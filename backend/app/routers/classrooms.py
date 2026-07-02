from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session

from app.database import get_db
from app.models.classroom import ClassRoom
from app.schemas.classroom import ClassRoomCreate
from app.models.student import Student
from app.models.grade import Grade


router = APIRouter(
    prefix="/classrooms",
    tags=["ClassRooms"]
)


@router.post("/")
def create_classroom(
    classroom_data: ClassRoomCreate,
    db: Session = Depends(get_db)
):

    classroom = ClassRoom(
        name=classroom_data.name,
        level=classroom_data.level,
        school_year=classroom_data.school_year
    )

    db.add(classroom)

    db.commit()

    db.refresh(classroom)

    return classroom

@router.get("/{classroom_id}/statistics")
def get_classroom_statistics(
    classroom_id: int,
    db: Session = Depends(get_db)
):

    classroom = (
        db.query(ClassRoom)
        .filter(ClassRoom.id == classroom_id)
        .first()
    )

    if not classroom:
        return {
            "message": "Classroom not found"
        }

    students = (
        db.query(Student)
        .filter(Student.classroom_id == classroom_id)
        .all()
    )

    if not students:
        return {
            "message": "No students in classroom"
        }

    student_averages = []

    for student in students:

        grades = (
            db.query(Grade)
            .filter(Grade.student_id == student.id)
            .all()
        )

        if grades:

            average = (
                sum(g.value for g in grades)
                / len(grades)
            )

            student_averages.append(average)

    if not student_averages:

        return {
            "message": "No grades available"
        }

    class_average = (
        sum(student_averages)
        / len(student_averages)
    )

    return {
        "classroom": classroom.name,
        "number_of_students": len(students),
        "class_average": round(class_average, 2),
        "highest_average": round(max(student_averages), 2),
        "lowest_average": round(min(student_averages), 2)
    }

@router.get("/{classroom_id}/top-students")
def get_top_students(
    classroom_id: int,
    db: Session = Depends(get_db)
):

    students = (
        db.query(Student)
        .filter(Student.classroom_id == classroom_id)
        .all()
    )

    results = []

    for student in students:

        grades = (
            db.query(Grade)
            .filter(Grade.student_id == student.id)
            .all()
        )

        if grades:

            average = (
                sum(g.value for g in grades)
                / len(grades)
            )

            results.append({
                "student": f"{student.first_name} {student.last_name}",
                "average": round(average, 2)
            })

    results.sort(
        key=lambda x: x["average"],
        reverse=True
    )

    return results[:5]

@router.get("/{classroom_id}/support")
def students_needing_support(
    classroom_id: int,
    db: Session = Depends(get_db)
):

    students = (
        db.query(Student)
        .filter(Student.classroom_id == classroom_id)
        .all()
    )

    struggling_students = []

    for student in students:

        grades = (
            db.query(Grade)
            .filter(Grade.student_id == student.id)
            .all()
        )

        if grades:

            average = (
                sum(g.value for g in grades)
                / len(grades)
            )

            if average < 13:

                struggling_students.append({
                    "student": f"{student.first_name} {student.last_name}",
                    "average": round(average, 2)
                })

    return struggling_students

@router.get("/{classroom_id}/distribution")
def performance_distribution(
    classroom_id: int,
    db: Session = Depends(get_db)
):

    students = (
        db.query(Student)
        .filter(
            Student.classroom_id
            == classroom_id
        )
        .all()
    )

    excellent = 0
    good = 0
    average = 0
    support = 0

    for student in students:

        grades = (
            db.query(Grade)
            .filter(
                Grade.student_id
                == student.id
            )
            .all()
        )

        if not grades:
            continue

        student_average = (
            sum(
                g.value
                for g in grades
            )
            / len(grades)
        )

        if student_average >= 16:
            excellent += 1

        elif student_average >= 14:
            good += 1

        elif student_average >= 10:
            average += 1

        else:
            support += 1

    return {
        "excellent": excellent,
        "good": good,
        "average": average,
        "support": support
    }

@router.get("/{classroom_id}/ranking")
def classroom_ranking(
    classroom_id: int,
    db: Session = Depends(get_db)
):

    students = (
        db.query(Student)
        .filter(
            Student.classroom_id == classroom_id
        )
        .all()
    )

    results = []

    for student in students:

        grades = (
            db.query(Grade)
            .filter(
                Grade.student_id == student.id
            )
            .all()
        )

        if not grades:
            continue

        average = (
            sum(
                grade.value
                for grade in grades
            )
            / len(grades)
        )

        results.append({
            "student_id": student.id,
            "student": (
                f"{student.first_name} "
                f"{student.last_name}"
            ),
            "average": round(
                average,
                2
            )
        })

    results.sort(
        key=lambda x: x["average"],
        reverse=True
    )

    ranking = []

    for index, student in enumerate(results):

        ranking.append({
            "rank": index + 1,
            **student
        })

    return ranking