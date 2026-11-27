import sqlite3
from pathlib import Path

from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates


# ---------- PROJECT PATH ----------

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)

DB_NAME = BASE_DIR / "database" / "students.db"


# ---------- DATABASE CONNECTION ----------

def get_connection():
    DB_NAME.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_NAME)


# ---------- CREATE DATABASE TABLE ----------

def init_db():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            marks INTEGER,
            course TEXT,
            image TEXT,
            status INTEGER DEFAULT 1
        )
    """)

    connection.commit()
    connection.close()


init_db()


# ---------- HOME PAGE ----------

@app.get("/")
def home(req: Request):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students")

    stds = cursor.fetchall()

    connection.close()

    return templates.TemplateResponse(
        request=req,
        name="home.html",
        context={
            "stds": stds
        }
    )


# ---------- ADD STUDENT PAGE ----------

@app.get("/students/add")
def send_std_form(req: Request):

    return templates.TemplateResponse(
        request=req,
        name="add-student.html",
        context={}
    )


# ---------- SAVE STUDENT DETAILS ----------

@app.post("/students/add")
def add_student(
    name: str = Form(...),
    age: int = Form(...),
    gender: str = Form(...),
    marks: int = Form(...),
    course: str = Form(...),
    image: str = Form(""),
    status: int = Form(1)
):

    connection = get_connection()
    cursor = connection.cursor()

    q = """
        INSERT INTO students
        (name, age, gender, marks, course, image, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """

    values = (
        name,
        age,
        gender,
        marks,
        course,
        image,
        status
    )

    cursor.execute(q, values)

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/",
        status_code=303
    )


# ---------- SHORTCUT ADDRESSES ----------

@app.get("/add")
@app.get("/student")
@app.get("/student/add")
def add_redirect():

    return RedirectResponse(
        url="/students/add",
        status_code=303
    )


# ---------- VIEW SINGLE STUDENT ----------

@app.get("/students/{std_id}")
def single_std(req: Request, std_id: int):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (std_id,)
    )

    student = cursor.fetchone()

    connection.close()

    if student is None:
        return RedirectResponse(
            url="/",
            status_code=303
        )

    return templates.TemplateResponse(
        request=req,
        name="single-std.html",
        context={
            "std": student
        }
    )


# ---------- UPDATE STUDENT PAGE ----------

@app.get("/students/edit/{std_id}")
def edit_std(req: Request, std_id: int):

    connection = get_connection()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (std_id,)
    )

    student = cursor.fetchone()
    connection.close()

    if student is None:
        return {"message": "Student not found"}

    return templates.TemplateResponse(
        request=req,
        name="edit-student.html",
        context={
            "std": student
        }
    )


# ---------- SAVE UPDATED STUDENT DETAILS ----------

@app.post("/students/update/{std_id}")
def update_std(
    std_id: int,
    name: str = Form(...),
    age: int = Form(...),
    gender: str = Form(...),
    marks: int = Form(...),
    course: str = Form(...),
    image: str = Form(""),
    status: int = Form(...)
):

    connection = get_connection()
    cursor = connection.cursor()

    q = """
        UPDATE students
        SET name = ?,
            age = ?,
            gender = ?,
            marks = ?,
            course = ?,
            image = ?,
            status = ?
        WHERE id = ?
    """

    values = (
        name,
        age,
        gender,
        marks,
        course,
        image,
        status,
        std_id
    )

    cursor.execute(q, values)

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/",
        status_code=303
    )


# ---------- DELETE STUDENT ----------

@app.post("/std/delete/{std_id}")
def delete_std(std_id: int):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id = ?",
        (std_id,)
    )

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/",
        status_code=303
    )