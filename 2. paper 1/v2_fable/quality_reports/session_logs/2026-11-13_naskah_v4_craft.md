# Session Log: Naskah v4 menurut The Craft of Research
Date: 2026-11-13

## Goal
Menulis ulang naskah v3 menjadi v4 yang lebih lengkap dan berstandar top field, mengikuti Booth et al. (2016), tanpa analisis baru.

## Approach
Folder terpisah `6. paper/v4_craft/`; v3 `main.tex` tidak disentuh (salinan asli `main_v3_asal.tex`). Draf ditulis agen Fable (claude-fable) dengan brief: diagnosis v3 → revisi top-down → cek angka. Lalu diverifikasi sendiri oleh sesi utama.

## Decisions Log
- 16:40 Build v4: 58 hlm, 0 galat, 0 rujukan tak terdefinisi, 0 overfull >10pt. HASIL_BEKU_v3 45/45 OK, PAP_v3/PAP_v2 hash tetap, 5 skrip beku OK; tak ada berkas di luar v4_craft yang berubah.
- 16:41 18 angka yang baru muncul di v4 (tidak ada di v3) dilacak ke CSV v3: 7.501 = 1.412 T + 6.089 C (d04_boottest n_obs); R8_strata_pesisir −0,13 [−4,84; 4,58]; R8_C_seluruh_jejak −1,23 [−4,13; 1,66]; Sumbar seluruh jejak +2,07; R2_tanpa_kelurahan +0,22 [−3,92; 4,36]; R5_mmi_titik −0,66 [−4,68; 3,37]; R5_alt_shakemap LOO [−4,20; −2,17]; HonestDiD L1 M̄=2 ub 8,19. Semua cocok.
- 16:41 "Tiga kontras terbesar meneruskan gerak pra-gempa": Sumbar (lead −2 −2,56 vs τ +9,14), Palu (+11,75 vs −6,91), Lombok (+3,65 vs −4,09). Didukung d02_per_episode_v3.
- 16:42 Kalimat Bagian 2.2 (bantuan rumah bergantung penilaian kerusakan per rumah) dihapus: tanpa sumber resmi (hanya-bukti-mendukung).
- 16:42 Angka literatur Meksiko +15% dan Cile −30% terverifikasi di quality_reports/2026-11-09_pembanding_literatur.md (kutipan dari paper).
- 16:43 Kesimpulan: dua kalimat dikoreksi supaya tidak lebih kuat dari bukti ("bounded but not signed"; batas atas bersyarat tren sejajar).
- 16:43 /ai-sweep: lapisan mekanis bersih; PASSAGE_SCANNER tak ada → register dibaca manual (pendahuluan + kesimpulan). 5 dugaan plumbing di Lampiran B/D (L631, 678, 686, 688, 704), menunggu keputusan Billy.

## Session End
Status: Done (draf v4), menunggu tinjauan Billy.
Open questions:
- Keputusan plumbing Lampiran B/D; 13 analisis belum ada (01_analisis_yang_belum_ada.md), terutama WCR-S, validasi luaran dengan ACLED/SNPK, tahap pertama Lombok/Palu/Cianjur dari sumber lain; 8 kelompok sitasi yang kurang.
- Apakah v4 menggantikan main.tex v3 sebagai naskah utama.
