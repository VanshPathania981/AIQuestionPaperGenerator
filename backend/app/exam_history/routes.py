
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import ExamHistory, User
from app.auth.routes import get_current_user


router = APIRouter(
    prefix="/exam-history",
    tags=["Exam History"]
)


@router.get("/")
def get_exam_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    exams = (
        db.query(ExamHistory)
        .filter(ExamHistory.user_id == current_user.id)
        .order_by(ExamHistory.id.desc())
        .all()
    )

    return [
        {
            "id": exam.id,
            "exam_title": exam.exam_title,
            "exam_date": exam.exam_date,
            "duration": exam.duration,
            "total_marks": exam.total_marks,
            "subject_id": exam.subject_id,
            "syllabus_id": exam.syllabus_id,
            "question_paper_path": exam.question_paper_path,
            "answer_key_path": exam.answer_key_path,
            "created_at": exam.created_at
        }
        for exam in exams
    ]
