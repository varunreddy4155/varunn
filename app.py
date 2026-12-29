import os
import sqlite3
from pathlib import Path
from flask import Flask, flash, redirect, render_template, request, url_for

SUBJECTS = {
    1: ["Mathematics I", "Physics", "Programming in Python", "Engineering Chemistry"],
    2: ["Data Structures", "Discrete Mathematics", "Digital Electronics", "Object-Oriented Programming"],
    3: ["Database Management Systems", "Operating Systems", "Computer Networks", "Design and Analysis of Algorithms"],
    4: ["Machine Learning", "Cloud Computing", "Cyber Security", "Software Engineering"],
}

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY", "local-development-only"), DATABASE=os.environ.get("DATABASE_PATH", "data/enrollment.db"))
    if test_config:
        app.config.update(test_config)
    db_path = Path(app.config["DATABASE"])
    db_path.parent.mkdir(parents=True, exist_ok=True)

    def connect():
        db = sqlite3.connect(db_path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS students (
          student_id TEXT PRIMARY KEY,
          name TEXT NOT NULL,
          email TEXT NOT NULL,
          college TEXT NOT NULL,
          year INTEGER NOT NULL CHECK(year BETWEEN 1 AND 4)
        );
        CREATE TABLE IF NOT EXISTS enrollments (
          student_id TEXT NOT NULL,
          subject TEXT NOT NULL,
          PRIMARY KEY(student_id, subject),
          FOREIGN KEY(student_id) REFERENCES students(student_id) ON DELETE CASCADE
        );
        """)

    @app.get("/")
    def index():
        with connect() as db:
            students = db.execute("SELECT * FROM students ORDER BY name, student_id").fetchall()
            enrollments = db.execute("SELECT student_id, subject FROM enrollments ORDER BY subject").fetchall()
        by_student = {}
        for row in enrollments:
            by_student.setdefault(row["student_id"], []).append(row["subject"])
        return render_template("index.html", students=students, by_student=by_student, subjects=SUBJECTS)

    @app.post("/students")
    def add_student():
        student_id = request.form.get("student_id", "").strip()
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        college = request.form.get("college", "").strip()
        year_raw = request.form.get("year", "")
        try:
            year = int(year_raw)
        except ValueError:
            year = 0
        selected = request.form.getlist("subjects")
        if not all([student_id, name, email, college]) or len(student_id) > 50 or len(name) > 150 or len(email) > 254 or len(college) > 150 or "@" not in email or year not in SUBJECTS or not selected or len(selected) != len(set(selected)) or any(s not in SUBJECTS[year] for s in selected):
            flash("Enter valid student details and select subjects for the chosen year.", "error")
            return redirect(url_for("index"))
        try:
            with connect() as db:
                db.execute("INSERT INTO students (student_id, name, email, college, year) VALUES (?, ?, ?, ?, ?)", (student_id, name, email, college, year))
                db.executemany("INSERT INTO enrollments (student_id, subject) VALUES (?, ?)", [(student_id, s) for s in selected])
        except sqlite3.IntegrityError:
            flash("Student ID already exists.", "error")
        else:
            flash("Student enrolled successfully.", "success")
        return redirect(url_for("index"))

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")))
