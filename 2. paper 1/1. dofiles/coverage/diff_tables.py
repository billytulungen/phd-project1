"""Bandingkan dua kumpulan tabel LaTeX dan laporkan setiap angka yang bergeser.

Dipakai sesudah panel dibangun ulang. Gerbang Z.1d hanya bisa menjawab "apakah
angka di naskah punya sumber"; ia tidak bisa menjawab "angka mana yang berubah
dan menjadi berapa". Tanpa jawaban kedua, memperbaiki prosa berarti membaca 57
tabel satu per satu.

Pemakaian:
    python3 diff_tables.py <folder_lama> [<folder_baru>]
"""
import re, sys, pathlib

NEW_DEFAULT = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1/6. paper/tables")
# Bilangan bulat harus ikut: baris Observations dan N tidak punya desimal,
# sehingga perubahan ukuran sampel tak pernah terlihat oleh versi pertama.
NUM = re.compile(r"-?\d[\d,]*\.?\d*")

def cells(path):
    """Ambil angka per baris tabel, dikunci pada label baris supaya bisa dipadankan."""
    out = {}
    for raw in path.read_text(encoding="utf-8", errors="ignore").split("\n"):
        if raw.lstrip().startswith("%"):
            continue
        if "&" not in raw:
            continue
        head = raw.split("&")[0]
        key = re.sub(r"[^A-Za-z0-9 ]", " ", head)
        key = " ".join(key.split())[:46]
        nums = NUM.findall(raw)
        if not nums:
            continue
        # Baris standard error di keluaran esttab punya sel pertama KOSONG
        # (& (0.0040) & ...). Versi pertama membuangnya, sehingga perubahan SE,
        # dan karenanya perubahan bintang signifikansi, tidak pernah terdeteksi.
        if not key:
            key = "(baris lanjutan)"
        out.setdefault(key, []).append(nums)
    return out

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    old = pathlib.Path(sys.argv[1])
    new = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else NEW_DEFAULT
    moved = same = 0
    for po in sorted(old.glob("*.tex")):
        pn = new / po.name
        if not pn.exists():
            print(f"[HILANG] {po.name} tidak ada di folder baru")
            continue
        co, cn = cells(po), cells(pn)
        rows = []
        # Perubahan JUMLAH baris tidak terlihat kalau hanya nilai per label yang
        # diadu: zip() berhenti di daftar yang lebih pendek. Tabel yang barisnya
        # tergandakan lalu diperbaiki lolos tanpa terdeteksi. Diperiksa lebih dulu.
        no = sum(len(v) for v in co.values())
        nn = sum(len(v) for v in cn.values())
        if no != nn:
            rows.append(("(jumlah baris)", f"{no} -> {nn}", "", ""))
        for k, vo in co.items():
            vn = cn.get(k)
            if vn is None:
                rows.append((k, "baris hilang", "", ""))
                continue
            for i, (a, b) in enumerate(zip(vo, vn)):
                if a != b:
                    rows.append((k, f"kemunculan {i+1}", " ".join(a[:6]), " ".join(b[:6])))
        if rows:
            moved += 1
            print(f"\n=== {po.name} ===")
            for k, tag, a, b in rows[:10]:
                print(f"  {k}  [{tag}]")
                if a or b:
                    print(f"      lama: {a}")
                    print(f"      baru: {b}")
            if len(rows) > 10:
                print(f"  ... dan {len(rows)-10} baris lagi")
        else:
            same += 1
    print("\n" + "-" * 74)
    print(f"tabel berubah: {moved}   tabel identik: {same}")

main()
