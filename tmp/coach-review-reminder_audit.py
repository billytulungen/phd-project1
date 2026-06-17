#!/usr/bin/env python3
"""
Stop hook for Coach PPBJ Madya project.
Reminds the assistant to apply the official review gates before ending.
"""
import sys

MESSAGE = """
[COACH PPBJ MADYA REVIEW GATE]
Sebelum final:
1. Apakah ini Pra-Laporan atau Laporan Pelatihan?
2. Jika Laporan Pelatihan, apakah sudah jelas termasuk JK 1, JK 2, JK 3, atau JK 4?
3. Apakah peserta perlu menyusun 4 laporan terpisah?
4. Apakah setiap indikator punya dokumen utama dan dokumen pendukung?
5. Apakah 5W1H berbasis paket/dokumen, bukan teori umum?
6. Apakah kompleksitas Level 4 dibuktikan?
7. Apakah sudah dicek terhadap modul Level 3 vs Level 4 agar laporan tidak masih dominan Level 3/Muda?
8. Apakah sudah mulai dari peta induk regulasi dan Perpres terbaru?
9. Jika JK 2 Pemilihan Penyedia, apakah MDP yang dipakai sudah sesuai jenis pekerjaan, metode pemilihan, metode kualifikasi, metode evaluasi, dan bentuk kontrak?
10. Jika JK 4 Swakelola, apakah tipe Swakelola dan MDS Tipe I/II/III/IV yang dipakai sudah tepat?
11. Jika Swakelola, apakah Perlem 3/2021 sudah dicek?
12. Apakah standar kompetensi Permenpan 52/2020 sudah dikaitkan dengan indikator?
13. Apakah klaim regulasi sudah diverifikasi atau diberi label perlu verifikasi regulasi?
14. Jika menilai, apakah sudah membedakan rubrik Coach dan Evaluator?
15. Apakah catatan review sudah formal, sopan, dan actionable?
"""

def main():
    print(MESSAGE, file=sys.stderr)
    sys.exit(0)

if __name__ == "__main__":
    main()
