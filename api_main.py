from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from database.orm_connection import Base, engine, get_db
from database.models import Student

app = FastAPI(title="Student Attendance System")

# Create table in PostgreSQL
Base.metadata.create_all(bind=engine)


class StudentCreate(BaseModel):
    name: str
    email: str
    enrollment_no: str
    semester: int


class StudentResponse(StudentCreate):
    id: int
    created_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)


@app.get("/")
def home():
    return {"message": "Student API Running with PostgreSQL"}


# Add Student
@app.post("/students", response_model=StudentResponse)
def add_student(student: StudentCreate, db: Session = Depends(get_db)):

    existing = db.query(Student).filter(
        Student.email == student.email
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    new_student = Student(**student.model_dump())

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return new_student


# View All Students
@app.get("/students", response_model=list[StudentResponse])
def view_students(db: Session = Depends(get_db)):
    return db.query(Student).all()


# View Student By ID
@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return student


# Update Student
@app.put("/students/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, updated: StudentCreate, db: Session = Depends(get_db)):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    if updated.email != student.email:
        existing = db.query(Student).filter(
            Student.email == updated.email
        ).first()

        if existing:
            raise HTTPException(status_code=400, detail="Email already exists")

    for key, value in updated.model_dump().items():
        setattr(student, key, value)

    db.commit()
    db.refresh(student)

    return student


# Delete Student
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()

    return {"message": "Student deleted successfully"}