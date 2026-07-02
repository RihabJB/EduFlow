from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session

from app.database import get_db

from app.models.grade import Grade

from app.schemas.grade import GradeCreate

from typing import List

router = APIRouter(
    prefix="/grades",
    tags=["Grades"]
)


@router.post("/")
def create_grade(
    grade_data: GradeCreate,
    db: Session = Depends(get_db)
):

    grade = Grade(
        value=grade_data.value,
        evaluation_name=grade_data.evaluation_name,
        semester=grade_data.semester,
        comment=grade_data.comment,
        student_id=grade_data.student_id,
        subject_id=grade_data.subject_id
    )

    db.add(grade)

    db.commit()

    db.refresh(grade)

    return grade

@router.post("/bulk")
def create_grades_bulk(
    grades_data: List[GradeCreate],
    db: Session = Depends(get_db)
):

    created_grades = []

    for grade_data in grades_data:

        grade = Grade(
            value=grade_data.value,
            evaluation_name=grade_data.evaluation_name,
            semester=grade_data.semester,
            comment=grade_data.comment,
            student_id=grade_data.student_id,
            subject_id=grade_data.subject_id
        )

        db.add(grade)

        created_grades.append(grade)

    db.commit()

    return {
        "message": f"{len(created_grades)} grades created successfully"
    }