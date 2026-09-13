#!/usr/bin/env python3
"""Gerbang PROVENANS tabel.

Tiap tabel yang di-\\input naskah harus punya produsen yang hidup, produsen itu
harus terdaftar di master, dan log yang menyuplainya harus pasca-rebuild panel.

Latar. Dua cacat terburuk yang ditemukan 2026-09-13 keduanya kelas ini, dan
keduanya lolos setiap gerbang yang ada:

  * tab_dropaceh_g6_nb2005.tex dan delapan makro \\attDA* dikutip naskah, tetapi
    do-file-nya sudah diarsipkan ke _archive/superseded_specs pada konsolidasi
    2026-07-30, lognya bertanggal 23 Agustus, dan master tidak pernah
    menjalankannya.
  * 22b_onset_base_nb2005.do menyuplai Panel B tab_onset_nb2005.tex lewat lognya,
    tetapi tidak terdaftar di master mana pun, jadi tabel itu bergantung pada run
    manual.

Kriteria konsolidasi 2026-07-30 mencari do-file yang MENULIS exhibit. Berkas yang
menyalurkan hasilnya lewat log yang diparsing pembangun Python tidak terlihat oleh
uji itu, dan itulah lubang yang ditutup di sini: rantai log-ke-pembangun ikut
ditelusuri.

Pakai:  python3 check_table_provenance.py [--cutoff EPOCH]
Keluar 1 kalau ada tabel tanpa produsen, produsen tak terdaftar, atau log basi.
"""
import re, sys, pathlib

ROOT   = pathlib.Path(__file__).resolve().parents[2]
PAPER  = ROOT / "6. paper"
DOFILE = ROOT / "1. dofiles"
BLD    = DOFILE / "coverage"
LOGS   = ROOT / "2. log"
MASTER = DOFILE / "00_master_paper1_nb2005.do"
CUTOFF = 1789107549        # mtime analysis_panel_nb2005.dta saat panel dibangun ulang

def inputs_of(doc):
    try:
        s = doc.read_text(errors="ignore")
    except OSError:
        return set()
    s = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in s.split("\n"))
    return set(re.findall(r"\\input\{tables/([A-Za-z0-9_]+)(?:\.tex)?\}", s))

def main():
    argv = sys.argv[1:]
    cutoff = CUTOFF
    if "--cutoff" in argv:
        i = argv.index("--cutoff"); cutoff = int(argv[i + 1])

    # Hanya dokumen yang dikirim. working_paper_b2003_nb2005.tex adalah naskah
    # baseline b2003 yang sudah pensiun dan merujuk tabel yang memang tidak ada
    # lagi; memasukkannya hanya menghasilkan derau.
    DOCS = ["paper1_journal.tex", "paper1_supplement.tex"]
    wanted = set()
    for nm in DOCS:
        wanted |= inputs_of(PAPER / nm)

    master_txt = MASTER.read_text(errors="ignore") if MASTER.exists() else ""

    # peta: nama tabel -> produsen (do-file Stata atau pembangun Python)
    prod = {}
    for f in list(DOFILE.glob("*.do")) + list(DOFILE.rglob("*/*.do")) + list(BLD.glob("*.py")):
        if "_archive" in f.parts:
            continue
        try:
            t = f.read_text(errors="ignore")
        except OSError:
            continue
        # [2026-09-13] Deteksi dilonggarkan. Versi pertama menuntut nama tabel DAN
        # kata kunci tulis pada BARIS yang sama, sehingga pembangun yang menyusun
        # pathnya lewat variabel (OUT = ROOT / "5. output" / "tables" / "...") tidak
        # terlihat dan 13 tabel yang sebenarnya punya produsen dilaporkan yatim.
        # Sekarang: nama tabel muncul di berkas, dan berkas itu memang menulis
        # sesuatu. Longgar, tetapi temuan "tanpa produsen" jadi berarti.
        writes = re.search(r"(file write|export delimited|outsheet|esttab|estout|"
                           r"write_text|\.write\(|open\([^)]*'w'|shutil\.copy|"
                           r"graph export)", t) is not None
        if not writes:
            continue
        for m in re.finditer(r"\b(tab_[A-Za-z0-9_]+)\.tex", t):
            nm = m.group(1)
            ln = t[t.rfind("\n", 0, m.start()) + 1 : m.start()]
            if ln.lstrip().startswith(("*", "#", "//")):
                continue                       # sekadar disebut di komentar
            prod.setdefault(nm, set()).add(f)

    # log yang dibaca tiap pembangun Python (rantai yang tak terlihat gerbang lama)
    reads = {}
    for f in BLD.glob("*.py"):
        t = f.read_text(errors="ignore")
        reads[f.name] = set(re.findall(r"2\.\s*log/([A-Za-z0-9_.]+\.log)", t))

    # [2026-09-13] Uji KEUTUHAN. 79_onset_fullhistory mati rc=198 di tengah baris
    # `file write` catatan tabel, meninggalkan .tex terpotong: tanpa baris bintang
    # signifikansi, tanpa penutup kurung, tanpa \end{tabular}. Berkas itu tetap
    # memuat angka-angka yang benar di bagian awalnya, jadi membacanya sekilas
    # memberi kesan run berhasil. Yang menyelamatkan naskah hanyalah kebetulan
    # sync belum berjalan lagi. Uji ini menutup kebetulan itu.
    def truncated(fp):
        try:
            t = fp.read_text(errors="ignore")
        except OSError:
            return "tidak terbaca"
        for env in ("tabular", "tabularx", "longtable"):
            if t.count(f"\\begin{{{env}}}") != t.count(f"\\end{{{env}}}"):
                return f"\\begin/\\end{{{env}}} tidak berpasangan"
        if t.strip() and not t.endswith("\n"):
            return "tidak berakhir dengan baris baru (tanda tulis terpotong)"
        return None

    for d in (ROOT / "5. output" / "tables", PAPER / "tables"):
        if not d.exists():
            continue
        for fp in sorted(d.glob("tab_*.tex")):
            why = truncated(fp)
            if why:
                print(f"  TERPOTONG: {d.name}/{fp.name}\n      {why}")

    bad, ok = [], 0
    for nm in sorted(wanted):
        shipped = PAPER / "tables" / f"{nm}.tex"
        if not shipped.exists():
            bad.append((nm, "TIDAK ADA di 6. paper/tables"))
            continue
        pr = prod.get(nm)
        if not pr:
            bad.append((nm, "TANPA PRODUSEN: tidak ada do-file/pembangun yang menulisnya"))
            continue
        # produsen Stata harus terdaftar di master
        for f in pr:
            if f.suffix == ".do" and f.name not in master_txt:
                bad.append((nm, f"produsen {f.name} TIDAK TERDAFTAR di master"))
        # log yang menyuplai pembangun Python harus segar
        for f in pr:
            for lg in reads.get(f.name, ()):
                lp = LOGS / lg
                if not lp.exists():
                    bad.append((nm, f"{f.name} membaca {lg}, yang TIDAK ADA"))
                elif lp.stat().st_mtime < cutoff:
                    bad.append((nm, f"{f.name} membaca {lg}, BASI (pra-rebuild)"))
        ok += 1

    print(f"tabel di-\\input naskah: {len(wanted)}   diperiksa: {ok}")
    if not bad:
        print("bersih: setiap tabel punya produsen hidup, terdaftar, dengan log segar.")
        return 0
    print(f"\nTEMUAN ({len(bad)}):")
    for nm, why in bad:
        print(f"  {nm}\n      {why}")
    return 1

if __name__ == "__main__":
    sys.exit(main())
