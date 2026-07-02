import random

from app.database import SessionLocal
from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade

db = SessionLocal()

try:

    for student_id in range(1, 24):

        for subject_id in [1, 2, 3]:

            grade = Grade(
                value=random.randint(8, 20),
                evaluation_name="Evaluation 1",
                semester=1,
                comment="Generated grade",
                student_id=student_id,
                subject_id=subject_id
            )

            db.add(grade)

    db.commit()

    print("Grades generated successfully!")

finally:
    db.close()