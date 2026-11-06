# Catatan untuk penulis: naskah JDE Paper 1 (draf 19 Okt 2026, putaran 4)

Naskah ada di `6. paper/jde/main.tex` (PDF `main.pdf`, 48 halaman). Semua angka berasal dari hasil PAP v3 yang dibekukan. Tabel dan gambar dibuat oleh `1. dofiles/a3_4_analisis/87_paper_exhibits_v3.do`, peta oleh `89_map_footprints_v3.py`. Naskah WD lama tidak disentuh.

## Yang perlu Anda putuskan atau setujui

Menurut aturan proyek, kontribusi dan interpretasi tidak boleh diserahkan ke AI tanpa persetujuan penulis.

1. **Judul.** Kini "Do Earthquakes Ignite Communal Conflict? Evidence from Eleven Indonesian Earthquakes". Kata "Pre-Registered" dibuang karena deposit OSF baru dilakukan sesudah estimasi.
2. **Paragraf kontribusi** (`sections/01_introduction.tex`, paragraf "The paper contributes..."). Dua kontribusi:
   - batas atas respons konflik lokal terhadap guncangan yang menggabungkan kerusakan aset dan bantuan yang bisa diperebutkan;
   - penurunan 1,6 poin dari desain bertahap standar rapuh: di desain per episode ia menyusut separuh, tidak bisa dibedakan dari jejak plasebo, terkonsentrasi di episode yang sudah konvergen, dan tak terpisahkan dari pandemi (tetapi penurunan sebesar itu juga tidak bisa disingkirkan).

   Respons desa (kesiapsiagaan) hanya satu kalimat.
3. **Tafsir pembanding positif yang gagal.** Di pendahuluan, bagian 8, dan kesimpulan ditulis bahwa batasnya berlaku untuk *perkelahian yang dilaporkan*, karena kepekaan ukuran sensus terhadap konflik bermotif ekonomi tidak terbukti. Ini pilihan tafsir yang jujur, tetapi melemahkan daya jual.
4. **Diskusi butir ketiga.** Bukti biaya peluang dari perang saudara mungkin tidak berlaku untuk perkelahian kecil. Ini interpretasi, bukan hasil uji.
5. **Langkah lanjut di Conclusion** diganti: semula "pelajari ciri sengketa", kini "validasi ukuran konflik desa terhadap guncangan ekonomi yang diketahui menggerakkannya".
6. **Sasaran jurnal.** JDE masih dipertahankan di naskah. Editor putaran 2 menilai desk reject tipis di JDE; World Development lebih realistis.
7. **Tautan OSF.** Di `05_strategy.tex` masih "[link to be added]". Teksnya sudah menyebut bahwa deposit dilakukan sesudah estimasi, jadi urutan pembekuan bertumpu pada catatan kita sendiri (hash dan pemeriksaan checksum di kode).

## Koreksi sesudah review (19 Okt)

- **Klaim "earthquakes do not ignite conflict" ditarik.** Batas atas tanpa 2018–19 = 32% dari rata-rata awal subsampel itu, di atas ambang 25%. Lihat `quality_reports/PAP_v3_deviations.md`.
- **Spesifikasi di dalam kabupaten** semula −0,035, dan angka itu tidak sah karena bug. Kini estimasinya hanya Cianjur: +0,012.
- **Aturan "dua spesifikasi tidak sepakat" berlaku**, jadi tidak ada klaim arah.
- **Argumen "uji klaster terlalu sering menolak" dibuang.** Diganti dua bacaan: tren regional yang berbeda, atau uji klaster yang menolak berlebihan dengan sedikit episode. Kita tidak bisa membedakannya.

- **Bahasa tentang penurunan dilunakkan** sesuai PAP §4.5 dan §9: "halves and is no longer distinguishable from placebo footprints", bukan "disappears"; data tidak bisa menyingkirkan penurunan sebesar 1,6 poin.
- **Syarat H3 dinilai ulang memakai seri PDRB pertanian basis 2000** (yang disebut PAP): efek gempa tahun guncangan +0,073 dengan lead besar, jadi syarat kedua juga gagal. Seri basis 2010 kini disebut tambahan tak terencana. Dua penyimpangan baru (vi, vii) di lampiran dan di log.

## Putaran 4: perbaikan perombakan (eksploratif, dicatat sebagai penyimpangan viii dan ix)

- **Data berita ACLED, bulan 1–12 sesudah 5 gempa terbaru** (skrip 90/90b): peluang kerusuhan naik +0,32 poin dari 0,24 persen (p plasebo 0,046). Kenaikan itu hampir seluruhnya Ambon 2019 (sekitar 2 dari 66 desa); kategori kekerasan luas juga naik di Lombok; tiga episode lain nol. Secara absolut sekitar 3 dari 837 desa. Ini membatasi tafsir batas atas: kerusuhan singkat dan lokal pada bulan-bulan pertama tidak bisa disingkirkan.
- **Validasi ukuran PODES** (skrip 92): desa dengan kerusuhan ACLED melapor perkelahian 11,3 persen berbanding 2,9 persen. Insiden SNPK juga bergerak bersama laporan PODES di dalam kecamatan dari waktu ke waktu. Jadi ukuran sensus tidak buta konflik, meski pembanding positif gagal.
- **HonestDiD** (skrip 91): bila pelanggaran tren sesudah gempa sebesar pelanggaran sebelum gempa, batas atas non-pandemi naik dari 1,4 ke 2,4 poin (sekitar separuh basis). Hasil ini melemahkan klaim batas, dan dilaporkan.
- **Koreksi pengungkapan:** PAP §1.3 menyebut ACLED "too sparse", padahal log 77 menunjukkan kenaikan kerusuhan. Dikoreksi di lampiran (ix).
- **Keputusan Anda:** apakah kalimat eksploratif di abstrak dipertahankan. Abstrak kini 236 kata (batas WD dan JDE 250). Skor editor akhir: JDE 66, WD 76.
- **Highlights** (wajib di JDE): `6. paper/jde/highlights.txt`, lima butir di bawah 85 karakter; mohon disetujui.
- **Paket OSF:** `quality_reports/osf_PAP_v3/` kini juga berisi `PAP_v3_deviations_2026-10-19.md`, untuk diunggah bersama PAP.
- **Proofreading** sudah diterapkan. Verba kausal untuk kerusakan dan bantuan dilunakkan menjadi "were followed by", karena hasil H3 dibaca deskriptif.

## Yang sengaja tidak diklaim (sesuai aturan PAP)

- Penurunan konflik sebagai efek kausal.
- Kontras gempa vs guncangan pendapatan.
- Interpretasi "aset vs pendapatan". Di bagian kerangka hanya dipakai sebagai motivasi saluran.

## Sudah dikerjakan di putaran 3

- Peta jejak gempa (Gambar 2), gambar desain bertahap vs bertumpuk (Gambar 1), tabel konstruksi sampel (lampiran).
- Kolom k = −2 di tabel H3/H4; label "placebo-footprint" di tabel H1.

## Yang belum dikerjakan

- **Commit git** (menunggu izin). Tabel pra-tren per episode dan Aceh per episode sudah dibuat, dan rantai v3 sudah didaftarkan di `00_master_paper1.do` (master belum dijalankan penuh).
