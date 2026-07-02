from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session
from app.database import get_db
from app.models.student import Student
from app.schemas.student import StudentCreate
from app.models.grade import Grade
from app.models.student import Student
from typing import List
from app.models.subject import Subject
from fastapi import UploadFile
from fastapi import File
from fastapi.responses import StreamingResponse

from app.services.student_service import (
    get_student_average,
    get_subject_performance,
)

from app.services.pdf_service import (
    generate_student_report,
)

import csv
import io

router = APIRouter(
    prefix="/students",
    tags=["Students"]
)


@router.post("/")
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db)
):

    student = Student(
        first_name=student_data.first_name,
        last_name=student_data.last_name,
        classroom_id=student_data.classroom_id
    )

    db.add(student)

    db.commit()

    db.refresh(student)

    return student

@router.get("/")
def get_students(
    db: Session = Depends(get_db)
):
    students = db.query(Student).all()

    return students

@router.get("/{student_id}")
def get_student(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        return {
            "message": "Student not found"
        }

    return student

@router.get("/{student_id}/grades")
def get_student_grades(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        return {
            "message": "Student not found"
        }

    grades = (
        db.query(Grade)
        .filter(Grade.student_id == student_id)
        .all()
    )

    return {
        "student": f"{student.first_name} {student.last_name}",
        "grades": [
            {
                "subject_id": grade.subject_id,
                "evaluation_name": grade.evaluation_name,
                "semester": grade.semester,
                "value": grade.value
            }
            for grade in grades
        ]
    }

@router.get("/{student_id}/average")
def get_student_average(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        return {
            "message": "Student not found"
        }

    grades = (
        db.query(Grade)
        .filter(Grade.student_id == student_id)
        .all()
    )

    if not grades:
        return {
            "student": f"{student.first_name} {student.last_name}",
            "average": 0
        }

    average = sum(
        grade.value
        for grade in grades
    ) / len(grades)

    return {
        "student": f"{student.first_name} {student.last_name}",
        "average": round(average, 2)
    }



@router.post("/bulk")
def create_students_bulk(
    students: List[StudentCreate],
    db: Session = Depends(get_db)
):
    created_students = []

    for student_data in students:

        student = Student(
            first_name=student_data.first_name,
            last_name=student_data.last_name,
            classroom_id=student_data.classroom_id
        )

        db.add(student)
        created_students.append(student)

    db.commit()

    return {
        "message": f"{len(created_students)} students created"
    }

@router.get("/{student_id}/average")
def get_student_average(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        return {
            "message": "Student not found"
        }

    grades = (
        db.query(Grade)
        .filter(Grade.student_id == student_id)
        .all()
    )

    if not grades:
        return {
            "student": f"{student.first_name} {student.last_name}",
            "average": 0
        }

    average = (
        sum(g.value for g in grades)
        / len(grades)
    )

    return {
        "student": f"{student.first_name} {student.last_name}",
        "average": round(average, 2)
    }

@router.get("/{student_id}/subject-performance")
def get_student_subject_performance(
    student_id: int,
    db: Session = Depends(get_db)
):

    subjects = db.query(Subject).all()

    results = []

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

@router.post("/import")
def import_students(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    content = file.file.read().decode("utf-8-sig")

    delimiter = ";" if ";" in content.splitlines()[0] else ","

    csv_reader = csv.DictReader(
        io.StringIO(content),
        delimiter=delimiter
    )
    count = 0

    for row in csv_reader:

        print(row)

        classroom = row.get("classroom_id")

        if not classroom:
            continue

        student = Student(
            first_name=row.get("first_name", "").strip(),
            last_name=row.get("last_name", "").strip(),
            classroom_id=int(classroom)
        )

        db.add(student)
        count += 1

    db.commit()

    return {
        "message": f"{count} students imported successfully."
    }

@router.get("/{student_id}/report")
def student_report(
    student_id: int,
    db: Session = Depends(get_db)
):

    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        return {
            "message": "Student not found"
        }

    grades = (
        db.query(Grade)
        .filter(
            Grade.student_id == student_id
        )
        .all()
    )

    average = get_student_average(
        student_id,
        db
    )

    subject_performance = (
        get_subject_performance(
            db,
            student_id
        )
    )

    pdf = generate_student_report(
        student,
        average,
        grades,
        subject_performance
    )

    return StreamingResponse(
        pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
            f'attachment; filename="student_{student_id}.pdf"'
        }
    )