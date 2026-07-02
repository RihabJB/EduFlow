from pydantic import BaseModel


class ClassRoomCreate(BaseModel):
    name: str
    level: str
    school_year: str