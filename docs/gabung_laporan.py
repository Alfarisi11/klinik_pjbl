"""Gabungkan bagian-bagian laporan menjadi docs/LAPORAN_LENGKAP.md."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
bagian = ["bagian1_database.md", "bagian2_api.md", "bagian3_keamanan_interop.md", "bagian4_performa.md", "hasil_performa.md"]
isi = ["# Laporan Evaluasi Aplikasi Klinik/Puskesmas (Kelompok 2)"]
for n in bagian:
    if os.path.exists(n):
        isi.append(open(n, encoding="utf-8").read().strip())
    else:
        print("BELUM ADA:", n)
open("LAPORAN_LENGKAP.md", "w", encoding="utf-8").write("\n\n".join(isi) + "\n")
print("tertulis: docs/LAPORAN_LENGKAP.md")