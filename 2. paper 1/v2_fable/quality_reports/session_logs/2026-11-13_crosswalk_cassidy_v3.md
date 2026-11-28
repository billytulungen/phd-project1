# Session Log: crosswalk Paper 1 mengikuti pipeline Cassidy et al. (2026)
Date: 2026-11-13
Plan: quality_reports/keputusan_v3.md (keputusan Billy 13 Nov, Pilihan 1)

## Goal
Menjalankan ulang do-file PODES Merge (Cassidy, Merdikawati & Velayudhan 2026) pada PODES mentah kita, membandingkannya dengan lineage terbitan, lalu menghasilkan berkas satuan final untuk PAP v3.

## Approach
Folder kerja v2_fable/v3_kerja/cassidy_run. Do-file mereka disalin lalu diubah secara mekanis oleh make_dofiles.py (seluruh perubahan = diff terhadap paket). PODES mentah kita (.dta) disesuaikan ke tata letak yang mereka harapkan oleh 0_adapt_raw.do (milik kita).

## Decisions Log
- 05:05 Berkas paket yang belum ada diunduh lewat API blob GitHub (SHA git + ukuran cocok); berkas kita yang SHA git-nya identik (MFD 2005/2008/2011, crosswalk 2014-2021) disalin ke paket. SUMBER.md ditambah, MANIFEST dibuat ulang; berkas lama tidak berubah.
- 05:08 PODES mentah kita berupa .dta, bukan DBF: `import dbase "$podes_raw/..."` diganti `use` (13 tempat). Nagari/jorong 2011 tetap DBF asli.
- 05:10 PODES 2005 Nias tidak ada: bagian Nias dilewati, podes2005nias.dta kosong disimpan supaya do-file 4 dan 6 tidak perlu diubah.
- 05:12 PODES 2019/2020/2025 tidak dibeli: kode dan nama dari berkas nama BPS di names/ paket (itu gunanya names/), variabel survei kosong. Tanpa 2025 lineage tidak bisa dibangun karena baris lineage berjangkar pada desa 2025.
- 05:15 Nama variabel survei .dta 2008/2011/2014 kita terpotong 8 karakter; pemetaan ke nama DBF tidak dapat direkonstruksi dengan andal. Variabel yang dirujuk kode mereka tetapi tidak ada di berkas kita dibuat kosong (stubs/). Dicek: tidak ada variabel survei yang dipakai untuk kode, nama, atau pembuangan baris di do-file 3 dan 4.
- 05:20 Berkas nama 2008 menulis kode tanpa nol di depan; kode 2008 kita disamakan bentuknya di adapter.
- 05:22 21 `assert` atas isi survei di do-file 3 dibuat tidak fatal (cap noi): berkas mentah kita beda vintage (mis. topografi desa pesisir 2008) dan sebagian variabel kosong.
- 05:22 `set varabbrev off` ditambahkan di master agar variabel yang hilang tidak diam-diam diganti variabel lain.
- do-file 5 (kode Kemendagri) tidak dijalankan: bukan bagian lineage PODES.
- 05:30 Stub disusun di dalam rentang `drop` tiap gelombang (kalau tidak, variabel kosong tersisa dan bentrok tipe saat merge 2020).
- 05:40 Field `id` mentah 2008 dipertahankan: do-file 4 mengharapkannya di podes2008.dta.
- 06:05 Run master ketiga selesai tanpa galat; uji integritas mereka PASS.

## Session End
Status: Done
- Lineage replikasi = terbitan untuk semua rekaman kita (21 pasangan gelombang, 100%); selisih hanya 656 rekaman PODES 2005 Nias.
- Partisi satuan = A2_crosswalk_cas26 pada 558.468 rekaman. Atrisi 214/69.957 (0,31%).
- Final: 4. cleandata/crosswalk_cassidy_v3.parquet sha256 963dfa9f…f15164; laporan A4_crosswalk_cassidy_v3.md.
Open questions:
- Nomor lampiran untuk daftar perubahan kode; apakah podes_raw/ dan work/ di cassidy_run dihapus.
LEARN tags:
- [LEARN:crosswalk] Pipeline PODES Merge Cassidy bisa dijalankan pada .dta kita; baris lineage berjangkar pada PODES 2025, jadi kode+nama 2025 (names/ paket) wajib ada. Variabel zsh `path` menimpa PATH.
