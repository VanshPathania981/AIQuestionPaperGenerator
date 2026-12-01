
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.models import User, Institution
from app.auth.routes import get_db, get_current_user
from app.schemas.user import UserRegister, UserResponse
from app.auth.security import hash_password
from app.schemas.user import FacultyUpdate
from pydantic import BaseModel, Field
from app.database.connection import get_db
from app.auth.routes import get_current_user
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

class InstitutionUpdate(BaseModel):
    college_name: str = Field(min_length=2, max_length=255)
    university_name: str = Field(min_length=2, max_length=255)

# ==========================================
# ADMIN AUTHORIZATION
# ==========================================

def require_admin(
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    return current_user


# ==========================================
# GET ALL FACULTY
# ==========================================

@router.get("/faculty")
def get_all_faculty(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    faculty = db.query(User).filter(
        User.role == "faculty"
    ).all()

    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
        for user in faculty
    ]


# ==========================================
# CREATE FACULTY
# ==========================================

@router.post(
    "/faculty",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def create_faculty(
    faculty: UserRegister,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    existing_user = db.query(User).filter(
        User.email == faculty.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    new_faculty = User(
        name=faculty.name,
        email=faculty.email,
        password_hash=hash_password(faculty.password),
        role="faculty"
    )

    try:
        db.add(new_faculty)
        db.commit()
        db.refresh(new_faculty)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create faculty account"
        )

    return new_faculty

@router.put("/faculty/{faculty_id}", response_model=UserResponse)
def update_faculty(
    faculty_id: int,
    data: FacultyUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    faculty = db.query(User).filter(
        User.id == faculty_id,
        User.role == "faculty"
    ).first()

    if not faculty:
        raise HTTPException(
            status_code=404,
            detail="Faculty not found"
        )

    update_data = data.model_dump(exclude_unset=True)

    if "email" in update_data:
        existing = db.query(User).filter(
            User.email == update_data["email"],
            User.id != faculty_id
        ).first()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

    for key, value in update_data.items():
        setattr(faculty, key, value)

    try:
        db.commit()
        db.refresh(faculty)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already registered")

    return faculty

@router.patch("/faculty/{faculty_id}/deactivate")
def deactivate_faculty(
    faculty_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    faculty = db.query(User).filter(
        User.id == faculty_id,
        User.role == "faculty"
    ).first()

    if not faculty:
        raise HTTPException(
            status_code=404,
            detail="Faculty not found"
        )

    faculty.is_active = False

    db.commit()

    return {
        "message": "Faculty deactivated successfully"
    }

# ==========================================
# ASSIGN SUBJECT TO FACULTY
# ==========================================

@router.patch("/subjects/{subject_id}/assign/{faculty_id}")
def assign_subject(
    subject_id: int,
    faculty_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    from app.database.models import Subject

    faculty = db.query(User).filter(
        User.id == faculty_id,
        User.role == "faculty",
        User.is_active == True
    ).first()

    if not faculty:
        raise HTTPException(
            status_code=404,
            detail="Active faculty not found"
        )

    subject = db.query(Subject).filter(
        Subject.id == subject_id
    ).first()

    if not subject:
        raise HTTPException(
            status_code=404,
            detail="Subject not found"
        )

    subject.user_id = faculty.id

    db.commit()
    db.refresh(subject)

    return {
        "message": "Subject assigned successfully",
        "subject_id": subject.id,
        "faculty_id": faculty.id,
        "faculty_name": faculty.name
    }

@router.get("/subjects")
def get_all_subjects(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    from app.database.models import Subject

    subjects = db.query(Subject).all()

    return [
        {
            "id": subject.id,
            "name": subject.name,
            "subject_code": subject.subject_code,
            "faculty_id": subject.user_id
        }
        for subject in subjects
    ]



@router.put("/institution")
def update_institution(
    data: InstitutionUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can update institution details"
        )

    institution = db.query(Institution).first()

    if institution is None:
        institution = Institution(
            college_name=data.college_name.strip(),
            university_name=data.university_name.strip()
        )
        db.add(institution)
    else:
        institution.college_name = data.college_name.strip()
        institution.university_name = data.university_name.strip()

    if not institution.college_name or not institution.university_name:
        raise HTTPException(
            status_code=400,
            detail="College and university names are mandatory"
        )

    db.commit()
    db.refresh(institution)

    return {
        "message": "Institution details saved successfully",
        "college_name": institution.college_name,
        "university_name": institution.university_name
    }


@router.get("/institution")
def get_institution(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    institution = db.query(Institution).first()

    if not institution:
        raise HTTPException(
            status_code=404,
            detail="Institution details have not been configured"
        )

    return {
        "college_name": institution.college_name,
        "university_name": institution.university_name
    }