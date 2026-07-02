from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import Float
from sqlalchemy import String
from sqlalchemy import ForeignKey

from sqlalchemy.orm import relationship

from app.database import Base


class Grade(Base):
    __tablename__ = "grades"

    id = Column(
        Integer,
        primary_key=True
    )

    value = Column(
        Float,
        nullable=False
    )

    evaluation_name = Column(
        String,
        nullable=True
    )

    semester = Column(
    Integer,
    nullable=False
    )

    comment = Column(
        String,
        nullable=True
    )

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    subject_id = Column(
        Integer,
        ForeignKey("subjects.id"),
        nullable=False
    )

    student = relationship(
        "Student",
        back_populates="grades"
    )

    subject = relationship(
        "Subject",
        back_populates="grades"
    )