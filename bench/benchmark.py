"""Ukur performa sebelum/sesudah dan tulis docs/hasil_performa.md.
Syarat: data besar sudah diisi (sql/seed_besar.py) dan server jalan (python app.py).
Pakai: python bench/benchmark.py     (meminta kata sandi root untuk indeks)"""
import getpass, os, platform, statistics, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import mysql.connector
from dotenv import load_dotenv

load_dotenv()
URL = os.getenv("BASE_URL", "http://127.0.0.1:5000") + "/api/v1/laporan/jumlah-kunjungan?per_page=100&mode="
SQL = ("SELECT id, id_pasien, tgl_kunjungan FROM kunjungan "
       "WHERE tgl_kunjungan BETWEEN '2026-01-01' AND '2026-01-31'")

def sekali(mode):
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(URL + mode, timeout=60) as r:
            r.read()
            ok = r.status == 200
    except OSError:
        ok = False
    return (time.perf_counter() - t) * 1000, ok

def ringkas(hasil):
    ms = sorted(m for m, ok in hasil if ok)
    galat = 100 * (len(hasil) - len(ms)) / len(hasil)
    if not ms:
        return "-", "-", f"{galat:.1f}"
    p95 = ms[max(0, -(-95 * len(ms) // 100) - 1)]
    return f"{statistics.mean(ms):.1f}", f"{p95:.1f}", f"{galat:.1f}"

def http(mode, total, serentak):
    with ThreadPoolExecutor(serentak) as ex:
        return ringkas(list(ex.map(sekali, [mode] * total)))

def ukur_sql(cur):
    cur.execute("EXPLAIN " + SQL)
    e = dict(zip([d[0] for d in cur.description], cur.fetchone()))
    waktu = []
    for _ in range(21):
        t = time.perf_counter()
        cur.execute(SQL)
        cur.fetchall()
        waktu.append((time.perf_counter() - t) * 1000)
    return e["type"], e["key"], e["rows"], f"{statistics.median(waktu[1:]):.1f}"

def main():
    pw = os.getenv("DB_ADMIN_PASSWORD")
    if pw is None:
        pw = getpass.getpass("Kata sandi root: ")
    cn = mysql.connector.connect(host=os.getenv("DB_HOST", "127.0.0.1"), port=int(os.getenv("DB_PORT", "3305")),
                                 user=os.getenv("DB_ADMIN_USER", "root"), password=pw,
                                 database=os.getenv("DB_NAME", "klinik"), autocommit=True)
    cur = cn.cursor()
    if not sekali("join")[1]:
        raise SystemExit("Server tidak menjawab. Jalankan dulu: python app.py")
    cur.execute("SELECT COUNT(*) FROM kunjungan")
    jumlah = cur.fetchone()[0]
    cur.execute("SELECT VERSION()")
    versi = cur.fetchone()[0]

    cur.execute("SHOW INDEX FROM kunjungan WHERE Key_name='idx_kunj_tgl'")
    if cur.fetchall():
        cur.execute("DROP INDEX idx_kunj_tgl ON kunjungan")
    cur.execute("ANALYZE TABLE kunjungan"); cur.fetchall()
    a = ukur_sql(cur)
    cur.execute("CREATE INDEX idx_kunj_tgl ON kunjungan (tgl_kunjungan)")
    cur.execute("ANALYZE TABLE kunjungan"); cur.fetchall()
    b = ukur_sql(cur)

    for mode in ("n1", "join"):
        http(mode, 5, 1)  # pemanasan, tidak dihitung

    baris = [
        "# Hasil ukur performa", "",
        f"Diukur {datetime.now():%d-%m-%Y %H:%M} pada {platform.system()} {platform.release()}, "
        f"database {versi}, {jumlah} baris kunjungan.", "",
        "## Indeks tgl_kunjungan", "",
        "| | type | key | rows (perkiraan) | median 20 kali (ms) |", "|---|---|---|---|---|",
        f"| Sebelum | {a[0]} | {a[1]} | {a[2]} | {a[3]} |",
        f"| Sesudah | {b[0]} | {b[1]} | {b[2]} | {b[3]} |", "",
        "## Laporan jumlah kunjungan: N+1 lawan JOIN", "",
        "| Skenario | Mode | rata-rata (ms) | p95 (ms) | galat (%) |", "|---|---|---|---|---|",
    ]
    for nama, total, serentak in (("1 pengguna, 50 request", 50, 1), ("50 pengguna, 500 request", 500, 50)):
        for mode in ("n1", "join"):
            r = http(mode, total, serentak)
            print(nama, mode, r)
            baris.append(f"| {nama} | {mode} | {r[0]} | {r[1]} | {r[2]} |")
    with open("docs/hasil_performa.md", "w", encoding="utf-8") as f:
        f.write("\n".join(baris) + "\n")
    print("tertulis: docs/hasil_performa.md")

if __name__ == "__main__":
    main()
