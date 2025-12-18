import sqlite3
import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
print(f"BASE_DIR: {BASE_DIR}")
DB_PATH = os.path.join(BASE_DIR, "database", "barang.db")
print(f"Database path: {DB_PATH}")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


def get_connection():
    """Membuat koneksi ke database"""
    print(f"Connecting to database at: {DB_PATH}")

    if not os.path.exists(DB_PATH):
        print(f"Database file not found, will create new one at: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS barang (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            nama TEXT NOT NULL,
            kategori TEXT,
            stok INTEGER DEFAULT 0,
            harga REAL DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS barang_masuk (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        id_barang INTEGER NOT NULL,
        jumlah INTEGER NOT NULL,
        catatan TEXT,
        tanggal TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(id_barang) REFERENCES barang(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS barang_keluar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        id_barang INTEGER NOT NULL,
        jumlah INTEGER NOT NULL,
        catatan TEXT,
        tanggal TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(id_barang) REFERENCES barang(id)
    )
    """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("\n✅ Database siap digunakan!")
