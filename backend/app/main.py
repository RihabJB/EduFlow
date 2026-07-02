from fastapi import FastAPI

from app.routers.auth import router as auth_router
from app.routers.classrooms import router as classroom_router
from app.routers.students import router as student_router
from app.routers.subjects import router as subject_router
from app.routers.grades import router as grade_router
from app.routers.competencies import router as competency_router
from app.routers.dashboard import router as dashboard_router
from fastapi.middleware.cors import CORSMiddleware
from app.routers import teacher

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(classroom_router)
app.include_router(student_router)
app.include_router(subject_router)
app.include_router(grade_router)
app.include_router(competency_router)
app.include_router(dashboard_router)
app.include_router(
    teacher.router,
    prefix="/teacher",
    tags=["Teacher"]
)