USE klinik;
-- LANGKAH 1 (SEBELUM): simpan hasil EXPLAIN ke laporan
EXPLAIN SELECT id, id_pasien, tgl_kunjungan FROM kunjungan
WHERE tgl_kunjungan BETWEEN '2026-01-01' AND '2026-01-31';
-- EXPLAIN ANALYZE SELECT ... (MySQL 8.0.18+) untuk waktu aktual

-- LANGKAH 2: pasang indeks
-- (kolom id_pasien sudah otomatis terindeks oleh foreign key InnoDB)
CREATE INDEX idx_kunj_tgl ON kunjungan (tgl_kunjungan);

-- LANGKAH 3 (SESUDAH): ulangi EXPLAIN yang sama, bandingkan type, key, rows
EXPLAIN SELECT id, id_pasien, tgl_kunjungan FROM kunjungan
WHERE tgl_kunjungan BETWEEN '2026-01-01' AND '2026-01-31';

-- Slow query log
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 1;
