from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)

    first_name = Column(String, nullable=False)

    last_name = Column(String, nullable=False)

    email = Column(
        String,
        unique=True,
        nullable=False
    )

    password_hash = Column(String, nullable=False)

    role = Column(
        String,
        nullable=False
    )

    classrooms = relationship(
        "ClassRoom",
        back_populates="teacher"
    )

    subjects = relationship(
        "Subject",
        back_populates="teacher"
    )