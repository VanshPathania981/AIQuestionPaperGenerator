
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.ml.predict import predict_difficulty
from app.database.models import Question, Topic, Syllabus, Subject
from app.database.connection import get_db
from app.auth.routes import get_current_user


router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"]
)


class DifficultyRequest(BaseModel):
    question_text: str = Field(min_length=3)
    question_type: str
    marks: float = Field(gt=0)
    topic_name: str
    topic_id: int = Field(gt=0)


@router.post("/predict-difficulty")
def predict_question_difficulty(
    request: DifficultyRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # 1. Find selected topic
    topic = db.query(Topic).filter(
        Topic.id == request.topic_id
    ).first()

    if not topic:
        raise HTTPException(
            status_code=404,
            detail="Selected topic was not found."
        )

    # 2. Find syllabus
    syllabus = db.query(Syllabus).filter(
        Syllabus.id == topic.syllabus_id
    ).first()

    if not syllabus:
        raise HTTPException(
            status_code=404,
            detail="Syllabus was not found."
        )

    # 3. Find subject
    subject = db.query(Subject).filter(
        Subject.id == syllabus.subject_id
    ).first()

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject was not found."
        )

    # 4. Verify ownership
    if subject.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to predict difficulty for this topic."
        )

    # 5. Allow only supported subjects
    supported_subjects = [
        "computer science",
        "dsa",
        "data structures",
        "data structures and algorithms",
        "mathematics",
        "math",
        "maths"
    ]

    if subject.name.strip().lower() not in supported_subjects:
        raise HTTPException(
            status_code=400,
            detail=(
                f"AI difficulty prediction is not currently "
                f"supported for {subject.name}."
            )
        )

    # 6. Predict difficulty
    try:
        result = predict_difficulty(
            request.question_text,
            request.question_type,
            request.marks,
            topic.name,
            subject.name
        )

        result["subject"] = subject.name
        return result

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An error occurred during difficulty prediction."
        )

@router.put("/correct-difficulty/{question_id}")
def correct_question_difficulty(
    question_id: int,
    difficulty: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    difficulty = difficulty.strip().lower()

    if difficulty not in ["easy", "medium", "hard"]:
        raise HTTPException(
            status_code=400,
            detail="Difficulty must be easy, medium or hard."
        )

    # Find question
    question = db.query(Question).filter(
        Question.id == question_id
    ).first()

    if not question:
        raise HTTPException(
            status_code=404,
            detail="Question does not exist."
        )

    # Find topic
    topic = db.query(Topic).filter(
        Topic.id == question.topic_id
    ).first()
    if not topic:
        raise HTTPException(
        status_code=404,
        detail="Question topic was not found."
        )
    # Find syllabus
    syllabus = db.query(Syllabus).filter(
        Syllabus.id == topic.syllabus_id
    ).first() if topic else None

    # Find subject
    subject = db.query(Subject).filter(
        Subject.id == syllabus.subject_id
    ).first() if syllabus else None

    # Verify ownership
    if not subject or subject.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to update this question."
        )

    # Save corrected difficulty
    question.difficulty = difficulty.capitalize()

    db.commit()
    db.refresh(question)

    return {
        "message": "Difficulty corrected successfully.",
        "question_id": question.id,
        "corrected_difficulty": question.difficulty
    }
