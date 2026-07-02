from sqlalchemy.orm import Session

from app.models.grade import Grade
from app.models.student import Student
from app.models.subject import Subject


def get_student_average(
    db: Session,
    student_id: int
):

    grades = (
        db.query(Grade)
        .filter(
            Grade.student_id == student_id
        )
        .all()
    )

    if not grades:
        return 0

    return round(
        sum(g.value for g in grades)
        / len(grades),
        2
    )


def get_subject_performance(
    db: Session,
    student_id: int
):

    subjects = db.query(Subject).all()

    result = []

    for subject in subjects:

        grades = (
            db.query(Grade)
            .filter(
                Grade.student_id == student_id,
                Grade.subject_id == subject.id
            )
            .all()
        )

        if grades:

            average = (
                sum(g.value for g in grades)
                / len(grades)
            )

            result.append({
                "subject": subject.name,
                "average": round(
                    average,
                    2
                )
            })

    return result