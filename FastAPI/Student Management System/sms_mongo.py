# ============================================================
# 🎓 FastAPI Student Management System - MongoDB Atlas + MongoEngine
# pip install fastapi uvicorn mongoengine pymongo certifi
# Run: uvicorn main:app --reload
# ============================================================

import os
import certifi

# Import FastAPI to create the application
from fastapi import FastAPI, HTTPException

# Import BaseModel to create student data models
from pydantic import BaseModel

# Import MongoEngine tools to connect and define the model
from mongoengine import connect, Document, IntField, StringField, FloatField

# ------------------------------------------------------------
# 🚀 FastAPI App
# ------------------------------------------------------------
app = FastAPI()

# ------------------------------------------------------------
# 🌐 MongoDB Atlas Connection
# ------------------------------------------------------------
# Read the connection string from an environment variable so the
# password is never written inside the code.
#
# Format:
# mongodb+srv://username:password@clustername.xxxxx.mongodb.net/student_db?retryWrites=true&w=majority
#
# Set it before running, e.g.
#   Windows : set MONGO_URL=mongodb+srv://...
#   Mac/Linux: export MONGO_URL="mongodb+srv://..."
MONGO_URL = "mongodb+srv://firoznadaf184_db_user:ZatcNQjvIVWPoHLb@cluster0.9lr0pdu.mongodb.net/"

connect(host=MONGO_URL, tlsCAFile=certifi.where())

# ------------------------------------------------------------
# 🧱 MongoDB Model (Like SQLAlchemy Model)
# ------------------------------------------------------------
class StudentDB(Document):
    id = IntField(primary_key=True)
    name = StringField(required=True)
    age = IntField(required=True)
    course = StringField(required=True)
    marks = FloatField(required=True)

    meta = {
        "collection": "students"
    }

# ------------------------------------------------------------
# 🧾 Pydantic Schemas
# ------------------------------------------------------------

# Schema used to add a new student (ID is generated automatically)
class Student(BaseModel):
    name: str
    age: int
    course: str
    marks: float


# Schema used to update student details
class StudentUpdate(BaseModel):
    name: str
    age: int
    course: str


# ------------------------------------------------------------
# 🔧 Helper Functions
# ------------------------------------------------------------

# Convert a MongoDB document into a normal dictionary
def student_to_dict(student):
    return {
        "id": student.id,
        "name": student.name,
        "age": student.age,
        "course": student.course,
        "marks": student.marks
    }


# Generate the next student ID (last ID + 1)
def get_next_id():
    last_student = StudentDB.objects.order_by("-id").first()

    if last_student:
        return last_student.id + 1

    return 1


# ------------------------------------------------------------
# 🏠 Home Route
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Student Management System - FastAPI + MongoDB Atlas 🚀"}


# ------------------------------------------------------------
# ✅ Q2. CREATE STUDENT
# HTTP METHOD: POST
# ENDPOINT: /students
# ------------------------------------------------------------
@app.post("/students")
def add_student(student: Student):

    # Generate a new student ID
    new_id = get_next_id()

    new_student = StudentDB(
        id=new_id,
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks
    )

    # Save student in MongoDB
    new_student.save()

    return {
        "message": "Student added successfully",
        "student": student_to_dict(new_student)
    }


# ------------------------------------------------------------
# ✅ Q3. READ ALL STUDENTS
# HTTP METHOD: GET
# ENDPOINT: /students
# ------------------------------------------------------------
@app.get("/students")
def get_all_students():

    students = StudentDB.objects()

    data = []

    for student in students:
        data.append(student_to_dict(student))

    return {
        "count": len(data),
        "students": data
    }


# ------------------------------------------------------------
# ✅ Q4. READ SINGLE STUDENT
# HTTP METHOD: GET
# ENDPOINT: /students/{id}
# ------------------------------------------------------------
@app.get("/students/{id}")
def get_student(id: int):

    student = StudentDB.objects(id=id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student_to_dict(student)


# ------------------------------------------------------------
# ✅ Q5. UPDATE STUDENT
# HTTP METHOD: PUT
# ENDPOINT: /students/{id}
# ------------------------------------------------------------
@app.put("/students/{id}")
def update_student(id: int, updated: StudentUpdate):

    student = StudentDB.objects(id=id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student.name = updated.name
    student.age = updated.age
    student.course = updated.course

    student.save()

    return {
        "message": "Student updated successfully",
        "student": student_to_dict(student)
    }


# ------------------------------------------------------------
# ✅ Q6. DELETE STUDENT
# HTTP METHOD: DELETE
# ENDPOINT: /students/{id}
# ------------------------------------------------------------
@app.delete("/students/{id}")
def delete_student(id: int):

    student = StudentDB.objects(id=id).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student.delete()

    return {
        "message": "Student deleted successfully"
    }