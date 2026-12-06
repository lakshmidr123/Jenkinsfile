from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DB = "students.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            usn TEXT NOT NULL UNIQUE,
            branch TEXT NOT NULL,
            semester INTEGER NOT NULL,
            phone TEXT,
            email TEXT
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def index():
    conn = get_db()
    students = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    conn.close()
    return render_template("index.html", students=students, count=count)

@app.route("/add", methods=["POST"])
def add_student():
    data = (
        request.form["name"].strip(),
        request.form["usn"].strip().upper(),
        request.form["branch"].strip(),
        request.form["semester"],
        request.form["phone"].strip(),
        request.form["email"].strip()
    )
    conn = get_db()
    try:
        conn.execute("""
            INSERT INTO students (name, usn, branch, semester, phone, email)
            VALUES (?, ?, ?, ?, ?, ?)
        """, data)
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return "USN already exists. Please use a different USN.", 400
    conn.close()
    return redirect(url_for("index"))

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
