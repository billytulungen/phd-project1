#!/usr/bin/env python3
"""
PostToolUse hook for edits/writes in Coach PPBJ Madya project.
Reminds to preserve official format and evidence traceability.
"""
import sys

MESSAGE = """
[COACH PPBJ MADYA EDIT CHECK]
Jika baru mengedit laporan/catatan:
- Jangan ubah laporan pelatihan menjadi pra-laporan.
- Pertahankan struktur per jenis kompetensi.
- Pastikan dokumen utama dan pendukung tetap traceable per indikator.
- Jangan menambah fakta/regulasi/skor tanpa dasar dokumen.
- Untuk Pemilihan Penyedia, cek MDP Lampiran IV/V/VI yang tepat.
- Untuk Swakelola, cek Perlem 3/2021 dan MDS Tipe I/II/III/IV yang tepat.
- Untuk kompetensi Madya, cek Permenpan 52/2020.
- Cek modul Level 3 vs Level 4; jangan biarkan laporan Madya hanya menunjukkan capaian Level 3/Muda.
- Untuk penilaian, bedakan Coach dan Evaluator sesuai form resmi.
"""

def main():
    print(MESSAGE, file=sys.stderr)
    sys.exit(0)

if __name__ == "__main__":
    main()
