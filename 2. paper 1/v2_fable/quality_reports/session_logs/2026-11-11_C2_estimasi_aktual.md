# Session Log: Tahap C2, estimasi aktual PAP v2 dan keluaran naskah
Date: 2026-11-11
Plan: mandat Tahap C2 dari orkestrator (tidak ada berkas rencana terpisah; tugas 1–8 tertulis di prompt)

## Goal
Menjalankan estimasi PAP v2 persis seperti dibekukan (c02 aktual, c03, c04), memverifikasi secara independen, membuat tabel LaTeX dan gambar siap naskah, dan menulis laporan hasil jujur `C2_hasil.md`.

## Approach
Skrip beku tidak disentuh; semua kode baru (c05_gambar, c06_bh, c07_tabel, c00_master.sh, cek independen) ditulis sebagai berkas baru di `v2_fable/1. dofiles/`. Setiap angka yang dilaporkan dibaca dari log/CSV hasil run. Deviasi dari PAP dicatat di `log_deviasi_v2.md` sebelum dijalankan.

## Decisions Log
- [09:40] Hash PAP_v2.md = 01ff898e… cocok dengan PAP_v2.sha256; keenam hash skrip cocok dengan PAP_v2_kode.sha256 (shasum -a 256, dibaca langsung).
- [09:25] c02 --mode aktual dijalankan (PYTHONHASHSEED=0, python -I); 236 s, exit 0, nol error. τ −0,474 pp [−3,790; 2,682] p 0,775; τ^A −1,380 [−2,952; 0,831] p 0,304; spesifikasi v1 pada CW2 −1,423 [−4,128; 1,377].
- [09:30] c03 (HonestDiD) dan c04 (boottest) batch dari folder do-file: bersih (nol `r(`). τ Stata −0,4736 = Python; SE CV3 1,953 = Python; WCR-C p 0,825 [−4,73; 4,46]; WCR-S p 0,825.
- [09:31] Cek independen `c08_cek_independen.py` (hanya c01, tanggal ditulis ulang dari PAP §3.2, pencemaran dihitung sendiri): τ, τ^A, lead −2, ketujuh τ_e dan τ^A_e, n_T/n_C, τ Stata: semua sama sampai 4 desimal (exit 0).
- [09:31] `c06_bh.py`: M-A p 0,046 tetapi q BH 0,138 → "tidak terbukti" menurut §14.3; M-B, M-C, H1, H2 tidak terbukti. Aturan §14 yang terpicu: 14.2 null berbatas (batas dari τ: [−3,79; 2,68]); 14.4 tidak wajib memimpin HonestDiD (Wald p 0,898, daya 0,92); 14.5 tidak ada pertentangan; 14.6 tahap pertama tervalidasi (F_T +50,6 pp).
- [09:32] Log deviasi dibuat sebelum c09 dijalankan: RI tahap pertama tidak terdefinisi (keterbatasan kode beku, dilaporkan CV3); dekomposisi deskriptif komponen τ_e; titik patah +100% dasar dari grid halus c03.
- [09:33] c09: selisih dengan v1 hampir seluruhnya Sumatera Barat (20 satuan C provinsi sama turun 11,7 → 4,2 pp; τ_Sumbar +9,16 vs +2,01 seluruh jejak). Spesifikasi v1 per episode diverifikasi independen = c02 persis.
- [09:35] c05 gambar: F1 peta dari units_peta.gpkg per bbox episode (5.572 poligon terbanyak, 33 s total), F1b histogram, F2–F5. Logger fontTools dibungkam; metadata tanggal PDF dibuang agar hash reproduksibel.
- [09:39] c07 tabel: 9 tabel LaTeX terkompilasi (pdflatex exit 0). Koreksi: jumlah satuan T/C harus dari 7 episode utama saja (1.382/6.069), bukan termasuk episode perluasan (1.396/9.713 salah); Panel B T1 disejajarkan; A2, A4 dibuat landscape.
- [09:45] `c00_master.sh` ditulis (cek hash → a01 → c01b → c01 → c02 → c03/c04 → c08 → c09 → c06 → c05 → c07 → kompilasi → manifest) dan dijalankan penuh di latar belakang untuk membuktikan reproduksi.
- [09:46] c06 diperluas: aturan §14.5 diterapkan juga pada τ^A; kasus "sebaliknya" terpicu (semua buang-satu τ^A negatif, selang memuat nol).
- [09:49] Master selesai 7 menit 11 detik, exit 0; CSV hasil identik sebelum/sesudah (deterministik); manifest HASIL_BEKU_v2.sha256 51 berkas; PDF gambar deterministik pada run ulang. `C2_hasil.md` ditulis.

## Session End
Status: Done (C2). Semua tugas 1–8 selesai; tidak ada skrip beku yang disentuh; tiga butir di log deviasi (keterbatasan RI tahap pertama, dekomposisi deskriptif, titik patah +100% dasar dari grid c03).
Open questions:
- Sumatera Barat bersandar pada 20 satuan C provinsi sama dengan level pra 11,7%; menggeser τ +1,0 pp. Aturan PAP terpenuhi; harus ditulis terbuka di Limitations, bukan diganti.
- Pengapit τ^A: tanda negatif stabil terhadap buang-satu tetapi selang memuat nol; abstrak wajib menyebutnya (§14.5).
- R5 klasifikasi pasti −5,1 (p 0,049, 4 episode) dan ShakeMap alternatif −3,4 (p 0,074) mengarah negatif; bukti awal, bukan konfirmatori.
- Tahap D (naskah): kalimat §14.7 sudah tersedia di C2_hasil.md bagian 1; tier realistis C.
LEARN tags:
- [LEARN:replication] Metadata tanggal PDF matplotlib harus dibuang (`metadata={"CreationDate": None, "ModDate": None}`) agar hash gambar reproduksibel; logger fontTools harus dibungkam agar log tidak tercemar.
- [LEARN:tables] Jumlah satuan per kolom harus dijumlahkan hanya atas episode sampel kolom itu; `c02_per_episode.csv` memuat episode perluasan dan v1 juga.
