"""API Klinik / Puskesmas (Flask + MySQL). Semua endpoint di bawah /api/v1."""
import os
from datetime import date, datetime
from decimal import Decimal

import bcrypt
from flask import Flask, jsonify, request, send_from_directory
from mysql.connector import errors as dberr

import db

app = Flask(__name__)
app.json.ensure_ascii = False  # teks Indonesia & karakter khusus tampil apa adanya


# ---------- kontrak respons yang seragam ----------
def _clean(v):
    if isinstance(v, (date, datetime)):
        return v.isoformat()          # ISO 8601
    if isinstance(v, Decimal):
        return float(v)
    return v

def clean(rows):
    if isinstance(rows, list):
        return [clean(r) for r in rows]
    if isinstance(rows, dict):
        return {k: _clean(v) for k, v in rows.items()}
    return rows

def ok(data, status=200, meta=None):
    body_ = {"data": clean(data)}
    if meta:
        body_["meta"] = meta
    return jsonify(body_), status

def err(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status

class ApiError(Exception):
    def __init__(self, code, message, status):
        self.code, self.message, self.status = code, message, status

@app.errorhandler(ApiError)
def _api_error(e):
    return err(e.code, e.message, e.status)

@app.errorhandler(404)
def _404(e):
    return err("TIDAK_DITEMUKAN", "Sumber daya tidak ditemukan", 404)

@app.errorhandler(405)
def _405(e):
    return err("METODE_TIDAK_DIIZINKAN", "Metode HTTP tidak diizinkan", 405)

@app.errorhandler(Exception)
def _500(e):  # jangan bocorkan detail internal ke client
    app.logger.exception(e)
    return err("GALAT_SERVER", "Terjadi kesalahan pada server", 500)


# ---------- validasi & utilitas ----------
def body():
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        raise ApiError("BODY_TIDAK_VALID", "Body harus berupa JSON object", 400)
    return d

def need(d, field, tipe=str, maks=None):
    v = d.get(field)
    if v is None or (tipe is str and not str(v).strip()):
        raise ApiError("INPUT_TIDAK_VALID", f"Field '{field}' wajib diisi", 400)
    if not isinstance(v, tipe) or isinstance(v, bool):
        raise ApiError("INPUT_TIDAK_VALID", f"Field '{field}' bertipe salah", 400)
    if maks and tipe is str and len(v) > maks:
        raise ApiError("INPUT_TIDAK_VALID", f"Field '{field}' maksimal {maks} karakter", 400)
    return v.strip() if tipe is str else v

def need_tanggal(d, field):
    v = need(d, field, str)
    try:
        return date.fromisoformat(v)
    except ValueError:
        raise ApiError("INPUT_TIDAK_VALID", f"Field '{field}' harus berformat YYYY-MM-DD", 400)

def paging():
    try:
        page = max(int(request.args.get("page", 1)), 1)
        per = min(max(int(request.args.get("per_page", 20)), 1), 100)
    except ValueError:
        raise ApiError("PARAMETER_TIDAK_VALID", "page/per_page harus angka", 400)
    return page, per, (page - 1) * per

def audit(aksi, detail):
    db.execute("INSERT INTO log_audit (aksi, detail) VALUES (%s,%s)", (aksi, detail))


# ---------- 1. PASIEN (CRUD lengkap: 5 endpoint) ----------
KOLOM_PASIEN = "id, no_rm, nama, tgl_lahir, jenis_kelamin, no_hp, alamat"

@app.get("/api/v1/pasien")
def list_pasien():
    page, per, off = paging()
    like = f"%{request.args.get('q', '').strip()}%"
    rows = db.query(f"SELECT {KOLOM_PASIEN} FROM pasien WHERE nama LIKE %s OR no_rm LIKE %s "
                    "ORDER BY id LIMIT %s OFFSET %s", (like, like, per, off))
    total = db.query("SELECT COUNT(*) AS n FROM pasien WHERE nama LIKE %s OR no_rm LIKE %s",
                     (like, like), one=True)["n"]
    return ok(rows, meta={"page": page, "per_page": per, "total": total})

@app.get("/api/v1/pasien/<int:id>")
def detail_pasien(id):
    r = db.query(f"SELECT {KOLOM_PASIEN} FROM pasien WHERE id=%s", (id,), one=True)
    if not r:
        raise ApiError("PASIEN_TIDAK_ADA", "Pasien tidak ditemukan", 404)
    return ok(r)

def _data_pasien(d):
    jk = need(d, "jenis_kelamin", str)
    if jk not in ("L", "P"):
        raise ApiError("INPUT_TIDAK_VALID", "jenis_kelamin harus 'L' atau 'P'", 400)
    return (need(d, "nama", str, 100), need_tanggal(d, "tgl_lahir"), jk, d.get("no_hp"), d.get("alamat"))

@app.post("/api/v1/pasien")
def tambah_pasien():
    d = body()
    no_rm = need(d, "no_rm", str, 20)
    try:
        new_id, _ = db.execute("INSERT INTO pasien (no_rm, nama, tgl_lahir, jenis_kelamin, no_hp, alamat) "
                               "VALUES (%s,%s,%s,%s,%s,%s)", (no_rm, *_data_pasien(d)))
    except dberr.IntegrityError:
        raise ApiError("NO_RM_SUDAH_ADA", "Nomor rekam medis sudah terdaftar", 409)
    audit("TAMBAH_PASIEN", f"id={new_id}")
    return ok({"id": new_id}, 201)

@app.put("/api/v1/pasien/<int:id>")
def ubah_pasien(id):
    d = body()
    data = _data_pasien(d)
    if not db.query("SELECT id FROM pasien WHERE id=%s", (id,), one=True):
        raise ApiError("PASIEN_TIDAK_ADA", "Pasien tidak ditemukan", 404)
    db.execute("UPDATE pasien SET nama=%s, tgl_lahir=%s, jenis_kelamin=%s, no_hp=%s, alamat=%s WHERE id=%s",
               (*data, id))
    audit("UBAH_PASIEN", f"id={id}")
    return ok({"id": id})

@app.delete("/api/v1/pasien/<int:id>")
def hapus_pasien(id):
    try:
        _, n = db.execute("DELETE FROM pasien WHERE id=%s", (id,))
    except dberr.IntegrityError:
        raise ApiError("PASIEN_MASIH_DIPAKAI", "Pasien masih memiliki riwayat kunjungan", 409)
    if n == 0:
        raise ApiError("PASIEN_TIDAK_ADA", "Pasien tidak ditemukan", 404)
    audit("HAPUS_PASIEN", f"id={id}")
    return "", 204

@app.get("/api/v1/pasien/<int:id>/riwayat")
def riwayat_pasien(id):
    if not db.query("SELECT id FROM pasien WHERE id=%s", (id,), one=True):
        raise ApiError("PASIEN_TIDAK_ADA", "Pasien tidak ditemukan", 404)
    rows = db.query("SELECT k.id, k.tgl_kunjungan, k.no_antrian, d.nama AS dokter, k.keluhan, "
                    "k.diagnosa, k.status FROM kunjungan k JOIN dokter d ON d.id = k.id_dokter "
                    "WHERE k.id_pasien=%s ORDER BY k.tgl_kunjungan DESC, k.id DESC LIMIT 100", (id,))
    return ok(rows)


# ---------- 2. DOKTER & OBAT ----------
@app.get("/api/v1/dokter")
def list_dokter():
    return ok(db.query("SELECT id, nama, spesialis, aktif FROM dokter ORDER BY id"))

@app.post("/api/v1/dokter")
def tambah_dokter():
    d = body()
    new_id, _ = db.execute("INSERT INTO dokter (nama, spesialis) VALUES (%s,%s)",
                           (need(d, "nama", str, 100), need(d, "spesialis", str, 80)))
    audit("TAMBAH_DOKTER", f"id={new_id}")
    return ok({"id": new_id}, 201)

@app.get("/api/v1/obat")
def list_obat():
    page, per, off = paging()
    rows = db.query("SELECT id, nama, satuan, stok, harga FROM obat ORDER BY id LIMIT %s OFFSET %s", (per, off))
    total = db.query("SELECT COUNT(*) AS n FROM obat", one=True)["n"]
    return ok(rows, meta={"page": page, "per_page": per, "total": total})

@app.get("/api/v1/obat/<int:id>")
def detail_obat(id):
    r = db.query("SELECT id, nama, satuan, stok, harga FROM obat WHERE id=%s", (id,), one=True)
    if not r:
        raise ApiError("OBAT_TIDAK_ADA", "Obat tidak ditemukan", 404)
    return ok(r)

@app.post("/api/v1/obat")
def tambah_obat():
    d = body()
    stok, harga = need(d, "stok", int), need(d, "harga", int)
    if stok < 0 or harga < 0:
        raise ApiError("INPUT_TIDAK_VALID", "stok dan harga tidak boleh negatif", 400)
    new_id, _ = db.execute("INSERT INTO obat (nama, satuan, stok, harga) VALUES (%s,%s,%s,%s)",
                           (need(d, "nama", str, 100), need(d, "satuan", str, 20), stok, harga))
    audit("TAMBAH_OBAT", f"id={new_id}")
    return ok({"id": new_id}, 201)


# ---------- 3. TRANSAKSI: pendaftaran kunjungan (+ resep obat) ----------
@app.post("/api/v1/kunjungan")
def daftar_kunjungan():
    d = body()
    id_pasien, id_dokter = need(d, "id_pasien", int), need(d, "id_dokter", int)
    keluhan = need(d, "keluhan", str, 255)
    resep = d.get("resep", [])
    if not isinstance(resep, list):
        raise ApiError("INPUT_TIDAK_VALID", "Field 'resep' harus berupa daftar", 400)
    for item in resep:
        if not isinstance(item, dict):
            raise ApiError("INPUT_TIDAK_VALID", "Setiap resep harus berupa object", 400)
        need(item, "id_obat", int)
        if need(item, "jumlah", int) <= 0:
            raise ApiError("INPUT_TIDAK_VALID", "jumlah obat harus lebih dari 0", 400)
    hari_ini = date.today()
    # atomik: nomor antrian + kunjungan + pengurangan stok obat + resep, atau batal semua
    with db.transaction() as cur:
        cur.execute("SELECT id FROM pasien WHERE id=%s", (id_pasien,))
        if cur.fetchone() is None:
            raise ApiError("PASIEN_TIDAK_ADA", "Pasien tidak ditemukan", 404)
        cur.execute("SELECT id FROM dokter WHERE id=%s AND aktif=1 FOR UPDATE", (id_dokter,))
        if cur.fetchone() is None:  # kunci baris dokter -> nomor antrian tidak ganda
            raise ApiError("DOKTER_TIDAK_ADA", "Dokter tidak ditemukan atau tidak aktif", 404)
        cur.execute("SELECT COALESCE(MAX(no_antrian),0)+1 AS n FROM kunjungan "
                    "WHERE id_dokter=%s AND tgl_kunjungan=%s", (id_dokter, hari_ini))
        no_antrian = cur.fetchone()["n"]
        cur.execute("INSERT INTO kunjungan (id_pasien, id_dokter, tgl_kunjungan, no_antrian, keluhan) "
                    "VALUES (%s,%s,%s,%s,%s)", (id_pasien, id_dokter, hari_ini, no_antrian, keluhan))
        id_kunj = cur.lastrowid
        for item in resep:
            cur.execute("UPDATE obat SET stok = stok - %s WHERE id=%s AND stok >= %s",
                        (item["jumlah"], item["id_obat"], item["jumlah"]))
            if cur.rowcount == 0:
                cur.execute("SELECT id FROM obat WHERE id=%s", (item["id_obat"],))
                if cur.fetchone() is None:
                    raise ApiError("OBAT_TIDAK_ADA", "Obat tidak ditemukan", 404)
                raise ApiError("STOK_OBAT_HABIS", "Stok obat tidak mencukupi", 409)
            cur.execute("INSERT INTO resep (id_kunjungan, id_obat, jumlah) VALUES (%s,%s,%s)",
                        (id_kunj, item["id_obat"], item["jumlah"]))
        cur.execute("INSERT INTO log_audit (aksi, detail) VALUES (%s,%s)", ("DAFTAR_KUNJUNGAN", f"id={id_kunj}"))
    return ok({"id": id_kunj, "no_antrian": no_antrian, "tgl_kunjungan": hari_ini}, 201)

@app.post("/api/v1/kunjungan/<int:id>/selesai")
def selesai_kunjungan(id):
    diagnosa = need(body(), "diagnosa", str, 255)
    with db.transaction() as cur:
        cur.execute("SELECT status FROM kunjungan WHERE id=%s FOR UPDATE", (id,))
        k = cur.fetchone()
        if not k:
            raise ApiError("KUNJUNGAN_TIDAK_ADA", "Kunjungan tidak ditemukan", 404)
        if k["status"] == "SELESAI":
            raise ApiError("SUDAH_SELESAI", "Kunjungan sudah diselesaikan", 409)
        cur.execute("UPDATE kunjungan SET status='SELESAI', diagnosa=%s WHERE id=%s", (diagnosa, id))
        cur.execute("INSERT INTO log_audit (aksi, detail) VALUES (%s,%s)", ("SELESAI_KUNJUNGAN", f"id={id}"))
    return ok({"id": id, "status": "SELESAI"})

@app.get("/api/v1/kunjungan")
def list_kunjungan():
    page, per, off = paging()
    rows = db.query("SELECT id, id_pasien, id_dokter, tgl_kunjungan, no_antrian, status "
                    "FROM kunjungan ORDER BY id DESC LIMIT %s OFFSET %s", (per, off))
    total = db.query("SELECT COUNT(*) AS n FROM kunjungan", one=True)["n"]
    return ok(rows, meta={"page": page, "per_page": per, "total": total})

@app.get("/api/v1/kunjungan/<int:id>")
def detail_kunjungan(id):
    k = db.query("SELECT k.id, p.nama AS pasien, d.nama AS dokter, k.tgl_kunjungan, k.no_antrian, "
                 "k.keluhan, k.diagnosa, k.status FROM kunjungan k JOIN pasien p ON p.id=k.id_pasien "
                 "JOIN dokter d ON d.id=k.id_dokter WHERE k.id=%s", (id,), one=True)
    if not k:
        raise ApiError("KUNJUNGAN_TIDAK_ADA", "Kunjungan tidak ditemukan", 404)
    k["resep"] = db.query("SELECT o.nama, r.jumlah, o.satuan FROM resep r JOIN obat o ON o.id=r.id_obat "
                          "WHERE r.id_kunjungan=%s", (id,))
    return ok(k)


# ---------- 3b. ANTRIAN HARIAN (dipakai tampilan web) ----------
@app.get("/api/v1/antrian")
def antrian_harian():
    q = request.args.get("tanggal")
    try:
        tgl = date.fromisoformat(q) if q else date.today()
    except ValueError:
        raise ApiError("PARAMETER_TIDAK_VALID", "tanggal harus berformat YYYY-MM-DD", 400)
    rows = db.query("SELECT k.id, k.no_antrian, k.id_dokter, d.nama AS dokter, p.nama AS pasien, p.no_rm, "
                    "k.keluhan, k.status FROM kunjungan k JOIN pasien p ON p.id = k.id_pasien "
                    "JOIN dokter d ON d.id = k.id_dokter WHERE k.tgl_kunjungan=%s "
                    "ORDER BY k.id_dokter, k.no_antrian", (tgl,))
    return ok(rows, meta={"tanggal": tgl.isoformat(), "total": len(rows)})


# ---------- TAMPILAN WEB ----------
@app.get("/")
def beranda():
    return send_from_directory(app.static_folder, "index.html")


# ---------- 4. LAPORAN (bahan uji performa: N+1 vs JOIN) ----------
@app.get("/api/v1/laporan/jumlah-kunjungan")
def laporan_jumlah_kunjungan():
    page, per, off = paging()
    if request.args.get("mode") == "n1":
        # VERSI LAMBAT (sengaja) untuk bukti "sebelum": 1 + N query
        pasien = db.query("SELECT id, nama FROM pasien ORDER BY id LIMIT %s OFFSET %s", (per, off))
        for p in pasien:
            p["jumlah_kunjungan"] = db.query("SELECT COUNT(*) AS n FROM kunjungan WHERE id_pasien=%s",
                                             (p["id"],), one=True)["n"]
        return ok(pasien, meta={"page": page, "per_page": per, "mode": "n1"})
    # VERSI PERBAIKAN: satu query JOIN + GROUP BY
    rows = db.query("SELECT p.id, p.nama, COUNT(k.id) AS jumlah_kunjungan FROM "
                    "(SELECT id, nama FROM pasien ORDER BY id LIMIT %s OFFSET %s) p "
                    "LEFT JOIN kunjungan k ON k.id_pasien = p.id GROUP BY p.id, p.nama ORDER BY p.id",
                    (per, off))
    return ok(rows, meta={"page": page, "per_page": per, "mode": "join"})


# ---------- 5. AUTH: bukti hash bcrypt ----------
@app.post("/api/v1/auth/login")
def login():
    d = body()
    u, pw = need(d, "username", str, 50), need(d, "password", str, 200)
    r = db.query("SELECT id, password_hash FROM petugas WHERE username = %s", (u,), one=True)
    if not r or not bcrypt.checkpw(pw.encode(), r["password_hash"].encode()):
        raise ApiError("LOGIN_GAGAL", "Username atau kata sandi salah", 401)
    audit("LOGIN", f"petugas={r['id']}")
    return ok({"id": r["id"], "username": u})


if __name__ == "__main__":
    app.run(debug=False, port=5000)