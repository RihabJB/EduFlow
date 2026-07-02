from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user

from app.models.user import User
from app.models.classroom import ClassRoom
from app.models.student import Student
from app.models.grade import Grade
from app.models.subject import Subject

router = APIRouter()


@router.get("/dashboard")
def teacher_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "teacher":
        raise HTTPException(
            status_code=403,
            detail="Teacher access only."
        )

    classes = (
        db.query(ClassRoom)
        .filter(ClassRoom.teacher_id == current_user.id)
        .all()
    )

    class_ids = [c.id for c in classes]

    students = (
        db.query(Student)
        .filter(Student.classroom_id.in_(class_ids))
        .all()
    )

    student_ids = [s.id for s in students]

    grades = []

    if student_ids:
        grades = (
            db.query(Grade)
            .filter(Grade.student_id.in_(student_ids))
            .all()
        )

    average = 0

    if grades:
        average = round(
            sum(g.value for g in grades) / len(grades),
            2
        )

    subject = (
        db.query(Subject)
        .filter(Subject.teacher_id == current_user.id)
        .first()
    )

    return {
        "teacher": {
            "id": current_user.id,
            "name": f"{current_user.first_name} {current_user.last_name}",
            "subject": subject.name if subject else "Not Assigned"
        },
        "cards": {
            "classes": len(classes),
            "students": len(students),
            "average": average
        }
    }

@router.get("/classes")
def get_my_classes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "teacher":
        raise HTTPException(
            status_code=403,
            detail="Teacher access only."
        )

    classes = (
        db.query(ClassRoom)
        .filter(ClassRoom.teacher_id == current_user.id)
        .all()
    )

    response = []

    for classroom in classes:

        students = (
            db.query(Student)
            .filter(Student.classroom_id == classroom.id)
            .all()
        )

        student_ids = [student.id for student in students]

        grades = []

        if student_ids:
            grades = (
                db.query(Grade)
                .filter(Grade.student_id.in_(student_ids))
                .all()
            )

        average = 0

        if grades:
            average = round(
                sum(grade.value for grade in grades) / len(grades),
                2
            )

        response.append({
            "id": classroom.id,
            "name": classroom.name,
            "level": classroom.level,
            "school_year": classroom.school_year,
            "students_count": len(students),
            "average": average
        })

    return response

@router.get("/classes/{class_id}")
def get_class_dashboard(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "teacher":
        raise HTTPException(
            status_code=403,
            detail="Teacher access only."
        )

    classroom = (
        db.query(ClassRoom)
        .filter(
            ClassRoom.id == class_id,
            ClassRoom.teacher_id == current_user.id
        )
        .first()
    )

    if not classroom:
        raise HTTPException(
            status_code=404,
            detail="Class not found"
        )

    students = (
        db.query(Student)
        .filter(Student.classroom_id == classroom.id)
        .all()
    )

    student_list = []

    class_grades = []

    for student in students:

        grades = (
            db.query(Grade)
            .filter(Grade.student_id == student.id)
            .all()
        )

        average = 0

        if grades:
            average = round(
                sum(g.value for g in grades) / len(grades),
                2
            )

            class_grades.extend(grades)

        student_list.append({
            "id": student.id,
            "first_name": student.first_name,
            "last_name": student.last_name,
            "average": average
        })

    class_average = 0

    if class_grades:
        class_average = round(
            sum(g.value for g in class_grades) / len(class_grades),
            2
        )

    ranking = sorted(
        student_list,
        key=lambda s: s["average"],
        reverse=True
    )

    top_students = ranking[:3]

    support_students = [
        student
        for student in ranking
        if student["average"] < 10
    ]

    return {
        "class": {
            "id": classroom.id,
            "name": classroom.name,
            "level": classroom.level,
            "school_year": classroom.school_year
        },
        "statistics": {
            "students": len(student_list),
            "average": class_average
        },
        "students": student_list,
        "ranking": ranking,
        "top_students": top_students,
        "support_students": support_students
    }

@router.get("/students/{student_id}")
def get_student_profile(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "teacher":
        raise HTTPException(
            status_code=403,
            detail="Teacher access only."
        )

    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Security check
    if student.classroom.teacher_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    grades = (
        db.query(Grade)
        .filter(Grade.student_id == student.id)
        .all()
    )

    grades_data = []

    total = 0

    for grade in grades:

        total += grade.value

        grades_data.append({
            "id": grade.id,
            "subject": grade.subject.name,
            "evaluation": grade.evaluation_name,
            "semester": grade.semester,
            "grade": grade.value,
            "comment": grade.comment
        })

    average = 0

    if grades:
        average = round(total / len(grades), 2)

    return {
        "student": {
            "id": student.id,
            "first_name": student.first_name,
            "last_name": student.last_name,
            "classroom": student.classroom.name
        },

        "average": average,

        "grades": grades_data
    }