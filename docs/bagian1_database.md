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
