from pydantic import BaseModel, Field


class SubjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    subject_code: str = Field(min_length=2, max_length=20)
    description: str | None = None


class SubjectResponse(BaseModel):
    id: int
    name: str
    subject_code: str
    description: str | None
    user_id: int

    model_config = {"from_attributes": True}


class SubjectUpdate(BaseModel):
    name: str | None = None
    subject_code: str | None = None
    description: str | None = None