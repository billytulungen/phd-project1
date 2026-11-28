# Session Log: G4 estimasi PAP v5
Date: 2026-11-22

## Goal
Estimasi persis sesuai PAP v5 (beku 08:22, sha256 930cefd0…) lewat `1. dofiles/p47_pap5_estimasi.py`.

## Decisions Log
- 08:40 Skrip ditulis; fungsi beku p41/p42/p46 dipakai ulang lewat reuse(); pilihan implementasi di header skrip.
- 08:42 Uji jalan 20/40 tarikan: N, keseimbangan, cek identitas; blok estimasi diuji pada katalog pseudo (seed 424242), keluaran hanya di scratchpad.
- 08:43 Baris "(sebelum dijalankan)" di log deviasi, hash f92dda19… dicatat; run penuh 1.
- 09:18 Run 1 berhenti di cek SD nol = D87 (1,19e-8 lawan toleransi 1e-8; pembulatan). Tanpa β. Perbaikan toleransi dicatat, hash baru da530c6f…, run penuh 2.
- 09:57 Run 2 selesai, semua cek lolos. Baris "(hasil)" di log deviasi; ringkasan quality_reports/hasil_pap_v5.md.

## Session End
Status: Done (G4). Belum ada commit git.
Open questions: tabel naskah (p45 diperluas atau p48); keseimbangan ACLED gagal; himpunan RI V1/V2 tidak terbatas pada inversi D83.
