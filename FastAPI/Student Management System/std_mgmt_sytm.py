from fastapi import FastAPI, HTTPException  
from pydantic import BaseModel  

app = FastAPI()  

# -----------------------------
# Student Model (structure of data)
# -----------------------------
class Student(BaseModel):
    id: int | None = None   
    name: str               
    age: int              
    course: str            
    marks: int             

# -----------------------------
# Temporary database (Python list)
# -----------------------------
students = []  # Stores all student records in memory
student_id_counter = 1  # Auto-increment ID generator

# -----------------------------
# 1. Add Student
# POST /students
# -----------------------------
@app.post("/students")
def add_student(student: Student):
    global student_id_counter 

    student.id = student_id_counter  
    student_id_counter += 1  

    students.append(student) 

    return {"message": "Student added successfully"} 

# -----------------------------
# 2. Get All Students
# GET /students
# -----------------------------
@app.get("/students")
def get_students():
    return students  # Return full list

# -----------------------------
# 3. Get Student by ID
# GET /students/{id}
# -----------------------------
@app.get("/students/{id}")
def get_student(id: int):
    for student in students:  
        if student.id == id:  
            return student  

    # If not found, show error
    raise HTTPException(status_code=404, detail="Student not found")

# -----------------------------
# 4. Update Student
# PUT /students/{id}
# -----------------------------
@app.put("/students/{id}")
def update_student(id: int, updated_student: Student):
    for index, student in enumerate(students):  
        if student.id == id:  

            updated_student.id = id  
            students[index] = updated_student  

            return {"message": "Student updated successfully"}

    raise HTTPException(status_code=404, detail="Student not found")

# -----------------------------
# 5. Delete Student
# DELETE /students/{id}
# -----------------------------
@app.delete("/students/{id}")
def delete_student(id: int):
    for index, student in enumerate(students):  
        if student.id == id:  

            students.pop(index)  
            return {"message": "Student deleted successfully"}

    raise HTTPException(status_code=404, detail="Student not found")