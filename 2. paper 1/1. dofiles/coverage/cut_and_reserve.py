#!/usr/bin/env python3
"""Potong materi dari main.tex DAN arsipkan ke reserve dalam satu operasi.

Alasan alat ini ada: pemangkasan yang dilakukan tangan demi tangan mudah
kehilangan materi, dan penulis ingin bisa mengembalikan apa pun yang ditanyakan
referee tanpa menulis ulang. Memisahkan "potong" dari "simpan" menciptakan
peluang lupa; di sini keduanya satu langkah, dan pemotongan dibatalkan kalau
pengarsipannya gagal.

Pemakaian:
    cut_and_reserve.py plan.json [--dry-run]

plan.json berisi daftar objek:
    {"start": 1166, "end": 1183,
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

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    dry = "--dry-run" in sys.argv
    plan = json.loads(pathlib.Path(sys.argv[1]).read_text())
    lines = MAIN.read_text(encoding="utf-8").split("\n")
    n0 = len(lines)

    for it in plan:
        for k in ("start", "end", "title", "tier", "reason"):
            if k not in it:
                sys.exit(f"entri kurang field '{k}': {it.get('title', it)}")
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
    res = res.replace(MARK, MARK + "\n" + "\n".join(entries))
    shutil.copy(MAIN, MAIN.with_suffix(".tex.bak_cut"))
    RES.write_text(res, encoding="utf-8")
    MAIN.write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(plan)} entri diarsipkan ke reserve; {freed} baris dipotong dari main.tex")
    print(f"cadangan: {MAIN.with_suffix('.tex.bak_cut').name}")

if __name__ == "__main__":
    main()
