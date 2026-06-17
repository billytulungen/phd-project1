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
"""

def main():
    print(MESSAGE, file=sys.stderr)
    sys.exit(0)

if __name__ == "__main__":
    main()
