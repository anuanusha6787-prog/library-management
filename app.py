
import sqlite3
from flask import Flask, jsonify, request
from database import get_connection, init_db

app = Flask(__name__)

# Create database tables and update existing database if needed.
init_db()


# Allow the frontend (VS Code Live Server) to communicate with Flask.
@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = (
        "GET, POST, PUT, DELETE, OPTIONS"
    )
    return response


@app.route("/", methods=["GET"])
def home():
    return "Library Management System Backend is Working!"


# Convert database book rows to frontend-friendly JSON.
def format_book(book):
    return {
        "id": book["id"],
        "name": book["name"],
        "author": book["author"],
        "status": book["status"],
        "studentId": book["student_id"],
        "studentName": book["student_name"],
        "department": book["department"],
        "issueDate": book["issue_date"],
        "returnDate": book["return_date"]
    }


# =========================
# BOOK APIs
# =========================

@app.route("/books", methods=["GET"])
def get_books():
    connection = get_connection()
    rows = connection.execute(
        "SELECT * FROM books ORDER BY id"
    ).fetchall()
    connection.close()

    return jsonify([format_book(book) for book in rows])


@app.route("/books", methods=["POST"])
def add_book():
    data = request.get_json(silent=True) or {}

    book_id = str(data.get("id", "")).strip()
    name = str(data.get("name", "")).strip()
    author = str(data.get("author", "")).strip()

    if not book_id or not name or not author:
        return jsonify({"error": "Please fill all book fields!"}), 400

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO books (id, name, author, status)
            VALUES (?, ?, ?, 'Available')
        """, (book_id, name, author))

        connection.commit()
        return jsonify({"message": "Book added successfully!"}), 201

    except sqlite3.IntegrityError:
        return jsonify({"error": "Book ID already exists!"}), 409

    finally:
        connection.close()


@app.route("/books/<book_id>", methods=["PUT"])
def edit_book(book_id):
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    author = str(data.get("author", "")).strip()

    if not name or not author:
        return jsonify({"error": "Enter book name and author!"}), 400

    connection = get_connection()

    book = connection.execute(
        "SELECT id FROM books WHERE id = ?", (book_id,)
    ).fetchone()

    if book is None:
        connection.close()
        return jsonify({"error": "Book not found!"}), 404

    connection.execute("""
        UPDATE books
        SET name = ?, author = ?
        WHERE id = ?
    """, (name, author, book_id))

    connection.commit()
    connection.close()

    return jsonify({"message": "Book updated successfully!"})


@app.route("/books/<book_id>", methods=["DELETE"])
def delete_book(book_id):
    connection = get_connection()

    book = connection.execute(
        "SELECT status FROM books WHERE id = ?", (book_id,)
    ).fetchone()

    if book is None:
        connection.close()
        return jsonify({"error": "Book not found!"}), 404

    if book["status"] == "Issued":
        connection.close()
        return jsonify({
            "error": "Return this book before deleting it!"
        }), 409

    connection.execute(
        "DELETE FROM books WHERE id = ?", (book_id,)
    )

    connection.commit()
    connection.close()

    return jsonify({"message": "Book deleted successfully!"})


# =========================
# STUDENT APIs
# =========================

@app.route("/students", methods=["GET"])
def get_students():
    connection = get_connection()

    rows = connection.execute(
        "SELECT * FROM students ORDER BY id"
    ).fetchall()

    connection.close()

    return jsonify([dict(student) for student in rows])


@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True) or {}

    student_id = str(data.get("id", "")).strip()
    name = str(data.get("name", "")).strip()
    department = str(data.get("department", "")).strip()
    phone = str(data.get("phone", "")).strip()

    if not all([student_id, name, department, phone]):
        return jsonify({
            "error": "Please fill all student details!"
        }), 400

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO students (id, name, department, phone)
            VALUES (?, ?, ?, ?)
        """, (student_id, name, department, phone))

        connection.commit()
        return jsonify({
            "message": "Student registered successfully!"
        }), 201

    except sqlite3.IntegrityError:
        return jsonify({"error": "Student ID already exists!"}), 409

    finally:
        connection.close()


@app.route("/students/<student_id>", methods=["PUT"])
def edit_student(student_id):
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    department = str(data.get("department", "")).strip()
    phone = str(data.get("phone", "")).strip()

    if not all([name, department, phone]):
        return jsonify({
            "error": "Please fill all student details!"
        }), 400

    connection = get_connection()

    student = connection.execute(
        "SELECT id FROM students WHERE id = ?", (student_id,)
    ).fetchone()

    if student is None:
        connection.close()
        return jsonify({"error": "Student not found!"}), 404

    connection.execute("""
        UPDATE students
        SET name = ?, department = ?, phone = ?
        WHERE id = ?
    """, (name, department, phone, student_id))

    # Update the name and department shown on currently issued books.
    connection.execute("""
        UPDATE books
        SET student_name = ?, department = ?
        WHERE student_id = ? AND status = 'Issued'
    """, (name, department, student_id))

    connection.commit()
    connection.close()

    return jsonify({"message": "Student updated successfully!"})


@app.route("/students/<student_id>", methods=["DELETE"])
def delete_student(student_id):
    connection = get_connection()

    active_book = connection.execute("""
        SELECT id FROM books
        WHERE student_id = ? AND status = 'Issued'
    """, (student_id,)).fetchone()

    if active_book:
        connection.close()
        return jsonify({
            "error": "This student has a book that must be returned first!"
        }), 409

    cursor = connection.execute(
        "DELETE FROM students WHERE id = ?", (student_id,)
    )

    connection.commit()
    connection.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Student not found!"}), 404

    return jsonify({"message": "Student deleted successfully!"})


# =========================
# ISSUE AND RETURN APIs
# =========================

@app.route("/books/<book_id>/issue", methods=["POST"])
def issue_book(book_id):
    data = request.get_json(silent=True) or {}

    student_id = str(data.get("student_id", "")).strip()
    issue_date = str(data.get("issue_date", "")).strip()
    return_date = str(data.get("return_date", "")).strip()

    if not all([student_id, issue_date, return_date]):
        return jsonify({
            "error": "Student ID, issue date and return date are required!"
        }), 400

    connection = get_connection()

    try:
        connection.execute("BEGIN")

        book = connection.execute(
            "SELECT * FROM books WHERE id = ?", (book_id,)
        ).fetchone()

        if book is None:
            connection.rollback()
            return jsonify({"error": "Book not found!"}), 404

        if book["status"] == "Issued":
            connection.rollback()
            return jsonify({"error": "This book is already issued!"}), 409

        student = connection.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()

        if student is None:
            connection.rollback()
            return jsonify({"error": "Student ID not found!"}), 404

        connection.execute("""
            UPDATE books
            SET status = 'Issued',
                student_id = ?,
                student_name = ?,
                department = ?,
                issue_date = ?,
                return_date = ?
            WHERE id = ?
        """, (
            student["id"],
            student["name"],
            student["department"],
            issue_date,
            return_date,
            book_id
        ))

        connection.execute("""
            INSERT INTO borrowing_history
            (student_id, student_name, book_id, book_name,
             issue_date, return_date, status)
            VALUES (?, ?, ?, ?, ?, ?, 'Issued')
        """, (
            student["id"],
            student["name"],
            book["id"],
            book["name"],
            issue_date,
            return_date
        ))

        connection.commit()
        return jsonify({"message": "Book issued successfully!"}), 200

    except Exception:
        connection.rollback()
        return jsonify({"error": "Could not issue this book."}), 500

    finally:
        connection.close()


@app.route("/books/<book_id>/return", methods=["POST"])
def return_book(book_id):
    connection = get_connection()

    try:
        connection.execute("BEGIN")

        book = connection.execute(
            "SELECT * FROM books WHERE id = ?", (book_id,)
        ).fetchone()

        if book is None:
            connection.rollback()
            return jsonify({"error": "Book not found!"}), 404

        if book["status"] != "Issued":
            connection.rollback()
            return jsonify({"error": "This book is not currently issued!"}), 409

        history = connection.execute("""
            SELECT id FROM borrowing_history
            WHERE book_id = ? AND status = 'Issued'
            ORDER BY id DESC
            LIMIT 1
        """, (book_id,)).fetchone()

        if history is None:
            connection.rollback()
            return jsonify({
                "error": "Active borrowing history record not found!"
            }), 409

        connection.execute("""
            UPDATE borrowing_history
            SET status = 'Returned'
            WHERE id = ?
        """, (history["id"],))

        connection.execute("""
            UPDATE books
            SET status = 'Available',
                student_id = NULL,
                student_name = NULL,
                department = NULL,
                issue_date = NULL,
                return_date = NULL
            WHERE id = ?
        """, (book_id,))

        connection.commit()
        return jsonify({"message": "Book returned successfully!"}), 200

    except Exception:
        connection.rollback()
        return jsonify({"error": "Could not return this book."}), 500

    finally:
        connection.close()


# =========================
# BORROWING HISTORY API
# =========================

@app.route("/history", methods=["GET"])
def get_history():
    connection = get_connection()

    rows = connection.execute("""
        SELECT
            id,
            student_id AS studentId,
            student_name AS studentName,
            book_id AS bookId,
            book_name AS bookName,
            issue_date AS issueDate,
            return_date AS returnDate,
            status
        FROM borrowing_history
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return jsonify([dict(record) for record in rows])


# =========================
# RUN SERVER
# =========================

if __name__ == "__main__":
    app.run(debug=True)
