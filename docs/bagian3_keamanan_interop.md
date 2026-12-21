# Bagian 3: Keamanan dan Interoperabilitas (Anggota 3)

> Hasil di bawah berasal dari MariaDB sandbox (21 Desember 2026). Jalankan ulang di laptop sendiri (MySQL) sebelum dipakai di laporan, lalu tempel screenshot.

## 3.1 Temuan keamanan

| No | Butir | Sebelum | Risiko (penilaian) | Perbaikan | Uji ulang |
|---|---|---|---|---|---|
| 1 | SQL injection `' OR '1'='1` | Tidak tembus (cari: 0 baris, login: 401) | Tinggi bila kueri tidak berparameter | Sudah berparameter | Tetap tidak tembus |
| 2 | Input ekstrem (`no_hp` objek atau kepanjangan, sandi >72 byte, stok 10^12, page raksasa) | 500 GALAT_SERVER | Sedang | Validasi tipe, panjang, rentang | 400, 401, atau halaman kosong |
| 3 | Kata sandi database ter-commit di `sql/03_user_grants.sql` | Ada di repo dan riwayat Git | Tinggi | Diganti placeholder; **kata sandi wajib diganti** | Cek repo |
| 4 | Login gagal tidak tercatat | Hanya login sukses di `log_audit` | Sedang | Catat `LOGIN_GAGAL` dan `AKSES_DITOLAK` | Cek `log_audit` |
| 5 | Endpoint tanpa login | Data pasien terbaca siapa saja yang bisa mengakses server | Tinggi | **Sebagian**: ekspor/impor baru memakai Basic Auth. Endpoint lama masih terbuka | Ekspor/impor tanpa login: 401 |
| 6 | TLS aplikasi ke database | Sandbox: tidak terenkripsi | Sedang (tinggi bila beda mesin) | Opsi `DB_SSL_CA` di `db.py` | Sandbox: `TLS_AES_256_GCM_SHA384` |
| 7 | Backup dan restore | Belum pernah diuji | Tinggi | `sql/backup_restore.py` | Jumlah baris dan checksum 7 tabel sama |
| 8 | Header dan ukuran body | Tanpa header pengaman, body tidak dibatasi | Rendah | nosniff, DENY, no-store, maksimal 1 MB | Cek di DevTools |

Sudah ada sejak awal: user `app_web` hanya SELECT, INSERT, UPDATE, DELETE pada `klinik.*`; hash bcrypt (`$2b$12$`); `.env` di `.gitignore`.

Sisa keterbatasan: endpoint CRUD belum berautentikasi, belum ada rate limiting, HTTP belum HTTPS (Basic Auth hanya aman di localhost), server pengembangan Flask, berkas backup tidak dienkripsi.

UU PDP No. 27/2022: data kesehatan termasuk data pribadi spesifik (cek lagi ke naskah resmi). `pasien` tidak menyimpan NIK.

## 3.2 Interoperabilitas

- JSON `{"data": ...}` dan galat `{"error": {"code","message"}}`, `/api/v1`, tanggal ISO 8601, utf8mb4.
- `GET /api/v1/ekspor/{pasien|kunjungan}?format=json|csv` (login petugas).
- `POST /api/v1/impor/pasien` dari CSV, atomik.
- CSV ber-BOM UTF-8; nilai berawalan `= + - @` diberi tanda `'` agar tidak dijalankan sebagai rumus. Akibatnya nilai itu berubah di CSV; JSON tetap asli.
- Spesifikasi: `openapi.yaml`. Contoh respons: `contoh_respons.md`.
- Portabilitas SQL: sandbox memakai MariaDB; kecocokan di MySQL harus dikonfirmasi di laptop.

## 3.3 Langkah uji di laptop (Windows)

```bat
pip install -r requirements.txt
pytest -v
python sql\cek_tls.py
python sql\backup_restore.py
curl -u admin:KATA_SANDI "http://127.0.0.1:5000/api/v1/ekspor/pasien?format=csv" -o pasien.csv
```
- `pytest` diharapkan 21 passed. Tes memakai akun `admin` / `Rahasia#2026`.
- `backup_restore.py` butuh `mysqldump` dan `mysql` ada di PATH; database `klinik_restore` dihapus lalu dibuat ulang.
- TLS: MySQL 8 umumnya membuat sertifikat otomatis, jadi `Ssl_cipher` mungkin sudah terisi. Untuk verifikasi, isi `DB_SSL_CA` di `.env` dengan path `ca.pem` di folder data MySQL.

## 3.4 Poin slide 5 sampai 7

- Slide 5, temuan: injeksi tidak tembus; error 500; kata sandi ter-commit; endpoint terbuka.
- Slide 6, perbaikan dan uji ulang: tabel 3.1, bukti TLS dan restore.
- Slide 7, interoperabilitas: format seragam, ekspor/impor, OpenAPI.
