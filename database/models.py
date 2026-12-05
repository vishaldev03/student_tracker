from sqlalchemy import Column, Integer, String, DateTime, func
from database.orm_connection import Base


class Student(Base):

    __tablename__ = "student"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    email = Column(String(100), unique= True, index= True, nullable=False)

    enrollment_no = Column(String(50), unique= True, index= True, nullable=False)

    semester = Column(Integer, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default= func.now())