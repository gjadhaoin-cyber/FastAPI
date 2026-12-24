from fastapi import FastAPI
import mysql.connector
from pydantic import BaseModel
app=FastAPI()

class Student(BaseModel):
    name:str
    email:str
    course:str

class StudentUpdate(BaseModel):
    name:str | None=None
    email:str | None=None
    course:str | None=None

def get_db_connection():
    connection=mysql.connector.connect(
        host="localhost",
        user="root",
        password="RootGJ",
        database="students_db"
    )
    return connection
@app.get("/")
def home():
    return{"message":"welcome to Fastapi"}

@app.get("/health")
def health_check():
    try:
        connection=get_db_connection()

        if connection.is_connected():
            connection.close()

            return {
                "status":"success",
                "message":"MySQL connected successfully"
            }
    except mysql.connector.Error as error:
        return{
            "status":"error",
            "message": str(error)
        }
#create student
@app.post("/students",status_code=201)
def create_student(student: Student):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """Insert into students(name,email,course)
            values(%s,%s,%s) """

    values=(
        student.name,
        student.email,
        student.course
    )

    cursor.execute(query,values)

    connection.commit()

    student_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return{
        "message": "student created successfully",
        "student_id":student_id
    }
#Read student 
@app.get("/students")
def get_students():

    connection = get_db_connection()
    cursor=connection.cursor(dictionary=True)

    query = "SELECT * FROM students"

    cursor.execute(query)

    students=cursor.fetchall()

    cursor.close()
    connection.close()

    return{
        "students":students
    }
#Specific read
@app.get("/students/{student_id}")
def get_student(student_id: int):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students WHERE id = %s"

    cursor.execute(query, (student_id,))

    student = cursor.fetchone()

    cursor.close()
    connection.close()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student

@app.put("/students/{student_id}")
def update_student(student_id:int,student:Student):

    connection=get_db_connection()
    cursor=connection.cursor()

    query = """UPDATE students SET name=%s ,email=%s, course=%s
     WHERE id = %s"""

    values=(
        student.name,
        student.email,
        student.course,
        student_id
    )

    cursor.execute(query,values)
    connection.commit()

    updated_rows = cursor.rowcount
    cursor.close()
    connection.close()

    if updated_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="student not found"
        )
    return {
        "message":"student updated successfully"
    }

@app.patch("/students/{student_id}")
def patch_student(student_id:int,student:StudentUpdate):

    connection = get_db_connection()
    cursor = connection.cursor()

    #check whether the student exists
    cursor.execute(
        "SELECT * FROM students WHERE id = %s",
        (student_id,)
    )

    existing_student=cursor.fetchone()

    if existing_student is None:
        raise HTTPExecution(
        status_code=404,
        detail="student not found"
    )

# Update name if provided
    if student.name is not None:
        cursor.execute(
            "Update students SET name=%s WHERE id =%s",
            (student.name,student_id)
    )

    if student.email is not None:
        cursor.execute(
            "Update students SET email=%s WHERE id =%s",
            (student.email,student_id)
        )

    if student.course is not None:
        cursor.execute(
            "Update students SET course=%s WHERE id =%s",
            (student.course,student_id)
        )
    connection.commit()

    cursor.close()
    connection.close()

    return{
        "message":"student details updated successfully"
    }
# DELETE student
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    connection = get_db_connection()
    cursor = connection.cursor()

    # Check student exists
    cursor.execute(
        "SELECT id FROM students WHERE id = %s",
        (student_id,)
    )

    existing_student = cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    query = "DELETE FROM students WHERE id = %s"

    cursor.execute(query, (student_id,))
    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student deleted successfully",
        "student_id": student_id
    }
