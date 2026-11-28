# Rencana: tindak lanjut audit handoff 2026-11-27 (DRAF, belum disetujui)

Sumber: `quality_reports/2026-11-27_audit_paper1_handoff_claude.md`.
Status q18 saat rencana ditulis: run penuh berjalan ulang sesudah D136b; belum ada hasil yang dibaca.

## Goal
Menjawab setiap temuan audit yang terverifikasi, dengan urutan yang menjaga
disiplin pra-registrasi: pekerjaan tanpa luaran dulu, hasil D136 dibaca menurut
aturan yang dikunci, dan analisis tambahan dicatat sebagai eksploratif sebelum
dijalankan.

## Verifikasi klaim audit (dicek terhadap kode dan CSV, 2026-11-27)

| Klaim | Status | Bukti |
|---|---|---|
| Tabel bukti P0/P4/P5/P6 KRB dan nasional | benar | `q16_1_proses.csv`, `q17_semua/q06_1_model.csv` |
| Lead q16 ≈ −0,60/SD, p 0,022 (P0) dan 0,031 (P4); dCdH plasebo 0,088 / 0,464 | benar | `q16_2_lag.csv` (P0 −0,597 p 0,0215; P4 −0,599 p 0,0305), `q16_4_dcdh.csv` |
| Satuan = per 1 SD stok mentah di tiap sampel | benar | q06:354–367; q18:232 (`self.sd = G[m].std`) |
| P6 menahan anggota pasca-2011 dari rangkaian pra-2011 | benar | q18: `GRP6 = heads dengan th ≥ EN11`; anggota rangkaian lain tetap; masuk G, hilang dari G − μ |
| Katalog dipotong di awal pencacahan 2024 sebelum declustering | benar | p73_umum.py:58 lalu segmen GK p14; jendela GK M7 ≈ 920 hari |
| Stok sejak 2000, waktu paruh 6, tanpa jendela 15 tahun | benar (pilihan PAP v5, bukan bug) | p56_indeks_v6_g2.py:220–224 |
| Waktu gempa UTC vs tanggal pencacahan lokal | benar | p73:52 (`utc=True … tz_localize(None)`); p70 JADWAL_V2 tanggal lokal |
| Lead p RI hanya sah untuk nol tajam seluruh efek | benar (konseptual) | RI mengacak seluruh vektor regresor, Y tetap |
| p RI tanpa +1 Monte Carlo | benar | q18 `ptwo` = mean(|d| ≥ |o|) |
| 0,40 g diwarisi D131 dan dipakai lagi sesudah hasil P0 × PU diketahui | benar | log deviasi D131, D136 |
| Validasi bukan untuk PGA indeks 3 | benar | `tab_v7_validasi.tex`: MAE dalam satuan MMI, indeks 8 dan 4 |
| Abstrak v7 menyatakan "menurunkan" | TIDAK cocok dengan berkas saat ini | `main.tex:32–33` (26 Nov 22:49) tidak memuat kalimat hasil sama sekali; klaim ada di Kesimpulan :275 |
| Penyangga katalog untuk sensor kanan | tersedia sebagian | `usgs_comcat_m45` s.d. 2025-12-30 (≈19 bln sesudah cutoff); `_lebar` s.d. 2024-12-31 |

Temuan tambahan (bukan dari audit): Kesimpulan v7 :279 mengusulkan "geser seluruh
sejarah zona" sebagai langkah berikut, padahal itu P4 dan sudah dijalankan (q16).
Kalimat D135 "efek terbatas pada KRB" melampaui bukti: dua nilai p di sisi
berbeda ambang tidak menguji beda efek (audit P2); tulis "tidak terlihat di panel
nasional; beda tidak diuji".

## Steps

### Blok A — tanpa luaran, bisa jalan sambil menunggu q18
1. Provenance q18: setelah selesai, cek C1–C6, jumlah tarikan 2.000, semua CSV
   bertanggal run yang sama; tulis manifest (sha256 kode dan input turunan, seed,
   versi Python/numpy/pandas). Uji regresi kecil: SE klaster keseimbangan dengan
   `tile` ≠ `repeat` pada data mainan, harus gagal bila dikembalikan.
2. Dekomposisi stok: ekspor S_i0, F (rangkaian kepala ≥ EN11), dan R (anggota
   pasca-2011 rangkaian pra-2011). Cek: z = 0 di 2011; G − μ = F − E[F] sebelum FE;
   pangsa R di G dan di penyebut IV.
3. Sensor kanan: hitung rangkaian yang jendela GK-nya melewati 2024-05-02 dan
   pangsa Σz² mereka; bangun ulang rangkaian dengan katalog penyangga s.d.
   2025-12 dan bandingkan z (tanpa luaran). Estimasi ulang hanya bila material,
   dengan entri log deviasi dulu.
4. Waktu: daftar gempa M ≥ 5 yang berpindah sisi batas pencacahan bila waktu
   diubah ke WIB/WITA/WIT; tabel per gelombang (butir PODES, redaksi, periode
   ingatan, jadwal lapangan bersumber, cutoff kode). Redaksi dan jadwal yang belum
   dicek di kuesioner = BELUM TERVERIFIKASI.
5. Aliran sampel: 78.569 → 78.237 seimbang → 77.147 berlokasi → KRB 18.819 /
   PU040 7.409; uji ketercakupan vs paparan dan sifat 2011.

### Blok B — sesudah q18
6. Baca D136/D136a menurut aturan terkunci. Label tambahan (bukan perubahan
   aturan): p lead = diagnostik nominal; 0,40 g = warisan D131.
7. Tentukan baris tabel klaim (audit §"Aturan…") dari hasil itu.

### Blok C — eksploratif, perlu entri log deviasi dan keputusan Billy
8. Kontras langsung kelompok PU 2010 yang saling lepas, satu skala per g.
9. Daya uji / MDE terhadap besaran substantif yang ditetapkan Billy lebih dulu.
10. Varian pengukuran 1996 / rolling 15 tahun; lag dalam tahun.
11. RI baru dengan p (1 + k)/(B + 1); uji khusus lead lewat plasebo luaran pra-variasi.
12. Validasi PGA langsung (data stasiun PGA: BELUM TERVERIFIKASI).

### Blok D — naskah (sesudah B)
13. Abstrak dengan hasil dan besaran (KRB dan nasional, sensitivitas 2021);
    judul; kesimpulan (hapus langkah P4 yang basi; batas atas hanya bila didukung).
14. Satu tabel utama P0/P6 × KRB/PU/nasional × semua/tanpa 2021; satu figur
    garis waktu; satu figur estimasi pada skala bersama.

## Verification
Setiap langkah: log dibaca, cek internal lolos, angka dari CSV. Naskah: kompilasi
bersih dan PDF dicek visual.

## Risks
- RAM 8 GB: Blok A langkah 2–3 tidak dijalankan bersamaan dengan q18.
- Langkah 3 bisa mengubah himpunan rangkaian P6, sehingga D136 perlu diulang; itu
  deviasi baru, bukan pengganti D136.
- Blok C seluruhnya dipilih sesudah hasil terdahulu diketahui → eksploratif.
