# Rencana D8: perbandingan estimator DiD lengkap (14 Nov 2026)

Permintaan Billy (14 Nov): "sun abraham, bjs, dcdh, twfe dgn spek wave*province, csdd, atau estimator lainnya. coba lakukan secara deep, detil".

## Tujuan

Mengestimasi efek guncangan ≥ VII pada konflik desa dengan semua estimator DiD utama, pada panel, perlakuan, horizon, dan inferensi yang sama. Dengan begitu perbedaan antarbaris hanya berasal dari estimator (bobot dan pembanding), bukan dari data.

## Data dan perlakuan (tidak berubah dari D3)

- `4. cleandata/d10_panel_paparan_v3.dta`: 69.819 satuan × 7 gelombang (t = 1..7 = 2005..2024).
- **FE**: paparan pertama, dengan sensor. Kohort 2008/2011/2018/2021/2024 = 28/458/540/291/88 satuan.
- **AB**: menyerap. Kohort 28/565/540/314/90.
- Satuan yang dibuang mengikuti d10.
- Luaran: perkelahian massal (0/1) di gelombang itu.

## Dua struktur pembanding

- **N (nasional)**: efek tetap satuan + gelombang. Pembandingnya semua satuan yang belum atau tidak pernah terguncang di Indonesia.
- **P (provinsi)**: efek tetap satuan + provinsi × gelombang. Pembandingnya hanya satuan di provinsi yang sama.

## Estimator (masing-masing untuk N dan P bila didukung)

| Estimator | Paket | Pembanding | Catatan |
|---|---|---|---|
| TWFE statis | reghdfe | semua yang D = 0 | rujukan "naif"; termasuk perbandingan terlarang |
| TWFE studi peristiwa | reghdfe, semua dummy waktu relatif kecuali −1 | sama | |
| Sun & Abraham (2021) | eventstudyinteract | tidak pernah terguncang | IW |
| Wooldridge (2021) ETWFE | reghdfe, sel kohort × gelombang | belum + tidak pernah | numerik sama dengan imputasi |
| Gardner (2022) dua tahap | manual (reghdfe tahap 1) | sama | numerik sama dengan BJS (cek) |
| Borusyak et al. (2024) | did_imputation | sama | |
| Callaway & Sant'Anna (2021) | csdid long2, notyet dan never | nasional saja | versi provinsi = dCdH P (aljabar sama) |
| de Chaisemartin & D'Haultfœuille | did_multiplegt_dyn | N dan trends_nonparam(prov) | |
| Stacked (Cengiz et al. 2019; Wing et al. 2024) | reghdfe dengan bobot Q | pembanding bersih: G = 0 atau G > g+2 | efek tetap satuan×sub dan gelombang×sub (N) atau provinsi×gelombang×sub (P) |
| LP-DiD (Dube et al. 2025) | lpdid, rw | pembanding bersih (belum diperlakukan) | absorb(prov#t) untuk P |

Diagnostik (sampel penuh saja):
- twowayfeweights, type(feTR): bobot negatif TWFE N;
- versi P dengan dummy provinsi × gelombang sebagai kontrol sel, bila bisa;
- bacondecomp pada panel AB seimbang (efek tetap satuan + gelombang).

## Horizon dan konvensi

- ℓ = 0, 1, 2 = gelombang ke-ℓ sesudah gelombang pertama yang melihat guncangan.
- Lead k = −2, −3 relatif ke gelombang −1 dengan konvensi studi peristiwa biasa, yaitu (Y_k − Y_{−1}) T − C:
  - dCdH placebo_l = k = −1−l;
  - csdid long2 Tm_l;
  - TWFE, SA, stacked, dan LP-DiD langsung.
- Lead BJS memakai acuan lain (semua periode tak terperlakukan sebelumnya), sehingga diberi label sendiri.
- Statis: rata-rata pasca, bila estimator memberikannya.

## Inferensi

- Klaster kabupaten 2005, dari perintahnya.
- Inferensi yang dipegang: jackknife buang-satu-gempa.
  - Semua satuan diperlakukan yang guncangan penentunya episode e dibuang, satu episode setiap kali; FE 10 episode, AB 11.
  - CV3 hanya atas replikat yang menyumbang (|b_−e − b| > 1e-8).
  - t(E* − 1), dengan E* = gempa yang menyumbang ≥ 20 satuan diperlakukan teramati (= 7, aturan D4).

## Aturan baca (sama dengan D4, dipatok sebelum run)

Sebuah sel estimator × pembanding × desain × ℓ ∈ {0, 1} dihitung sebagai bukti efek kausal hanya bila keempat syarat ini terpenuhi:
1. p Wald pra-tren > 0,10, untuk lead −2 dan −3 bersama dengan kovarians jackknife, atau lead −2 saja bila hanya itu yang ada;
2. MDE pra-tren = (t.975 + t.80) × SE lead −2 ≤ |efek|;
3. selang efek tidak memuat nol sesudah BH q = 0,10 atas semua sel efek D8;
4. tanda efek tetap di setiap replikat buang-satu-gempa.

Estimator tanpa lead yang sebanding (BJS, Gardner, ETWFE) dinilai dengan lead BJS dan diberi tanda. Semua sel dilaporkan.

## Langkah

1. Entri log deviasi D8 (sebelum run).
2. `d21_estimator_lengkap_v3.do`: argumen desain dan episode yang dibuang; satu berkas .dta per run.
3. `d21_jalan.sh`: menjalankan 23 run (FE 1 + 10, AB 1 + 11) dalam batch paralel di latar belakang.
4. `d22_ringkas_estimator_v3.py`:
   - gabungan, CV3, aturan baca;
   - cek kesamaan aljabar: BJS = Gardner = ETWFE; CS notyet = dCdH N; LP-DiD rw dibandingkan dengan CS;
   - tabel CSV dan TeX, gambar studi peristiwa per estimator.
5. PDF penjelasan (Indonesia), `quality_reports/penjelasan_estimator_did/`.
6. Log sesi dan memori.

## Risiko

- Waktu run: sekitar 10 menit per run, jadi sekitar 1 jam bila 4 berjalan paralel.
- eventstudyinteract pada panel tak seimbang (sensor FE) berada di luar teori Sun–Abraham; dicatat.
- Tumpukan stacked sekitar 2 juta baris.
- lpdid dan twowayfeweights dengan efek tetap provinsi × gelombang mungkin gagal; kegagalan dicatat, bukan disembunyikan.
