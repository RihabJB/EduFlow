from pydantic import BaseModel


class CompetencyCreate(BaseModel):
    name: str
    description: str | None = None
    subject_id: int