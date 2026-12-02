# Rencana: menerapkan perkembangan terbaru TWFE (bukan DiD, bukan IV, tanpa recentering) pada q24

Tanggal: 30 Nov 2026. Status: **RENCANA, belum disetujui, belum ada kode.**
Pemicu: Billy diminta mencari "recent development TWFE tanpa DiD" untuk Paper 1. Keputusan yang sudah ada hari ini: TWFE polos, tanpa recentering/IV (D144a); klaster kecamatan (D144b); indeks ShakeMap 9/10 (D144). Efek tetap utama (gelombang / pulau × gelombang / provinsi × gelombang) **belum dipilih**.
Sasaran: Tier C (jurnal Q1 Scopus). Kuartil SJR jurnal sasaran dicek sebelum disebut Q1.

## 1. Goal

Menguji apakah koefisien TWFE q24 bertahan terhadap perkembangan terbaru literatur TWFE/regresi panel. Ini mencakup inferensi yang sesuai dengan tingkat penugasan perlakuan, variasi mana yang sebenarnya mengidentifikasi koefisien, dan uji waktu di dalam TWFE. Tujuannya bukan mengubah estimatornya.

## 2. Mengapa ini yang paling penting (dari bukti yang sudah ada)

- q24 (TWFE, indeks 9, PU040, F1): −1,41 pp per SD (SE kab 0,58; SE kec 0,37), −33% dari rata-rata 4,23. Signifikan di hampir semua sel indeks 9/10.
- q21 (populasi PU040, inferensi RI kalender): RF −2,79 per SD, **p 0,53**, CI RI [−7,23; 5,06].
- Tinjauan 28 Nov §2: "SE klaster desa/kabupaten terlalu sempit: SD RI 2,0–2,8× SE klaster". Pola kesalahan #1 dan #2 (identifikasi dari lokasi; inferensi di tingkat desa) adalah penyebab Gen 1 (TWFE, −1,73 pp) tereproduksi oleh gempa plasebo (−1,8) dan simulasi tanpa efek (−1,9).

Jadi perbedaan antara "signifikan" (q24) dan "nol berbatas" (q21) hampir seluruhnya soal **inferensi dan sumber variasi**, bukan soal estimator. Wasit Q1 akan menanyakan hal ini lebih dulu. Perkembangan TWFE terbaru yang relevan menjawab persis pertanyaan itu.

## 3. Literatur yang diterapkan (semua bukan DiD/IV)

| Kode | Rujukan | Yang dijawab |
|---|---|---|
| L1 | Abadie, Athey, Imbens & Wooldridge (2023, *QJE* 138(1)) | Klaster ditentukan desain penugasan. Paparan dibentuk oleh rangkaian gempa yang melintasi banyak kecamatan/kabupaten, jadi klaster kecamatan bisa terlalu sempit |
| L2 | Müller & Watson (2022, *Econometrica* 90(6)); versi regresi/panel (2023, *JBES* 41(4)) | Inferensi SCPC, tahan korelasi spasial, untuk regresor yang halus secara spasial seperti guncangan |
| L3 | Conley (acreg, sudah terpasang) | Pembanding L2 pada jarak 50/100/300 km |
| L4 | MacKinnon, Nielsen & Webb (2023, *J. Econometrics* 232(2)) | CV3/jackknife dan pengaruh klaster: apakah satu kabupaten/rangkaian menentukan hasil |
| L5 | Aronow & Samii (2016, *AJPS* 60(1)); Gibbons, Suárez Serrato & Urbancic (2019, *JEM*) | Bobot regresi efektif: bobot ∝ residual² paparan sesudah FE. Rangkaian, provinsi, dan gelombang mana yang memberi bobot |
| L6 | Uji waktu TWFE (lead) | Paparan gelombang berikutnya tidak boleh "memengaruhi" luaran sekarang |
| L7 (opsional, keputusan Billy) | Arkhangelsky, Imbens, Lei & Luo (2024, *Quantitative Economics* 15(4)), "Design-Robust TWFE Regression for Panel Data" | TWFE diberi bobot unit dari model penugasan; tetap konsisten bila model penugasan ATAU model TWFE benar (doubly robust). Syarat: perlakuan **biner** (mis. MMI ≥ VI dalam jendela) dan model peluang terguncang per satuan (mis. dari bahaya pra-periode PU 2010/GSHAP). Model penugasan ini mirip keberatan terhadap Borusyak–Hull, jadi perlu persetujuan |
| Rujukan latar | Arkhangelsky & Imbens (2024, *REStud*), Generalized Mundlak; Arkhangelsky & Imbens (2024, *Econometrics Journal*), survei "Causal Models for Longitudinal and Panel Data" | Bingkai teori TWFE tanpa tren paralel; dikutip di bagian empiris, tidak dijalankan |

Yang **tidak** dipakai, beserta alasannya:
- estimator DiD dan IV, recentering Borusyak–Hull: keputusan Billy;
- grouped FE (Freeman–Weidner, BLM): T = 5 gelombang terlalu pendek untuk klasifikasi;
- double ML: tidak sepadan untuk jurnal Q1 ekonomi;
- PPML/Chen–Roth: luarannya biner.

## 4. Steps

Semuanya didahului entri log deviasi (nomor bebas berikutnya sesudah D148, kira-kira D149) **sebelum** kode. Skrip baru `q29_twfe_inferensi.py` (atau nomor bebas berikutnya). q24 tidak ditimpa.

1. **Reproduksi q24** di keempat populasi × indeks 9/10 × F1/F3/F2: b dan SE kab sama persis (|Δ| < 1e-8). Ini cek pertama skrip.
2. **L5, bobot efektif.** Residualisasikan G pada FE, lalu bobot w_i = r_i² / Σr². Laporkan pangsa bobot menurut rangkaian gempa terbesar (Palu 2018, Lombok 2018, Cianjur 2022, dst.), provinsi, dan gelombang (terutama 2021). Tidak membaca luaran.
3. **L4, pengaruh klaster.** CV3 pada kabupaten, dan buang-satu-rangkaian (setiap rangkaian yang memberi ≥ 5% bobot di langkah 2), b dan CI untuk tiap kasus. Ditambah tanpa gelombang 2021.
4. **L2/L3, inferensi spasial.** SE Conley 50/100/300 km (acreg atau Python), dan SCPC Müller–Watson. Paket Stata `scpc` belum terpasang; cek replikasi resmi penulis dulu. Kalau tidak ada implementasi yang bisa diverifikasi, L2 dicatat sebagai tidak dijalankan.
5. **L6, uji lead.** Tambahkan G gelombang berikutnya ke TWFE yang sama (sampel 2011–2021). Laporkan koefisien lead dengan SE yang sama seperti hasil utama, beserta daya ujinya terhadap besaran q24.
6. **Uji kalender plasebo (PERLU KEPUTUSAN BILLY).** TWFE yang sama, tetapi G dibangun dari tanggal rangkaian yang diacak (proses P6 yang sudah ada di q21). Sebaran b plasebo dibandingkan dengan b aktual. Ini **bukan** recentering: regresornya tetap G aktual, dan kalender tandingan hanya dipakai untuk menguji apakah TWFE menghasilkan koefisien sebesar itu tanpa efek. Ini uji yang menggugurkan Gen 1.
7. **Tabel ringkas.** Satu baris per sel: b, SE kab, SE kec, SE Conley 100 km, SCPC, CV3, p plasebo-kalender, b tanpa 2021, rentang buang-satu-rangkaian, lead.

## 5. Aturan baca (ditulis sebelum hasil)

- Klaim "TWFE menunjukkan penurunan" hanya dipertahankan bila CI-nya menyingkirkan nol di bawah **inferensi yang paling sesuai dengan tingkat penugasan** (SCPC/Conley 300 km atau p kalender plasebo), tidak hanya di bawah SE kab/kec.
- Kalau b bergantung pada satu rangkaian atau pada 2021, abstrak menyatakannya.
- Kalau lead menolak, atau b plasebo-kalender rata-rata mendekati b aktual, hasil q24 dibaca sebagai artefak desain (seperti Gen 1), dan klaim diturunkan ke nol berbatas.
- Pilihan FE utama diputuskan Billy dengan alasan desain sebelum langkah 3–6 dijalankan, bukan menurut hasil. Ketiganya tetap dilaporkan.

## 6. Files touched

- Baru: `1. dofiles/q29_twfe_inferensi.py`, `2. log/q29_*.log`, `5. output/tables/q29/*.csv`.
- Ditambah: `quality_reports/log_deviasi_v3.md` (entri sebelum kode, lalu hasil; cadangan `.bak` seperti biasa), log sesi `quality_reports/session_logs/2026-11-30_twfe_inferensi.md`.
- Dibaca saja: parquet populasi q06/q15/q17, `q01_satuan_2011.parquet` (koordinat satuan diperlukan untuk L2/L3; cek apakah sudah ada di q02/q03), keluaran q21 (proses P6).

## 7. Verification

- Cek C0: reproduksi q24 persis.
- Cek C1: bobot L5 berjumlah 1 per sel; jumlah rangkaian tercatat.
- Cek C2: Conley 0 km ≈ SE robust HC1.
- Cek C3: kalender plasebo memakai fungsi stok yang sama dengan q21 (identitas G aktual).
- Log dibaca sebelum melapor; angka dikutip dari CSV produser.

## 8. Risks

- **Sesi lain aktif** di `v2_fable` hari ini (q23–q28, D143–D148). Nomor D/q bisa bertabrakan, dan `log_deviasi_v3.md` bisa disunting bersamaan. Mitigasi: baca ulang ekor log tepat sebelum menulis, pakai nomor bebas saat itu.
- SCPC: implementasi resmi mungkin hanya Matlab/Stata dari replikasi penulis; perlu diverifikasi sebelum dipakai.
- Kalender plasebo (langkah 6) mahal (q21 ±22 menit per run) dan memakai mesin P6. Billy perlu memastikan ini tidak bertentangan dengan keputusan "tanpa recentering".
- Hasil bisa melemahkan klaim q24. Sesuai CLAUDE.md §3, hasil itu dilaporkan, bukan disembunyikan.
