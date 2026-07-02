from app.database import Base, engine

from app.models.user import User
from app.models.classroom import ClassRoom 
from app.models.student import Student
from app.models.subject import Subject
from app.models.grade import Grade
from app.models.competency import Competency

def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")


if __name__ == "__main__":
    create_tables()