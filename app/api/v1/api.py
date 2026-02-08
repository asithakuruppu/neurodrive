from fastapi import APIRouter, Depends, status, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.db.db import get_db, engine, Base
from app.models.models import EnrollmentStatus, Student, Course, Enrollment
from app.schemas.schemas import CourseCreate, EnrollmentCreate, StudentCreate
from app.services import StudentService, CourseService, EnrollmentService
from app.config.config import get_settings

settings = get_settings()
api_router = APIRouter()

# Create tables on startup
Base.metadata.create_all(bind=engine)

@api_router.get("/", tags=["Health"])
def root():
    return {
        "message": "Student Enrollment Service API",
        "version": "1.0.0",
        "status": "running"
    }

@api_router.get("/db-test", tags=["Health"])
def test_database(db: Session = Depends(get_db)):
    try:
        from sqlalchemy import inspect
        inspector = inspect(engine)
        
        return {
            "status": "success",
            "tables": inspector.get_table_names(),
            "counts": {
                "students": db.query(Student).count(),
                "courses": db.query(Course).count(),
                "enrollments": db.query(Enrollment).count()
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB Connection failed: {str(e)}")

@api_router.post("/students", status_code=status.HTTP_201_CREATED, tags=["Students"])
def create_student(student_data: StudentCreate, db: Session = Depends(get_db)):
    return StudentService.create_student(db, student_data)

@api_router.get("/students", tags=["Students"])
def get_students(
    offset: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    students, total = StudentService.get_students(db, offset, limit)
    return {"total": total, "students": students}

@api_router.get("/students/{id}", tags=["Students"])
def get_student_by_id(id: int, db: Session = Depends(get_db)):
    return StudentService.get_student_by_id(db, id)

@api_router.post("/courses", status_code=status.HTTP_201_CREATED, tags=["Courses"])
def create_course(course_data: CourseCreate, db: Session = Depends(get_db)):
    return CourseService.create_course(db, course_data)

@api_router.get("/courses", tags=["Courses"])
def get_courses(
    offset: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    courses, total = CourseService.get_courses(db, offset, limit)
    return {"total": total, "courses": courses}

@api_router.get("/courses/{id}", tags=["Courses"])
def get_course_by_id(id: int, db: Session = Depends(get_db)):
    return CourseService.get_course_by_id(db, id)

# --- Enrollments ---

@api_router.post("/enrollments", status_code=status.HTTP_201_CREATED, tags=["Enrollments"])
def enroll_student(enrollment_data: EnrollmentCreate, db: Session = Depends(get_db)):
    return EnrollmentService.enroll_student(db, enrollment_data)

@api_router.get("/enrollments", tags=["Enrollments"])
def get_enrollments(
    student_id: Optional[int] = None,
    course_id: Optional[int] = None,
    status: Optional[EnrollmentStatus] = None,
    db: Session = Depends(get_db)
):
    enrollments, total = EnrollmentService.get_enrollments(db, student_id, course_id, status)
    return {"total": total, "enrollments": enrollments}

@api_router.patch("/enrollments/{id}/cancel", tags=["Enrollments"])
def cancel_enrollment(id: int, db: Session = Depends(get_db)):
    return EnrollmentService.cancel_enrollment(db, id)