from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import Grade, Student, Subject, User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/class/{class_id}")
def class_analytics(
    class_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Average, min and max grade per subject for a class."""
    results = (
        db.query(
            Subject.name.label("subject_name"),
            func.avg(Grade.value).label("average"),
            func.min(Grade.value).label("min"),
            func.max(Grade.value).label("max"),
            func.count(Grade.id).label("count"),
        )
        .join(Grade,   Grade.subject_id == Subject.id)
        .join(Student, Student.id       == Grade.student_id)
        .filter(Student.class_id == class_id)
        .group_by(Subject.id, Subject.name)
        .all()
    )
    return [
        {
            "subject": r.subject_name,
            "average": round(float(r.average), 2),
            "min":     round(float(r.min),     2),
            "max":     round(float(r.max),     2),
            "count":   r.count,
        }
        for r in results
    ]


@router.get("/class/{class_id}/students")
def class_students_averages(
    class_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Overall average for every student in a class, highest first."""
    results = (
        db.query(
            Student.id,
            Student.full_name,
            func.avg(Grade.value).label("average"),
            func.count(Grade.id).label("grades_count"),
        )
        .outerjoin(Grade, Grade.student_id == Student.id)
        .filter(Student.class_id == class_id)
        .group_by(Student.id, Student.full_name)
        .order_by(func.avg(Grade.value).desc().nullslast())
        .all()
    )
    return [
        {
            "id":           r.id,
            "name":         r.full_name,
            "average":      round(float(r.average), 2) if r.average else None,
            "grades_count": r.grades_count,
        }
        for r in results
    ]


@router.get("/at-risk/{class_id}")
def at_risk_students(
    class_id: int,
    threshold: float = 50.0,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """Students whose overall average is below the threshold (default 50%)."""
    results = (
        db.query(
            Student.id,
            Student.full_name,
            func.avg(Grade.value).label("average"),
        )
        .join(Grade, Grade.student_id == Student.id)
        .filter(Student.class_id == class_id)
        .group_by(Student.id, Student.full_name)
        .having(func.avg(Grade.value) < threshold)
        .order_by(func.avg(Grade.value))
        .all()
    )
    return [
        {
            "id":      r.id,
            "name":    r.full_name,
            "average": round(float(r.average), 2),
        }
        for r in results
    ]


@router.get("/student/{student_id}")
def student_analytics(
    student_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    """One student's average per subject per period — used for line charts."""
    results = (
        db.query(
            Subject.name.label("subject_name"),
            Grade.period,
            func.avg(Grade.value).label("average"),
            func.count(Grade.id).label("count"),
        )
        .join(Grade, Grade.subject_id == Subject.id)
        .filter(Grade.student_id == student_id)
        .group_by(Subject.name, Grade.period)
        .order_by(Grade.period, Subject.name)
        .all()
    )
    return [
        {
            "subject": r.subject_name,
            "period":  r.period,
            "average": round(float(r.average), 2),
            "count":   r.count,
        }
        for r in results
    ]