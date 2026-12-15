USE klinik;
INSERT INTO pasien (no_rm, nama, tgl_lahir, jenis_kelamin, no_hp, alamat) VALUES
 ('RM-0001','arata naoko','1998-03-12','P','081200000001','Bandung'),
 ('RM-0002','Jendral Fuad','1985-11-02','L','081200000002','Ngawi'),
 ('RM-0003','Mayor Anton','2001-07-25','L','081200000003','Bekasi');
INSERT INTO dokter (nama, spesialis) VALUES
 ('dr. wowo','Umum'),
 ('dr. wiwi','Anak');
INSERT INTO obat (nama, satuan, stok, harga) VALUES
 ('Paracetamol 500 mg','tablet',200,500),
 ('Amoxicillin 500 mg','kapsul',100,1500),
 ('Vitamin C 50 mg','tablet',150,300),
 ('Sirup Batuk','botol',30,12000);
-- petugas dibuat lewat: python sql/buat_petugas.py admin <kata_sandi>  (hash bcrypt)
