Setup & Installation

1. Prerequisites

Python

PostgreSQL database

2.  Environment Setup

Bash

# Clone the repository

git clone git@github.com:asithakuruppu/neurodrive.git
cd student-enrollment-service

# Create virtual environment

python -m venv venv

# Activate virtual environment

source venv/bin/activate

# Install dependencies

pip install -r requirements.txt 3. Environment Configuration

Create a copy of .example.env and use as .env file in the root directory and add your credentials.

How to Run
Start the Application:

`
uvicorn app.main:app --reload`

1. Students

Create Student

`
curl -X POST "http://localhost:8000/api/v1/students" \
 -H "Content-Type: application/json" \
 -d '{"full_name": "John Doe", "email": "john.doe@example.com"}'
Get Students (with Pagination)`

`
curl -X GET "http://localhost:8000/api/v1/students?offset=0&limit=10" 2. Courses`

Create Course

`
curl -X POST "http://localhost:8000/api/v1/courses" \
 -H "Content-Type: application/json" \
 -d '{"title": "Computer Science 101", "code": "CS101", "capacity": 30}' 3. Enrollments`

Enroll Student in Course
`
Bash
curl -X POST "http://localhost:8000/api/v1/enrollments" \
 -H "Content-Type: application/json" \
 -d '{"student_id": 1, "course_id": 1}'`

Cancel Enrollment
`
Bash
curl -X PATCH "http://localhost:8000/api/v1/enrollments/1/cancel"`
