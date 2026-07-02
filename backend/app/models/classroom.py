from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class ClassRoom(Base):
    __tablename__ = "classrooms"

    id = Column(
        Integer,
        primary_key=True
    )

    name = Column(
        String,
        nullable=False
    )

    level = Column(
        String,
        nullable=False
    )

    school_year = Column(
        String,
        nullable=False
    )

    teacher_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    teacher = relationship(
        "User",
        back_populates="classrooms"
    )

    students = relationship(
        "Student",
        back_populates="classroom",
        cascade="all, delete-orphan"
    )