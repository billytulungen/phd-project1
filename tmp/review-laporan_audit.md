# /review-laporan

Review laporan peserta Pelatihan Penjenjangan JF PPBJ Ahli Madya.

Gunakan `coach-ppbj-orchestrator` dan sub-agent terkait.

## Input

User sebaiknya memberikan path dokumen laporan peserta.

## Workflow

1. Baca dokumen peserta.
2. Tentukan apakah dokumen pra-laporan atau laporan pelatihan.
3. Jika laporan pelatihan, tentukan jenis kompetensi.
4. Jalankan:
   - `ppbj-format-auditor`
   - `ppbj-competency-mapper`
   - `ppbj-evidence-auditor`
   - `ppbj-5w1h-reviewer`
   - `ppbj-complexity-reviewer`
     - gunakan `modul-level-3-4-map.md` untuk memastikan laporan benar-benar Level 4/Madya dan tidak masih dominan Level 3/Muda
   - `ppbj-regulation-reviewer`
     - mulai dari `ppbj-regulatory-master-map.md`
     - gunakan `perpres-pbj-hierarchy.md`
     - gunakan rule teknis: `perlem-12-2021-pbj-penyedia.md`, `perlem-4-2024-konstruksi-terintegrasi.md`, atau `perlem-3-2021-swakelola.md`
     - untuk JK 2 Pemilihan Penyedia, gunakan `model-dokumen-pemilihan-map.md`
     - untuk JK 4 Swakelola, gunakan `model-dokumen-swakelola-map.md`
     - gunakan `permenpan-52-2020-kompetensi-ppbj.md` untuk validasi Level 4
   - `ppbj-swakelola-reviewer` jika laporan adalah JK 4 Swakelola
   - `ppbj-scoring-evaluator`
     - gunakan `scoring-rubric-map.md`
   - `ppbj-final-editor`
5. Berikan catatan Coach/Evaluator yang actionable.

## Output

- Ringkasan status laporan.
- Tabel indikator kompetensi.
- Tabel dokumen utama dan pendukung per indikator.
- Temuan 5W1H.
- Temuan kompleksitas Level 4.
- Status pembanding Level 3 vs Level 4.
- Catatan regulasi.
- Rekomendasi revisi prioritas.
- Kesiapan seminar.
