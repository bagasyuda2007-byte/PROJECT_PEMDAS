from backend.database import get_connection
from backend.barang_service import get_barang_by_id

def tambah_barang_keluar(user_id, id_barang, jumlah, catatan):
    conn = get_connection()
    cursor = conn.cursor()

    barang = get_barang_by_id(user_id, id_barang)
    if not barang:
        conn.close()
        return False

    stok_asli = barang["stok"]  
    stok_baru = stok_asli - jumlah
    if stok_baru < 0:
        conn.close()
        return False

    cursor.execute("""
        INSERT INTO barang_keluar (user_id, id_barang, jumlah, catatan, tanggal)
        VALUES (?, ?, ?, ?, datetime('now','localtime'))
    """, (user_id, id_barang, jumlah, catatan))

    cursor.execute("""
        UPDATE barang SET stok = ?
        WHERE id = ? AND user_id = ?
    """, (stok_baru, id_barang, user_id))

    conn.commit()
    conn.close()
    return True

def get_all_barang_keluar(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            bk.id,
            b.nama,
            bk.jumlah,
            b.harga,
            (bk.jumlah * b.harga) AS total_harga,
            bk.catatan,
            bk.tanggal
        FROM barang_keluar bk
        JOIN barang b ON bk.id_barang = b.id
        WHERE bk.user_id = ?
        ORDER BY bk.id DESC
    """, (user_id,))

    result = cursor.fetchall()
    conn.close()
    return result

def delete_barang_keluar(id_transaksi):
    """Hapus riwayat keluar + rollback stok"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id_barang, jumlah
        FROM barang_keluar
        WHERE id = ?
    """, (id_transaksi,))
    trx = cursor.fetchone()

    if not trx:
        conn.close()
        return False

    id_barang, jumlah = trx

    cursor.execute("""
        UPDATE barang
        SET stok = stok + ?
        WHERE id = ?
    """, (jumlah, id_barang))

    cursor.execute("DELETE FROM barang_keluar WHERE id = ?", (id_transaksi,))

    conn.commit()
    conn.close()
    return True
