# app/routers/courses.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

# Опис моделі для курсу
class CourseCreate(BaseModel):
    title: str
    category: str
    level: str
    duration_min: int
    tags: list[str]

# Створення роутера
router = APIRouter()

@router.post("/courses/")
async def create_course(course: CourseCreate):
    # Логіка для створення курсу
    try:
        # Ваш код для збереження курсу, наприклад в базі даних
        return {"message": "Course created successfully", "course": course}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
