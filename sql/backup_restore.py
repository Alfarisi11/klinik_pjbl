"""Backup database klinik lalu uji restore ke database klinik_restore.
Pakai: python sql/backup_restore.py   (meminta kata sandi root)
Berkas backup berisi data pasien: simpan di tempat aman, jangan di-commit."""
import getpass, os, subprocess, sys
from datetime import datetime
import mysql.connector
from dotenv import load_dotenv

load_dotenv()
HOST, PORT = os.getenv("DB_HOST", "127.0.0.1"), os.getenv("DB_PORT", "3305")
USER = os.getenv("DB_ADMIN_USER", "root")
PW = os.getenv("DB_ADMIN_PASSWORD")
if PW is None:
    PW = getpass.getpass(f"Kata sandi {USER}: ")
ENV = {**os.environ, "MYSQL_PWD": PW}
ARG = ["-h", HOST, "-P", PORT, "-u", USER, "--protocol=TCP", "--default-character-set=utf8mb4"]
TABEL = ["pasien", "dokter", "obat", "kunjungan", "resep", "petugas", "log_audit"]

os.makedirs("backup", exist_ok=True)
berkas = f"backup/klinik_{datetime.now():%Y%m%d_%H%M%S}.sql"
subprocess.run(["mysqldump", *ARG, "--single-transaction", f"--result-file={berkas}", "klinik"], env=ENV, check=True)
print("backup :", berkas, os.path.getsize(berkas), "byte")

cn = mysql.connector.connect(host=HOST, port=int(PORT), user=USER, password=PW)
cur = cn.cursor()
cur.execute("DROP DATABASE IF EXISTS klinik_restore")
cur.execute("CREATE DATABASE klinik_restore CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
with open(berkas, "rb") as f:
    subprocess.run(["mysql", *ARG, "klinik_restore"], stdin=f, env=ENV, check=True)

def isi(basis, t):
    cur.execute(f"SELECT COUNT(*) FROM {basis}.{t}")
    n = cur.fetchone()[0]
    cur.execute(f"CHECKSUM TABLE {basis}.{t}")
    return n, cur.fetchone()[1]

gagal = 0
print(f"{'tabel':12}{'asli':>8}{'restore':>9}  hasil")
for t in TABEL:
    a, b = isi("klinik", t), isi("klinik_restore", t)
    gagal += a != b
    print(f"{t:12}{a[0]:>8}{b[0]:>9}  {'SAMA' if a == b else 'BEDA'}")
print("RESTORE BERHASIL" if not gagal else f"{gagal} tabel BEDA (cek apakah data berubah saat backup)")
sys.exit(1 if gagal else 0)
