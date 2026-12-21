"""Lapisan akses data: connection pool + helper query berparameter + transaksi."""
import os
import threading
import time
from contextlib import contextmanager
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv

load_dotenv()  # kredensial dari .env, bukan dari kode

_pool = None
_lock = threading.Lock()

def opsi_tls():
    """Bila DB_SSL_CA diisi, koneksi wajib TLS dan sertifikat server diverifikasi."""
    ca = os.getenv("DB_SSL_CA")
    return {"ssl_ca": ca, "ssl_verify_cert": True} if ca else {}

def pool():
    global _pool
    with _lock:  # cegah banyak thread membuat pool ganda saat request pertama
        if _pool is None:
            _pool = pooling.MySQLConnectionPool(
                pool_name="app", pool_size=int(os.getenv("DB_POOL_SIZE", "10")),
                host=os.getenv("DB_HOST", "localhost"),
                port=int(os.getenv("DB_PORT", "3305")),
                user=os.getenv("DB_USER"), password=os.getenv("DB_PASSWORD"),
                database=os.getenv("DB_NAME"), charset="utf8mb4",
                collation="utf8mb4_unicode_ci",
                **opsi_tls(),
            )
    return _pool

def get_conn(timeout=10):
    """Ambil koneksi dari pool; bila semua sedang terpakai, tunggu sebentar (bukan langsung error)."""
    batas = time.time() + timeout
    while True:
        try:
            return pool().get_connection()
        except pooling.PoolError:
            if time.time() > batas:
                raise
            time.sleep(0.01)

def query(sql, params=(), one=False):
    """SELECT berparameter -> list[dict] (atau satu dict)."""
    cn = get_conn()
    try:
        cur = cn.cursor(dictionary=True)
        cur.execute(sql, params)
        rows = cur.fetchall()
        return (rows[0] if rows else None) if one else rows
    finally:
        cn.close()  # kembali ke pool

def execute(sql, params=()):
    """INSERT/UPDATE/DELETE tunggal, commit otomatis. Mengembalikan (lastrowid, rowcount)."""
    cn = get_conn()
    try:
        cur = cn.cursor()
        cur.execute(sql, params)
        cn.commit()
        return cur.lastrowid, cur.rowcount
    finally:
        cn.close()

@contextmanager
def transaction():
    """with transaction() as cur: ... -> commit bila sukses, rollback bila ada error."""
    cn = get_conn()
    try:
        cn.start_transaction()
        cur = cn.cursor(dictionary=True)
        yield cur
        cn.commit()
    except Exception:
        cn.rollback()
        raise
    finally:
        cn.close()