import sqlite3
from backend.database import get_connection

def register_user(username: str, password: str):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password) 
        )
        conn.commit()
        return True, "Registrasi berhasil"
    except sqlite3.IntegrityError:
        return False, "Username sudah digunakan"
    finally:
        conn.close()

def login_user(username: str, password: str):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, username, password FROM users WHERE username = ? AND password = ?",
        (username, password)  
    )
    user = cursor.fetchone()
    conn.close()

    if user:
        return True, dict(user)
    return False, "Username atau password salah"
