from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session

from app.database import get_db

from app.models.competency import Competency

from app.schemas.competency import CompetencyCreate


router = APIRouter(
    prefix="/competencies",
    tags=["Competencies"]
)


@router.post("/")
def create_competency(
    competency_data: CompetencyCreate,
    db: Session = Depends(get_db)
):

    competency = Competency(
        name=competency_data.name,
        description=competency_data.description,
        subject_id=competency_data.subject_id
    )

    db.add(competency)

    db.commit()

    db.refresh(competency)

    return competency