
import sqlite3
from pathlib import Path

DATABASE = Path(__file__).with_name("library.db")


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()
    cursor = connection.cursor()

    # BOOKS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            author TEXT NOT NULL,
            status TEXT DEFAULT 'Available'
        )
    """)

    # STUDENTS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            phone TEXT NOT NULL
        )
    """)

    # Add issue-related columns to existing books table.
    # This also works if the table was created earlier.
    existing_columns = {
        row["name"]
        for row in cursor.execute("PRAGMA table_info(books)").fetchall()
    }

    new_columns = {
        "student_id": "TEXT",
        "student_name": "TEXT",
        "department": "TEXT",
        "issue_date": "TEXT",
        "return_date": "TEXT"
    }

    for column, data_type in new_columns.items():
        if column not in existing_columns:
            cursor.execute(
                f"ALTER TABLE books ADD COLUMN {column} {data_type}"
            )

    # BORROWING HISTORY TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS borrowing_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            student_name TEXT NOT NULL,
            book_id TEXT NOT NULL,
            book_name TEXT NOT NULL,
            issue_date TEXT NOT NULL,
            return_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Issued'
        )
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    init_db()
    print("Library database is ready!")
