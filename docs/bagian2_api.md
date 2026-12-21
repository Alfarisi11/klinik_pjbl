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
