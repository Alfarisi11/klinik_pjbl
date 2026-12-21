"""Uji API dan transaksi Klinik (Anggota 2): 26 langkah, hasil PASS/FAIL di terminal.
Pakai:  1) jalankan  python app.py  di terminal lain
        2) jalankan  python uji_api.py
Opsional: python uji_api.py http://127.0.0.1:5000   (alamat server lain)
Catatan: skrip ini MENAMBAH data uji ke database (pasien, obat, kunjungan). Hapus setelah screenshot."""
import sys, time
from datetime import datetime
import requests

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000").rstrip("/") + "/api/v1"
v = {}            # variabel antar langkah (seperti variabel koleksi Postman)
hasil = []

def langkah(nama, metode, path, body=None, status=200, kode=None, cek=None, simpan=None):
    url = BASE + path.format(**v)
    t0 = time.perf_counter()
    try:
        r = requests.request(metode, url, json=body, timeout=10)
    except requests.RequestException as e:
        print(f"[GAGAL] {nama}\n        server tidak dapat dihubungi: {e}")
        hasil.append(False); return None
    ms = (time.perf_counter() - t0) * 1000
    j = r.json() if r.content else None
    masalah = []
    if r.status_code != status:
        masalah.append(f"status {r.status_code}, seharusnya {status}")
    if kode and not (j and j.get("error", {}).get("code") == kode):
        masalah.append(f"kode galat {j and j.get('error')}, seharusnya {kode}")
    if cek and not masalah:
        try:
            ok_, info = cek(j)
            if not ok_:
                masalah.append(info)
        except Exception as e:
            masalah.append(f"pemeriksaan gagal: {e}")
    if simpan and not masalah:
        v[simpan[0]] = simpan[1](j)
    tanda = "PASS " if not masalah else "GAGAL"
    ekstra = f"  [{kode}]" if kode else ""
    print(f"[{tanda}] {nama:<58} {metode:<6} {r.status_code}{ekstra}  ({ms:.0f} ms)")
    for m in masalah:
        print(f"        -> {m}")
    hasil.append(not masalah)
    return j

print(f"Uji API Klinik  |  {datetime.now():%Y-%m-%d %H:%M:%S}  |  {BASE}\n")
no_rm = "RM-" + str(int(time.time() * 1000))
print("--- 1. CRUD pasien ---")
langkah("1.1 GET daftar pasien", "GET", "/pasien?per_page=5&page=1", cek=lambda j: (set(j["meta"]) >= {"page", "per_page", "total"}, "meta paginasi tidak lengkap"))
langkah("1.2 POST tambah pasien", "POST", "/pasien", {"no_rm": no_rm, "nama": "Pasien Uji API", "tgl_lahir": "2000-05-17", "jenis_kelamin": "L", "no_hp": "081234567890", "alamat": "Gresik"}, 201, simpan=("pasien_id", lambda j: j["data"]["id"]))
langkah("1.3 GET detail pasien", "GET", "/pasien/{pasien_id}", cek=lambda j: (j["data"]["nama"] == "Pasien Uji API", "nama tidak sesuai"))
langkah("1.4 PUT ubah pasien", "PUT", "/pasien/{pasien_id}", {"nama": "Pasien Uji API (diubah)", "tgl_lahir": "2000-05-17", "jenis_kelamin": "L"}, 200)
langkah("1.5 POST no. RM ganda", "POST", "/pasien", {"no_rm": no_rm, "nama": "Ganda", "tgl_lahir": "2000-05-17", "jenis_kelamin": "L"}, 409, "NO_RM_SUDAH_ADA")
langkah("1.6 POST input tidak valid (nama kosong)", "POST", "/pasien", {"no_rm": "RM-X", "nama": "", "tgl_lahir": "2000-05-17", "jenis_kelamin": "L"}, 400, "INPUT_TIDAK_VALID")
langkah("1.7 GET pasien tidak ada", "GET", "/pasien/99999999", status=404, kode="PASIEN_TIDAK_ADA")
langkah("1.8 POST pasien sementara", "POST", "/pasien", {"no_rm": "TMP-" + str(int(time.time() * 1000)), "nama": "Pasien Sementara", "tgl_lahir": "1999-01-01", "jenis_kelamin": "P"}, 201, simpan=("pasien_tmp", lambda j: j["data"]["id"]))
langkah("1.9 DELETE pasien sementara", "DELETE", "/pasien/{pasien_tmp}", status=204)
langkah("1.10 GET pasien sementara setelah dihapus", "GET", "/pasien/{pasien_tmp}", status=404)

print("\n--- 2. Dokter dan obat ---")
langkah("2.1 GET daftar dokter", "GET", "/dokter", simpan=("dokter_id", lambda j: next(d["id"] for d in j["data"] if d["aktif"])))
langkah("2.2 POST obat A (stok 5)", "POST", "/obat", {"nama": "Obat Uji A", "satuan": "tablet", "stok": 5, "harga": 1000}, 201, simpan=("obat_a", lambda j: j["data"]["id"]))
langkah("2.3 POST obat B (stok 1)", "POST", "/obat", {"nama": "Obat Uji B", "satuan": "tablet", "stok": 1, "harga": 1000}, 201, simpan=("obat_b", lambda j: j["data"]["id"]))
langkah("2.4 GET detail obat A (stok awal 5)", "GET", "/obat/{obat_a}", cek=lambda j: (j["data"]["stok"] == 5, f"stok {j['data']['stok']}"))

print("\n--- 3. Transaksi kunjungan dan rollback ---")
langkah("3.1 GET jumlah kunjungan sebelum", "GET", "/kunjungan?per_page=1", simpan=("total0", lambda j: j["meta"]["total"]))
langkah("3.2 POST daftar kunjungan + resep (SUKSES)", "POST", "/kunjungan",
        {"id_pasien": v.get("pasien_id"), "id_dokter": v.get("dokter_id"), "keluhan": "Demam dan batuk", "resep": [{"id_obat": v.get("obat_a"), "jumlah": 2}]},
        201, cek=lambda j: (isinstance(j["data"]["no_antrian"], int), "tidak ada nomor antrian"),
        simpan=("kunjungan_id", lambda j: j["data"]["id"]))
langkah("3.3 GET stok obat A setelah sukses (5 -> 3)", "GET", "/obat/{obat_a}", cek=lambda j: (j["data"]["stok"] == 3, f"stok {j['data']['stok']}, seharusnya 3"))
langkah("3.4 POST kunjungan, stok obat B kurang (ROLLBACK)", "POST", "/kunjungan",
        {"id_pasien": v.get("pasien_id"), "id_dokter": v.get("dokter_id"), "keluhan": "Uji rollback",
         "resep": [{"id_obat": v.get("obat_a"), "jumlah": 1}, {"id_obat": v.get("obat_b"), "jumlah": 5}]}, 409, "STOK_OBAT_HABIS")
langkah("3.5 GET stok obat A setelah rollback (tetap 3)", "GET", "/obat/{obat_a}", cek=lambda j: (j["data"]["stok"] == 3, f"stok {j['data']['stok']}, seharusnya tetap 3"))
langkah("3.6 GET jumlah kunjungan sesudah (+1 saja)", "GET", "/kunjungan?per_page=1", cek=lambda j: (j["meta"]["total"] == v["total0"] + 1, f"total {j['meta']['total']}, seharusnya {v['total0'] + 1}"))
langkah("3.7 GET detail kunjungan + resep", "GET", "/kunjungan/{kunjungan_id}", cek=lambda j: (len(j["data"]["resep"]) == 1 and j["data"]["resep"][0]["jumlah"] == 2, "resep tidak sesuai"))
langkah("3.8 GET riwayat pasien", "GET", "/pasien/{pasien_id}/riwayat", cek=lambda j: (len(j["data"]) > 0, "riwayat kosong"))
langkah("3.9 POST selesaikan kunjungan", "POST", "/kunjungan/{kunjungan_id}/selesai", {"diagnosa": "ISPA"}, 200)
langkah("3.10 POST selesaikan kunjungan lagi", "POST", "/kunjungan/{kunjungan_id}/selesai", {"diagnosa": "ISPA"}, 409, "SUDAH_SELESAI")
langkah("3.11 GET antrian hari ini", "GET", "/antrian", cek=lambda j: (j["meta"]["total"] > 0, "antrian kosong"))
langkah("3.12 DELETE pasien yang punya kunjungan (foreign key)", "DELETE", "/pasien/{pasien_id}", status=409, kode="PASIEN_MASIH_DIPAKAI")

lolos = sum(hasil)
print(f"\nRINGKASAN: {lolos} dari {len(hasil)} langkah PASS, {len(hasil) - lolos} GAGAL")
sys.exit(0 if lolos == len(hasil) else 1)
