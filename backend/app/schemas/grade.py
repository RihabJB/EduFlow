from pydantic import BaseModel, Field


class GradeCreate(BaseModel):
    value: float = Field(..., ge=0, le=20)
    evaluation_name: str | None = None
    semester: int = Field(..., ge=1, le=2)
    comment: str | None = None
    student_id: int
    subject_id: int