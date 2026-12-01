
from pathlib import Path
from uuid import uuid4
from io import BytesIO

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session
from pypdf import PdfReader

from app.database.models import Syllabus, Subject
from app.auth.routes import get_db, get_current_user
from app.database.models import Syllabus, Subject, Topic
from app.topic_extraction.extractor import extract_topics

router = APIRouter(prefix="/syllabus", tags=["Syllabus"])

BACKEND_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BACKEND_DIR / "app" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/subjects/{subject_id}/upload", status_code=status.HTTP_201_CREATED)
async def upload_syllabus(
    subject_id: int,
    file: UploadFile = File(...),
    title: str | None = Form(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Confirm that the subject belongs to this faculty member.
    subject = db.query(Subject).filter(
        Subject.id == subject_id,
        Subject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject not found or not assigned to you"
        )

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    contents = await file.read(MAX_FILE_SIZE + 1)

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="PDF must be 10 MB or smaller")

    if not contents.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="Invalid PDF file")

    try:
        reader = PdfReader(BytesIO(contents))

        if reader.is_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Password-protected PDFs are not supported"
            )

        if len(reader.pages) > 600:
            raise HTTPException(status_code=400, detail="PDF cannot exceed 600 pages")

        extracted_text = "\n".join(
            page.extract_text() or "" for page in reader.pages
        ).strip()

        if not extracted_text:
            raise HTTPException(
                status_code=400,
                detail="No selectable text found. Scanned PDFs need OCR support."
            )

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read this PDF")

    filename = f"{uuid4().hex}.pdf"
    saved_path = UPLOAD_DIR / filename

    syllabus_title = (title or Path(file.filename).stem).strip()
    if not syllabus_title:
        raise HTTPException(status_code=400, detail="Syllabus title is required")

    try:
        saved_path.write_bytes(contents)

        syllabus = Syllabus(
            title=syllabus_title,
            file_path=f"app/uploads/{filename}",
            extracted_text=extracted_text,
            subject_id=subject_id,
        )

        db.add(syllabus)
        db.commit()
        db.refresh(syllabus)

        return {
            "message": "Syllabus uploaded successfully",
            "id": syllabus.id,
            "title": syllabus.title,
            "subject_id": syllabus.subject_id,
            "extracted_characters": len(extracted_text),
        }

    except Exception:
        db.rollback()
        saved_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Could not save syllabus"
        )

    finally:
        await file.close()


@router.get("/subjects/{subject_id}")
def get_subject_syllabi(
    subject_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    subject = db.query(Subject).filter(
        Subject.id == subject_id,
        Subject.user_id == current_user.id
    ).first()

    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    syllabi = db.query(Syllabus).filter(
        Syllabus.subject_id == subject_id
    ).all()

    return [
        {
            "id": syllabus.id,
            "title": syllabus.title,
            "subject_id": syllabus.subject_id,
            "file_path": syllabus.file_path,
            "extracted_characters": len(syllabus.extracted_text or "")
        }
        for syllabus in syllabi
    ]


@router.get("/{syllabus_id}")
def get_syllabus_details(
    syllabus_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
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
            detail="Syllabus not found"
        )

    return {
        "id": syllabus.id,
        "title": syllabus.title,
        "subject_id": syllabus.subject_id,
        "extracted_text": syllabus.extracted_text
    }


@router.post("/{syllabus_id}/extract-topics")
def extract_and_save_topics(
    syllabus_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Find syllabus and verify faculty ownership.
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
            detail="Syllabus not found"
        )

    if not syllabus.extracted_text:
        raise HTTPException(
            status_code=400,
            detail="No extracted syllabus text available"
        )

    # Avoid creating duplicate topics.
    existing_topics = db.query(Topic).filter(
        Topic.syllabus_id == syllabus_id
    ).first()

    if existing_topics:
        raise HTTPException(
            status_code=409,
            detail="Topics have already been extracted for this syllabus"
        )

    # Extract units and topics.
    extracted_units = extract_topics(syllabus.extracted_text)

    if not extracted_units:
        raise HTTPException(
            status_code=422,
            detail="No units or topics could be identified"
        )

    saved_topics = []

    try:
        for unit in extracted_units:
            for topic_data in unit["topics"]:

                subtopics_text = "\n".join(
                    topic_data["subtopics"]
                )

                topic = Topic(
                    name=topic_data["title"],
                    syllabus_id=syllabus_id,
                    unit_name=unit["title"],
                    subtopics=subtopics_text
                )

                db.add(topic)
                saved_topics.append({
                    "unit": unit["title"],
                    "topic": topic_data["title"],
                    "subtopics": topic_data["subtopics"]
                })

        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save extracted topics"
        )

    return {
        "message": "Topics extracted and saved successfully",
        "syllabus_id": syllabus_id,
        "total_topics": len(saved_topics),
        "topics": saved_topics
    }
