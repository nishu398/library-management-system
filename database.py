import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path(__file__).parent / "books.db"

# Initialize the SQLite database and ensure tables exist.
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS Admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS Books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT,
            quantity INTEGER NOT NULL,
            available INTEGER NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS Students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            department TEXT,
            phone TEXT
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS IssuedBooks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id TEXT NOT NULL,
            student_id TEXT NOT NULL,
            issue_date TEXT NOT NULL,
            return_date TEXT,
            status TEXT NOT NULL,
            FOREIGN KEY(book_id) REFERENCES Books(book_id),
            FOREIGN KEY(student_id) REFERENCES Students(student_id)
        )
        """
    )

    conn.commit()

    # Create default admin if missing
    cursor.execute("SELECT COUNT(1) FROM Admin")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO Admin (username, password) VALUES (?, ?)",
            ("admin", "admin123"),
        )
        conn.commit()

    conn.close()


def authenticate_admin(username: str, password: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM Admin WHERE username = ? AND password = ?",
        (username.strip(), password.strip()),
    )
    result = cursor.fetchone()
    conn.close()
    return result is not None


def get_all_books() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM Books ORDER BY title", conn)
    conn.close()
    return df


def search_books(query: str) -> pd.DataFrame:
    conn = get_connection()
    sql = "SELECT * FROM Books WHERE title LIKE ? OR author LIKE ? ORDER BY title"
    pattern = f"%{query}%"
    df = pd.read_sql_query(sql, conn, params=(pattern, pattern))
    conn.close()
    return df


def add_book(book_id: str, title: str, author: str, category: str, quantity: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Books (book_id, title, author, category, quantity, available) VALUES (?, ?, ?, ?, ?, ?)",
        (book_id.strip(), title.strip(), author.strip(), category.strip(), quantity, quantity),
    )
    conn.commit()
    conn.close()


def update_book(book_id: str, title: str, author: str, category: str, quantity: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT quantity, available FROM Books WHERE book_id = ?", (book_id,))
    row = cursor.fetchone()
    if row:
        current_quantity = row[0]
        current_available = row[1]
        diff = quantity - current_quantity
        new_available = max(0, current_available + diff)
        cursor.execute(
            "UPDATE Books SET title = ?, author = ?, category = ?, quantity = ?, available = ? WHERE book_id = ?",
            (title.strip(), author.strip(), category.strip(), quantity, new_available, book_id),
        )
        conn.commit()
    conn.close()


def delete_book(book_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Books WHERE book_id = ?", (book_id,))
    conn.commit()
    conn.close()


def get_all_students() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM Students ORDER BY name", conn)
    conn.close()
    return df


def add_student(student_id: str, name: str, department: str, phone: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Students (student_id, name, department, phone) VALUES (?, ?, ?, ?)",
        (student_id.strip(), name.strip(), department.strip(), phone.strip()),
    )
    conn.commit()
    conn.close()


def update_student(student_id: str, name: str, department: str, phone: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE Students SET name = ?, department = ?, phone = ? WHERE student_id = ?",
        (name.strip(), department.strip(), phone.strip(), student_id),
    )
    conn.commit()
    conn.close()


def delete_student(student_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Students WHERE student_id = ?", (student_id,))
    conn.commit()
    conn.close()


def get_available_books() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM Books WHERE available > 0 ORDER BY title", conn)
    conn.close()
    return df


def issue_book(book_id: str, student_id: str, issue_date: str, return_date: str) -> str:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT available FROM Books WHERE book_id = ?", (book_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return "Book not found."
    if row[0] <= 0:
        conn.close()
        return "Book is unavailable."
    cursor.execute(
        "INSERT INTO IssuedBooks (book_id, student_id, issue_date, return_date, status) VALUES (?, ?, ?, ?, ?)",
        (book_id, student_id, issue_date, return_date, "Issued"),
    )
    cursor.execute("UPDATE Books SET available = available - 1 WHERE book_id = ?", (book_id,))
    conn.commit()
    conn.close()
    return "Book issued successfully."


def return_book(issue_id: int) -> str:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT book_id, status FROM IssuedBooks WHERE id = ?", (issue_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return "Issue record not found."
    book_id, status = row
    if status == "Returned":
        conn.close()
        return "Book is already returned."
    cursor.execute("UPDATE IssuedBooks SET status = ? WHERE id = ?", ("Returned", issue_id))
    cursor.execute("UPDATE Books SET available = available + 1 WHERE book_id = ?", (book_id,))
    conn.commit()
    conn.close()
    return "Book returned and stock updated."


def get_issued_books() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM IssuedBooks ORDER BY issue_date DESC", conn)
    conn.close()
    return df


def get_recent_activities(limit: int = 10) -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM IssuedBooks ORDER BY id DESC LIMIT ?", conn, params=(limit,)
    )
    conn.close()
    return df


def get_dashboard_metrics() -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(1) FROM Books")
    total_books = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(1) FROM Students")
    total_students = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(1) FROM IssuedBooks WHERE status = 'Issued'")
    issued_books = cursor.fetchone()[0]
    cursor.execute("SELECT SUM(available) FROM Books")
    available = cursor.fetchone()[0] or 0
    conn.close()
    return {
        "total_books": total_books,
        "total_students": total_students,
        "issued_books": issued_books,
        "available_books": available,
    }


def get_issue_report() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM IssuedBooks ORDER BY issue_date DESC", conn)
    conn.close()
    return df


def get_return_report() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM IssuedBooks WHERE status = 'Returned' ORDER BY return_date DESC", conn)
    conn.close()
    return df


def report_most_issued_books() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT book_id, COUNT(1) as count FROM IssuedBooks GROUP BY book_id ORDER BY count DESC LIMIT 10",
        conn,
    )
    conn.close()
    return df


def book_category_distribution() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT category, COUNT(1) as count FROM Books GROUP BY category ORDER BY count DESC",
        conn,
    )
    conn.close()
    return df


def monthly_issue_trends() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT SUBSTR(issue_date, 1, 7) as month, COUNT(1) as count FROM IssuedBooks GROUP BY month ORDER BY month",
        conn,
    )
    conn.close()
    return df
