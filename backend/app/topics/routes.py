
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.models import Topic, Syllabus, Subject
from app.auth.routes import get_db, get_current_user

router = APIRouter(prefix="/topics", tags=["Topic Management"])


# Request schemas
class TopicCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str | None = None
    unit_name: str | None = None
    subtopics: str | None = None


class TopicUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = None
    unit_name: str | None = None
    subtopics: str | None = None


# Check whether a syllabus belongs to the logged-in faculty
def get_owned_syllabus(syllabus_id: int, db: Session, user):
    syllabus = (
        db.query(Syllabus)
        .join(Subject)
        .filter(
            Syllabus.id == syllabus_id,
            Subject.user_id == user.id
        )
        .first()
    )

    if not syllabus:
        raise HTTPException(
            status_code=404,
            detail="Syllabus not found"
        )

    return syllabus


# GET all topics of a syllabus
@router.get("/syllabus/{syllabus_id}")
def get_topics(
    syllabus_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    get_owned_syllabus(syllabus_id, db, current_user)

    topics = db.query(Topic).filter(
        Topic.syllabus_id == syllabus_id
    ).all()

    return topics


# GET individual topic
@router.get("/{topic_id}")
def get_topic(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    topic = (
        db.query(Topic)
        .join(Syllabus)
        .join(Subject)
        .filter(
            Topic.id == topic_id,
            Subject.user_id == current_user.id
        )
        .first()
    )

    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")

    return topic


# POST create topic manually
@router.post("/syllabus/{syllabus_id}", status_code=status.HTTP_201_CREATED)
def create_topic(
    syllabus_id: int,
    topic_data: TopicCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    get_owned_syllabus(syllabus_id, db, current_user)

    topic = Topic(
        name=topic_data.name,
        description=topic_data.description,
        unit_name=topic_data.unit_name,
        subtopics=topic_data.subtopics,
        syllabus_id=syllabus_id
    )

    try:
        db.add(topic)
        db.commit()
        db.refresh(topic)
        return topic

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not create topic"
        )


# PUT update topic
@router.put("/{topic_id}")
def update_topic(
    topic_id: int,
    topic_data: TopicUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    topic = (
        db.query(Topic)
        .join(Syllabus)
        .join(Subject)
        .filter(
            Topic.id == topic_id,
            Subject.user_id == current_user.id
        )
        .first()
    )

    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")

    updates = topic_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(topic, field, value)

    try:
        db.commit()
        db.refresh(topic)
        return topic

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not update topic"
        )


# DELETE topic
@router.delete("/{topic_id}")
def delete_topic(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    topic = (
        db.query(Topic)
        .join(Syllabus)
        .join(Subject)
        .filter(
            Topic.id == topic_id,
            Subject.user_id == current_user.id
        )
        .first()
    )

    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")

    try:
        db.delete(topic)
        db.commit()
        return {"message": "Topic deleted successfully"}

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not delete topic"
        )
