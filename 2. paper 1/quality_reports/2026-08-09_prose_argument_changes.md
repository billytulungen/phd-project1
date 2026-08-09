# main.tex: perubahan yang BUKAN sekadar tukar angka

Tanggal: 2026-08-09
Sumber angka: run Tier-B penuh `00_master_paper1_nb2005__8_Aug_2026_21-13-59.log`
plus perbaikan B2.5/B4.5 pasca-run. Seluruh 25 tabel `\input` sudah tersinkron ke
`6. paper/tables/` (checksum cocok).

**Status: TIDAK ADA prosa yang diubah.** Dokumen ini hanya mencatat. `main.tex`
masih bertanggal 30 Juli dan belum disentuh.

Perubahan yang murni tukar-nilai (klaim kualitatifnya tetap benar setelah angkanya
diganti) tidak didaftar di sini; itu pekerjaan mekanis yang menyusul setelah
keputusan framing.

---

## A. Dua pernyataan yang FAKTUAL SALAH di dalam tabel yang di-generate

Keduanya teks yang di-hardcode di do-file pengekspor, bukan hasil hitungan, dan
keduanya dibantah oleh angka di tabel yang sama.

### A1. `tab_staggered_windowed_nb2005.tex`, catatan tabel

Berbunyi: *"while the definition-stable \emph{warga} outcome passes cleanly."*

Barisnya sendiri melaporkan warga joint Wald **χ²(15)=29.4, p=0.014** — menolak
pada 5%. Catatan itu salah.

### A2. `tab_estimator_comparison.tex`, baris "Pre-trend checks"

Berbunyi: *"CS Pre\_avg n.s.; SA leads n.s.; dCdH joint placebo n.s."*
Di-hardcode di `11_export_estimator_comparison_nb2005.do:972`; empat baris
kemudian, `:979`, do-file yang sama mencetak **`CS Pre_avg p=0.0001`**.

**Tapi ini bukan sekadar salah ketik, dan inilah temuan substantifnya:** kedua
angka benar untuk spesifikasi masing-masing.

| Spesifikasi csdid | CS Pre_avg komposit |
|---|---|
| `long2` (tabel staggered utama) | −0.0077, **p = 0.33** (tidak menolak) |
| tanpa `long2` (pengekspor estimator comparison) | **p = 0.0001** (menolak keras) |

**Verdict pre-trend bergantung pada opsi `long2`.** Itu harus diputuskan dan
diungkapkan, bukan diselesaikan dengan memperbaiki teks footer. Terkait
[[project_long2_migration]].

dCdH joint placebo: warga p=0.0864, komposit p=0.0561. "n.s." pada 5% secara teknis
benar tetapi tipis, dan layak disebut angkanya alih-alih dilabeli n.s.

---

## B. Pertahanan pre-trend: asimetrinya hilang, DAN df-nya berubah

Prosa di L159-163, L808-818, L871-881, L1145-1167, L1183-1200 (catatan gambar),
L1386-1410, L1679-1683, L1717-1720, L2273-2280, L3295-3297, L3326-3327.

| | Prosa sekarang | Run 2026-08-09 |
|---|---|---|
| Joint Wald komposit | χ²(**10**) = 22.9, p = 0.007 | χ²(**15**) = 42.9, p = 0.000 |
| Joint Wald warga | χ²(**10**) = 13.4, p = 0.15, **"passes"** | χ²(**15**) = 29.4, **p = 0.014, MENOLAK** |
| Average lead | −0.0062 (p=0.40) / −0.0065 (p=0.35) | −0.0077 (p=0.33) / −0.0038 (p=0.56) |
| Lead t−2 | +0.029, p = 0.001 | komposit **+0.0138\*\***, warga +0.0077 |

**Kenapa bukan tukar angka:** seluruh arsitektur argumen bertumpu pada asimetri
"komposit menolak, warga lolos", dan asimetri itu tidak ada lagi. Kalimat seperti
*"read 'warga passes its pre-trend test' as evidence in its own right"* (L1167) dan
*"the warga series passes the joint pre-trend test cleanly"* (Kesimpulan, L2273-2280)
tidak punya dasar. Derajat kebebasan juga berubah 10 → 15, jadi setiap kutipan
"χ²(10)" salah bahkan sebelum angkanya dibahas.

**Ini keputusan yang Anda tunda.** Empat opsi framing masih terbuka dan tidak
bisa diselesaikan secara mekanis.

---

## C. Headline magnitude: naik ~36%, dan basisnya berubah

Abstrak L83-84, Pendahuluan L144-147, Kesimpulan L2260-2263, plus L970-980, L991,
L999, L1746-1747.

| | Prosa sekarang | Run 2026-08-09 |
|---|---|---|
| CS komposit ATT | −0.0108 = **1.1 pp** | **−0.0150 = 1.5 pp** |
| SE, p | 0.0055, p = 0.049 | 0.0043, **p = 0.000** |
| N | 217,506 | **227,045** |
| Basis pra-paparan | 4.8% | **6.1%** (pre-treatment mean, ever-treated) |
| Rasio terhadap counterfactual | 22% | **≈ 25%** |

**Kenapa bukan tukar angka:**
1. Basis 4.8% tidak cocok dengan kandidat mana pun di tabel sekarang (pooled 0.026,
   pre-treatment ever-treated 0.061). Sebelum mengganti angkanya harus dipastikan
   dulu basis mana yang dimaksud penulis, kalau tidak rasio 25% itu mengarang.
2. Bingkai *"the 95 percent interval only just excludes zero"* (L971) menggambarkan
   p = 0.049. Estimasinya sekarang p < 0.001. Kalimat itu harus dibuang, bukan
   diperbarui angkanya.

---

## D. Jumlah gempa: 26 → 19, dan inferensi tingkat-event membalik

Prosa di L1272, L1281, L1304-1307, L1345-1346, L1377, L1710-1711, L2804-2827.

| | Prosa sekarang | Run 2026-08-09 |
|---|---|---|
| Jumlah event | **26** | **19** |
| Treated-village-weighted ATT | −0.017, "marginal at 10 percent" | **−0.0242 (0.0102), p = 0.009** |
| Equal-event mean | −0.007 (p = 0.58) | −0.0148 **[p = 0.34]** |
| Hitungan tanda | "15 of 26" | **12 of 19** |
| Stacked, event-clustered | — | −0.0237 (0.0100), p = 0.030, 19 klaster |

**Kenapa bukan tukar angka:** setiap "of 26" dan setiap hitungan tanda harus
DIHITUNG ULANG, bukan diskalakan. Lebih penting lagi, arah argumennya membalik:
paper sekarang menyajikan inferensi tingkat-event sebagai **kelemahan** yang
diungkap jujur ("marginal at 10 percent"). Pada angka sekarang, treated-weighted
ATT signifikan pada **1%**. Bagian "Taking Stock" dan "Limitations" perlu ditulis
ulang ke arah yang berlawanan dari sekarang.

Catatan: 26 → 19 bukan kehilangan data. Perbaikan bug membuat lebih banyak desa
sudah terpapar sebelum panel mulai, sehingga bukan lagi *first*-treated, dan
beberapa event jatuh di bawah ambang ≥20 desa in-sample.

---

## E. Perpindahan spasial: kolom 3 membunuh seluruh cincin

`tab_displacement_nb2005.tex`, prosa L1211, L1220-1223, L2838-2841.

| Cincin | Prosa sekarang | Kolom 1 baru | **Kolom 3 (prov×wave FE, klaster kabupaten)** |
|---|---|---|---|
| 0-25 km | −0.0076 | **−0.0101\*\*\*** | −0.0024 (n.s.) |
| 25-50 km | −0.0037 | −0.0048\*\* | +0.0016 (n.s.) |
| 50-100 km | −0.0082 | **−0.0099\*\*\*** | −0.0051 (n.s.) |

N = 212,016 (prosa menyebut "the 35,112 villages" — hitungan desa perlu dicek ulang).

**Kenapa bukan tukar angka:** efeknya menguat di kolom 1 tetapi **hilang seluruhnya**
di bawah province×wave FE. Paper belum pernah menyatakan kesimpulannya di bawah
spesifikasi itu, hanya membiarkannya di tabel. Argumen "the decline does not
displace" harus menyatakan pendiriannya di spesifikasi paling ketat.

---

## F. Keseimbangan pra-perlakuan memburuk

`tab_balance_nb2005.tex`, prosa L903-907.

Prosa: *"the largest are 0.147 (health centers) and −0.094 (household electricity)"*,
di bawah ambang konvensional 0.25.

Sekarang: sekolah dasar **0.197**, jarak ke ibu kota kabupaten **−0.169**, pos polisi
**0.157**, jalan aspal **0.153**, populasi 0.102, jumlah rumah tangga 0.095.

**Kenapa bukan tukar angka:** variabel yang disebut sebagai "terbesar" sudah bukan
yang terbesar, dan magnitudonya naik hampir sepertiga. Masih di bawah 0.25, jadi
klaimnya bertahan, tetapi daftar contohnya harus diganti dan nada "reassuring"-nya
ditinjau. Ini juga berinteraksi dengan bagian pre-trend, karena kontrol
baseline×wave dipilih justru untuk menangani ketidakseimbangan ini.

---

## G. Gradien intensitas: sekarang di vintage yang benar

`tab_robust_mmi_nb2005.tex`, prosa L1112-1113, L1121-1124, L1131-1132.

Desa pernah-terpapar sekarang **8,085 / 3,207 / 1,436** untuk MMI≥V/VI/VII, dan
angka ini kini **cocok persis** dengan `M2b_intensity_gradient_p2005` (jalur
independen). Sebelum 2026-08-09 tabel ini dibangun dari
`4. cleandata/mmi_event_raw.csv` (5 Mei, ber-anchor 2003), yaitu vintage exposure
yang tidak dipakai tabel lain mana pun di paper.

**Kenapa perlu perhatian:** angka gradien di prosa sekarang berasal dari vintage
yang sudah tidak ada. Harus dibaca ulang seluruhnya dari tabel baru, dan klaim
dose-response monoton diperiksa ulang, bukan diasumsikan bertahan.

---

## H. Yang tidak ter-regenerate otomatis dan harus dicek satu per satu

**12 blok `tabular` yang diketik tangan di dalam `main.tex`** (rentang baris
terverifikasi masih akurat karena `main.tex` belum berubah sejak 30 Juli):

L614-647 (`tab:descriptive`), L2402-2446 (`tab:group_att`), L2697-2735
(`tab:acled_events`), L2748-2780 (`tab:placebo_admin`), L3000-3019
(`tab:dropaceh_g6`), L3045-3064 (`tab:slopebalance`), L3244-3270
(`tab:altmmi_nb2005`), L3398-3451 (`tab:badcontrol`), L3478-3496 dan L3520-3549
(mekanisme pre-trend-failed), L3598-3627 (`tab:covtrends`), L3819-3838
(`tab:honestdid_nb2005`).

Nol do-file yang menulis blok-blok ini. `tab:group_att` (ATT per kohort) dan
`tab:honestdid_nb2005` paling berisiko karena keduanya bergerak bersama estimasi
utama.

**Selain itu:** `tab_spatial_placebo_nb2005.tex` ada di `5. output/tables/` tetapi
tidak pernah disalin ke `6. paper/tables/` dan tidak pernah di-`\input`. Angka
placebo spasial dibawa sebagai prosa di L3125-3153, jadi harus dibaca ulang manual
dari tabel itu.

---

## H2. Dua jumlah klaster kabupaten untuk geografi yang sama

- Catatan `tab_main_windowed`: **350** klaster kabupaten (sampel N=292.712).
- `tab_robust_cluster`: **320** klaster kabupaten (sampel N=227.045),
  plus 32.435 klaster desa dan 28 provinsi.

Keduanya bisa benar karena sampelnya berbeda (episodik vs csdid-estimable), tetapi
paper tidak boleh mengutip dua jumlah klaster untuk geografi yang sama tanpa
menjelaskan sebabnya. Angka lama di audit 5 Agustus (324) sudah tidak berlaku.

---

## C2. Outcome primer bukan yang dikira paper (ditambahkan 2026-08-09 malam)

Ini bukan perubahan angka melainkan perubahan **apa yang diukur**, dan ia
menyentuh setiap kalimat di bagian C.

`conflict_any` dideskripsikan di paper sebagai konflik komunal, dan variabelnya
sendiri berlabel *"APAPUN jenisnya (union semua tipe)"*. Keduanya tidak bisa
sama-sama benar, dan yang benar adalah yang pertama: ia union sub-tipe **komunal**.
Masalahnya, di gelombang 2005 `conflict_intergroup` justru gate telanjang, jadi
outcome primer **luas di gelombang penjangkar dan sempit sesudahnya**.

Wedge terukur pada panel: 0% (2005) → 11,7% (2008) → 23,7% (2018) → **33,7% (2024)**.

| | Sepanjang panel |
|---|---|
| `conflict_any` | 0.0239 → 0.0187 (**−22%**) |
| `conflict_gate` | 0.0239 → 0.0282 (**+18%**) |

**Kenapa ini bukan tukar angka:** penurunan konflik yang jadi latar seluruh
narasi paper sebagian besar adalah definisi yang menyempit. Dan efek gempanya
sendiri mengecil ketika diukur dengan outcome yang stabil:

| Outcome | CS ATT | Relatif terhadap basis |
|---|---|---|
| `conflict_any` | −0.0150 (0.0043) | **−58,5%** |
| `conflict_gate` | −0.0093 (0.0045) p=0.040 | **−29,8%** |

Klaim "about 22 percent of the treated counterfactual" (L145-147, L2261-2262)
karena itu bukan hanya perlu diperbarui angkanya; besaran relatifnya sendiri
bergantung pada pilihan outcome yang selama ini tidak disadari sebagai pilihan.

**Sisi yang menguntungkan paper, tetapi belum boleh dipakai.** Komunal turun
sementara non-komunal NAIK (+0.0059, p=0.011), jadi yang terjadi bukan penekanan
kekacauan sosial umum melainkan pergeseran sasaran — persis yang dibutuhkan klaim
spesifisitas antar-kelompok. **Tetapi pre-trend `conflict_noncom` menolak
p=0.0005 dengan `Pre_avg` sebesar ATT-nya.** Ini hipotesis, bukan bukti, dan
tidak boleh masuk paper sebagai temuan tanpa desain yang menanganinya.

**Yang TIDAK berubah:** gate tidak memperbaiki pre-trend (jointWald p=0.0006).
Jadi C2 tidak menawarkan jalan keluar untuk bagian B; keduanya masalah terpisah.

Sumber: `2. log/zz_gate_outcome_battery.log` (master B6.4).

---

## I. Utang teknis yang terungkap, di luar angka

1. **Tidak ada langkah salin otomatis** `5. output/tables` → `6. paper/tables`.
   Didokumentasikan sebagai manual di `REPLICATION.md:71-79`. Itulah sebabnya paper
   membawa angka pra-6-Agustus selama tiga hari tanpa ada yang menyadari. Usul:
   tambahkan langkah salin + guard checksum, atau terima manual tetapi tambahkan
   pemeriksaan checksum di master.
2. **`replication_package/paper/tables/`** adalah fork ketiga yang lebih tua
   (14-27 Juli, era pra-perbaikan bad-control) dengan `main.tex` sendiri.
   **Sengaja TIDAK disentuh**: menimpa tabelnya sementara `main.tex`-nya tetap
   vintage Juli akan menghasilkan paket replikasi hibrida yang tidak konsisten
   dengan dirinya sendiri. Perlu keputusan tersendiri.
3. Klaim "hand-polished" untuk `6. paper/tables/` ternyata **tidak berdasar**:
   20 dari 25 byte-identical dengan output pra-run, dan satu-satunya perbedaan
   struktural (`tab_staggered_windowed`, label df di dalam baris) justru
   melestarikan "χ²(10)" yang sekarang salah. Konvensi salin-tangan itu bisa
   dipensiunkan.
