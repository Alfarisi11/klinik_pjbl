# Refleksi Individu - Anggota 3

&#91;Nama\] · \[NIM\] · Kelompok 2 · Basis Data Relasional

## Peran saya

Dalam proyek aplikasi Klinik/Puskesmas, saya memegang bagian keamanan dan interoperabilitas: memeriksa celah, memperbaiki, menguji ulang, serta menyediakan ekspor dan impor data. Sebagian besar kode dan dokumen awal disusun dengan bantuan asisten AI. Bagian saya adalah memasang, menjalankan pengujian di laptop, dan memahami hasilnya.

## Yang saya pelajari

Query berparameter membuat percobaan injeksi `' OR '1'='1` gagal, tetapi itu belum berarti aplikasi aman. Input yang tidak wajar masih bisa membuat server error 500, dan sebagian data masih dapat dibaca tanpa login. Saya juga belajar bahwa backup baru bisa dipercaya setelah dicoba dipulihkan.

## Kendala dan cara mengatasinya

Kata sandi database sempat ikut ter-commit ke Git. Menghapusnya dari berkas tidak cukup karena masih tersimpan di riwayat, sehingga kata sandinya harus diganti.

&#91;Tambahkan satu kendala yang benar-benar Anda alami saat memasang atau menguji.\]

## Amanah dan shidiq

Data pasien adalah titipan, jadi membatasi siapa yang bisa mengaksesnya adalah bentuk amanah. Shidiq bagi saya berarti menulis apa adanya: endpoint CRUD lama belum memakai login, HTTP belum HTTPS, dan belum ada rate limiting.

## Perbaikan berikutnya

Saya ingin menambahkan autentikasi pada semua endpoint dan menjalankan aplikasi melalui HTTPS.
