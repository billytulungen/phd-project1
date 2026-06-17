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
   - `ppbj-regulation-reviewer`
   - `ppbj-scoring-evaluator`
   - `ppbj-final-editor`
5. Berikan catatan Coach/Evaluator yang actionable.

## Output

- Ringkasan status laporan.
- Tabel indikator kompetensi.
- Tabel dokumen utama dan pendukung per indikator.
- Temuan 5W1H.
- Temuan kompleksitas Level 4.
- Catatan regulasi.
- Rekomendasi revisi prioritas.
- Kesiapan seminar.
