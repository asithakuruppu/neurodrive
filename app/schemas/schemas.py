from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from app.models.models import EnrollmentStatus

class StudentBase(BaseModel):
    full_name: str
    email: EmailStr

class StudentCreate(StudentBase):
    pass

class CourseBase(BaseModel):
    title: str
    code: str
    capacity: int = Field(default=30, ge=1)

class CourseCreate(CourseBase):
    pass

class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int