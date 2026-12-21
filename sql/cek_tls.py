"""Cek apakah koneksi aplikasi ke database terenkripsi. Pakai: python sql/cek_tls.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import db

r = db.query("SHOW SESSION STATUS LIKE 'Ssl_cipher'", one=True)
print("DB_SSL_CA :", os.getenv("DB_SSL_CA") or "(kosong)")
print("Ssl_cipher:", r["Value"] or "(kosong = TIDAK terenkripsi)")
