"""Membuat docs/contoh_respons.md dari respons asli semua endpoint.
Pakai database UJI: skrip ini menambah data contoh. python docs/buat_contoh_respons.py"""
import base64, json, os, sys, uuid
AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AKAR)
from app import app

c = app.test_client()
user, sandi = sys.argv[1:3] if len(sys.argv) > 2 else ("admin", "Rahasia#2026")
AUTH = {"Authorization": "Basic " + base64.b64encode(f"{user}:{sandi}".encode()).decode()}
out = ["# Contoh respons semua endpoint", "", "Dihasilkan oleh `docs/buat_contoh_respons.py` (data contoh)."]

def panggil(m, url, **kw):
    r = c.open(url, method=m, **kw)
    teks = r.get_data(as_text=True).lstrip("\ufeff")
    if r.is_json:
        j = r.get_json()
        if isinstance(j.get("data"), list):
            j["data"] = j["data"][:2]
        teks = json.dumps(j, ensure_ascii=False, indent=2)
    else:
        teks = "\n".join(teks.splitlines()[:3])
    out.extend(["", f"## {m} {url} → {r.status_code}", "```", teks or "(tanpa body)", "```"])
    return r

tag = uuid.uuid4().hex[:8]
p = {"no_rm": "CTH-" + tag, "nama": "Pasien Contoh", "tgl_lahir": "2000-01-01", "jenis_kelamin": "L"}
pid = panggil("POST", "/api/v1/pasien", json=p).get_json()["data"]["id"]
panggil("GET", "/api/v1/pasien?per_page=2")
panggil("GET", f"/api/v1/pasien/{pid}")
panggil("PUT", f"/api/v1/pasien/{pid}", json=p)
did = panggil("POST", "/api/v1/dokter", json={"nama": "dr. Contoh", "spesialis": "Umum"}).get_json()["data"]["id"]
panggil("GET", "/api/v1/dokter")
oid = panggil("POST", "/api/v1/obat", json={"nama": "Obat Contoh", "satuan": "tablet", "stok": 5, "harga": 500}).get_json()["data"]["id"]
panggil("GET", "/api/v1/obat?per_page=2")
panggil("GET", f"/api/v1/obat/{oid}")
k = {"id_pasien": pid, "id_dokter": did, "keluhan": "Demam", "resep": [{"id_obat": oid, "jumlah": 2}]}
kid = panggil("POST", "/api/v1/kunjungan", json=k).get_json()["data"]["id"]
panggil("POST", "/api/v1/kunjungan", json={**k, "resep": [{"id_obat": oid, "jumlah": 99}]})
panggil("GET", "/api/v1/kunjungan?per_page=2")
panggil("GET", f"/api/v1/kunjungan/{kid}")
panggil("POST", f"/api/v1/kunjungan/{kid}/selesai", json={"diagnosa": "ISPA"})
panggil("GET", f"/api/v1/pasien/{pid}/riwayat")
panggil("GET", "/api/v1/antrian")
panggil("GET", "/api/v1/laporan/jumlah-kunjungan?per_page=2")
panggil("POST", "/api/v1/auth/login", json={"username": user, "password": sandi})
panggil("GET", "/api/v1/ekspor/pasien")
panggil("GET", "/api/v1/ekspor/pasien?format=json", headers=AUTH)
panggil("GET", "/api/v1/ekspor/kunjungan?format=csv", headers=AUTH)
panggil("POST", "/api/v1/impor/pasien", headers=AUTH,
        data=f"no_rm,nama,tgl_lahir,jenis_kelamin\nIMP-{tag},Pasien Impor,2001-02-03,P\n")
sid = c.post("/api/v1/pasien", json={**p, "no_rm": "DEL-" + tag}).get_json()["data"]["id"]
panggil("DELETE", f"/api/v1/pasien/{sid}")
open(os.path.join(AKAR, "docs", "contoh_respons.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("tertulis: docs/contoh_respons.md")
