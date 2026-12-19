"""Membuat petugas dengan kata sandi ter-hash bcrypt.
Pakai: python sql/buat_petugas.py admin kata_sandi_anda"""
import os, sys, bcrypt, mysql.connector
from dotenv import load_dotenv
load_dotenv(override=True)
u, pw = sys.argv[1], sys.argv[2]
h = bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()
cn = mysql.connector.connect(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "3305")),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
)
cur = cn.cursor()
cur.execute("INSERT INTO petugas (username, password_hash) VALUES (%s, %s)", (u, h))
cn.commit(); print("petugas dibuat:", u)