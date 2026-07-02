from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.student import Student
from app.models.classroom import ClassRoom
from app.models.subject import Subject
from app.models.grade import Grade

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/")
def dashboard(
    db: Session = Depends(get_db)
):

    students_count = db.query(Student).count()

    classrooms_count = db.query(ClassRoom).count()

    subjects_count = db.query(Subject).count()

    grades = db.query(Grade).all()

    overall_average = 0

    if grades:
        overall_average = (
            sum(g.value for g in grades)
            / len(grades)
        )

    return {
        "students_count": students_count,
        "classrooms_count": classrooms_count,
        "subjects_count": subjects_count,
        "overall_average": round(
            overall_average,
            2
        )
    }