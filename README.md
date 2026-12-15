# Klinik / Puskesmas — PjBL Basis Data Relasional (Flask + MySQL)
Fitur: CRUD pasien, dokter, obat, **transaksi pendaftaran kunjungan + resep obat** (nomor antrian otomatis, stok obat berkurang), riwayat pasien, laporan, login bcrypt. Semua endpoint `/api/v1`.

## Menjalankan
```bash
git clone <url-repo> && cd <folder-repo>
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # isi DB_PASSWORD (jangan di-commit)
mysql -u root -p < sql/01_schema.sql
mysql -u root -p < sql/02_seed.sql
mysql -u root -p < sql/03_user_grants.sql              # ganti GANTI_KATA_SANDI_KUAT dan samakan dengan .env
python sql/buat_petugas.py admin <kata_sandi>
python app.py                                          # http://127.0.0.1:5000
pytest -v                                              # uji fungsional, keamanan, interoperabilitas
```
Windows/XAMPP: bila `localhost` gagal, pakai `DB_HOST=127.0.0.1`.

## Evaluasi performa
```bash
python sql/seed_besar.py 200000                        # data besar (jalankan dengan DB_USER yang punya INSERT)
python bench/benchmark.py "/api/v1/laporan/jumlah-kunjungan?mode=n1" sebelum
python bench/benchmark.py "/api/v1/laporan/jumlah-kunjungan" sesudah
mysql -u root -p < sql/04_index_before_after.sql       # simpan EXPLAIN sebelum/sesudah
```
Dokumen: `docs/` (pembagian tugas, laporan, OpenAPI, kerangka slide, refleksi). Angka hasil uji harus diukur sendiri.
