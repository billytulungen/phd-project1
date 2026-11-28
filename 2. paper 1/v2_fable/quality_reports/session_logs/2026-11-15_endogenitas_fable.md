# Session Log: endogenitas dan ancaman identifikasi A1 (D10–D17), A1 masuk naskah v4
Date: 2026-11-15
Plan: tugas dari sesi induk (permintaan Billy 15 Nov: "pakai Fable terbaru; buat kausal sebisanya; tangani endogenitas; yang tidak bisa jadikan limitasi"). Rencana rekentering: quality_reports/plans/2026-11-15_rekentering_borusyak_hull.md

## Goal
Audit setiap ancaman identifikasi spesifikasi utama A1, jalankan remedi berbasis desain yang mungkin dengan data yang ada (dicatat dulu di log deviasi), dan tulis ancaman, remedi, dan limitasi ke naskah v4 dengan A1 sebagai spesifikasi utama.

## Approach
"Kausal" = identifikasi yang kredibel, bukan signifikansi. Tidak ada pencarian spesifikasi; setiap remedi dimotivasi satu ancaman bernama dan dipatok sebelum hasilnya dilihat. Penaksir dCdH tulis-tangan (d13/d24) diperluas dengan pengecualian pembanding per kohort (dcdh_g di d31; mereproduksi d24 untuk 12 angka).

## Decisions Log
- [00:55] Verifikasi Sumbar 2011 dari PDF kuesioner (Podes 2011-Nagari, -Jorong) dan DBF: butir 1101a sama bunyinya; nagari = gabungan jorong 648/648. Tabulasi verifikasi (scratchpad) menampilkan rata-rata luaran per formulir SEBELUM entri D10 ditulis → diungkap di entri D10 dan di Lampiran naskah.
- [01:03] D10–D17 dicatat di log_deviasi_v3.md sebelum d31/d32 dijalankan. Pita dan jarak dipatok: pita V 5,0–<6,0; 25 dan 50 km; donat ambang ±0,5; overlap ≥ 30 dihitung sesudah pengecualian.
- [01:05] d31 jalan bersih (86 detik). Temuan desain: 11/11 pembanding Sumbar kohort 2011 terguncang 5,65–5,99 oleh gempa yang sama; sel itu gugur dengan tiga alasan independen dari luaran.
- [01:09] d32 (RI waktu, 2.000 permutasi, seed 20261115): p 0,61 / 0,30 (overlap). Sebaran tidak berpusat di nol → dilaporkan.
- [01:13] d33 tabel naskah (T6, A12–A16). Catatan tabel A15 dikoreksi: klaim "24 satuan tak pernah terguncang berformulir desa tanpa luaran" dibuang (G = 0 mencakup satuan yang dibuang d10; tidak diverifikasi).
- [01:14] Naskah: salinan main_sebelum_A1_endogenitas.tex. A1 = spesifikasi utama (kolom overlap utama, semua sel di samping; komentar `% KEPUTUSAN BILLY`), PAP v3 = desain praregistrasi berdampingan. Klaim lama yang kini keliru diperbaiki: "formulir nagari berlaku untuk seluruh Sumbar sehingga sama di kedua lengan" (salah: 11 kabupaten saja); "DKI dikeluarkan karena formulir 2005–2008 berbeda" (tidak terverifikasi → diganti angka patahan dan pernyataan bahwa sebabnya tidak diketahui).
- [01:17] Cek angka sebelum kompilasi menangkap tiga klaim teks yang salah dan dikoreksi: kovariat × gelombang menggeser s.d. 0,25 (bukan 0,16); perubahan kovariat pra tidak "seimbang" di semua sel (nd s.d. 0,34; jumlah desa anggota 0,19 desa); "empat kali rata-rata provinsi" → "beberapa kali".
- [01:21] bangun.sh: 77 hlm, 0 galat, 0 rujukan tak terdefinisi, 0 kotak meluber > 10 pt. Tabel lebar A12/A13 dibuat sideways (resizebox di dalam threeparttable gagal). main.aux sempat dihapus untuk memaksa kompilasi ulang (berkas turunan).
- [01:22] ai-sweep: PASSAGE_SCANNER tidak terpasang → hanya lapisan mekanis (INCOMPLETE). 1 register fail ("Taken together") ditulis ulang; 5 hipotesis plumbing mekanis (semua di Lampiran B/D lama) + butir dari pembacaan manual dilaporkan, tidak dipotong.
- Pustaka baru: Borusyak dan Hull (2023), diverifikasi lewat Crossref (10.3982/ECTA19367) dan PDF di 5. main literature.

## Session End
Status: Done (audit, remedi, naskah, log). Tidak commit. sinkron_drive.sh dijalankan.
Open questions (keputusan Billy):
- Kolom utama: overlap (rekomendasi; kini didukung tiga alasan desain) atau semua sel.
- Apakah A1 + aturan overlap + remedi dibekukan sebagai amandemen PAP (PAP v4) sebelum rekentering atau data baru.
- Jalankan rekentering Borusyak–Hull (2–3 hari) atau tidak.
- Sasaran jurnal: Tier C sekarang; Tier B butuh rekentering + luaran bertanggal.
- Butir plumbing ai-sweep (pengungkapan proses di §5.3, §6.8, §6.11, Lampiran B.8): simpan, pindah, atau potong.
- Teks identifikasi dan tafsir yang baru perlu dibaca Billy (aturan writing-ai-assistance: logika identifikasi tidak boleh dilepas tanpa telaah penulis).
LEARN tags:
- [LEARN:podes] PODES 2011 Sumbar: formulir nagari + jorong hanya di 11 kabupaten (1302–1312), bukan seluruh provinsi; nilai nagari = gabungan jorong (648/648); kota dan Mentawai formulir desa. Klaim "patahan sama di kedua lengan dalam provinsi" salah.
- [LEARN:did] Sebelum membaca sel provinsi × kohort, cek MMI pembanding dari gempa yang sama: 11 pembanding Sumbar 2011 terguncang 5,65–5,99 (di bawah ambang selisih < ketidakpastian ShakeMap). Donat pita V membuang sel itu tanpa aturan overlap.
- [LEARN:latex] \resizebox di dalam threeparttable gagal ("Missing \endgroup"); pakai sidewaystable atau perkecil huruf. latexmk mengingat galat lama: bangun.sh yang keluar tanpa pesan = lihat build.log.
- [LEARN:kode] Kolom judul tabel log deviasi memuat teks "(diisi sesudah run)"; pengisian otomatis harus melewati kemunculan pertama.
