"""Uji otomatis: fungsional, transaksi (sukses & rollback), keamanan, interoperabilitas.
Jalankan: pytest -v   (butuh MySQL hidup dan .env terisi). Simpan keluarannya sebagai bukti laporan."""
import re, sys, os, uuid
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from app import app

@pytest.fixture
def c():
    app.testing = True
    return app.test_client()

def pasien_baru(c, nama="Pasien Uji"):
    r = c.post("/api/v1/pasien", json={"no_rm": "RM-" + uuid.uuid4().hex[:10], "nama": nama,
               "tgl_lahir": "2000-05-17", "jenis_kelamin": "L"})
    assert r.status_code == 201
    return r.get_json()["data"]["id"]

def obat_baru(c, stok):
    r = c.post("/api/v1/obat", json={"nama": "Obat Uji", "satuan": "tablet", "stok": stok, "harga": 1000})
    assert r.status_code == 201
    return r.get_json()["data"]["id"]

def stok(c, id_obat):
    rows = c.get("/api/v1/obat?per_page=100&page=1").get_json()
    # cari lewat semua halaman bila perlu
    total, page = rows["meta"]["total"], 1
    while True:
        for o in rows["data"]:
            if o["id"] == id_obat:
                return o["stok"]
        if page * 100 >= total:
            return None
        page += 1
        rows = c.get(f"/api/v1/obat?per_page=100&page={page}").get_json()

# ---------- fungsional ----------
def test_crud_pasien(c):
    i = pasien_baru(c)
    assert c.get(f"/api/v1/pasien/{i}").status_code == 200
    r = c.put(f"/api/v1/pasien/{i}", json={"nama": "Baru", "tgl_lahir": "1999-01-01", "jenis_kelamin": "P"})
    assert r.status_code == 200
    assert c.delete(f"/api/v1/pasien/{i}").status_code == 204
    assert c.get(f"/api/v1/pasien/{i}").status_code == 404

def test_validasi_input(c):
    ok_ = {"no_rm": "RM-X", "nama": "A", "tgl_lahir": "2000-01-01", "jenis_kelamin": "L"}
    assert c.post("/api/v1/pasien", json={**ok_, "nama": ""}).status_code == 400
    assert c.post("/api/v1/pasien", json={**ok_, "tgl_lahir": "17-05-2000"}).status_code == 400
    assert c.post("/api/v1/pasien", json={**ok_, "jenis_kelamin": "X"}).status_code == 400
    assert c.post("/api/v1/pasien", data="bukan json").status_code == 400

def test_no_rm_ganda_409(c):
    rm = "RM-" + uuid.uuid4().hex[:10]
    data = {"no_rm": rm, "nama": "A", "tgl_lahir": "2000-01-01", "jenis_kelamin": "L"}
    assert c.post("/api/v1/pasien", json=data).status_code == 201
    assert c.post("/api/v1/pasien", json=data).status_code == 409

def test_transaksi_sukses_dan_antrian(c):
    p, o = pasien_baru(c), obat_baru(c, 10)
    r1 = c.post("/api/v1/kunjungan", json={"id_pasien": p, "id_dokter": 1, "keluhan": "Demam",
                "resep": [{"id_obat": o, "jumlah": 3}]})
    assert r1.status_code == 201
    assert stok(c, o) == 7
    r2 = c.post("/api/v1/kunjungan", json={"id_pasien": p, "id_dokter": 1, "keluhan": "Batuk"})
    assert r2.get_json()["data"]["no_antrian"] == r1.get_json()["data"]["no_antrian"] + 1
    detail = c.get(f"/api/v1/kunjungan/{r1.get_json()['data']['id']}").get_json()["data"]
    assert detail["resep"][0]["jumlah"] == 3

def test_transaksi_rollback_stok_obat_habis(c):
    p, o_ok, o_kurang = pasien_baru(c), obat_baru(c, 10), obat_baru(c, 1)
    total_sebelum = c.get("/api/v1/kunjungan").get_json()["meta"]["total"]
    r = c.post("/api/v1/kunjungan", json={"id_pasien": p, "id_dokter": 1, "keluhan": "Uji rollback",
               "resep": [{"id_obat": o_ok, "jumlah": 2}, {"id_obat": o_kurang, "jumlah": 5}]})
    assert r.status_code == 409 and r.get_json()["error"]["code"] == "STOK_OBAT_HABIS"
    assert stok(c, o_ok) == 10                      # pengurangan obat pertama ikut dibatalkan
    assert c.get("/api/v1/kunjungan").get_json()["meta"]["total"] == total_sebelum
    assert c.get(f"/api/v1/pasien/{p}/riwayat").get_json()["data"] == []

def test_selesai_kunjungan(c):
    p = pasien_baru(c)
    i = c.post("/api/v1/kunjungan", json={"id_pasien": p, "id_dokter": 1, "keluhan": "Pusing"}).get_json()["data"]["id"]
    assert c.post(f"/api/v1/kunjungan/{i}/selesai", json={"diagnosa": "Vertigo"}).status_code == 200
    assert c.post(f"/api/v1/kunjungan/{i}/selesai", json={"diagnosa": "Vertigo"}).status_code == 409

# ---------- keamanan ----------
PAYLOAD = "' OR '1'='1"

def test_sqli_parameter_query(c):
    r = c.get("/api/v1/pasien", query_string={"q": PAYLOAD})
    assert r.status_code == 200
    assert r.get_json()["data"] == []          # diperlakukan sebagai data, bukan perintah SQL

def test_sqli_login(c):
    r = c.post("/api/v1/auth/login", json={"username": PAYLOAD, "password": PAYLOAD})
    assert r.status_code == 401

def test_login_hash_bcrypt(c):
    assert c.post("/api/v1/auth/login", json={"username": "admin", "password": "Rahasia#2026"}).status_code == 200
    assert c.post("/api/v1/auth/login", json={"username": "admin", "password": "salah"}).status_code == 401

def test_error_tidak_bocorkan_detail(c):
    assert "Traceback" not in c.get("/api/v1/tidak-ada").get_data(as_text=True)

# ---------- interoperabilitas ----------
def test_format_error_seragam(c):
    for r in (c.get("/api/v1/pasien/999999"), c.post("/api/v1/pasien", json={}),
              c.get("/api/v1/tidak-ada"), c.delete("/api/v1/dokter")):
        assert set(r.get_json()["error"]) == {"code", "message"}

def test_charset_utf8mb4(c):
    nama = "Nurul Hidāyah ‘Aisyah 日本語 😀"
    i = pasien_baru(c, nama)
    assert c.get(f"/api/v1/pasien/{i}").get_json()["data"]["nama"] == nama

def test_tanggal_iso8601(c):
    p = pasien_baru(c)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", c.get(f"/api/v1/pasien/{p}").get_json()["data"]["tgl_lahir"])
    c.post("/api/v1/kunjungan", json={"id_pasien": p, "id_dokter": 1, "keluhan": "Cek"})
    tgl = c.get(f"/api/v1/pasien/{p}/riwayat").get_json()["data"][0]["tgl_kunjungan"]
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", tgl)

def test_meta_paginasi(c):
    assert {"page", "per_page", "total"} <= set(c.get("/api/v1/pasien?per_page=2").get_json()["meta"])

# ---------- tampilan web ----------
def test_halaman_web_dilayani(c):
    r = c.get("/")
    assert r.status_code == 200 and b"Klinik PjBL" in r.data

def test_antrian_harian(c):
    p = pasien_baru(c)
    c.post("/api/v1/kunjungan", json={"id_pasien": p, "id_dokter": 1, "keluhan": "Uji antrian"})
    r = c.get("/api/v1/antrian")
    assert r.status_code == 200 and r.get_json()["meta"]["total"] >= 1
    assert c.get("/api/v1/antrian?tanggal=bukan-tanggal").status_code == 400