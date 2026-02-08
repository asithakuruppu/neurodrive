from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from fastapi import HTTPException, status
from app.models.models import Student, Course, Enrollment, EnrollmentStatus

class CourseService:
    """Service layer for Course operations"""
    
    @staticmethod
    def create_course(db: Session, course_data) -> Course:
        """Create a new course"""
        existing_course = db.query(Course).filter(Course.code == course_data.code).first()
        if existing_course:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Course with code '{course_data.code}' already exists"
            )
        
        course = Course(**course_data.model_dump())
        db.add(course)
        db.commit()
        db.refresh(course)
        return course
    
    @staticmethod
    def get_courses(db: Session, offset: int = 0, limit: int = 100) -> tuple[list[Course], int]:
        """Get list of courses with pagination"""
        total = db.query(func.count(Course.id)).scalar()
        courses = db.query(Course).offset(offset).limit(limit).all()
        return courses, total
    
    @staticmethod
    def get_course_by_id(db: Session, course_id: int) -> Course:
        """Get course by ID"""
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Course with id {course_id} not found"
            )
        return course
