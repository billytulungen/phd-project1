# Tahap D: naskah penuh v2 (`v2_fable/6. paper/main.tex`)

Dibuat 11 November 2026. Naskah ditulis dari nol dalam bahasa Inggris akademik mengikuti `CLAUDE.md` §8 (struktur Bellemare, intro rumus Head, tanpa tinjauan pustaka terpisah) dan `publication-bar.md` (null berbatas "the estimate is b, 95% CI [l, u]", tanpa bintang, magnitudo relatif dasar). Semua angka diambil dari `C2_hasil.md`, `PAP_v2.md`, `A_atrisi_crosswalk.md`, `C1_daya_uji.md`, `log_deviasi_v2.md`, dan CSV di `5. output/tables/`; literatur hanya dari `2. paper 1/6. paper/paper1.bib` (31 entri yang dikutip disalin ke `references.bib`). Prosa tidak disalin dari `6. paper/main.tex` v1. Sasaran: World Development (Tier C, sesuai penilaian `C2_hasil.md` §12).

## 1. Keluaran dan status kompilasi

| Berkas | Isi |
|---|---|
| `6. paper/main.tex` | naskah 101 KB; judul "Earthquakes and Communal Conflict: Evidence from Indonesian Villages"; penulis Billy Thandy Tulungen, Faculty of Economics and Business, Universitas Indonesia |
| `6. paper/references.bib` | 31 entri, subset `paper1.bib` yang dikutip (dua catatan `note` diterjemahkan ke Inggris karena tercetak di daftar pustaka) |
| `6. paper/bangun.sh` | salin `tab_*.tex` dan `fig_*.pdf` dari `5. output`, `latexmk -pdf -bibtex`, cek log (error, undefined, overfull > 10 pt, halaman) |
| `6. paper/main.pdf` | **45 halaman**; `main.log`: 0 error, 0 undefined reference/citation, 0 overfull hbox > 10 pt (sisa terbesar 5,7 pt di catatan tabel T4) |
| `6. paper/main.keeps.md` | catatan keep ai-sweep (14 butir, semua pengungkapan yang diwajibkan PAP §0 / mandat) |
| `6. paper/tables/`, `figures/` | salinan 9 tabel dan 6 gambar dari `5. output` (tidak disunting tangan) |

Jumlah kata (texcount): 13.547 total termasuk lampiran (12.860 kata teks); sekitar 10.900 dari judul sampai `\appendix`; abstrak 265 kata (texcount menghitung angka dan "percent"; cek batas kata World Development sebelum kirim).

Dua perubahan kode non-beku yang diperlukan naskah, keduanya di `1. dofiles/c07_tabel.py` (bukan bagian `PAP_v2_kode.sha256`): (i) tiga catatan tabel yang menulis "Table 2"/"Table 3" secara literal diganti `Table~\ref{tab:T2}`/`\ref{tab:T3}`, karena naskah menambah dua tabel buatan tangan (bunyi pertanyaan, jadwal pencacahan) sebelum T1; (ii) parameter `colsep` pada pembungkus `table()` dan pengaturan `\tabcolsep` 4 pt (T2 juga `\scriptsize`, T3 3 pt, A2, A3) untuk menghilangkan overfull 11–36 pt pada margin 1 inci. Tidak ada angka tabel yang berubah; `c07` dijalankan ulang, `uji_kompilasi_tabel.pdf` dikompilasi ulang, dan `HASIL_BEKU_v2.sha256` dibuat ulang dengan perintah yang sama seperti `c00_master.sh` (51 berkas).

## 2. Struktur (halaman PDF)

1 Introduction (2–5); 2 Background (5–6: 2.1 earthquakes and shaking intensity, 2.2 communal violence and the village census); 3 Conceptual Framework (6–8: primitif, M-A–M-D, prediksi, moderator, yang dikeluarkan); 4 Data and Descriptive Statistics (8–14: 4.1 panel dan atrisi, 4.2 luaran dan butir lain + Tabel 1 bunyi pertanyaan, 4.3 jadwal pencacahan + Tabel 2, 4.4 paparan dan episode + Gambar 1 peta, 4.5 aturan episode dan sampel, 4.6 deskriptif dan keseimbangan + Tabel 3 = T1); 5 Empirical Framework (13–19: 5.1 estimand, 5.2 estimator pers. 1–7, 5.3 identifikasi dan ancaman, 5.4 pembanding, 5.5 inferensi, 5.6 pra-tren dan sensitivitas, 5.7 uji berganda dan aturan tafsir, 5.8 desain berinformasi hasil); 6 Results and Discussion (19–30: 6.1 tahap pertama, 6.2 estimasi utama + Tabel 4 = T2 + Gambar 2 buang-satu, 6.3 pra-tren dan HonestDiD + Tabel 5 = T3 + Gambar 3 studi peristiwa, 6.4 mengapa berbeda dari v1, 6.5 ketahanan, 6.6 mekanisme + Tabel 6 = T4, 6.7 heterogenitas + Tabel 7 = T5, 6.8 Limitations tujuh butir); 7 Conclusion (30); Declaration of generative AI use (placeholder); References (31–33); Appendix A tabel A1–A4 dan Gambar A1–A3 (34–39); Appendix B desain berinformasi hasil, reproduksi v1, dekomposisi, deviasi (40–41); Appendix C PAP v2 ringkas dalam bahasa Inggris dengan hash (42–45).

Penomoran persamaan mengikuti PAP sehingga rujukan "eq. (2)–(6)" di catatan tabel benar: (1) ΔY, (2) τ_e dan τ, (3) LPM, (4) studi peristiwa bertumpuk, (5) pengapit ANCOVA, (6) dosis, (7) tahap pertama.

## 3. Jejak angka abstrak dan pendahuluan

| Angka di naskah | Sumber |
|---|---|
| 7 gelombang 2005–2024; 7 episode | `PAP_v2.md` §3.1; `C1_tabel_episode.csv` (`utama` = True: 7) |
| atrisi kumulatif 0,50% | `A_atrisi_crosswalk.csv` baris CW2 `atrisi_kumulatif` 0,00496 |
| tahap pertama +50,6 pp (abstrak: 51), rata-rata C 20,4, SE CV3 9,4, 4 episode | `c02_estimasi.csv` baris `F_T` (50,558; `dasar_pra_pp` 20,35; `se_cv3_pp` 9,44; `n_episode` 4) |
| 34 pp di VI, 86 pp di VIII+ | baris `F_VI` 33,97; `F_VIII` 86,29 |
| τ −0,47; CI [−3,79; 2,68]; p 0,78 | baris `tau`: `estimasi_pp` −0,4736, `ci95_fisher_lo/hi` −3,790 / 2,682, `p_ri` 0,775 |
| dasar 3,57% | baris `tau` `dasar_pra_pp` 3,574 |
| 75% dasar | `c06_aturan_tafsir.csv` baris 14.7 (2,68 / 3,57 = 0,750) |
| 1.382 satuan T; 37 laporan tambahan | `tab_T2_utama.tex` (jumlah `n_T_bersih` di `c02_per_episode.csv`); 0,0268 × 1.382 = 37,0 (aritmetika) |
| MDE 4,9 pp, 107% | `c02_mde.csv` baris `tau` `mde_pp` 4,883, `mde_pct_dasar` 107,2 |
| uji lead p 0,90 | `c02_pratren_wald.csv` p 0,898 |
| daya 0,34 dan 0,92 | `c02_daya_pratren.csv` baris 50 dan 100 |
| HonestDiD M̄ 0,5 [−6,88; 6,26]; M̄ 1 [−10,83; 10,30] | `c03_honestdid.csv` baris `rm`, `ri`, mbar 0,5 dan 1 (×100) |
| dasar 6 episode 4,17; 150%; 247% | baris `tau_lead7` `dasar_pra_pp` 4,169; 6,26/4,17; 10,30/4,17 |
| τ^A −1,38 [−2,95; 0,83]; SD RI 1,00 vs 1,74; buang-satu [−2,04; −0,40] | baris `tau_A` (`sd_ri_pp` 1,0007; `loo_min/max`); baris `tau` `sd_ri_pp` 1,744 |
| R5 pasti −5,11 [−11,90; −0,09], 4 episode, LOO [−7,76; 1,25] | baris `R5_pasti` |
| ShakeMap alternatif −3,40 [−8,36; 0,37], 5 episode | baris `R5_alt_shakemap` |
| M-A +8,43 [0,11; 14,97], q 0,138 | baris `MA_pencurian_minus_penganiayaan`; `c06_bh.csv` M-A `q_bh` 0,138 |
| M-B +0,59, dasar 0,12 | baris `MB_sebab_harta_kebijakan` |
| bantuan pusat +61 pp (60,8) | baris `MBp_bantuan_pusat` 60,77 |
| v1 −1,44 [−4,50; 1,62] | `PAP_v2.md` §0 (hasil yang sudah dilihat); `C2_hasil.md` §9 |
| v1 direproduksi −1,42 [−4,13; 1,38] | baris `tau_v1_cw2` (−1,423; −4,128; 1,377) |
| Sumbar: 20 C, 11,7→4,2; 430 T, 3,4→5,1; +9,16; 2.982 C jejak; +2,01; ≈ 1 pp | `c09_dekomposisi_v1.csv` ep 84; `C2_hasil.md` §9 (7,15/7 = 1,02) |
| tanpa Sumbar −2,08 [−5,32; 1,26] | baris `R1_tanpa_sumbar` |
| uji langsung COVID +0,36 [−2,95; 3,52] | baris `R3_uji_langsung_2018_2021` |
| 3,6 guncangan efektif | `C1_daya_uji.md` §1 (3,59); `tab_T2_utama.tex` |
| "between 0 and 12 percent" (rata-rata pra per episode) | `c09_dekomposisi_v1.csv` `T_pra_pp` 0,0–11,85, `C_prov_pra_pp` 0,44–11,73; Tabel 3 Panel A |
| jendela sesudah mulai 4–22 bulan | `C1_tabel_episode.csv` `h_e` 3,7–21,9 |
| 2.000 undian; seed 20261111 | `PAP_v2.md` §6; `c02_mde.csv` `n_undian_valid` |

Angka di badan naskah yang berasal dari laporan, bukan CSV: 68.992 satuan dan 480.775 satuan-gelombang, pangsa satuan multi-desa 1,8%→11,9%, 70% satuan T di Pidie Jaya dan Sumbar (`C1_daya_uji.md` §1–2); 18→7 satuan T Sumut 2023, Tuban 11 bulan pra-gempa, 37→20 C Sumbar karena Solok Maret 2007, 2.991 C jauh (`PAP_v2.md` §4, `C1_daya_uji.md` §1); 2,2% (2008) dan 3,4% (2014) desa gelombang lanjut tanpa garis keturunan basis, 347 desa hilang dan sebarannya (`A_atrisi_crosswalk.md`); daftar hasil v1 yang sudah dilihat di Lampiran B (`PAP_v2.md` §0). Satu angka turunan: 37 laporan satuan (0,0268 × 1.382). Tidak ada angka yang tidak bisa dilacak; angka pangsa nasional desa berkonflik per gelombang (ada di naskah v1) sengaja tidak dipakai karena tidak ada di keluaran v2.

## 4. Sapuan ai-sweep

`PASSAGE_SCANNER` tidak terpasang, sehingga mesin hanya menjalankan lapisan mekanis (tanpa FAIL frasa stok, 17 hipotesis plumbing, 1 catatan em-dash yang ternyata tidak ada di `main.tex`). Lapisan register dibaca manual: 25 kalimat yang subjeknya naskah atau rencana ("the reader should know", "the paper reads it as", "the plan requires the abstract to state", "designed with this precision in mind", "reports those movements rather than resolving them", autopsi tahap pertama Sumbar v1 di §6.1) ditulis ulang dengan temuan sebagai subjek atau dipindah ke Lampiran B; semua catatan tabel/gambar dan satu catatan kaki (`\thanks`) dibaca penuh, faktual. 14 hipotesis plumbing yang tersisa adalah pengungkapan wajib (status berinformasi hasil, perbandingan v1, deviasi, PAP) dan dicatat sebagai keep di `main.keeps.md`; sapuan ulang bersih. Dua klaim tanpa bukti di berkas proyek dibuang: "episode lain di provinsi tanpa konflik bersenjata" dan "bantuan rumah dibayar per kategori kerusakan" (`peta_kontribusi.md` menandainya belum terverifikasi); label "Tanimbar" untuk episode Maluku 2023 dihapus karena nama episode adalah label kerja dari koordinat.

## 5. Butir terbuka untuk penulis

1. **Deklarasi AI**: placeholder `\textbf{[AI declaration: to be completed by the author]}` di akhir teks utama.
2. **Rujukan pengapit ANCOVA**: PAP §5.3 merujuk Ding dan Li (2019) dan McKenzie (2012); keduanya tidak ada di `paper1.bib` terverifikasi, jadi §5.2 menjelaskan sifat pengapit tanpa sitasi. Tambahkan setelah verifikasi metadata.
3. **Abstrak 265 kata** (texcount); periksa batas World Development dan pangkas bila perlu (kalimat pengapit atau MDE bisa dipadatkan).
4. **Lampiran C** adalah terjemahan ringkas PAP v2 (hash `01ff898e…b822`); cocokkan dengan naskah Indonesia sebelum unggah OSF, dan unggah PAP ke registri (langkah Billy menurut PAP §15.3).
5. **Lapisan register ai-sweep** belum dijalankan oleh pemindai; pembacaan manual sudah dilakukan, tetapi naskah ini belum dibaca orang.
6. **Tabel 1 dan 2** (bunyi pertanyaan, jadwal pencacahan) ditulis tangan di `main.tex` dari `PAP_v2.md` §3.1–3.2 dan `4. cleandata/jadwal_pencacahan.csv`, bukan dari kode; tanggal 2005 masih "bulan terverifikasi, hari diasumsikan".
7. **Verifikasi SJR** World Development untuk tahun pengiriman (`publication-bar.md` Tier C) belum dilakukan.
8. **Dua baris R5** (klasifikasi pasti −5,11; ShakeMap alternatif −3,40) ditulis sebagai bukti awal; bila penulis ingin menaikkannya ke klaim, itu memerlukan PAP baru, bukan suntingan naskah.
9. **Sinkron Drive**: `PhD Project/sinkron_drive.sh` belum dijalankan untuk sesi ini (memori `sinkron-drive-paper1`).
10. `c07_tabel.py` berubah (butir 1); bila `c00_master.sh` dijalankan ulang, tabel dan manifest akan identik dengan yang ada sekarang.
