# Pembagian Tugas PjBL (4 Anggota) — Kasus 2: Klinik / Puskesmas

Entitas inti: pasien, dokter, kunjungan, obat (+ resep). Fungsi wajib: **pendaftaran kunjungan** dan **riwayat pasien**.
Deadline SPADA: **Senin, 14 Desember 2026, 23:59**. Presentasi: 20 menit demo + 10 menit tanya jawab, slide maksimal 12.
Setiap anggota membuat **commit atas namanya sendiri** (rubrik: "riwayat commit teratur" dan "kontribusi merata").

| | Anggota 1 — Database & Integrasi | Anggota 2 — API & Transaksi | Anggota 3 — Keamanan & Interoperabilitas | Anggota 4 — Performa, Dokumentasi & Koordinator |
|---|---|---|---|---|
| Bobot rubrik utama | Rancangan DB & integrasi (20) | Fungsionalitas API & transaksi (15) | Keamanan (15) + Interoperabilitas (10) | Performa (15) + Dokumentasi/repo (10) |
| Berkas utama | `sql/01_schema.sql`, `02_seed.sql`, `03_user_grants.sql`, `db.py`, `.env.example` | `app.py` (CRUD pasien, dokter, obat, kunjungan, resep) | `tests/test_evaluasi.py`, `docs/openapi.yaml`, `sql/buat_petugas.py` | `sql/04_index_before_after.sql`, `sql/seed_besar.py`, `bench/benchmark.py`, `README.md` |
| Tugas | ERD (pasien, dokter, obat, kunjungan, resep, petugas, log_audit); jalankan DDL; user `app_web` + `SHOW GRANTS`; pool & `.env`; screenshot tabel | Uji semua endpoint di Postman; uji transaksi kunjungan sukses **dan** rollback (stok obat habis); cek kode status | Uji `' OR '1'='1` di semua parameter; bukti hash bcrypt di tabel `petugas`; uji karakter khusus (utf8mb4), tanggal ISO 8601; OpenAPI; catatan UU PDP (data kesehatan) | `seed_besar.py`; EXPLAIN sebelum/sesudah indeks; benchmark `mode=n1` vs JOIN; benchmark 50 pengguna; tabel sebelum/sesudah; kelola repo Git |
| Bukti untuk laporan | ERD, DDL, SHOW GRANTS, screenshot tabel | Screenshot Postman, keluaran `pytest -v` | Screenshot uji injeksi, cuplikan tabel petugas (tanpa data asli), contoh JSON semua endpoint | Keluaran EXPLAIN, `bench/hasil_*.json`, tabel perbandingan |
| Bagian slide (maks 12) | 1–2 (kasus, ERD) | 3–4 (arsitektur, demo kunjungan & transaksi) | 5–7 (keamanan, interoperabilitas) | 8–10 (performa), 11 (rekomendasi), 12 (penutup) |
| Waktu bicara | ±5 menit | ±5 menit | ±5 menit | ±5 menit |

## Tugas bersama
- Refleksi individu 1 halaman (`docs/REFLEKSI_TEMPLATE.md`).
- Latihan presentasi 1 kali; siapkan rekaman demo cadangan.
- Review silang: Anggota 1 ↔ 2, Anggota 3 ↔ 4.
