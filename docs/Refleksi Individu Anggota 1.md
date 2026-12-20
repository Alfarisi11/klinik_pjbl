# Refleksi Individu

Nama: Muhamad Alfarisi | NIM: \[isi NIM\] | Kelompok 2 (Klinik/Puskesmas) | Peran: Anggota 1, Database dan Integrasi

## 1. Bagian yang saya kerjakan

Saya bertanggung jawab pada lapisan basis data: merancang skema `klinik` (7 tabel dengan 4 foreign key) dan ERD-nya, membuat user MySQL khusus aplikasi dengan hak minimal beserta bukti `SHOW GRANTS`, serta menghubungkan aplikasi ke MySQL lewat berkas `.env` dan connection pool. Hasilnya saya simpan di repositori Git berupa berkas `.sql`, `db.py`, ERD, dan tangkapan layar bukti, lalu saya tulis di bagian 1 laporan dan slide 1-2.

## 2. Pelajaran teknis terpenting

- **Rancangan dijaga oleh basis data, bukan hanya oleh aplikasi.** Foreign key, batasan UNIQUE pada nomor antrian, dan `CHECK` pada stok membuat data tetap benar walaupun ada kesalahan di kode.
- **Hak akses perlu dicek, bukan diasumsikan.** Setelah basis data lama dihapus, hak `app_web` atas basis data itu ternyata masih tersimpan. Saya baru tahu setelah membaca `SHOW GRANTS`, lalu mencabutnya dengan `REVOKE`.
- **Connection pool perlu dirancang untuk beban serentak.** Pool kecil yang langsung menolak saat penuh, dan pembuatan pool yang tidak dikunci, membuat uji beban gagal. Perbaikannya: menunggu koneksi kosong dan mengunci pembuatan pool.
- **Pesan galat adalah petunjuk.** Beberapa kali `Access denied` berasal dari kata sandi di `.env` yang tidak sama dengan di MySQL, dan dari variabel lingkungan yang menimpa `.env`. Membaca pesan aslinya di terminal lebih cepat daripada menebak.

## 3. Kesulitan dan cara mengatasinya

Kesulitan terbesar adalah menyamakan konfigurasi di tiap komputer: port MySQL, nama user, dan kata sandi. Saya mengatasinya dengan menguji koneksi langsung lewat klien `mysql` lebih dulu, baru menjalankan aplikasi, sehingga sumber masalah terlihat jelas.

## 4. Nilai amanah dan shidiq

Menjaga data adalah amanah. Pada push pertama, berkas `.env` yang berisi kata sandi ikut terkirim ke repositori publik karena `.gitignore` belum ada. Saya mengakuinya, mengeluarkan berkas itu dari Git, dan mengganti kata sandi basis data, bukan membiarkannya. Sejak itu saya memeriksa `git status` sebelum setiap commit.

Prinsip shidiq saya terapkan dengan mencatat temuan apa adanya di laporan, termasuk hal yang belum selesai: koneksi ke MySQL belum memakai TLS, dan uji cadangan serta pemulihan belum dikerjakan. Angka hasil uji dari komputer saya sendiri yang dipakai sebagai bukti, tidak dikarang atau disalin dari tempat lain.
