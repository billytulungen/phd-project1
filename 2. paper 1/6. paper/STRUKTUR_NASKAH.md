# Struktur Naskah Paper 1

Diperbarui 2026-09-05. Empat berkas, tiga peran. Jangan menyunting dua berkas
untuk hal yang sama; lihat kolom "sumber kebenaran".

| Berkas | Peran | Ikut submit? | Halaman |
|---|---|---|---|
| `paper1_journal.tex` | **Naskah submit.** Badan teks + apendiks daring. | Ya, keduanya | 42 badan teks + 86 apendiks (13 seksi A--M) |
| `paper1_supplement.tex` | **Tier permintaan wasit.** Tidak dilampirkan saat submit; disiapkan kalau editor atau wasit meminta, dan ikut paket replikasi. | Tidak | 13 |
| `paper1_dissertation.tex` | **Versi lengkap** untuk disertasi. Sengaja panjang; jangan dipotong mengikuti versi jurnal. | Tidak | 175 |
| `main.tex` | Warisan. Fungsinya kini tertutup oleh versi jurnal dan disertasi. | Tidak | 160 |

## Apa yang masuk ke mana, dan kriterianya

**Badan teks jurnal (62 halaman).** Argumen, hasil, dan setiap caveat pada titik
pembaca meragukannya. Empat caveat sengaja ditahan di badan teks meski
rencana pemotongan menyarankan dipindah: pre-tren pencurian yang gagal
(-0,043, p = 0,04), pengakuan bahwa efeknya sebagian besar antar-provinsi,
angka 22,9 dan 11,3 persen untuk patahan definisi 2008, dan paragraf vonis
tren provinsi.

**Apendiks daring (95 halaman, 14 seksi, ikut submit).** Bahan yang dibutuhkan
wasit untuk menilai klaim: seluruh baterai robustness, asumsi identifikasi
kontras komposisi, HonestDiD, inferensi tingkat peristiwa, keseimbangan
pra-perlakuan, harmonisasi batas desa, MMI dari PGA, placebo artefak
pelaporan, ATT per kohort, gambar event study, dan pengkodean penuh peristiwa
ACLED.

**Suplemen permintaan (16 halaman, 8 seksi, TIDAK ikut submit).** Kriterianya:
tidak ada klaim di paper yang bergantung padanya. Isinya eksplorasi
heterogenitas yang paper tidak klaim teridentifikasi, proksi mekanisme yang
dilaporkan tidak konklusif, dan catatan mengapa satu sumber data alternatif
tidak bisa jadi pembanding.

| Seksi | Isi | Alasan tidak ikut submit |
|---|---|---|
| S1 | Heterogeneity in the Conflict Response | eksplorasi heterogenitas |
| S2 | Communication Infrastructure | proksi mekanisme, tidak konklusif |
| S3 | Social Capital | proksi mekanisme, tidak konklusif |
| S4 | Heterogeneity on the Definition-Stable Outcome | eksplorasi heterogenitas |
| S5 | SNPK/NVMS: Why It Cannot Corroborate | hasil negatif tentang sumber data |
| S6 | Polarization Heterogeneity in Full | eksplorasi heterogenitas |

**Dua seksi sempat salah ditaruh di sini dan sudah ditarik kembali** (2026-09-05,
setelah pembacaan koherensi): *Covariate Trajectories* dan *Capacity Inputs
Treated as Outcomes*. Keduanya melanggar kriteria: badan teks menjanjikan bukti
trajektori kovariat, dan pendahuluan serta kesimpulan sama-sama mengutip
kegagalan uji guardianship sebagai tanda kredibilitas. Kalau buktinya ditahan,
wasit membaca kesimpulan tanpa bisa memeriksanya. Keduanya kini di apendiks
daring yang ikut submit.

**Pelajarannya, dan ini aturan tambahan:** kriteria "tidak dirujuk badan teks"
tidak cukup. Yang benar adalah "tidak ada klaim di badan teks yang buktinya
hanya ada di sini". Seksi boleh dirujuk sekali dari badan teks dan tetap layak
masuk suplemen, asalkan yang dirujuk itu detail di balik hasil yang sudah
dinyatakan dan dibuktikan di teks yang disubmit.

Badan teks merujuknya sebagai "Supplementary Material Section~S2" dan
seterusnya, enam rujukan seluruhnya. Suplemen memakai paket `xr` dengan
`\externaldocument{paper1_journal}`, jadi rujukan silangnya ke naskah utama
tetap terselesaikan. **Kompilasi `paper1_journal.tex` lebih dulu**, baru
suplemen, supaya berkas `.aux`-nya tersedia.

## Disertasi wajib superset

Diperiksa 2026-09-05 dan sekarang benar: setiap tabel yang dipakai versi jurnal
atau suplemen ada di disertasi (nol yang kurang). Dua kekurangan nyata ditemukan
dan sudah ditambal, yaitu seksi Composition by Cohort berikut tabelnya, dan
pembahasan polarisasi yang tabelnya sudah ada tetapi prosanya belum.

Empat label apendiks hanya ada di versi jurnal (`app:comp_assumption`,
`app:designdetail`, `app:het_detail`, `app:pretrend_families`). Itu artefak
penataan, bukan isi yang hilang: di disertasi materinya tetap inline di badan
teks, dan keempatnya sudah diverifikasi ada.

**Aturan yang harus dijaga:** apa pun yang masuk ke versi jurnal atau suplemen
harus ada padanannya di disertasi. Cek cepatnya:

```
comm -23 <(cat <(grep -oE "tables/[a-z0-9_]+\.tex" paper1_journal.tex) \
               <(grep -oE "tables/[a-z0-9_]+\.tex" paper1_supplement.tex) | sort -u) \
         <(grep -oE "tables/[a-z0-9_]+\.tex" paper1_dissertation.tex | sort -u)
```

Keluaran kosong berarti disertasi masih superset.

## Kalau menambah bahan baru

Tanyakan satu hal: apakah ada klaim di badan teks yang bergantung padanya?
Kalau ya, apendiks daring. Kalau tidak, suplemen. Kalau ia menopang argumen
itu sendiri, badan teks.

## Catatan 2026-09-21: penyegaran disertasi + suplemen

Naskah jurnal direvisi besar hari ini (outcome utama = gate `conflict_gate`; modul
kejahatan 7 gelombang, N komposisi 300.018; judul baru "Earthquakes and Communal
Conflict: Collective Violence Falls, Ordinary Crime Does Not"). Disertasi dan
suplemen disejajarkan ke sana. Cek superset dijalankan ulang dan **kosong**: delapan
tabel yang sempat kurang (`tab_gate_primary`, `tab_gate_shocklevel`,
`tab_crime_bywave`, `tab_covariate_estimators`, `tab_mech_summary`,
`tab_ndis_spillover`, `tab_onset_vs30`, `tab_spatial_placebo`) kini ada di disertasi.

Halaman terkompilasi hari ini: jurnal 115 (badan + apendiks daring), suplemen 110,
disertasi 225. Gate angka prosa (`1. dofiles/coverage/check_prose_numbers.py`)
sekarang memeriksa ketiga berkas secara default.

Label yang hanya ada di jurnal dan dipetakan ke padanan disertasi: `subsec:preferred`
di jurnal = seksi gate, di disertasi seksi gate berlabel `subsec:gate` dan
`subsec:preferred` tetap menunjuk estimasi komposit; `app:level_detail`,
`app:estimator_detail`, `app:mech_narrative`, `app:comp_assumption`,
`app:pretrend_families`, `app:onset_full`, `app:het_detail` semuanya berlabel inline
di badan disertasi.

---

## Pemangkasan 2026-09-21/22

Badan teks dipangkas **48 -> 42 halaman** dengan MEMINDAHKAN, bukan menghapus.
Target penulis 32--38 tidak tercapai dan agen berhenti di 42 dengan alasan yang
benar: sisa blok yang cukup besar untuk menutup selisih adalah Pendahuluan dan
Kerangka Konseptual, yang merupakan argumen, bukan detail, dan tidak ada di daftar
pindah.

Dua apendiks baru: `app:data_detail` (Data and Exposure Detail) dan
`app:onset_detail` (The First-Time Margin: Design Detail). Apendiks daring kini 13
seksi.

**Aturan yang dipegang saat memangkas, dan harus dipegang lagi kalau dilanjutkan:**
setiap pemindahan meninggalkan satu kalimat di badan teks yang menyatakan hasilnya
dan menunjuk ke apendiks, sehingga tidak ada klaim kehilangan jejak buktinya. Dan
**konsesi paper tetap di badan teks, utuh** -- aritmetika daya uji pre-trend,
perbandingan HonestDiD yang menunjukkan gate tidak lebih baik, input mekanisme yang
menunjuk berlawanan, dan caveat misklasifikasi. Diverifikasi ulang setelah
pemangkasan: keempatnya ada sebelum `\appendix`.

Catatan struktural: preamble memuat `endfloat`, jadi seluruh tabel dan figur sudah
di belakang. Memindahkan tabel tidak menghemat halaman badan teks sama sekali --
hanya prosa yang menghemat.
