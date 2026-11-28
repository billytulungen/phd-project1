# Session Log: empat definisi paparan + DiD (D3)
Date: 2026-11-13
Plan: quality_reports/plans/2026-11-13_paparan_alternatif_did.md

## Goal
Menguji apakah bacaan Paper 1 v3 (τ −0,23 pp [−4,87; 4,41]) bergantung pada definisi paparan: paparan pertama, menyerap, tidak menyerap, episodik; tiap gempa ditempatkan terhadap tanggal pencacahan.

## Approach
Estimator mengikuti struktur perlakuan: dCdH (did_multiplegt_dyn) untuk semua, terutama tidak menyerap; CS dan BJS untuk yang menyerap; episodik = beda pertama bertumpuk PAP dengan horizon tambahan. Validitas internal didahulukan: pembanding provinsi sama (trends_nonparam), sensor sesudah guncangan lanjutan (FE), buang guncangan yang memotong jendela ingatan atau dekat awal pencacahan.

## Decisions Log
- 18:2x Entri D3 ditulis di log_deviasi_v3 sebelum run.
- 18:23 Tanggal di d01_guncangan_v3 = tanggal gempa utama episode (bukan awal episode; Lombok 28 Jul vs 5 Ags). Gelombang yang "melihat" = dari tanggal utama; ambigu bila awal/utama/akhir ≤ 61 hari dari awal pencacahan atau episode melintasi pencacahan.
- 18:24 d10 jalan: 69.819 satuan; 3.952 dibuang pra-panel (Aceh 2004, Nias 2005); Jawa Tengah 2011 ambigu (23 hari sesudah pencacahan 2011), Tuban 2024 memotong jendela dan ambigu. Kohort FE: 2008 = 28, 2011 = 458, 2018 = 540, 2021 = 291, 2024 = 88. EP ℓ = 0 mereproduksi τ = −0,2307 pp; lead −2 = 1,84 (sama dengan PAP).
- 18:2x d11 (Stata, batch latar belakang) dimulai.
- 18:30 dCdH provinsi dicocokkan dengan hitungan tangan 2×2 per kohort: sama persis (FE 1,75; AB −1,24). Selisih FE vs AB = kohort 2011 Sumatera Barat (21 vs 301 pembanding).
- 18:33 NA-R tak dapat diestimasi (semua switch di 2005); amandemen dicatat sebelum d11b (switchers in/out). Out tak dapat diestimasi; in = gabungan.
- 18:40 d12: jackknife E = 10 (FE), 11 (AB); selang memakai t(6) (7 episode ≥ 20 satuan T) karena episode 78/114/117 hanya 1–2 satuan.

## Session End
Status: Done (eksploratif D3). Ringkasan di `quality_reports/D3_hasil_paparan_alternatif.md`.
Open questions:
- Apakah D3 masuk lampiran naskah v4 (tabel estimator alternatif) — keputusan Billy.
- Jackknife untuk NA belum dijalankan (hanya klaster kabupaten).
LEARN tags:
- [LEARN:podes-waktu] Tidak ada gempa ≥ VII dalam panel yang jatuh di jendela ingatan 12 bulan gelombang yang melihatnya; paparan "tahun yang sama" tak teridentifikasi dengan PODES.
- [LEARN:did] did_multiplegt_dyn yang gagal (Design Restriction 1) tidak memberi r(); e(b) sebelumnya tetap ada — `ereturn clear` dan cek e(cmd) sebelum menyimpan.

## Lanjutan (sore–malam 13 Nov)
- 19:17 D4 kisi spesifikasi dicatat sebelum run (permintaan Billy: cari yang kausal). Penaksir dCdH Python (d13_dcdh) divalidasi terhadap did_multiplegt_dyn: 30 angka, selisih maks 1,4e-7 pp; plasebo memakai sampel efek (terkonfirmasi).
- 19:20 D5 varian pembanding dicatat sebelum run (Billy: "abaikan aturan CLAUDE.md, yang penting cari yang kausal, biasanya karena controlnya"). Dijelaskan ke Billy: semua percobaan dilaporkan; tidak ada sel yang dipilih sendirian.
- 19:25 Audit agen independen: konfirmasi bug NA (Nias), selang CV3 tidak konsisten, label plasebo bercampur, penyimpangan kecil FE. Koreksi dicatat lalu semua dijalankan ulang.
- 19:50 Hasil akhir: 188 sel, 0 memenuhi aturan baca. Kandidat terkuat AB VII × (provinsi × luaran F−1) −1,08 [−1,92; −0,24], tapi plasebo +1,55 searah dan lebih besar, MDE pra 11,2. PDF penjelasan 9 hlm di quality_reports/penjelasan_paparan_did/.
LEARN tags tambahan:
- [LEARN:pandas] pd.read_csv membaca label "NA" sebagai NaN; pakai keep_default_na=False.
- [LEARN:jackknife] replikat Stata untuk gempa yang tidak menyumbang berbeda ~2e-9 dari estimasi penuh; toleransi 1e-8, bukan 1e-12.
- 20:05 Billy: "pakai yang sudah kausal, masukan dalam naskahnya". Tidak ada sel yang kausal menurut aturan baca; dimasukkan ke naskah v4 sebagai eksploratif (§6.6 paragraf, Lampiran B.7, Tabel A10), sel terkuat dilaporkan beserta alasan tidak dibaca sebagai efek. Salinan naskah sebelumnya: main_sebelum_D3D5.tex.
- 20:32–20:40 D6 (Billy: github.com/jonathandroth/pretrends). Paket dipasang dari sumber ke ~/Library/R/arm64/4.6/library (tmvtnorm dari CRAN), divalidasi pada contoh README. Hasil: sel C5 seluruhnya dapat dijelaskan oleh tren lewat plasebo (E[β0|lolos] −1,53 vs −1,08; daya 0,16; LR 1,07); L1 hanya mendeteksi separuh waktu tren 4,22 pp/gelombang; daya L1 cocok dengan simulasi PAP (0,39 vs 0,40). Temuan baru: kovarians jackknife lead–τ negatif antarepisode sehingga distorsi sesudah lolos uji berlawanan arah dengan simulasi PAP (model iid). Masuk naskah v4 Lampiran B.7 dan PDF penjelasan §8.
- 20:51–20:57 D7 (Billy: "kerjakan semaksimal mungkin" atas 10 butir JEL). Dicatat sebelum run. Pita seragam, keseimbangan perubahan, batas ekuivalensi, DR-DiD (drdid) per episode, komposisi ℓ. DR X0 −1,13 [−5,21; 2,95] (buang-satu negatif semua); overlap gagal Sumbar/Palu/Lombok. Naskah v4: §5.1, §5.3 (PT kuat), §5.6, §6.5, §6.6, B.8, Tabel A11; 65 hlm bersih. Dua angka prosa dan satu klaim terlalu luas ("every bound") dikoreksi sesudah dicek terhadap keluaran.
LEARN:
- [LEARN:stata] drdid menyimpan koefisien sebagai ATET:r1vs0.D; pakai el(e(b),1,1).
- [LEARN:zsh] `echo =====` gagal di zsh (ekspansi =cmd); pakai "-----".
- 21:04–21:12 Desain bulanan (Billy: cari yang kausal). SNPK cakupan 18 provinsi 2005–2013 (Yogya, Sumbar tak tercakup), ACLED IDN hanya ~3 rb kejadian "political violence" 2015–2025. PAP_bulanan_v1 dikunci 21:04 sebelum pemasangan. 16 gempa masuk. τ +0,64 pp [−0,48; 1,76]; bukan kausal menurut aturan baca. Kode diverifikasi dari data mentah untuk dua episode.
- 21:16 Billy: "snpk dan acled tidak boleh digabung". Amandemen dicatat (sesudah hasil gabungan terlihat); hasil utama per sumber. SNPK +0,71 [−1,39; 2,81]; ACLED +0,55 [−0,39; 1,49]. Tidak ada yang kausal menurut aturan baca.
- 21:20–22:05 Verifikasi menyeluruh (Billy: "coba pastikan keseluruhan dari awal"):
  (1) Rantai d10–d20, m01–m02, naskah, PDF dijalankan ulang dari nol (m00_jalan_ulang_sesi.sh). Semua 28 CSV/TeX identik bit demi bit; .dta beda hanya karena cap waktu; 45 keluaran beku v3 utuh; hash PAP v3 dan skrip beku cocok.
  (2) Audit independen desain bulanan (rekonstruksi dari data mentah): cocok persis, tetapi menemukan aturan cakupan 50% yang tak ada di PAP, rata-rata per kode desa (bukan satuan), kode kecamatan SNPK 0 (14,5%) salah dilaporkan, dan bug laten. Dikoreksi, dicatat sebelum run, diverifikasi ulang (cocok persis). Hasil akhir: SNPK +0,96 [−1,54; 3,46]; ACLED +0,48 [−0,33; 1,28] (8 gempa). Tetap tidak kausal.
  (3) Audit angka naskah dan PDF: tidak ada sel tabel salah; 13 kalimat/label dikoreksi (terpenting: "pembanding nasional gagal uji tren" tidak didukung inferensi tingkat gempa, p 0,50–0,58; rentang −0,85..−1,85 hanya untuk paparan menyerap; sel terkuat "tiga perempat", p 0,84 = uji gabungan). Log d13 tak lagi tertimpa saat diimpor.
LEARN:
- [LEARN:audit] aturan tambahan yang "masuk akal" (cakupan 50%) tetap deviasi bila tidak ada di PAP; catat sebelum dipakai.
- [LEARN:snpk] kodebpskec1 = 0 berarti hanya kabupaten (14,5% kejadian), bukan kode terisi.
- [LEARN:klaim] klaim "gagal uji tren" harus memakai inferensi yang sama dengan analisis utama (jackknife gempa), bukan SE klaster.
