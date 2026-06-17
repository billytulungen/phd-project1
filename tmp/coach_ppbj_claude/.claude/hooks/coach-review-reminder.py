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
7. Apakah klaim regulasi sudah diverifikasi atau diberi label perlu verifikasi regulasi?
8. Apakah catatan review sudah formal, sopan, dan actionable?
"""

def main():
    print(MESSAGE, file=sys.stderr)
    sys.exit(0)

if __name__ == "__main__":
    main()
