# Rencana: paket replikasi naskah v8 dalam satu folder

Date: 2026-12-02 (diminta Billy 1 Des 2026: "nanti semua dofile, logfile, dll dikumpulkan dalam folder tersendiri agar gampang kalau dicari untuk menjadi replication package")

## Goal
Semua kode, log, tabel, dan gambar yang menghasilkan setiap angka di naskah v8 berada dalam satu folder dengan standar AEA Data Editor. Folder ini harus bisa dijalankan dari satu master tanpa langkah manual.

## Kapan
Sesudah tahap mekanisme SUSENAS (q50b) dan audit waktu (q51) selesai dan masuk naskah. Dengan begitu skrip-skrip itu ikut terkumpul dan paket cukup disusun sekali.

## Keputusan Billy (2 Des 2026)
- "jangan disimpan di v2_fable. harus di tempat paper 1. yang lama disimpan di arsip."
- **Lokasi paket:** folder standar Paper 1 (`2. paper 1/1. dofiles`, `2. log`, `4. cleandata`, `5. output`, `6. paper`), sesuai CLAUDE.md Paper 1 §12.
- **Arsip:** `2. paper 1/arsip/`.
  - `arsip/2026-11-08_desain_episode_global/`: isi lama root (1. dofiles, 2. log, 3. temp, 4. cleandata, 5. output, 6. paper, output/, README.md lama, quality_reports lama yang bukan milik v8). PAP v1 beserta hash-nya ikut diarsipkan utuh dan tidak diubah.
  - `arsip/v2_fable/`: seluruh v2_fable, dipindah SESUDAH paket terbukti berjalan bersih dari awal.
- **Urutan wajib:**
  1. Paket disusun dan diuji di folder sementara `2. paper 1/_paket_v8_staging/`.
  2. Hash keluaran harus sama.
  3. Isi lama root dipindah ke arsip.
  4. Staging dipindah ke folder standar.
  5. v2_fable dipindah ke arsip.
  6. Master dijalankan sekali lagi dari lokasi akhir.
- **Berkas root yang masih dibaca v8 disalin ke paket sebelum pengarsipan:** `1. dofiles/indonesia/02_podes/02a_bersih_podes.py`, `4. cleandata/podes_desa_{gelombang,tambahan}.parquet`, dan pembangunnya. `00. input/` (symlink data mentah) tetap di tempat.
- `.claude/`, `CLAUDE.md` dan `00. input/` tidak diarsipkan. CLAUDE.md Paper 1 diperbarui supaya menunjuk ke desain v8.

## Struktur folder (di root Paper 1 sesudah pemindahan)
```
README.md          data availability statement, computational requirements, program list, table/figure map (template AEA)
CLAUDE.md          diperbarui ke desain v8
00. input/         symlink data mentah (tetap, hanya baca)
1. dofiles/        00_master.sh, config.py/config.do; 01_data_build/, 02_analysis/, 03_tables_figures/
2. log/            satu log per langkah dari run bersih terakhir
3. temp/           perantara (dikosongkan sesudah run)
4. cleandata/      data bersih terbatas (tidak didistribusikan; dibangun ulang oleh 01_data_build)
5. output/         tables/, figures/ (salinan yang dipakai naskah)
6. paper/          main.tex, appendix.tex, references.bib, bangun.sh, main.pdf
quality_reports/   log_deviasi_v3.md, PAP + hash, manifest.csv, session_logs/, plans/
arsip/             2026-11-08_desain_episode_global/, v2_fable/
```

## Steps
1. **Trace dependencies mechanically, back from the manuscript.**
   - Inputs: every `\input{tables/...}`, `\includegraphics{figures/...}` and `angka_v8.tex` macro → its producer script (r06, q49*, q53) → the input files of that script → the scripts that write those files.
   - Recurse down to raw data in `00. input/`.
   - Output: `docs/manifest.csv` with columns script, role, inputs, outputs, log, and the table/figure/paragraph it feeds.
   - Scripts not on any path (designs c/d/p, v3–v7) are NOT included.
2. **Copy into staging first.** Old content is moved to the archive only after the hashes match (see the order above). Archiving uses `mv` within the same disk, never deletion.
3. **Normalize paths in the copies.** One root in `config`; no absolute paths outside it. The external-drive dependency (ShakeMap rasters, Tier A) is stated in the README.
4. **Write `00_master.sh`** in the manifest order, with the gates (`cek`/`assert`) left active.
5. **Clean end-to-end run** from the package folder. Compare the sha256 of every table and of `angka_v8.tex` against the files the manuscript uses now; any difference is reported, not patched.
6. **README** following the AEA template:
   - data sources and licences;
   - runtime per step;
   - software versions (Python 3.11.15 gis-env, pandas, numpy, Stata 19, psacalc 2.1, TeX Live);
   - the table/figure → script map.
7. **Confidentiality scan.** No village codes, raw microdata, or household identifiers in `logs/`, `output/` or `docs/` (grep for 10-digit codes and ID column names).

## Verification
- `00_master.sh` runs to completion with no FAILED check.
- Every table and figure in the manuscript appears in the manifest with exactly one producer.
- Hashes of the run outputs match the manuscript files.
- The confidentiality scan is clean.

## Risks
- Hidden dependencies: a script reads an artifact written by an old script.
  - Handled by the step 1 trace plus a run from a clean copy.
- Long runtime for the exposure build (ShakeMap, external drive BILLY).
  - The package separates data build from analysis; analysis can run from intermediate data that are documented but not distributed.
- Absolute paths in older scripts (q01–q17).
  - Fixed in the copies; the originals are not changed.
- Logs containing confidential paths or IDs. Handled by the scan in step 7.
