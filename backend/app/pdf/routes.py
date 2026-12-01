
import json
import random
import shutil
import zipfile

from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from pypdf import PdfReader

from app.database.connection import get_db
from app.database.models import (
    Institution,
    Subject,
    Syllabus,
    Question,
    Topic,
    User,
    ExamHistory,
)
from app.auth.routes import get_current_user

from app.pdf.service import (
    generate_pdf,
    generate_answer_key_pdf,
)


router = APIRouter(
    prefix="/pdf",
    tags=["PDF Generation"]
)


# ==========================================
# PDF STORAGE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

PDF_STORAGE_DIR = BASE_DIR / "generated_pdfs"


# ==========================================
# REQUEST SCHEMAS
# ==========================================

class SectionConfig(BaseModel):
    question_type: str
    marks: int = Field(gt=0)


class PDFGenerateRequest(BaseModel):
    syllabus_id: int

    exam_title: str = Field(
        min_length=2,
        max_length=255
    )

    exam_date: str
    duration: str

    total_marks: int = Field(gt=0)

    easy_percentage: int = Field(
        default=30,
        ge=0,
        le=100
    )

    medium_percentage: int = Field(
        default=40,
        ge=0,
        le=100
    )

    hard_percentage: int = Field(
        default=30,
        ge=0,
        le=100
    )

    topic_ids: list[int] | None = None

    sections: list[SectionConfig] = Field(
        min_length=1
    )


# ==========================================
# VALIDATE REQUEST
# ==========================================

def validate_request(request: PDFGenerateRequest):

    percentage_total = (
        request.easy_percentage
        + request.medium_percentage
        + request.hard_percentage
    )

    if percentage_total != 100:
        raise HTTPException(
            status_code=400,
            detail="Difficulty percentages must total 100"
        )

    section_total = sum(
        section.marks
        for section in request.sections
    )

    if section_total != request.total_marks:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Section marks must equal total marks",
                "section_marks": section_total,
                "requested_marks": request.total_marks
            }
        )

    allowed_types = {
        "MCQ",
        "SHORT_ANSWER",
        "LONG_ANSWER"
    }

    for section in request.sections:

        question_type = section.question_type.upper()

        if question_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid question type: {section.question_type}"
            )


# ==========================================
# CHECK SYLLABUS OWNERSHIP
# ==========================================

def get_owned_syllabus(db, syllabus_id, current_user):

    syllabus = (
        db.query(Syllabus)
        .join(Subject)
        .filter(
            Syllabus.id == syllabus_id,
            Subject.user_id == current_user.id
        )
        .first()
    )

    if not syllabus:
        raise HTTPException(
            status_code=404,
            detail="Syllabus not found or access denied"
        )

    return syllabus


# ==========================================
# GET INSTITUTION
# ==========================================

def get_institution(db):

    institution = db.query(Institution).first()

    if not institution:
        raise HTTPException(
            status_code=400,
            detail="Admin must configure institution details first"
        )

    if (
        not institution.college_name
        or not institution.college_name.strip()
        or not institution.university_name
        or not institution.university_name.strip()
    ):
        raise HTTPException(
            status_code=400,
            detail="College and university names are mandatory"
        )

    return institution


# ==========================================
# GET SYLLABUS QUESTIONS
# ==========================================


def get_syllabus_questions(db, request):

    query = (
        db.query(Question)
        .join(Topic)
        .filter(
            Topic.syllabus_id == request.syllabus_id
        )
    )

    if request.topic_ids:
        query = query.filter(
            Topic.id.in_(request.topic_ids)
        )

    questions = query.all()

    print("\n========== QUESTION FETCH DEBUG ==========")
    print("Syllabus ID:", request.syllabus_id)
    print("Selected Topic IDs:", request.topic_ids)
    print("Total Questions Found:", len(questions))

    for q in questions:
        print(
            "ID:", q.id,
            "| Topic:", q.topic_id,
            "| Type:", q.question_type,
            "| Difficulty:", q.difficulty,
            "| Marks:", q.marks
        )

    print("==========================================\n")

    if not questions:
        raise HTTPException(
            status_code=404,
            detail="No questions found for this syllabus or selected topics"
        )

    return questions

# ==========================================
# PREPARE QUESTION DATA
# ==========================================

def prepare_question_data(
    questions,
    include_answers=False
):

    question_data = []

    for question in questions:

        options = question.options

        if isinstance(options, str):
            try:
                options = json.loads(options)
            except (json.JSONDecodeError, TypeError):
                options = []

        item = {
            "id": question.id,
            "question_text": question.question_text,
            "question_type": question.question_type,
            "difficulty": question.difficulty,
            "marks": question.marks,
            "options": options
        }

        if include_answers:
            item["answer"] = question.answer

        question_data.append(item)

    return question_data


# ==========================================
# SELECT QUESTIONS
# ==========================================

def select_paper_questions(
    questions,
    sections,
    easy_percentage=30,
    medium_percentage=40,
    hard_percentage=30
):

    selected_questions = []
    available_questions = list(questions)

    total_marks = sum(
        section.marks for section in sections
    )

    targets = {
        "Easy": total_marks * easy_percentage / 100,
        "Medium": total_marks * medium_percentage / 100,
        "Hard": total_marks * hard_percentage / 100
    }

    selected_marks = {
        "Easy": 0,
        "Medium": 0,
        "Hard": 0
    }

    for section in sections:

        candidates = [
            q for q in available_questions
            if (
                (q.question_type or "").upper()
                == section.question_type.upper()
                and q.marks <= section.marks
            )
        ]

        # Store all possible combinations for each mark total.
        dp = {0: [[]]}

        for question in candidates:

            for current_marks in sorted(
                list(dp.keys()),
                reverse=True
            ):

                new_marks = current_marks + question.marks

                if new_marks > section.marks:
                    continue

                existing_combinations = dp.get(
                    current_marks,
                    []
                )

                for combination in existing_combinations:

                    new_combination = combination + [question]

                    dp.setdefault(new_marks, [])

                    if len(dp[new_marks]) < 2000:
                        dp[new_marks].append(new_combination)

        if section.marks not in dp:

            print("\n========== SELECTION FAILED ==========")
            print("Question Type:", section.question_type)
            print("Required Marks:", section.marks)
            print("Available Candidates:", len(candidates))
            print("Available Mark Combinations:", sorted(dp.keys()))
            print("======================================")

            generated_marks = sum(
                q.marks for q in selected_questions
            )

            return None, generated_marks

        combinations = dp[section.marks]

        def combination_score(combination):

            score = 0

            for difficulty in ["Easy", "Medium", "Hard"]:

                added_marks = sum(
                    q.marks
                    for q in combination
                    if (q.difficulty or "").capitalize()
                    == difficulty
                )

                remaining_target = (
                    targets[difficulty]
                    - selected_marks[difficulty]
                )

                score += abs(
                    remaining_target - added_marks
                )

            return score

        best_score = min(
            combination_score(combo)
            for combo in combinations
        )

        best_combinations = [
            combo
            for combo in combinations
            if combination_score(combo) == best_score
        ]

        chosen_questions = random.choice(
            best_combinations
        )

        for question in chosen_questions:

            selected_questions.append(question)

            available_questions.remove(question)

            difficulty = (
                question.difficulty or ""
            ).capitalize()

            if difficulty in selected_marks:
                selected_marks[difficulty] += question.marks

    generated_marks = sum(
        q.marks for q in selected_questions
    )

    return selected_questions, generated_marks


# ==========================================
# CHECK PDF PAGE LIMIT
# ==========================================

def check_pdf_page_limit(pdf_buffer):

    pdf_buffer.seek(0)

    reader = PdfReader(pdf_buffer)

    if len(reader.pages) > 200:
        raise HTTPException(
            status_code=400,
            detail="Generated PDF cannot exceed 200 pages"
        )

    pdf_buffer.seek(0)


# ==========================================
# SAVE BOTH PDF FILES
# ==========================================

def save_exam_pdfs(question_pdf, answer_pdf):

    exam_id = str(uuid4())

    exam_folder = PDF_STORAGE_DIR / exam_id

    exam_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    question_path = exam_folder / "Question_Paper.pdf"
    answer_path = exam_folder / "Answer_Key.pdf"

    question_pdf.seek(0)
    answer_pdf.seek(0)

    question_path.write_bytes(
        question_pdf.read()
    )

    answer_path.write_bytes(
        answer_pdf.read()
    )

    return (
        str(question_path),
        str(answer_path)
    )


# ==========================================
# GENERATE QUESTION PAPER
# ==========================================

@router.post("/generate")
def download_question_paper(
    request: PDFGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    validate_request(request)

    institution = get_institution(db)

    syllabus = get_owned_syllabus(
        db,
        request.syllabus_id,
        current_user
    )

    subject = syllabus.subject

    questions = get_syllabus_questions(
        db,
        request
    )

    selected_questions, generated_marks = select_paper_questions(
        questions,
        request.sections,
        request.easy_percentage,
        request.medium_percentage,
        request.hard_percentage
    )

    if (
        selected_questions is None
        or generated_marks != request.total_marks
    ):
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Could not generate the requested question paper",
                "requested_marks": request.total_marks,
                "generated_marks": generated_marks
            }
        )

    question_data = prepare_question_data(
        selected_questions,
        include_answers=False
    )

    pdf_buffer = generate_pdf(
        institution=institution,
        subject=subject,
        exam_title=request.exam_title,
        exam_date=request.exam_date,
        duration=request.duration,
        total_marks=generated_marks,
        questions=question_data
    )

    check_pdf_page_limit(pdf_buffer)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
                'attachment; filename="AIExamGenerator_QuestionPaper.pdf"'
        }
    )


# ==========================================
# GENERATE ANSWER KEY
# ==========================================

@router.post("/generate-answer-key")
def generate_answer_key(
    request: PDFGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    validate_request(request)

    institution = get_institution(db)

    get_owned_syllabus(
        db,
        request.syllabus_id,
        current_user
    )

    questions = get_syllabus_questions(
        db,
        request
    )

    selected_questions, generated_marks = select_paper_questions(
        questions,
        request.sections,
        request.easy_percentage,
        request.medium_percentage,
        request.hard_percentage
    )

    if (
        selected_questions is None
        or generated_marks != request.total_marks
    ):
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Could not generate the requested answer key",
                "requested_marks": request.total_marks,
                "generated_marks": generated_marks
            }
        )

    question_data = prepare_question_data(
        selected_questions,
        include_answers=True
    )

    pdf_buffer = generate_answer_key_pdf(
        institution=institution,
        questions=question_data,
        exam_title=request.exam_title,
        total_marks=generated_marks
    )

    check_pdf_page_limit(pdf_buffer)

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
                'attachment; filename="AIExamGenerator_AnswerKey.pdf"'
        }
    )


# ==========================================
# GENERATE COMPLETE EXAM
# QUESTION PAPER + ANSWER KEY + ZIP
# ==========================================

@router.post("/generate-complete")
def generate_complete_exam(
    request: PDFGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    # 1. Validate request
    validate_request(request)

    # 2. Get institution
    institution = get_institution(db)

    # 3. Verify syllabus ownership
    syllabus = get_owned_syllabus(
        db,
        request.syllabus_id,
        current_user
    )

    subject = syllabus.subject

    # 4. Get questions
    questions = get_syllabus_questions(
        db,
        request
    )

    # 5. Select questions ONCE
    selected_questions, generated_marks = select_paper_questions(
        questions,
        request.sections,
        request.easy_percentage,
        request.medium_percentage,
        request.hard_percentage
    )

    if (
        selected_questions is None
        or generated_marks != request.total_marks
    ):
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Could not generate the complete exam",
                "requested_marks": request.total_marks,
                "generated_marks": generated_marks,
                "remaining_marks": (
                    request.total_marks - generated_marks
                )
            }
        )

    # 6. Prepare question paper data
    question_data = prepare_question_data(
        selected_questions,
        include_answers=False
    )

    # 7. Prepare answer key data using SAME questions
    answer_data = prepare_question_data(
        selected_questions,
        include_answers=True
    )

    # 8. Generate question paper
    question_pdf = generate_pdf(
        institution=institution,
        subject=subject,
        exam_title=request.exam_title,
        exam_date=request.exam_date,
        duration=request.duration,
        total_marks=generated_marks,
        questions=question_data
    )

    # 9. Generate answer key
    answer_pdf = generate_answer_key_pdf(
        institution=institution,
        questions=answer_data,
        exam_title=request.exam_title,
        total_marks=generated_marks
    )

    # 10. Check PDF page limits
    check_pdf_page_limit(question_pdf)
    check_pdf_page_limit(answer_pdf)

    # 11. Save PDFs
    question_pdf_path = None
    answer_pdf_path = None

    try:

        question_pdf_path, answer_pdf_path = save_exam_pdfs(
            question_pdf,
            answer_pdf
        )

        # 12. Save Exam History
        exam_record = ExamHistory(
            exam_title=request.exam_title,
            exam_date=request.exam_date,
            duration=request.duration,
            total_marks=generated_marks,
            subject_id=subject.id,
            syllabus_id=request.syllabus_id,
            user_id=current_user.id,
            question_paper_path=question_pdf_path,
            answer_key_path=answer_pdf_path
        )

        db.add(exam_record)
        db.commit()
        db.refresh(exam_record)

    except Exception as error:

        db.rollback()

        # Remove saved files if history creation fails
        if question_pdf_path:
            shutil.rmtree(
                Path(question_pdf_path).parent,
                ignore_errors=True
            )

        raise HTTPException(
            status_code=500,
            detail="Could not save generated exam and exam history."
        ) from error

    # 13. Create ZIP
    zip_buffer = BytesIO()

    with zipfile.ZipFile(
        zip_buffer,
        "w",
        zipfile.ZIP_DEFLATED
    ) as zip_file:

        question_pdf.seek(0)
        answer_pdf.seek(0)

        zip_file.writestr(
            "Question_Paper.pdf",
            question_pdf.read()
        )

        zip_file.writestr(
            "Answer_Key.pdf",
            answer_pdf.read()
        )

    zip_buffer.seek(0)

    # 14. Return ZIP
    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={
            "Content-Disposition":
                'attachment; filename="Complete_Exam.zip"'
        }
    )


# ==========================================
# DOWNLOAD SAVED QUESTION PAPER
# ==========================================

@router.get("/history/{exam_id}/question-paper")
def download_saved_question_paper(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    exam = (
        db.query(ExamHistory)
        .filter(
            ExamHistory.id == exam_id,
            ExamHistory.user_id == current_user.id
        )
        .first()
    )

    if not exam:
        raise HTTPException(
            status_code=404,
            detail="Exam history not found."
        )

    if not exam.question_paper_path:
        raise HTTPException(
            status_code=404,
            detail="Question paper file path not found."
        )

    file_path = Path(exam.question_paper_path)

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Question paper PDF does not exist."
        )

    return FileResponse(
        path=str(file_path),
        media_type="application/pdf",
        filename="Question_Paper.pdf"
    )


# ==========================================
# DOWNLOAD SAVED ANSWER KEY
# ==========================================

@router.get("/history/{exam_id}/answer-key")
def download_saved_answer_key(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    exam = (
        db.query(ExamHistory)
        .filter(
            ExamHistory.id == exam_id,
            ExamHistory.user_id == current_user.id
        )
        .first()
    )

    if not exam:
        raise HTTPException(
            status_code=404,
            detail="Exam history not found."
        )

    if not exam.answer_key_path:
        raise HTTPException(
            status_code=404,
            detail="Answer key file path not found."
        )

    file_path = Path(exam.answer_key_path)

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Answer key PDF does not exist."
        )

    return FileResponse(
        path=str(file_path),
        media_type="application/pdf",
        filename="Answer_Key.pdf"
    )
