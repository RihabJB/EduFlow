from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session

from app.database import get_db
from app.models.subject import Subject
from app.schemas.subject import SubjectCreate
from app.models.grade import Grade


router = APIRouter(
    prefix="/subjects",
    tags=["Subjects"]
)


@router.post("/")
def create_subject(
    subject_data: SubjectCreate,
    db: Session = Depends(get_db)
):

    subject = Subject(
        name=subject_data.name,
        description=subject_data.description
    )

    db.add(subject)

    db.commit()

    db.refresh(subject)

    return subject

@router.get("/performance")
def subject_performance(
    db: Session = Depends(get_db)
):

    subjects = db.query(Subject).all()

    results = []

    for subject in subjects:

        grades = (
            db.query(Grade)
            .filter(
                Grade.subject_id == subject.id
            )
            .all()
        )

        if grades:

            average = (
                sum(
                    grade.value
                    for grade in grades
                )
                / len(grades)
            )

            results.append({
                "subject": subject.name,
                "average": round(
                    average,
                    2
                )
            })

    return results