from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Subject(Base):
    __tablename__ = "subjects"

    id = Column(
        Integer,
        primary_key=True
    )

    name = Column(
        String,
        nullable=False,
        unique=True
    )

    description = Column(
        String,
        nullable=True
    )

    teacher_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    teacher = relationship(
        "User",
        back_populates="subjects"
    )

    grades = relationship(
        "Grade",
        back_populates="subject"
    )

    competencies = relationship(
        "Competency",
        back_populates="subject",
        cascade="all, delete-orphan"
    )