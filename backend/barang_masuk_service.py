from backend.database import get_connection
from backend.barang_service import get_barang_by_id

def tambah_barang_masuk(user_id, id_barang, jumlah, catatan):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO barang_masuk (user_id, id_barang, jumlah, catatan, tanggal)
        VALUES (?, ?, ?, ?, datetime('now','localtime'))
    """, (user_id, id_barang, jumlah, catatan))


    barang = get_barang_by_id(user_id, id_barang)
    if not barang:
        conn.rollback()
        conn.close()
        return False

    stok_baru = barang[4] + jumlah  # indeks stok sesuai struktur tuple

    cursor.execute("""
        UPDATE barang SET stok = ?
        WHERE id = ? AND user_id = ?
    """, (stok_baru, id_barang, user_id))

    conn.commit()
    conn.close()
    return True

def get_all_barang_masuk(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT bm.id, b.nama, bm.jumlah, bm.catatan, bm.tanggal
        FROM barang_masuk bm
        JOIN barang b ON bm.id_barang = b.id
        WHERE bm.user_id = ?
        ORDER BY bm.id DESC
    """, (user_id,))

    data = cursor.fetchall()
    conn.close()
    return data

def delete_barang_masuk(id_transaksi):
    """Hapus riwayat masuk + rollback stok"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id_barang, jumlah
        FROM barang_masuk
        WHERE id = ?
    """, (id_transaksi,))
    trx = cursor.fetchone()

    if not trx:
        conn.close()
        return False

    id_barang, jumlah = trx

    cursor.execute("""
        UPDATE barang
        SET stok = stok - ?
        WHERE id = ?
    """, (jumlah, id_barang))

    cursor.execute("DELETE FROM barang_masuk WHERE id = ?", (id_transaksi,))

    conn.commit()
    conn.close()
    return True
