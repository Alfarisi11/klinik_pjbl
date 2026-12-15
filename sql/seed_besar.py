"""Mengisi data besar (default 200.000 kunjungan) agar EXPLAIN dan uji beban bermakna.
Jalankan SEBELUM pengukuran 'sebelum perbaikan'. Butuh user dengan hak INSERT."""
import os, random, sys
from collections import defaultdict
from datetime import date, timedelta
import mysql.connector
from dotenv import load_dotenv
load_dotenv()
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
cn = mysql.connector.connect(host=os.getenv("DB_HOST", "127.0.0.1"), port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER"), password=os.getenv("DB_PASSWORD"), database=os.getenv("DB_NAME"))
cur = cn.cursor()
cur.executemany("INSERT INTO pasien (no_rm,nama,tgl_lahir,jenis_kelamin) VALUES (%s,%s,%s,%s)",
    [(f"RM-B{i:05d}", f"Pasien {i}", date(1960,1,1)+timedelta(days=random.randint(0,18000)), random.choice("LP"))
     for i in range(2000)])
cn.commit()
cur.execute("SELECT id FROM pasien"); pas = [r[0] for r in cur.fetchall()]
cur.execute("SELECT id FROM dokter"); dok = [r[0] for r in cur.fetchall()]
antrian = defaultdict(int)
sql = ("INSERT INTO kunjungan (id_pasien,id_dokter,tgl_kunjungan,no_antrian,keluhan,diagnosa,status) "
       "VALUES (%s,%s,%s,%s,%s,%s,'SELESAI')")
rows = []
for _ in range(N):
    t = date(2025,1,1) + timedelta(days=random.randint(0, 600))
    d = random.choice(dok)
    antrian[(d, t)] += 1
    rows.append((random.choice(pas), d, t, antrian[(d, t)], "Demam dan batuk", "ISPA"))
    if len(rows) == 5000:
        cur.executemany(sql, rows); cn.commit(); rows = []
if rows:
    cur.executemany(sql, rows); cn.commit()
print("selesai:", N, "baris kunjungan")
