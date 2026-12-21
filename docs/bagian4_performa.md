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
