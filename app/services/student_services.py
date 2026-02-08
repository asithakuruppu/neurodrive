from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from fastapi import HTTPException, status
from app.models.models import Student, Course, Enrollment, EnrollmentStatus

from typing import Optional


class StudentService:
    """Service layer for Student operations"""

    @staticmethod
    def create_student(db: Session, student_data) -> Student:
        """Create a new student"""
        existing_student = db.query(Student).filter(Student.email == student_data.email).first()
        if existing_student:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Student with this email already exists"
            )
        
        student = Student(**student_data.model_dump())
        db.add(student)
        db.commit()
        db.refresh(student)
        return student
    
    @staticmethod
    def get_students(db: Session, offset: int = 0, limit: int = 100) -> tuple[list[Student], int]:
        """Get list of students with pagination"""
        total = db.query(func.count(Student.id)).scalar()
        students = db.query(Student).offset(offset).limit(limit).all()
        return students, total
    
    @staticmethod
    def get_student_by_id(db: Session, student_id: int) -> Student:
        """Get student by ID"""
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Student with id {student_id} not found"
            )
        return student


class CourseService:
    """Service layer for Course operations"""
    
    @staticmethod
    def create_course(db: Session, course_data) -> Course:
        """Create a new course"""
        # Check if course code already exists
        existing_course = db.query(Course).filter(Course.code == course_data.code).first()
        if existing_course:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Course with this code already exists"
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


class EnrollmentService:
    """Service layer for Enrollment operations"""
    
    @staticmethod
    def enroll_student(db: Session, enrollment_data) -> Enrollment:
        """Enroll a student in a course"""
        student = StudentService.get_student_by_id(db, enrollment_data.student_id)

        course = CourseService.get_course_by_id(db, enrollment_data.course_id)

        existing_enrollment = db.query(Enrollment).filter(
            and_(
                Enrollment.student_id == enrollment_data.student_id,
                Enrollment.course_id == enrollment_data.course_id
            )
        ).first()
        
        if existing_enrollment:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Student is already enrolled in course '{course.code}'"
            )
        
        # Check course capacity (only count active enrollments)
        active_enrollments_count = db.query(func.count(Enrollment.id)).filter(
            and_(
                Enrollment.course_id == enrollment_data.course_id,
                Enrollment.status == EnrollmentStatus.ACTIVE
            )
        ).scalar()
        
        if active_enrollments_count >= course.capacity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Course capacity reached. Course '{course.code}' is full (capacity: {course.capacity})"
            )

        enrollment = Enrollment(**enrollment_data.model_dump())
        db.add(enrollment)
        db.commit()
        db.refresh(enrollment)
        return enrollment
    
    @staticmethod
    def get_enrollments(
        db: Session,
        student_id: Optional[int] = None,
        course_id: Optional[int] = None,
        status: Optional[EnrollmentStatus] = None
    ) -> tuple[list[Enrollment], int]:
        """Get list of enrollments with optional filters"""
        query = db.query(Enrollment)
 
        if student_id:
            query = query.filter(Enrollment.student_id == student_id)
        if course_id:
            query = query.filter(Enrollment.course_id == course_id)
        if status:
            query = query.filter(Enrollment.status == status)
        
        total = query.count()
        enrollments = query.all()
        return enrollments, total
    
    @staticmethod
    def cancel_enrollment(db: Session, enrollment_id: int) -> Enrollment:
        """Cancel an enrollment"""
        enrollment = db.query(Enrollment).filter(Enrollment.id == enrollment_id).first()
        
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Enrollment with id {enrollment_id} not found"
            )
        
        if enrollment.status == EnrollmentStatus.CANCELLED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Enrollment is already cancelled"
            )
        
        enrollment.status = EnrollmentStatus.CANCELLED
        db.commit()
        db.refresh(enrollment)
        return enrollment