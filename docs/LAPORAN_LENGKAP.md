# Laporan Evaluasi Aplikasi Klinik/Puskesmas (Kelompok 2)

# Bagian 1. Rancangan Basis Data dan Integrasi

Penanggung jawab: Anggota 1 (Muhamad Alfarisi). Kasus: Klinik / Puskesmas (Kelompok 2).

## 1.1 Gambaran umum

Basis data `klinik` dikelola dengan MySQL (mesin InnoDB, charset `utf8mb4`, collation `utf8mb4_unicode_ci`). Basis data ini melayani dua fungsi wajib kasus: pendaftaran kunjungan dan riwayat pasien. Skema dibuat dari ERD, lalu diterjemahkan ke berkas `sql/01_schema.sql`, dengan data awal pada `sql/02_seed.sql`.

## 1.2 ERD

![ERD basis data klinik](../img/erd_klinik.png)

Relasi yang digunakan:

- Satu **pasien** dapat memiliki banyak **kunjungan** (1 : N, kunci asing `kunjungan.id_pasien`).
- Satu **dokter** menangani banyak **kunjungan** (1 : N, kunci asing `kunjungan.id_dokter`).
- Satu **kunjungan** dapat memiliki banyak baris **resep** (1 : N, kunci asing `resep.id_kunjungan`).
- Satu **obat** dapat muncul di banyak **resep** (1 : N, kunci asing `resep.id_obat`). Dengan demikian tabel `resep` menjadi tabel penghubung antara kunjungan dan obat (N : M).
- Tabel **petugas** (akun login dengan kata sandi ter-hash) dan **log_audit** (jejak perubahan penting) berdiri sendiri dan tidak memiliki kunci asing.

## 1.3 Ringkasan tabel

| Tabel | Fungsi | Kunci dan batasan penting |
|---|---|---|
| `pasien` | Data identitas pasien | `no_rm` UNIQUE; tidak menyimpan NIK |
| `dokter` | Dokter dan spesialisasinya | `aktif` menandai dokter yang melayani |
| `obat` | Persediaan obat | `CHECK (stok >= 0)` |
| `kunjungan` | Pendaftaran kunjungan | FK ke `pasien` dan `dokter`; UNIQUE `(id_dokter, tgl_kunjungan, no_antrian)` mencegah nomor antrian ganda |
| `resep` | Obat yang diresepkan pada satu kunjungan | FK ke `kunjungan` dan `obat`; `CHECK (jumlah > 0)` |
| `petugas` | Akun petugas | `username` UNIQUE; `password_hash` (bcrypt) |
| `log_audit` | Jejak aksi penting | `waktu`, `aksi`, `detail` |

Bukti tabel di basis data:

![Daftar tabel](../img/show%20tables.png)

Struktur tiap tabel (perintah `DESCRIBE`):

| | |
|---|---|
| ![pasien](../img/desc%20pasien.png) | ![dokter](../img/desc%20dokter.png) |
| ![obat](../img/desc%20obat.png) | ![kunjungan](../img/desc%20kunjungan.png) |
| ![resep](../img/desc%20resep.png) | ![petugas](../img/desc%20petugas.png) |
| ![log_audit](../img/desc%20log%20audit.png) | |

## 1.4 Keputusan rancangan dan alasannya

1. **InnoDB** dipilih karena mendukung transaksi dan kunci asing. Proses pendaftaran kunjungan mengubah beberapa tabel sekaligus (kunjungan, stok obat, resep) sehingga harus atomik.
2. **Nomor antrian disimpan di tabel `kunjungan`** dan dijaga oleh batasan UNIQUE per dokter per hari. Basis data sendiri menolak nomor ganda, tidak hanya aplikasi.
3. **Batasan `CHECK`** pada stok dan jumlah obat menjadi lapis pengaman kedua setelah validasi di API.
4. **`resep` dipisah dari `kunjungan`** karena satu kunjungan bisa membawa banyak obat, dan satu obat dipakai banyak kunjungan.
5. **Tanpa NIK.** Tabel `pasien` hanya menyimpan data yang dibutuhkan (minimasi data), sejalan dengan UU Pelindungan Data Pribadi No. 27 Tahun 2022. Data kesehatan termasuk data pribadi yang sensitif.
6. **`utf8mb4`** agar nama dan karakter khusus (misalnya tanda diakritik) tersimpan dan tampil benar.

## 1.5 Integrasi aplikasi dengan MySQL

**User khusus aplikasi dan hak akses minimal (least privilege).** Aplikasi tidak memakai `root`. Dibuat user `app_web` yang hanya boleh `SELECT`, `INSERT`, `UPDATE`, dan `DELETE` pada basis data `klinik` (`sql/03_user_grants.sql`):

```sql
CREATE USER 'app_web'@'localhost' IDENTIFIED BY '<kata sandi kuat>';
GRANT SELECT, INSERT, UPDATE, DELETE ON klinik.* TO 'app_web'@'localhost';
```

Hasil `SHOW GRANTS FOR 'app_web'@'localhost'`:

![SHOW GRANTS](../img/grants.png)

Tidak ada hak `DROP`, `ALTER`, `CREATE`, maupun `GRANT OPTION`. Bila kredensial `app_web` bocor, kerusakan dibatasi pada isi tabel di satu basis data, bukan strukturnya.

**Konfigurasi lewat `.env`.** Alamat server, port, nama user, kata sandi, dan nama basis data dibaca dari berkas `.env` melalui `python-dotenv`. Berkas `.env` masuk `.gitignore` sehingga tidak disimpan di repositori. Kode hanya memuat nama variabel, tidak memuat kata sandi. Contoh isi tersedia pada `.env.example`.

**Connection pool.** Koneksi dikelola oleh `MySQLConnectionPool` (`db.py`) berukuran 10 (dapat diatur lewat `DB_POOL_SIZE`). Koneksi dipakai ulang sehingga tidak dibuka baru pada setiap permintaan. Ketika semua koneksi sedang dipakai, permintaan menunggu koneksi kosong sampai 10 detik, tidak langsung gagal. Pembuatan pool dilindungi kunci (`threading.Lock`) agar permintaan serentak pertama tidak membuat pool ganda.

**Kueri berparameter dan transaksi.** Seluruh kueri memakai placeholder `%s` (bukan penggabungan string). Fungsi `transaction()` melakukan `commit` bila berhasil dan `rollback` bila terjadi galat.

**Bukti integrasi berjalan.** Seluruh uji otomatis (`pytest -v`) yang menyentuh basis data lolos:

[Tempel tangkapan layar `pytest -v` di sini]

## 1.6 Temuan selama integrasi

Pencatatan apa adanya dari proses pengerjaan:

- **Hak akses sisa.** Setelah basis data lama (`perpus`) dihapus, hak `app_web` atas `perpus.*` masih tersimpan di MySQL karena `DROP DATABASE` tidak mencabut hak. Hak itu dicabut dengan `REVOKE` sehingga `SHOW GRANTS` hanya memuat `klinik.*`.
- **Pool habis dan pool ganda.** Pada uji beban awal, pool lama berukuran 5 langsung menolak permintaan ketika penuh, dan permintaan serentak pertama dapat membuat beberapa pool sekaligus sampai MySQL menolak koneksi baru (`Too many connections`). Diperbaiki dengan menunggu koneksi kosong dan kunci pada pembuatan pool.
- **Kredensial tidak cocok.** Beberapa kali uji gagal dengan `Access denied` karena kata sandi di `.env` tidak sama dengan kata sandi user di MySQL. Variabel lingkungan sistem dengan nama yang sama juga dapat mengalahkan isi `.env`.
- **Berkas `.env` sempat ikut terkirim ke GitHub** pada push pertama karena `.gitignore` belum ada. Berkas itu dikeluarkan dari Git, dan kata sandi basis data diganti.

## 1.7 Keterbatasan dan rekomendasi

- Koneksi antara aplikasi dan MySQL belum dienkripsi dengan TLS. Rekomendasi: aktifkan TLS bila server basis data berada di mesin yang berbeda.
- Cadangan (`mysqldump`) dan uji pemulihan (restore) belum dilakukan oleh bagian ini; pengujiannya dicatat pada bagian evaluasi keamanan.
- Kata sandi `app_web` perlu diganti secara berkala dan disimpan hanya di `.env` atau pengelola rahasia.

# Bagian 2. Fungsionalitas API dan Transaksi

Penanggung jawab: Anggota 2 ([nama]). API dibangun dengan Python Flask dan MySQL. Seluruh endpoint berada di bawah awalan `/api/v1` dan membalas JSON.

## 2.1 Daftar endpoint (18 endpoint)

| Metode | Alamat | Fungsi | Kode status |
|---|---|---|---|
| GET | `/pasien` | Daftar pasien (`q`, `page`, `per_page`) | 200 |
| GET | `/pasien/{id}` | Detail pasien | 200, 404 |
| POST | `/pasien` | Tambah pasien | 201, 400, 409 |
| PUT | `/pasien/{id}` | Ubah pasien | 200, 400, 404 |
| DELETE | `/pasien/{id}` | Hapus pasien | 204, 404, 409 |
| GET | `/pasien/{id}/riwayat` | Riwayat kunjungan pasien | 200, 404 |
| GET | `/dokter` | Daftar dokter | 200 |
| POST | `/dokter` | Tambah dokter | 201, 400 |
| GET | `/obat` | Daftar obat | 200 |
| GET | `/obat/{id}` | Detail obat (stok terkini) | 200, 404 |
| POST | `/obat` | Tambah obat | 201, 400 |
| POST | `/kunjungan` | Daftar kunjungan beserta resep (**transaksi**) | 201, 400, 404, 409 |
| POST | `/kunjungan/{id}/selesai` | Selesaikan kunjungan dan isi diagnosa (**transaksi**) | 200, 404, 409 |
| GET | `/kunjungan` | Daftar kunjungan | 200 |
| GET | `/kunjungan/{id}` | Detail kunjungan beserta resep | 200, 404 |
| GET | `/antrian` | Antrian per hari (`tanggal`, bawaan hari ini) | 200, 400 |
| GET | `/laporan/jumlah-kunjungan` | Jumlah kunjungan per pasien | 200 |
| POST | `/auth/login` | Login petugas (bcrypt) | 200, 401 |

CRUD lengkap (create, read, update, delete) tersedia untuk **pasien**, sehingga syarat minimal 5 endpoint CRUD terpenuhi, ditambah endpoint untuk dokter, obat, kunjungan, dan laporan.

## 2.2 Kode status dan format galat

| Kode | Arti | Contoh di aplikasi |
|---|---|---|
| 200 OK | Berhasil | GET, PUT, selesaikan kunjungan |
| 201 Created | Data baru dibuat | POST pasien, POST kunjungan |
| 204 No Content | Berhasil tanpa isi | DELETE pasien |
| 400 Bad Request | Input salah | Nama kosong, tanggal bukan `YYYY-MM-DD`, jumlah obat 0 |
| 401 Unauthorized | Login gagal | Username atau kata sandi salah |
| 404 Not Found | Data tidak ada | Pasien atau obat tidak ditemukan |
| 405 | Metode tidak diizinkan | DELETE pada `/dokter` |
| 409 Conflict | Bentrok dengan kondisi data | No. RM ganda, stok obat kurang, pasien masih punya kunjungan, kunjungan sudah selesai |
| 500 | Galat server | Detail internal tidak dibocorkan ke klien |

Semua galat memakai bentuk yang sama sehingga klien dapat membacanya tanpa menebak:

```json
{ "error": { "code": "STOK_OBAT_HABIS", "message": "Stok obat tidak mencukupi" } }
```

## 2.3 Proses transaksi: pendaftaran kunjungan

`POST /api/v1/kunjungan` mengubah beberapa tabel sekaligus, sehingga dijalankan dalam **satu transaksi** (`db.transaction()`: `commit` bila berhasil, `rollback` bila ada galat):

1. Memeriksa pasien ada, dan dokter ada serta aktif (baris dokter dikunci dengan `FOR UPDATE`).
2. Menentukan nomor antrian berikutnya untuk dokter itu pada hari itu.
3. Mencatat baris `kunjungan`.
4. Untuk tiap obat pada resep: `UPDATE obat SET stok = stok - jumlah WHERE id = ... AND stok >= jumlah`, lalu mencatat baris `resep`. Bila tidak ada baris yang berubah, stok kurang.
5. Mencatat `log_audit`, lalu `commit`.

Bila stok salah satu obat tidak cukup, API membalas **409 `STOK_OBAT_HABIS`** dan **seluruh langkah dibatalkan**, termasuk pengurangan stok obat yang sudah diproses sebelumnya. Pemeriksaan dan pengurangan stok dilakukan dalam satu perintah `UPDATE`, sehingga dua pendaftaran serentak tidak membuat stok menjadi negatif. Penguncian baris dokter mencegah nomor antrian ganda; basis data menambah pengaman lewat batasan `UNIQUE (id_dokter, tgl_kunjungan, no_antrian)`.

Transaksi kedua: `POST /kunjungan/{id}/selesai` mengunci baris kunjungan (`FOR UPDATE`) agar tidak diselesaikan dua kali.

## 2.4 Bukti pengujian

**Pengujian di Postman** (koleksi `klinik.postman_collection.json`, 26 request, tiap request punya pemeriksaan otomatis):

[Tempel tangkapan layar hasil Collection Runner: semua pemeriksaan PASS]

Bukti transaksi dari urutan request 3.1 sampai 3.6:

| Langkah | Hasil yang diharapkan |
|---|---|
| 3.2 Daftar kunjungan dengan resep obat A × 2 | 201 dan nomor antrian |
| 3.3 Stok obat A | turun dari 5 menjadi 3 |
| 3.4 Daftar kunjungan dengan obat A × 1 dan obat B × 5 (stok B hanya 1) | 409 `STOK_OBAT_HABIS` |
| 3.5 Stok obat A | tetap 3 (pengurangan ikut dibatalkan) |
| 3.6 Jumlah kunjungan | hanya bertambah 1 (yang sukses) |

[Tempel tangkapan layar request 3.2, 3.4, dan 3.5 beserta kode status]

**Pengujian otomatis** (`pytest -v`):

[Tempel tangkapan layar `pytest -v`]

## 2.5 Temuan dan keterbatasan

- Endpoint data belum dikunci autentikasi. Login petugas (`/auth/login`) baru memverifikasi kata sandi ter-hash bcrypt dan belum menerbitkan token sesi. Rekomendasi: tambahkan token (misalnya JWT) dan wajibkan pada semua endpoint selain login.
- Server dijalankan dengan server pengembangan Flask. Untuk produksi disarankan server WSGI seperti Gunicorn atau Waitress.
- Pembatasan laju permintaan (rate limiting) belum ada.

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

# Bagian 4: Evaluasi Performa (Anggota 4)

## 4.1 Metode

- Data uji: `python sql/seed_besar.py 200000` (200.000 kunjungan dan 2.000 pasien tambahan).
- Alat: `python bench/benchmark.py`. Hasilnya ada di bagian "Hasil ukur performa".
- Indeks: kueri rentang `tgl_kunjungan` (Januari 2026) dijalankan tanpa dan dengan `idx_kunj_tgl`; dicatat `type`, `key`, `rows` dari `EXPLAIN` dan median 20 kali eksekusi.
- Laporan jumlah kunjungan: mode `n1` (1 + N kueri) dibandingkan `join` (satu kueri), 100 pasien per halaman.
- Beban: 1 pengguna (50 request) dan 50 pengguna bersamaan (500 request); dicatat rata-rata, p95, dan persentase galat.

## 4.2 Analisis

Isi setelah hasil ukur tersedia:

- Indeks: `type` berubah dari [...] menjadi [...], median dari [...] ms menjadi [...] ms.
- N+1 lawan JOIN (1 pengguna): rata-rata dari [...] ms menjadi [...] ms.
- 50 pengguna: p95 dari [...] ms menjadi [...] ms, galat [...]%.

## 4.3 Keterbatasan

- Server pengembangan Flask; aplikasi, database, dan pengirim beban berjalan di satu laptop.
- Data uji buatan, sehingga sebarannya tidak sama dengan klinik sungguhan.
- Indeks tanggal tidak memengaruhi kueri laporan jumlah kunjungan, yang mencari berdasarkan `id_pasien`; kedua perbaikan dinilai terpisah.
- Hasil berlaku untuk laptop dan kondisi saat diukur.
