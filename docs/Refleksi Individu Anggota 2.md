# Refleksi Individu

Nama: \[isi nama\] | NIM: \[isi NIM\] | Kelompok 2 (Klinik/Puskesmas) | Peran: Anggota 2, API dan Transaksi

## 1. Bagian yang saya kerjakan

Saya menguji API klinik (18 endpoint di `/api/v1`) dan membuktikan bahwa proses transaksi pendaftaran kunjungan berjalan benar. Hasilnya berupa skrip uji `uji_api.py` (26 langkah dengan keluaran PASS/FAIL), uji otomatis `pytest`, tangkapan layar sebagai bukti, bagian 2 laporan, serta slide 3-4 untuk presentasi.

## 2. Pelajaran teknis terpenting

- **Transaksi membuat beberapa perubahan menjadi satu kesatuan.** Pendaftaran kunjungan mengubah nomor antrian, tabel kunjungan, stok obat, dan resep. Ketika stok obat kedua tidak cukup, API membalas 409 `STOK_OBAT_HABIS` dan semuanya dibatalkan. Buktinya terlihat di hasil uji: stok obat pertama tetap 3 dan jumlah kunjungan hanya bertambah satu.
- **Memeriksa dan mengurangi stok dalam satu perintah lebih aman.** Perintah `UPDATE obat SET stok = stok - jumlah WHERE id = ... AND stok >= jumlah` mencegah stok menjadi negatif ketika dua pendaftaran terjadi bersamaan.
- **Kode status HTTP menyampaikan makna.** 201 untuk data baru, 204 untuk hapus, 400 untuk input salah, 404 untuk data tidak ada, dan 409 untuk bentrok dengan kondisi data (nomor RM ganda, stok kurang, pasien yang masih punya riwayat kunjungan tidak bisa dihapus). Format galat yang seragam memudahkan klien membaca kesalahan.
- **Foreign key melindungi data dari penghapusan yang merusak riwayat.** Menghapus pasien yang sudah punya kunjungan ditolak dengan 409.

## 3. Kesulitan dan cara mengatasinya

Impor koleksi Postman gagal di komputer saya: semua uji berhenti dengan pesan “Empty request URL” dan tidak ada request yang berjalan. Daripada terus mencoba, saya membuat skrip Python dengan paket `requests` yang menjalankan urutan 26 langkah yang sama dan mencetak hasilnya, lalu melengkapi bukti dengan contoh request manual di Postman. Dari situ saya belajar bahwa bukti pengujian harus bisa diulang oleh siapa pun, sehingga alat yang dipilih perlu yang bisa dijalankan sendiri dengan hasil yang sama.

## 4. Nilai amanah dan shidiq

Amanah berarti data pengguna tidak boleh rusak karena proses yang berhenti setengah jalan; karena itu transaksi dan rollback saya uji, bukan hanya dianggap benar. Shidiq saya terapkan dengan menampilkan hasil uji apa adanya dari komputer saya sendiri dan mencatat keterbatasan di laporan: endpoint belum dikunci autentikasi karena login baru memeriksa kata sandi dan belum menerbitkan token, server masih server pengembangan Flask, dan belum ada pembatasan laju permintaan. Data uji yang saya tambahkan juga saya bersihkan setelah tangkapan layar diambil.
