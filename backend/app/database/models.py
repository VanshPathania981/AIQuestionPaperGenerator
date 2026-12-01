from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    Float,
    Boolean,
)
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(30), default="faculty")
    is_active = Column(Boolean, default=True, nullable=False)
    subjects = relationship("Subject", back_populates="owner")
    role = Column(
        String(20),
        default="faculty",
        nullable=False
    )

class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    subject_code = Column(String(50))
    description = Column(Text)

    user_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="subjects")
    syllabi = relationship("Syllabus", back_populates="subject")

class Syllabus(Base):
    __tablename__ = "syllabi"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)

    extracted_text = Column(Text, nullable=True)

    subject_id = Column(
        Integer,
        ForeignKey("subjects.id"),
        nullable=False
    )

    subject = relationship(
        "Subject",
        back_populates="syllabi"
    )

    topics = relationship(
        "Topic",
        back_populates="syllabus"
    )


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)

    syllabus_id = Column(Integer, ForeignKey("syllabi.id"))

    syllabus = relationship("Syllabus", back_populates="topics")
    questions = relationship("Question", back_populates="topic")
    unit_name = Column(String(255), nullable=True)
    subtopics = Column(Text, nullable=True)


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    question_text = Column(Text, nullable=False)
    question_type = Column(String(50))
    difficulty = Column(String(30))
    marks = Column(Float, default=1.0)
    answer = Column(Text)
    options = Column(Text, nullable=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)

    topic = relationship("Topic", back_populates="questions")


class Institution(Base):
    __tablename__ = "institutions"

    id = Column(Integer, primary_key=True, index=True)

    college_name = Column(String(255), nullable=False)

    university_name = Column(String(255), nullable=False)



class ExamHistory(Base):
    __tablename__ = "exam_history"

    id = Column(Integer, primary_key=True, index=True)

    exam_title = Column(String(255), nullable=False)
    exam_date = Column(String(50), nullable=False)
    duration = Column(String(50), nullable=False)
    total_marks = Column(Integer, nullable=False)

    subject_id = Column(
        Integer,
        ForeignKey("subjects.id"),
        nullable=False
    )

    syllabus_id = Column(
        Integer,
        ForeignKey("syllabi.id"),
        nullable=False
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    question_paper_path = Column(String(500), nullable=True)
    answer_key_path = Column(String(500), nullable=True)

    created_at = Column(
        String(50),
        default=lambda: datetime.now().isoformat()
    )

    owner = relationship("User")
    subject = relationship("Subject")
    syllabus = relationship("Syllabus")