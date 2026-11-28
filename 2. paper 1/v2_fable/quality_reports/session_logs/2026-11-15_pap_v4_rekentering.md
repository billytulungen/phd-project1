# Session Log: PAP v4, resentering waktu, uji SNPK, pedoman PODES 2011
Date: 2026-11-15
Plan: PAP_v4.md (berfungsi sebagai rencana; Billy menyetujui empat langkah)

## Goal
Menjalankan empat langkah yang dipilih Billy: bekukan PAP v4, data konflik bertanggal, resentering Borusyak–Hull, pedoman PODES 2011.

## Approach
- Desain bulanan ternyata sudah dijalankan 13 Nov (PAP_bulanan_v1 + amandemen per sumber), jadi tidak diulang. Yang ditambahkan dari SNPK adalah uji pelaporan pada desain A1 (PAP v4 §5).
- Resentering memakai pergeseran WAKTU (lokasi dan ShakeMap teramati tetap), bukan pergeseran ruang dengan GMPE. Asumsinya lebih kuat (waktu gempa tak teramalkan), mesinnya sudah ada, dan biayanya sekitar satu menit, bukan 2–3 hari.

## Decisions Log
- 07:48 PAP v4 dibekukan (sha256 548f1983…). Kolom utama overlap ≥ 30, dipilih Claude atas delegasi.
- 07:50 d34 diagnostik: V_c 1,19, gerbang lolos. 07:52 d34 estimasi, identitas mereproduksi d24.
- 07:55 D18 dicatat sesudah d34 terlihat: tarikan punya lebih banyak satuan berpindah daripada yang teramati, jadi SD terlalu kecil. RI bersyarat dan keseimbangan acak dijalankan.
- 07:55 d35 run pertama memberi S = 0 palsu untuk 2018–2024 (cakupan akhir tidak dicek). Koreksi dicatat dulu, lalu dijalankan ulang. Gerbang gagal (E_s* 4).
- Agen pedoman: laporan diverifikasi sendiri (layout jorong→nagari dan definisi 2008/2011 cocok).

## Session End
Status: Done untuk keempat langkah. Naskah belum diperbarui.
Open questions:
- Apakah hasil PAP v4 (resentering, D18, d35 gagal gerbang, pedoman) dimasukkan ke naskah v4 (§5.5, §6.8, §6.11, lampiran)?
- Permintaan pedoman pengawas/pengolahan 2011 dan pedoman 2014 ke BPS.
LEARN tags:
- [LEARN:inferensi] RI dengan tarikan yang mengubah ukuran sampel perlakuan: cek SD terhadap jumlah satuan berpindah. Sebaran tanpa syarat bisa terlalu sempit, jadi pakai RI bersyarat atau statistik terstandar.
- [LEARN:data] Cakupan sumber bertanggal dicek di awal DAN akhir jendela. SNPK berakhir Des 2014, dan tanpa cek akhir muncul nol palsu.
- [LEARN:data] PODES 2011 nagari: keberadaan perkelahian massal nagari baru = OR atas jorong (Layout_Podes_2011.xls, Conditional 1).

## Lanjutan 09:00: "cek lagi penyebab endogeneity, lalu selesaikan"
- 09:01 D19 (diagnosis) dan D20 (penanganan) dicatat di log deviasi sebelum kode d36 ditulis. Aturan tafsir D20 (kurung A1 vs luaran tertunda + gerbang keseimbangan) dipatok sebelum run.
- 09:01 D19: plasebo hilang (−0,57) bila pembanding disamakan status F−2. Penurunan pra-guncangan = regresi dari level F−2 tinggi, terpusat di kohort 2021 (gempa 128, 129 Palu).
- 09:06 D20: ℓ=1 −0,85 [−2,69; 1,00], ℓ=0 +0,10. Keseimbangan 2005 gagal (p 0,035: kejahatan, penduduk, sekolah). Hanya kurung: ℓ=1 [−3,83; 1,00], ℓ=0 [−2,21; 1,67].
- Status: penyebab teridentifikasi; endogenitas tidak bisa dihapus dengan data ini, hanya dibatasi. Penyelesaian struktural = lebih banyak gempa efektif (desain global G0), bukan spesifikasi lain.
LEARN:
- [LEARN:desain] Plasebo positif + ketidakseimbangan dasar: samakan level luaran F−2 (bukan F−1) untuk membedakan regresi ke rata-rata dari tren; menyamakan F−1 membuat plasebo F−2→F−1 mekanis.
- 09:49 D21 ATT: overlap −1,09 (p 0,27 CV3); positif signifikan hanya Tp0 csdid semua sel, klaster kabupaten (dibawa Sumbar 2011).
- 10:02 D22 estimator gabungan + aturan berhenti dicatat; 10:05 hasil: plasebo lolos (+0,81, p 0,22), ℓ=1 −1,45 [−3,42; 0,51], ATT −0,63 → nol berbatas. Penanganan PODES selesai.
- 10:10 D23 dekomposisi tangga dicatat; 10:22 hasil (R1 ℓ=1 −1,98 p 0,035 memenuhi 4 syarat; R2 utama −1,45 p 0,14). Tabel T7 + A17 dari d39.
- 10:15–10:31 Naskah v4 ditulis ulang (cadangan main_sebelum_D22.tex): abstrak, intro (paragraf penanganan bias + hasil), §4 subbagian baru sec:handling (pers. rc, didx, aturan tafsir), tabel ancaman, hasil utama = T7 kolom 3, T6 = pembanding sederhana, remedies, limitations, kesimpulan, lampiran app:v4. Kompilasi 83 hlm, 0 galat/0 undefined/0 overfull. ai-sweep mekanis bersih (plumbing hanya di teks lampiran PAP lama); lapisan register tidak jalan (pohon privat).
- 11:00–11:45 Wasit internal (WD: revise first; JDE: retarget) → 8 ketidakcocokan teks diverifikasi dan diperbaiki (terpenting: "pemadanan menghapus penurunan" SALAH; pemadanan menghapus plasebo, bukan penurunan). D24 (d40) diagnostik nol kausal; D25 (d41 + d39 ulang): keseimbangan di sel kolom (2) gagal (p 0,035) → langkah kovariat terjustifikasi; RI tanpa syarat dicetak di T7. Agen literatur: rujukan nol kredibel terverifikasi (Abadie 2020, Hartman–Hidalgo 2018, Cengiz et al. 2019, Cheng–Hoekstra 2013 masuk bib). Subbagian baru sec:rulesout + Tabel A18. Naskah 86 hlm, kompilasi bersih.
- Tertunda (keputusan Billy): pangkas ke ~40 hlm teks utama untuk WD, sejarah PAP ke lampiran.

## Restrukturisasi naskah untuk WD (siang)
- [12:00] Billy: "tingkatkan kualitas paper yang sesuai to econ journal". Rencana di plans/2026-11-15_naskah_WD_restrukturisasi.md. Cadangan main_sebelum_WD.tex. Tanpa analisis baru.
- Kalsi et al. (2025) tidak ditemukan di OpenAlex -> tidak dikutip. Petrova & Rosvold (2023, WD 106372) terverifikasi -> boleh dikutip untuk kanal respons negara.
- [13:43] D26: gambar tangga (fig_F7_tangga_v4.pdf) dari d39, tanpa estimasi baru; angka = T7.
- [~14:30] Naskah dirakit ulang (skrip perakit di scratchpad, dari main_sebelum_WD.tex + fragmen baru): teks utama 11.700 kata / 33 hlm (dari 19.900 / 50). Desain utama D22 di depan; PAP v3 di §5.5/§6.5; lampiran B (rincian desain terdaftar), C (ancaman, perbandingan sederhana T6, remedi). Audit angka otomatis: semua angka teks utama ada di naskah lama/tabel. Koreksi isi: pembanding Chile 30% = 1,8 poin berada DI LUAR selang gelombang pertama (naskah lama menyebut "di dalam"). ai-sweep mekanis: 0 FAIL. Kompilasi 86 hlm, 0 rujukan tak terdefinisi.
- [13:55] Pembaca independen (konteks segar): 12 temuan, semua dicek. Diperbaiki: remedi dinyatakan dijalankan pada perbandingan sederhana (bukan D22); "move together" -> "do not diverge detectably"; "same reading" -> konsisten tapi jauh kurang presisi; "identifies reversion" -> "consistent with"; "effects not there" dilunakkan; jumlah sel overlap (8 sel/596 satuan; Sumbar 582); status kelurahan ℓ=1 −0,33 [−0,64; −0,01] dilaporkan; satu pengecualian remedi disebut; kerangka dikaitkan ke desain utama; rujukan lampiran sebagai Appendix; 7 episode PAP bukan bagian dari 41 gempa KRB. Belum: label baris A12 "Main specification" (tabel hasil skrip, perlu ubah skrip lalu run ulang). Kompilasi 86 hlm, 0 undefined; sinkron_drive 13:56 OK.

## Session End (restrukturisasi WD)
Status: Done (naskah), perlu tinjauan Billy atas logika identifikasi dan klaim.
Open: batas kata WD belum terverifikasi dari situs Elsevier; label A12; deklarasi AI belum diisi.

## Lanjutan 14:20–18:10: grafik tren paralel (D27)
- [14:20] Billy minta grafik tren paralel. D27 dicatat di log deviasi SEBELUM kode: lintasan teramati vs kontrafaktual (kolom 1 dan 3 T7) + plasebo k=−3 (kohort 2014–2021).
- [17:58] d43 dijalankan; asersi = d39 lolos. k=−3: utama +0,06 [−2,45; 2,58]; provinsi +0,75 [−1,75; 3,25]. Lolos tetapi berdaya rendah.
- [18:05] Gambar 2 baru (fig:trends) + satu paragraf di §6.2; kalimat identifikasi "moved together" diganti "diverged from two waves to one wave before" + kontras kedua. Kompilasi bersih, 87 hlm, 0 rujukan tak terdefinisi; sweep mekanis bersih.
- [18:40] D28 (d44) deskriptif MMI dalam satuan atas pertanyaan Billy soal grid: variasi dalam desa kecil (SD median 0,04 MMI; λ 0,98 berbobot satuan); 99% satuan berpindah punya ≥50% luas di VI. Grid tidak dipakai untuk PODES.
- [19:xx] Cek ulang tanpa ingatan: koreksi naskah 'a fifth' → 29% (877/3.043) dan 'effective earthquakes' → ≥20 satuan; Bacon/bobot TWFE dikonfirmasi dari log Stata mentah.
- [19:30] 'Maksimalkan, cek kembali': audit angka independen (~260 angka; 5 salah/inkonsisten, 6 tak terlacak → d45, 7 klaim berlebih) + simulasi wasit WD 62/100. Semua temuan diverifikasi ke sumber lalu dipatch (patch3.py di scratchpad). Tidak ada estimasi baru. Sisa: deklarasi AI, versi anonim, peta 41 gempa, gambar buang-satu-gempa estimator utama, pemangkasan ke ~8–9 ribu kata, batas kata WD resmi, deposit PAP.
- [20:30] 'Minimal 90': D30 (gambar buang-satu-gempa estimator utama; peta 41 gempa); patch4/5 restrukturisasi (~9.700 kata); versi anonim; draf deklarasi AI. Temuan: plasebo dua kali lipat tanpa Sumbar 2009 → diungkap.
- [21:40] Wasit WD kedua 62/100 → patch6 (teks/pengungkapan) + D31 gambar semua jalur. Wasit ketiga diminta menilai, termasuk skor maksimum yang bisa dicapai tanpa/dengan analisis baru.
- [22:20] Wasit ketiga 62/100 (plafon tanpa analisis baru ~77; dengan analisis ~82–84). Patch7 memperbaiki kontradiksi termasuk dua klaim salah yang saya tulis di patch6. Target 90 tidak tercapai dengan desain/data ini; dilaporkan jujur ke Billy.
[LEARN:skor] Penilaian diri saya (72–75) lebih tinggi dari tiga wasit independen (62, 62, 62): skor kesiapan harus dari wasit segar, bukan perkiraan sendiri.
