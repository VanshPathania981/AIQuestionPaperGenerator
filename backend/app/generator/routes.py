
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.auth.routes import get_current_user
from app.database.models import Question, Topic, Syllabus, Subject
from app.generator.service import generate_question_paper

router = APIRouter(prefix="/generator", tags=["Question Paper Generator"])



class PaperGenerateRequest(BaseModel):
    syllabus_id: int
    total_marks: int = Field(gt=0)

    easy_percentage: int = Field(default=30, ge=0, le=100)
    medium_percentage: int = Field(default=40, ge=0, le=100)
    hard_percentage: int = Field(default=30, ge=0, le=100)

    topic_ids: list[int] | None = None


@router.post("/generate")
def generate_paper(
    request: PaperGenerateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if (
        request.easy_percentage
        + request.medium_percentage
        + request.hard_percentage
        != 100
    ):
        raise HTTPException(
            status_code=400,
            detail="Difficulty percentages must total 100"
        )

    syllabus = (
        db.query(Syllabus)
        .join(Subject)
        .filter(
            Syllabus.id == request.syllabus_id,
            Subject.user_id == current_user.id
        )
        .first()
    )

    if not syllabus:
        raise HTTPException(
            status_code=404,
            detail="Syllabus not found"
        )

    # Validate selected topics belong to this syllabus
    if request.topic_ids is not None:

        if not request.topic_ids:
            raise HTTPException(
                status_code=400,
                detail="Please select at least one topic."
            )

    selected_topic_ids = set(request.topic_ids)

    valid_topic_ids = {
        topic_id
        for (topic_id,) in db.query(Topic.id)
        .filter(
            Topic.syllabus_id == request.syllabus_id,
            Topic.id.in_(selected_topic_ids)
        )
        .all()
    }

    if valid_topic_ids != selected_topic_ids:
        raise HTTPException(
            status_code=400,
            detail="One or more selected topics do not belong to this syllabus."
        )

    query = (
        db.query(Question)
        .join(Topic)
        .filter(Topic.syllabus_id == request.syllabus_id)
)

    if request.topic_ids is not None:
        query = query.filter(
        Question.topic_id.in_(request.topic_ids)
    )
    questions = query.all()

    if not questions:
        raise HTTPException(
            status_code=404,
            detail="No questions found for this syllabus"
        )
    
    available_marks = sum(
        q.marks for q in questions
    )

    if available_marks < request.total_marks:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Not enough questions in the question bank",
                "requested_marks": request.total_marks,
                "available_marks": available_marks,
                "missing_marks": request.total_marks - available_marks
            }
        )

    try:
        result = generate_question_paper(
            questions=questions,
            total_marks=request.total_marks,
            easy_percentage=request.easy_percentage,
            medium_percentage=request.medium_percentage,
            hard_percentage=request.hard_percentage,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {
        "syllabus_id": request.syllabus_id,
        "requested_marks": result["requested_marks"],
        "generated_marks": result["total_marks"],
        "remaining_marks": result["remaining_marks"],
        "questions": [
            {
                "id": q.id,
                "question_text": q.question_text,
                "question_type": q.question_type,
                "difficulty": q.difficulty,
                "marks": q.marks,
                "answer": q.answer,
                "topic_id": q.topic_id,
            }
            for q in result["questions"]
        ],
    }
