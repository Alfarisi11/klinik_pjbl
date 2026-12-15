# Laporan Evaluasi — Aplikasi Klinik / Puskesmas (Kelompok 2)
Anggota: 1) ___ 2) ___ 3) ___ 4) ___

## 1. Rancangan basis data & integrasi (Anggota 1)
- Tempel ERD. Tabel: pasien, dokter, obat, kunjungan, resep, petugas, log_audit (FK: kunjungan→pasien/dokter, resep→kunjungan/obat).
- Koneksi: connection pool (ukuran 10, menunggu bila penuh) lewat `.env`. Tempel `SHOW GRANTS`.

## 2. Fungsionalitas API & transaksi (Anggota 2)
- Tabel endpoint (lihat `docs/openapi.yaml`). Tempel hasil `pytest -v`.
- Transaksi pendaftaran kunjungan: nomor antrian + insert kunjungan + stok obat berkurang + insert resep + audit. Bukti sukses dan rollback (STOK_OBAT_HABIS: obat pertama ikut dibatalkan).

## 3. Evaluasi keamanan (Anggota 3)
| Butir | Bukti | Temuan | Risiko | Perbaikan | Uji ulang |
|---|---|---|---|---|---|
| SQL injection (`' OR '1'='1`) | screenshot / pytest | ___ | ___ | query berparameter | ___ |
| Least privilege | SHOW GRANTS | ___ | ___ | tanpa DROP/ALTER | ___ |
| Hash kata sandi | cuplikan tabel petugas | ___ | ___ | bcrypt | ___ |
| Kredensial | cek repo | `.env` di .gitignore | ___ | ___ | ___ |
| TLS ke MySQL | ___ | (isi apa adanya) | ___ | ___ | ___ |
| Backup & uji restore | mysqldump + restore | ___ | ___ | ___ | ___ |
| Audit | isi `log_audit` | ___ | ___ | ___ | ___ |
Catatan UU PDP No. 27/2022: data kesehatan pasien termasuk data pribadi yang bersifat spesifik. Tabel `pasien` sengaja tidak menyimpan NIK (minimasi data).

## 4. Evaluasi interoperabilitas (Anggota 3)
JSON konsisten • format error seragam • utf8mb4 • tanggal ISO 8601 • versi `/api/v1` • OpenAPI • ekspor CSV/JSON • portabilitas SQL. Tempel contoh respons semua endpoint.

## 5. Evaluasi performa (Anggota 4) — angka HARUS hasil ukur sendiri
| Skenario | Sebelum | Perbaikan | Sesudah |
|---|---|---|---|
| GET /laporan/jumlah-kunjungan (n1 vs JOIN) | ___ ms | JOIN | ___ ms |
| Query tgl_kunjungan (EXPLAIN type, rows) | ALL, ___ | indeks idx_kunj_tgl | range, ___ |
| 50 pengguna bersamaan | ___ ms; ___ % error | pool + JOIN | ___ ms; ___ % error |

## 6. Rekomendasi & refleksi kelompok
