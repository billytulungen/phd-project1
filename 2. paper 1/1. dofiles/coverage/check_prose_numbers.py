#!/usr/bin/env python3
"""Gate KESEGARAN angka prosa.

Masalah yang ditangkap. Panel dibangun ulang 2026-09-11 14:19 dan tabel ikut
disegarkan, tetapi prosa tidak. Puluhan angka di teks lalu menjadi basi tanpa
satu pun langkah gagal: angkanya pernah benar, hasil run yang sungguh terjadi,
hanya saja run itu sudah kedaluwarsa. Memeriksa "apakah angka ini ada di suatu
log" tidak menangkapnya, karena log lama masih tersimpan. Yang harus diuji
adalah apakah angka itu masih diproduksi oleh pipeline HARI INI.

Tiap angka mirip-koefisien di prosa diklasifikasi:
  SEGAR  ada di tabel yang dikirim ke paper atau di log pasca-rebuild
  BASI   hanya ada di log pra-rebuild  <- temuan utama gate ini
  YATIM  tidak ada di mana pun

Pakai:  python3 check_prose_numbers.py [--cutoff EPOCH] [file.tex ...]
Default memeriksa jurnal, suplemen, DAN disertasi.
Keluar 1 kalau ada BASI atau YATIM di badan teks (sebelum \\appendix).
"""
import re, sys, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAPER = ROOT / "6. paper"
# [2026-09-21] Disertasi ikut diperiksa: ia wajib superset jurnal + suplemen,
# jadi angka basi di sana sama fatalnya.
DEFAULT = ["paper1_journal.tex", "paper1_supplement.tex", "paper1_dissertation.tex",
    "paper1_indonesia.tex",
]
# mtime 4. cleandata/analysis_panel_nb2005.dta saat panel dibangun ulang
CUTOFF = 1789107549

COEF = re.compile(r"-?\d+\.\d{3,}")
TAGGED = re.compile(r"(?:p\s*[=<>]+\s*\$?|t\s*=\s*\$?\s*)(-?\d+\.\d{2,})")
# Stata mencetak keluaran mentah tanpa nol di depan (-.0236067), jadi bagian
# bilangan bulat harus opsional. Tanpa ini, angka prosa yang sebenarnya segar
# ditandai basi hanya karena hidup di keluaran regresi, bukan di tabel.
ANY_NUM = re.compile(r"(?:\d[\d,]*)?\.\d+")

def norm(n):
    return n.lstrip("-").replace(",", "")

def variants(tok):
    """Token korpus plus pembulatannya, supaya .0236067 cocok dengan 0.0236."""
    out = {norm(tok)}
    try:
        v = abs(float(tok.replace(",", "")))
    except ValueError:
        return out
    for d in (2, 3, 4, 5):
        out.add(f"{v:.{d}f}")
    return out

def strip_tex(s):
    s = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in s.split("\n"))
    return re.sub(r"\\input\{[^}]*\}", " ", s)   # isi tabel bukan klaim prosa

def harvest(paths):
    got = set()
    for f in paths:
        try:
            for m in ANY_NUM.findall(f.read_text(errors="ignore")):
                got |= variants(m)
        except OSError:
            pass
    return got

def corpora(cutoff):
    tables = list((PAPER / "tables").glob("*.tex")) + list(PAPER.glob("numbers_auto.tex"))
    out_tab = list((ROOT / "5. output" / "tables").glob("*")) if (ROOT / "5. output" / "tables").exists() else []
    logs = [f for f in (ROOT / "2. log").rglob("*.log") if f.is_file()]
    new = [f for f in logs if f.stat().st_mtime >= cutoff]
    old = [f for f in logs if f.stat().st_mtime < cutoff]
    fresh = harvest(tables + out_tab + new)
    stale = harvest(old)
    return fresh, stale, len(new), len(old)

def main():
    argv = sys.argv[1:]
    cutoff = CUTOFF
    if "--cutoff" in argv:
        i = argv.index("--cutoff")
        cutoff = int(argv[i + 1]); del argv[i:i + 2]
    targets = [a for a in argv if not a.startswith("--")] or DEFAULT

    fresh, stale, n_new, n_old = corpora(cutoff)
    print(f"korpus: {n_new} log pasca-rebuild, {n_old} log pra-rebuild, "
          f"{len(fresh)} angka segar")

    rc = 0
    for name in targets:
        p = PAPER / name if not pathlib.Path(name).exists() else pathlib.Path(name)
        if not p.exists():
            print(f"LEWAT (tidak ada): {name}")
            continue
        raw = p.read_text(errors="ignore")
        body_end = raw.find("\\appendix")
        lines = raw.split("\n")
        offs, acc = [], 0
        for l in lines:
            offs.append(acc); acc += len(l) + 1

        hits = collections.defaultdict(list)
        total = 0
        for i, line in enumerate(strip_tex(raw).split("\n")):
            found = set(COEF.findall(line)) | set(TAGGED.findall(line))
            if not found:
                continue
            in_body = body_end < 0 or offs[i] < body_end
            for n in found:
                total += 1
                k = norm(n)
                if k in fresh:
                    continue
                verdict = "BASI" if k in stale else "YATIM"
                hits[verdict].append((i + 1, n, line.strip()[:100], in_body))

        nb = sum(1 for v in hits.values() for *_, b in v if b)
        print(f"\n{'=' * 78}\n{p.name}: {total} angka diperiksa, "
              f"{len(hits.get('BASI', []))} BASI, {len(hits.get('YATIM', []))} YATIM "
              f"({nb} di badan teks)\n{'=' * 78}")
        for verdict in ("BASI", "YATIM"):
            for ln, n, ctx, in_body in sorted(hits.get(verdict, [])):
                tag = "BADAN" if in_body else "lamp."
                print(f"  {verdict} [{tag}] :{ln}  {n}\n        {ctx}")
        if nb:
            rc = 1
    return rc

if __name__ == "__main__":
    sys.exit(main())
