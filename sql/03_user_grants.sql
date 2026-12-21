-- User aplikasi: least privilege (tanpa DROP, ALTER, GRANT OPTION)
-- Ganti GANTI_KATA_SANDI_KUAT, JANGAN commit kata sandi asli.
CREATE USER IF NOT EXISTS 'app_web'@'localhost' IDENTIFIED BY 'GANTI_KATA_SANDI_KUAT';
GRANT SELECT, INSERT, UPDATE, DELETE ON klinik.* TO 'app_web'@'localhost';
FLUSH PRIVILEGES;
-- Bukti untuk laporan:
SHOW GRANTS FOR 'app_web'@'localhost';