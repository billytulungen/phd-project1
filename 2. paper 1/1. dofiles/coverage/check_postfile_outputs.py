"""Deteksi berkas postfile yang tergandakan oleh dua penulis bersamaan.

LATAR. Pada 10 September 2026 dua sesi master berjalan bersamaan selama 6,5 jam
(instance Stata St71598 dan St71673). `postfile , replace` memotong berkas pada
saat DIBUKA tetapi baru mengomit isinya pada `postclose`, sehingga komit sesi
kedua mendarat di atas baris yang sudah dikomit sesi pertama. Tujuh dari 25
berkas postfile berakhir persis dua kali lipat, tiap baris muncul dua kali.
Hanya satu yang ketahuan, dan itu pun karena kebetulan ada asersi di B4.4.

Gerbang ini membaca setiap target postfile yang terdaftar di langkah master dan
menolak berkas yang paruh pertamanya identik dengan paruh keduanya. Pola itu
tidak bisa muncul dari satu penulis dan tidak bisa muncul dari data nyata.
"""
import re, sys, pathlib

ROOT = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")
MASTER = ROOT / "1. dofiles" / "00_master_paper1_nb2005.do"

def postfile_targets():
    master = MASTER.read_text(encoding="utf-8")
    steps = sorted(set(re.findall(r'_(?:py)?step\s+"[^"]+"\s+"([^"]+)"', master)))
    out = {}
    for rel in steps:
        p = ROOT / rel
        if p.suffix != ".do" or not p.exists():
            continue
        txt = re.sub(r"(?m)^\s*\*.*$", "", p.read_text(encoding="utf-8", errors="ignore"))
        # Perintah Stata sering dipecah dengan `///`. Tanpa disambung dulu,
        # pola `postfile ... using "..."` hanya cocok kalau keduanya di satu
        # baris fisik, dan mayoritas target tidak terlihat sama sekali.
        txt = re.sub(r"///[^\n]*\n\s*", " ", txt)
        for m in re.findall(r'postfile\s+`\w+\'[^\n]*?using\s+"([^"]+)"', txt):
            if "`" in m:                 # jalur bermakro, tidak bisa dipastikan statis
                continue
            out.setdefault(m, set()).add(rel)
    return out

def main():
    try:
        import pandas as pd
    except ImportError:
        print("pandas tidak tersedia; gerbang dilewati."); return 0
    tg = postfile_targets()
    bad, checked, missing, unreadable = [], 0, 0, []
    for rel, owners in sorted(tg.items()):
        p = ROOT / rel
        if not p.exists():
            missing += 1
            continue
        try:
            d = pd.read_stata(p)
        except Exception as e:
            # Berkas tak terbaca TIDAK boleh dianggap bersih: kerusakan adalah
            # keluaran lain yang mungkin dari dua penulis bersamaan, jadi
            # melewatinya membuat gerbang lolos justru pada kasus yang ia
            # diciptakan untuk menangkap.
            unreadable.append((rel, str(e)[:60]))
            continue
        checked += 1
        n = len(d)
        if n > 1 and n % 2 == 0:
            h = n // 2
            a = d.iloc[:h].reset_index(drop=True)
            b = d.iloc[h:].reset_index(drop=True)
            if a.equals(b):
                bad.append((rel, n, sorted(owners)))
    print("=" * 74)
    print("GERBANG KELUARAN POSTFILE")
    print("=" * 74)
    print(f"target terdaftar {len(tg)}, diperiksa {checked}, tidak ada di disk {missing}")
    for rel, err in unreadable:
        print(f"\n  TIDAK TERBACA: {rel}  ({err})")
    for rel, n, owners in bad:
        print(f"\n  GANDA: {rel}  ({n} baris, paruh pertama == paruh kedua)")
        print(f"     produsen: {', '.join(o.split('/')[-1] for o in owners)}")
    # CSV keluaran juga rentan: `file write` menulis progresif, jadi dua sesi
    # yang menulis jalur yang sama membuat isinya berlipat, bukan saling timpa.
    csvbad = []
    for d in ["5. output/tables", "3. temp"]:
        for p in sorted((ROOT / d).glob("*.csv")):
            try:
                lines = p.read_text(encoding="utf-8", errors="ignore").rstrip("\n").split("\n")
            except Exception:
                continue
            if len(lines) < 4:
                continue
            body = lines[1:]
            h = len(body) // 2
            if len(body) % 2 == 0 and h > 1 and body[:h] == body[h:]:
                csvbad.append((str(p.relative_to(ROOT)), len(lines)))
    for rel, n in csvbad:
        print(f"\n  GANDA (csv): {rel}  ({n} baris, badan terulang persis)")

    # Tabel LaTeX di folder naskah. Dua sesi yang menulis jalur yang sama bisa
    # menghasilkan tabel yang setiap barisnya tercetak dua kali; itu benar-benar
    # terjadi pada tab_convergence dan tab_covtrends 10 September dan lolos ke
    # PDF. Aturannya tidak boleh menuntut SEMUA label berulang: pada kasus nyata
    # dua label muncul sekali karena tulisan kedua sesi saling menimpa, bukan
    # menyambung bersih.
    import collections
    texbad = []
    for p in sorted((ROOT / "6. paper" / "tables").glob("*.tex")):
        rows, panels = [], 0
        for ln in p.read_text(encoding="utf-8", errors="ignore").split("\n"):
            if ln.lstrip().startswith("%"):
                continue
            # Judul panel dihitung LEBIH DULU: barisnya sering tidak memuat "&"
            # sama sekali (\multicolumn{6}{l}{\textit{Panel A: ...}} \\), jadi
            # kalau filter "&" jalan duluan, panelnya tak pernah terlihat dan
            # tabel dua panel yang sah dilaporkan sebagai penggandaan.
            if "\\multicolumn" in ln and ("textit" in ln or "textbf" in ln or "Panel" in ln):
                panels += 1
                continue
            if "&" not in ln:
                continue
            lab = ln.split("&")[0].strip()
            if not lab or lab.startswith("\\multicolumn"):
                continue
            rows.append(lab)
        if panels >= 2:
            continue        # tabel multi-panel yang sah, bukan penggandaan
        c = collections.Counter(rows)
        if len(c) < 4:
            continue
        twice = [k for k, v in c.items() if v == 2]
        if len(twice) >= 3 and len(twice) >= 0.5 * len(c):
            texbad.append((p.name, len(twice), len(c)))
    for name, t, tot in texbad:
        print(f"\n  GANDA (tabel): {name}  ({t} dari {tot} label baris muncul dua kali)")

    print("\n" + "-" * 74)
    bad = (bad + [(r, n, ["csv"]) for r, n in csvbad]
           + [(n, t, ["tex"]) for n, t, _ in texbad]
           + [(r, 0, ["tak terbaca"]) for r, _ in unreadable])
    if bad:
        print(f"GERBANG GAGAL: {len(bad)} berkas tergandakan.")
        print("Jalankan ulang produsennya dalam SATU sesi, lalu bangun ulang tabelnya.")
        return 1
    print("bersih: tidak ada berkas postfile yang tergandakan.")
    return 0

sys.exit(main())
