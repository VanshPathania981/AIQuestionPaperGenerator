
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Database
from app.database.base import Base
from app.database.connection import engine
from app.database import models

# Routers
from app.subjects.routes import router as subject_router
from app.auth.routes import router as auth_router
from app.syllabus.routes import router as syllabus_router
from app.questions.routes import router as questions_router
from app.topics.routes import router as topics_router
from app.generator.routes import router as generator_router
from app.admin.routes import router as admin_router
from app.pdf.routes import router as pdf_router
from app.exam_history.routes import router as exam_history_router
from app.ml.routes import router as ml_router


# Create database tables
Base.metadata.create_all(bind=engine)


# Initialize FastAPI
app = FastAPI(
    title="AIExamGenerator API",
    description="AI-powered examination question paper generator",
    version="1.0.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register routers
app.include_router(auth_router)
app.include_router(subject_router)
app.include_router(syllabus_router)
app.include_router(topics_router)
app.include_router(questions_router)
app.include_router(generator_router)
app.include_router(admin_router)
app.include_router(pdf_router)
app.include_router(exam_history_router)
app.include_router(ml_router)


# Home route
@app.get("/")
def home():
    return {
        "message": "AIExamGenerator API is running"
    }


# Health check
@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "AIExamGenerator"
    }
