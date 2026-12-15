-- Kasus 2: Klinik / Puskesmas (pasien, dokter, obat, kunjungan, resep + petugas, log_audit)
CREATE DATABASE IF NOT EXISTS klinik
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE klinik;

CREATE TABLE pasien (
  id INT AUTO_INCREMENT PRIMARY KEY,
  no_rm VARCHAR(20) NOT NULL UNIQUE,           
  nama VARCHAR(100) NOT NULL,
  tgl_lahir DATE NOT NULL,
  jenis_kelamin ENUM('L','P') NOT NULL,
  no_hp VARCHAR(20),
  alamat VARCHAR(200),
  dibuat_pada DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;                               

CREATE TABLE dokter (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nama VARCHAR(100) NOT NULL,
  spesialis VARCHAR(80) NOT NULL,
  aktif TINYINT(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB;

CREATE TABLE obat (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nama VARCHAR(100) NOT NULL,
  satuan VARCHAR(20) NOT NULL,
  stok INT NOT NULL DEFAULT 0,
  harga INT NOT NULL DEFAULT 0,
  CONSTRAINT chk_stok_obat CHECK (stok >= 0)
) ENGINE=InnoDB;

CREATE TABLE kunjungan (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_pasien INT NOT NULL,
  id_dokter INT NOT NULL,
  tgl_kunjungan DATE NOT NULL,
  no_antrian INT NOT NULL,
  keluhan VARCHAR(255) NOT NULL,
  diagnosa VARCHAR(255) NULL,
  status ENUM('MENUNGGU','SELESAI') NOT NULL DEFAULT 'MENUNGGU',
  CONSTRAINT fk_kunj_pasien FOREIGN KEY (id_pasien) REFERENCES pasien(id),
  CONSTRAINT fk_kunj_dokter FOREIGN KEY (id_dokter) REFERENCES dokter(id),
  CONSTRAINT uq_antrian UNIQUE (id_dokter, tgl_kunjungan, no_antrian)
) ENGINE=InnoDB;

CREATE TABLE resep (
  id INT AUTO_INCREMENT PRIMARY KEY,
  id_kunjungan INT NOT NULL,
  id_obat INT NOT NULL,
  jumlah INT NOT NULL,
  CONSTRAINT fk_resep_kunj FOREIGN KEY (id_kunjungan) REFERENCES kunjungan(id),
  CONSTRAINT fk_resep_obat FOREIGN KEY (id_obat) REFERENCES obat(id),
  CONSTRAINT chk_jumlah CHECK (jumlah > 0)
) ENGINE=InnoDB;

CREATE TABLE petugas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE log_audit (
  id INT AUTO_INCREMENT PRIMARY KEY,
  waktu DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  aksi VARCHAR(50) NOT NULL,
  detail VARCHAR(255)
) ENGINE=InnoDB;
