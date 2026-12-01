
import json

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from typing import Optional
from app.database.models import Question, Topic, Syllabus, Subject
from app.auth.routes import get_db, get_current_user
from app.ml.predict import predict_difficulty

router = APIRouter(
    prefix="/questions",
    tags=["Questions"]
)

# ==========================================
# REQUEST SCHEMAS
# ==========================================

class QuestionCreate(BaseModel):
    question_text: str = Field(min_length=5)
    question_type: str
    difficulty: Optional[str] = "Medium"
    marks: float = Field(gt=0)
    answer: str | None = None
    options: list[str] | None = None
    topic_id: int

    @field_validator("question_type")
    @classmethod
    def validate_question_type(cls, value):
        if value not in ["MCQ", "SHORT_ANSWER", "LONG_ANSWER"]:
            raise ValueError("Invalid question type")
        return value

    @field_validator("difficulty")
    @classmethod
    def validate_difficulty(cls, value):
        if value is not None and value not in ["Easy", "Medium", "Hard"]:
            raise ValueError("Invalid difficulty")
        return value
    @field_validator("options")
    @classmethod
    def validate_options(cls, value, info):
        if info.data.get("question_type") == "MCQ":
            if not value or len(value) != 4:
                raise ValueError("MCQs require exactly four options")
        return value

class BulkQuestionCreate(BaseModel):
    questions: list[QuestionCreate] = Field(
        min_length=1,
        max_length=100
    )

class QuestionUpdate(BaseModel):
    question_text: str | None = Field(default=None, min_length=5)
    question_type: str | None = None
    difficulty: str | None = None
    marks: float | None = Field(default=None, gt=0)
    answer: str | None = None
    options: list[str] | None = None

# ==========================================
# VERIFY TOPIC OWNERSHIP
# ==========================================

def get_owned_topic(topic_id: int, db: Session, user):

    topic = (
        db.query(Topic)
        .join(Syllabus)
        .join(Subject)
        .filter(
            Topic.id == topic_id,
            Subject.user_id == user.id
        )
        .first()
    )

    if not topic:
        raise HTTPException(
            status_code=404,
            detail="Topic not found"
        )

    return topic

# ==========================================
# QUESTION RESPONSE
# ==========================================

def question_response(question):

    return {
        "id": question.id,
        "question_text": question.question_text,
        "question_type": question.question_type,
        "difficulty": question.difficulty,
        "marks": question.marks,
        "answer": question.answer,
        "options": json.loads(question.options) if question.options else None,
        "topic_id": question.topic_id
    }

# ==========================================
# ML DIFFICULTY PREDICTION
# ==========================================
def get_predicted_difficulty(question_data, topic):

    try:
        # Get subject through Topic -> Syllabus -> Subject
        subject_name = topic.syllabus.subject.name

        result = predict_difficulty(
            question_text=question_data.question_text,
            question_type=question_data.question_type,
            marks=question_data.marks,
            topic_name=topic.name,
            subject_name=subject_name
        )

        predicted = str(
            result["predicted_difficulty"]
        ).strip().capitalize()

        if predicted not in ["Easy", "Medium", "Hard"]:
            raise ValueError(
                f"Invalid predicted difficulty: {predicted}"
            )

        return predicted

    except Exception as error:
        print("ML difficulty prediction error:", error)

        raise HTTPException(
            status_code=503,
            detail="Difficulty prediction failed. Please try again."
        )
# ==========================================
# CREATE SINGLE QUESTION
# ==========================================

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_question(
    data: QuestionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    topic = get_owned_topic(
        data.topic_id,
        db,
        current_user
    )

    if data.question_type == "MCQ" and not data.answer:
        raise HTTPException(
            status_code=400,
            detail="MCQs require a correct answer"
        )

    try:

        predicted_difficulty = get_predicted_difficulty(
            data,
            topic
        )

        question = Question(
            question_text=data.question_text,
            question_type=data.question_type,
            difficulty=predicted_difficulty,
            marks=data.marks,
            answer=data.answer,
            options=json.dumps(data.options) if data.options else None,
            topic_id=data.topic_id
        )

        db.add(question)
        db.commit()
        db.refresh(question)

        return question_response(question)

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()
        print("Question creation error:", error)

        raise HTTPException(
            status_code=500,
            detail="Could not create question"
        )

# ==========================================
# BULK CREATE QUESTIONS
# ==========================================

@router.post("/bulk", status_code=status.HTTP_201_CREATED)
def create_questions_bulk(
    data: BulkQuestionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    created_questions = []
    topic_cache = {}

    try:

        for item in data.questions:

            # Verify topic ownership
            if item.topic_id not in topic_cache:

                topic_cache[item.topic_id] = get_owned_topic(
                    item.topic_id,
                    db,
                    current_user
                )

            topic = topic_cache[item.topic_id]

            # Validate MCQ answer
            if item.question_type == "MCQ" and not item.answer:

                raise HTTPException(
                    status_code=400,
                    detail="MCQs require a correct answer"
                )

            # Predict difficulty using ML
            predicted_difficulty = get_predicted_difficulty(
                item,
                topic
            )

            # Create question
            question = Question(
                question_text=item.question_text,
                question_type=item.question_type,
                difficulty=predicted_difficulty,
                marks=item.marks,
                answer=item.answer,
                options=json.dumps(item.options) if item.options else None,
                topic_id=item.topic_id
            )

            db.add(question)
            created_questions.append(question)

        # Save all questions together
        db.commit()

        for question in created_questions:
            db.refresh(question)

        return {
            "message": "Questions created successfully",
            "total_created": len(created_questions),
            "questions": [
                question_response(q)
                for q in created_questions
            ]
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as error:
        db.rollback()
        print("Bulk question creation error:", error)

        raise HTTPException(
            status_code=500,
            detail="Could not create questions in bulk"
        )

# ==========================================
# GET QUESTIONS BY TOPIC
# ==========================================

@router.get("/topic/{topic_id}")
def get_topic_questions(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    get_owned_topic(
        topic_id,
        db,
        current_user
    )

    questions = (
        db.query(Question)
        .filter(Question.topic_id == topic_id)
        .all()
    )

    return [
        question_response(q)
        for q in questions
    ]

# ==========================================
# GET SINGLE QUESTION
# ==========================================

@router.get("/{question_id}")
def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    question = (
        db.query(Question)
        .join(Topic)
        .join(Syllabus)
        .join(Subject)
        .filter(
            Question.id == question_id,
            Subject.user_id == current_user.id
        )
        .first()
    )

    if not question:

        raise HTTPException(
            status_code=404,
            detail="Question not found"
        )

    return question_response(question)

# ==========================================
# UPDATE QUESTION
# ==========================================

@router.put("/{question_id}")
def update_question(
    question_id: int,
    data: QuestionUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    question = (
        db.query(Question)
        .join(Topic)
        .join(Syllabus)
        .join(Subject)
        .filter(
            Question.id == question_id,
            Subject.user_id == current_user.id
        )
        .first()
    )

    if not question:

        raise HTTPException(
            status_code=404,
            detail="Question not found"
        )

    updates = data.model_dump(exclude_unset=True)

    if "question_type" in updates and updates["question_type"] not in [
        "MCQ",
        "SHORT_ANSWER",
        "LONG_ANSWER"
    ]:

        raise HTTPException(
            status_code=400,
            detail="Invalid question type"
        )

    if "difficulty" in updates and updates["difficulty"] not in [
        "Easy",
        "Medium",
        "Hard"
    ]:

        raise HTTPException(
            status_code=400,
            detail="Invalid difficulty"
        )

    final_type = updates.get(
        "question_type",
        question.question_type
    )

    final_options = updates.get(
        "options",
        json.loads(question.options) if question.options else None
    )

    if final_type == "MCQ":

        if not final_options or len(final_options) != 4:

            raise HTTPException(
                status_code=400,
                detail="MCQs require exactly four options"
            )

        if "answer" in updates and not updates["answer"]:

            raise HTTPException(
                status_code=400,
                detail="MCQs require a correct answer"
            )

        if "answer" not in updates and not question.answer:

            raise HTTPException(
                status_code=400,
                detail="MCQs require a correct answer"
            )

    for field, value in updates.items():

        if field == "options":

            question.options = (
                json.dumps(value) if value else None
            )

        else:

            setattr(question, field, value)

    if final_type != "MCQ":
        question.options = None

    try:

        db.commit()
        db.refresh(question)

        return question_response(question)

    except Exception as error:

        db.rollback()
        print("Question update error:", error)

        raise HTTPException(
            status_code=500,
            detail="Could not update question"
        )

# ==========================================
# DELETE QUESTION
# ==========================================

@router.delete("/{question_id}")
def delete_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    question = (
        db.query(Question)
        .join(Topic)
        .join(Syllabus)
        .join(Subject)
        .filter(
            Question.id == question_id,
            Subject.user_id == current_user.id
        )
        .first()
    )

    if not question:

        raise HTTPException(
            status_code=404,
            detail="Question not found"
        )

    try:

        db.delete(question)
        db.commit()

        return {
            "message": "Question deleted successfully"
        }

    except Exception as error:

        db.rollback()
        print("Question deletion error:", error)

        raise HTTPException(
            status_code=500,
            detail="Could not delete question"
        )