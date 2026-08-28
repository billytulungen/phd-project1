#!/usr/bin/env python3
"""Potong materi dari main.tex DAN arsipkan ke reserve dalam satu operasi.

Alasan alat ini ada: pemangkasan yang dilakukan tangan demi tangan mudah
kehilangan materi, dan penulis ingin bisa mengembalikan apa pun yang ditanyakan
referee tanpa menulis ulang. Memisahkan "potong" dari "simpan" menciptakan
peluang lupa; di sini keduanya satu langkah, dan pemotongan dibatalkan kalau
pengarsipannya gagal.

Pemakaian:
    cut_and_reserve.py plan.json [--dry-run]

plan.json berisi daftar objek. Blok dilokasikan lewat TEKS JANGKAR, bukan nomor
baris, karena nomor baris bergeser setiap kali dokumen disunting dan pernah
menyebabkan pemotongan meleset satu baris sehingga kalimat rusak:
    {"anchorStart": "The main robustness section tests",
     "anchorEnd": "and earthquake-level\nassignment.",
     "title": "Plausibility defence of the 25 percent relative effect",
     "section": "5 Results",
     "tier": "DROP",                     # DROP atau APPENDIX
     "reason": "angka sudah disebut dua kali; tidak ada yang bertumpu padanya",
     "answers": "Referee yang menanyakan apakah 25 persen masuk akal",
     "replacement": ""}                  # klausa pengganti, boleh kosong

Baris dihitung 1-indexed dan INKLUSIF, mengacu pada main.tex SEBELUM
pemotongan apa pun; alat ini menyortir dari belakang supaya nomor baris tidak
bergeser di tengah jalan.
"""
import json, sys, pathlib, datetime, shutil

ROOT = pathlib.Path(__file__).resolve().parents[2]
MAIN = ROOT / "6. paper" / "main.tex"
RES = ROOT / "6. paper" / "reserve" / "reserve_material.tex"
MARK = "% === ENTRIES APPENDED BELOW BY 1. dofiles/coverage/cut_and_reserve.py ==="

def esc(s):
    return s.replace("\\", r"\textbackslash{}").replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")

def resolve(text, it):
    """Ubah anchorStart/anchorEnd menjadi rentang baris; tolak yang ambigu."""
    if "start" in it and "end" in it:
        return it["start"], it["end"]
    a, b = it.get("anchorStart"), it.get("anchorEnd")
    if not a or not b:
        sys.exit(f"entri butuh anchorStart+anchorEnd atau start+end: {it['title']}")
    if text.count(a) != 1:
        sys.exit(f"anchorStart tidak unik ({text.count(a)}x): {it['title']}")
    i = text.index(a)
    j = text.find(b, i)
    if j < 0:
        sys.exit(f"anchorEnd tidak ditemukan setelah anchorStart: {it['title']}")
    if text.count(b, i) != 1:
        sys.exit(f"anchorEnd tidak unik setelah anchorStart: {it['title']}")
    start = text.count("\n", 0, i) + 1
    end = text.count("\n", 0, j + len(b)) + 1
    return start, end


def check_joint(before, after, title):
    """Periksa sambungan menghasilkan kalimat yang masuk akal."""
    tail = before[-90:].rstrip()
    head = after.lstrip()[:90]
    probs = []
    if tail and head:
        if tail.endswith((",", ";", "and", "the", "of", "to", "a", "an")) and head[:1].isupper():
            probs.append("koma/konjungsi bertemu huruf kapital")
        if tail.endswith(".") and head[:1].islower() and not head.startswith(("\\", "%")):
            probs.append("titik bertemu huruf kecil")
        w = tail.split()[-6:]
        if w and " ".join(w) in head:
            probs.append("frasa terduplikasi di sambungan")
    return probs


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    dry = "--dry-run" in sys.argv
    plan = json.loads(pathlib.Path(sys.argv[1]).read_text())
    lines = MAIN.read_text(encoding="utf-8").split("\n")
    n0 = len(lines)

    text = "\n".join(lines)
    for it in plan:
        for k in ("title", "tier", "reason"):
            if k not in it:
                sys.exit(f"entri kurang field '{k}': {it.get('title', it)}")
        it["start"], it["end"] = resolve(text, it)
        if not (1 <= it["start"] <= it["end"] <= n0):
            sys.exit(f"rentang di luar berkas: {it['title']} {it['start']}-{it['end']}")

    plan = sorted(plan, key=lambda x: x["start"], reverse=True)
    for a, b in zip(plan, plan[1:]):
        if b["end"] >= a["start"]:
            sys.exit(f"rentang beririsan: '{b['title']}' dan '{a['title']}'")

    today = datetime.date.today().isoformat()
    entries, freed = [], 0
    for it in plan:
        block = "\n".join(lines[it["start"] - 1 : it["end"]])
        freed += it["end"] - it["start"] + 1
        entries.append(
            "\n\\section{" + esc(it["title"]) + "}\n"
            "\\textbf{Origin:} " + esc(it.get("section", "?")) + ", main.tex lines "
            f"{it['start']}--{it['end']}, removed {today}.\\\\\n"
            "\\textbf{Tier:} " + esc(it["tier"]) + ".\\\\\n"
            "\\textbf{Why removed:} " + esc(it["reason"]) + "\\\\\n"
            "\\textbf{Would answer:} " + esc(it.get("answers", "not recorded")) + "\n\n"
            "\\begin{quote}\\small\n" + block + "\n\\end{quote}\n"
        )
        if not dry:
            repl = it.get("replacement", "")
            lines[it["start"] - 1 : it["end"]] = ([repl] if repl else [])

    if dry:
        print(f"DRY RUN: {len(plan)} entri, {freed} baris akan dipotong dari {n0}")
        for it in plan:
            print(f"  [{it['tier']}] {it['start']}-{it['end']}  {it['title']}")
        return

    res = RES.read_text(encoding="utf-8")
    if MARK not in res:
        sys.exit("penanda sisip tidak ditemukan di reserve_material.tex")
    joined = "\n".join(lines)
    issues = []
    for it in plan:
        k = joined.find(it.get("replacement") or "", 0) if it.get("replacement") else -1
        idx = k if k >= 0 else None
        pos = idx if idx is not None else joined.find(it["title"][:0] or "", 0)
        cut_at = len("\n".join(lines[: it["start"] - 1]))
        probs = check_joint(joined[:cut_at], joined[cut_at:], it["title"])
        if probs:
            issues.append(f"  {it['title']}: {', '.join(probs)}")
    if issues:
        print("PERINGATAN sambungan, periksa manual:")
        print("\n".join(issues))

    res = res.replace(MARK, MARK + "\n" + "\n".join(entries))
    shutil.copy(MAIN, MAIN.with_suffix(".tex.bak_cut"))
    RES.write_text(res, encoding="utf-8")
    MAIN.write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(plan)} entri diarsipkan ke reserve; {freed} baris dipotong dari main.tex")
    print(f"cadangan: {MAIN.with_suffix('.tex.bak_cut').name}")

if __name__ == "__main__":
    main()
