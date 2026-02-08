
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from fastapi import HTTPException, status
from app.models.models import Student, Course, Enrollment, EnrollmentStatus
from app.services.student_services import StudentService
from app.services.course_services import CourseService
from typing import Optional

class EnrollmentService:
  """Service layer for Enrollment operations"""
  
  @staticmethod
  def enroll_student(db: Session, enrollment_data) -> Enrollment:
      """Enroll a student in a course"""
      student = StudentService.get_student_by_id(db, enrollment_data.student_id)
      
      course = CourseService.get_course_by_id(db, enrollment_data.course_id)
       
       # Check if student is already enrolled in this course
      existing_enrollment = db.query(Enrollment).filter(
         and_(
             Enrollment.student_id == enrollment_data.student_id,
             Enrollment.course_id == enrollment_data.course_id
         )
     ).first()
     
      if existing_enrollment:
          raise HTTPException(
              status_code=status.HTTP_400_BAD_REQUEST,
              detail=f"Student '{student.full_name}' is already enrolled in course '{course.code}'"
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
      
      # Create enrollment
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
      
      # Apply filters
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
