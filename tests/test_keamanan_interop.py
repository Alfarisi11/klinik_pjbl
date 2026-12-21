"""Uji tambahan Anggota 3. Butuh akun petugas admin (sql/buat_petugas.py)."""
import base64, csv, io, uuid
from test_evaluasi import c  # noqa: F401  (fixture)

AUTH = {"Authorization": "Basic " + base64.b64encode(b"admin:Rahasia#2026").decode()}
BASE = {"nama": "Pasien Uji", "tgl_lahir": "2000-01-01", "jenis_kelamin": "L"}

def rm():
    return "RM-" + uuid.uuid4().hex[:10]

def test_input_ekstrem_bukan_500(c):
    for d in ({"no_hp": {"a": 1}}, {"no_hp": "9" * 50}, {"alamat": "x" * 500}):
        assert c.post("/api/v1/pasien", json={**BASE, "no_rm": rm(), **d}).status_code == 400
    assert c.post("/api/v1/auth/login", json={"username": "admin", "password": "a" * 100}).status_code == 401
    assert c.post("/api/v1/obat", json={"nama": "Obat Uji", "satuan": "x", "stok": 10**12, "harga": 1}).status_code == 400
    assert c.get("/api/v1/pasien?page=" + "9" * 30).status_code == 200

def test_ekspor_impor_butuh_login(c):
    assert c.get("/api/v1/ekspor/pasien").status_code == 401
    assert c.post("/api/v1/impor/pasien", data="x").status_code == 401
    salah = {"Authorization": "Basic " + base64.b64encode(b"admin:salah").decode()}
    assert c.get("/api/v1/ekspor/pasien", headers=salah).status_code == 401

def test_impor_ekspor_csv(c):
    no, nama = rm(), "=HYPERLINK(1) Uji 日本語"
    teks = f"no_rm,nama,tgl_lahir,jenis_kelamin\n{no},{nama},2000-01-01,P\n"
    assert c.post("/api/v1/impor/pasien", data=teks.encode(), headers=AUTH).status_code == 201
    r = c.get("/api/v1/ekspor/pasien?format=csv", headers=AUTH)
    baris = {b["no_rm"]: b for b in csv.DictReader(io.StringIO(r.data.decode("utf-8-sig")))}
    assert baris[no]["nama"] == "'" + nama          # rumus Excel dinetralkan
    j = c.get("/api/v1/ekspor/pasien?format=json", headers=AUTH).get_json()
    assert any(p["nama"] == nama for p in j["data"])

def test_impor_atomik(c):
    no = rm()
    kepala = "no_rm,nama,tgl_lahir,jenis_kelamin\n"
    for baris2, kode in ((f"{no},Pasien Uji,2000-01-01,L", 409), (f"{rm()},Pasien Uji,salah,L", 400)):
        teks = kepala + f"{no},Pasien Uji,2000-01-01,L\n{baris2}\n"
        assert c.post("/api/v1/impor/pasien", data=teks, headers=AUTH).status_code == kode
    assert c.get(f"/api/v1/pasien?q={no}").get_json()["meta"]["total"] == 0
