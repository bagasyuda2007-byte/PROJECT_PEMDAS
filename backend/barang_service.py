from backend.database import get_connection


def tambah_barang(user_id, nama, kategori, stok, harga):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO barang (user_id, nama, kategori, stok, harga)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, nama, kategori, stok, harga))

    conn.commit()
    conn.close()
    return True

insert_barang = tambah_barang

def get_all_barang(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, nama, kategori, harga, stok
        FROM barang
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    data = cursor.fetchall()
    conn.close()
    return data

def get_barang_by_id(user_id, id_barang):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM barang
        WHERE id = ? AND user_id = ?
    """, (id_barang, user_id))

    data = cursor.fetchone()
    conn.close()
    return data


def update_barang(user_id, id_barang, nama, kategori, stok, harga):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE barang
        SET nama = ?, kategori = ?, stok = ?, harga = ?
        WHERE id = ? AND user_id = ?
    """, (nama, kategori, stok, harga, id_barang, user_id))

    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success


def delete_barang(user_id, id_barang):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM barang
        WHERE id = ? AND user_id = ?
    """, (id_barang, user_id))

    success = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return success
