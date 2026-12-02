# Rencana q23: kontrol bersama μ dan efek tetap pulau × gelombang (D143)

**Tujuan:** menjalankan spesifikasi yang direkomendasikan Borusyak dan Hull (2023) untuk eksperimen alami (kontrol beberapa μ kandidat sekaligus) dengan tiga pilihan efek tetap (gelombang, pulau × gelombang, provinsi × gelombang) di empat populasi.

**Berkas:** baru `1. dofiles/q23_kontrol_mu_pulau.py` (mengeksekusi segmen q06 seperti q16, penggantian populasi seperti q15/q17). Keluaran `5. output/tables/q23_{KRB,SEMUA,PU025,PU040}/`, log `2. log/q23_kontrol_mu_pulau_{pop}.log`. Tidak ada berkas lama yang ditimpa.

**Langkah:**
1. Entri D143 di log deviasi (sebelum kode).
2. Tulis q23; uji smoke 20 tarikan per populasi ke scratchpad.
3. Run penuh 2.000 tarikan (P0 dan P5) per populasi, berurutan, di latar belakang.
4. Baca log; cek C1–C4; laporkan semua sel; catat entri D143 hasil.

**Verifikasi:** E1 di F1/F2 dan p RI identik dengan q06/q15/q17; KRB E4 F2 = q10 (−2,0626); KRB E1 di bawah P5 = q16.

**Risiko:** memori dan waktu untuk populasi semua desa (77.147 satuan; kernel sekitar 4× KRB); kernel hazardlib lambat; sel pulau × gelombang tunggal (Kalimantan di KRB).
