#!/usr/bin/env python3
"""
verify_manuscript.py - gerbang verifikasi angka untuk Paper 1.

MASALAH YANG DIJAWAB. Selama ini tidak ada satu langkah pun dalam alur kerja yang
membandingkan angka di naskah dengan angka yang benar-benar dihasilkan Stata.
Menjalankan analisis tidak menyentuh tabel yang koefisiennya diketik. Mengompilasi
PDF tidak menyentuh apa pun. Akibatnya angka yang usang atau salah bisa bertahan
berbulan-bulan sambil dipakai berpuluh kali. Tiga cacat nyata ditemukan dengan
pola persis ini pada 2026-09-08.

APA YANG DIPERIKSA.
  A. Angka dalam prosa naskah yang tidak muncul di tabel mana pun maupun di log
     mana pun. Ini menangkap kelas kesalahan paragraf Oster.
  B. Angka dalam berkas tabel yang tidak muncul di log sumbernya. Ini menangkap
     kelas kesalahan tabel plasebo.
  C. Do-file yang terdaftar di master tetapi tidak menulis log. Angkanya tidak
     bisa ditelusuri siapa pun, termasuk replikator. Kelas kesalahan lookback.
  D. Pembangkit tabel yang menuliskan koefisien sebagai teks keras alih-alih
     membacanya dari log.
  E. Rujukan silang yang menunjuk seksi tempatnya sendiri berada.
  F. Kalimat panjang yang identik antara badan teks dan apendiks.

KELUAR DENGAN KODE 1 kalau ada temuan tingkat BLOCK, supaya bisa dipasang di
pre-commit atau dijalankan sebelum submit.

Pemakaian:
    python3 "1. dofiles/coverage/verify_manuscript.py"            # semua
    python3 "1. dofiles/coverage/verify_manuscript.py" --checks AB
"""
import os, re, sys, glob
import io, tokenize
from pathlib import Path

R = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
PAPER = R / "6. paper"
LOGS = R / "2. log"
DOFILES = R / "1. dofiles"
MANUSCRIPTS = ["paper1_journal", "paper1_supplement", "paper1_dissertation"]

# Angka yang tidak perlu ditelusuri: tahun, ambang MMI, level signifikansi,
# nomor gelombang, dan bilangan bulat kecil yang muncul sebagai kata.
SKIP_EXACT = {
    "0.01", "0.05", "0.1", "0.10", "0.001", "0.5", "0.25", "1.0", "1.5", "2.0",
    "0.0", "1.3", "0.95", "0.90", "0.99",
}
YEAR = re.compile(r"^(19|20)\d\d$")

findings = []
def add(level, check, msg, where=""):
    findings.append((level, check, msg, where))

def read(p):
    try:
        return p.read_text(errors="ignore")
    except Exception:
        return ""

def strip_comments(tex):
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in tex.split("\n"))

def numbers_in(text, minimal_dp=3):
    """Angka desimal dengan minimal `minimal_dp` angka di belakang koma."""
    out = set()
    for m in re.finditer(r"-?\d+\.\d{%d,}" % minimal_dp, text):
        tok = m.group(0).lstrip("-")
        if tok in SKIP_EXACT:
            continue
        out.add(tok)
    return out

# ------------------------------------------------------------- korpora sumber
# Daya beda diukur 2026-09-08: angka 4-desimal acak lolos korpus SEMUA log 66
# persen dari waktu, jadi mengadu angka dengan "log mana pun" tidak menguji apa
# pun. Lolos korpus tabel hanya 2 persen, dan lolos satu log tunggal 0 persen.
# Karena itu tiap angka diadu dengan sumber spesifiknya, bukan dengan segalanya.
_LOGS = None
def per_log():
    global _LOGS
    if _LOGS is None:
        _LOGS = {}
        for p in sorted(LOGS.glob("*.log")):
            if p.name.startswith("00_master"):
                continue
            _LOGS[p.name] = read(p)
    return _LOGS

_TABS = None
def tab_corpus():
    global _TABS
    if _TABS is None:
        _TABS = "\n".join(read(p) for p in sorted((PAPER / "tables").glob("*.tex")))
    return _TABS

_NUMRE = re.compile(r"-?\d*\.\d+")
_NUMCACHE = {}

def _nums_rounded(text, dp):
    """Semua angka dalam teks, dibulatkan ke dp desimal, sebagai himpunan string.

    Tabel membulatkan ke 4 desimal sementara Stata mencetak 7, jadi pencocokan
    apa adanya menghasilkan alarm palsu. Yang benar adalah membandingkan nilai,
    bukan penulisan."""
    # JANGAN pakai id(text): CPython mendaur ulang id string yang sudah dibebaskan,
    # sehingga satu log bisa dinilai memakai angka log sebelumnya. Kunci dengan hash isi.
    key = (hash(text), len(text), dp)
    if key not in _NUMCACHE:
        out = set()
        for m in _NUMRE.finditer(text):
            try:
                out.add(f"{abs(float(m.group(0))):.{dp}f}")
            except ValueError:
                pass
        _NUMCACHE[key] = out
    return _NUMCACHE[key]

def in_text(tok, text):
    """tok cocok kalau ADA angka di text yang membulat ke tok pada presisi tok."""
    dp = len(tok.split(".")[1]) if "." in tok else 0
    target = f"{abs(float(tok)):.{dp}f}"
    return target in _nums_rounded(text, dp)

def logs_containing(tok):
    return [n for n, t in per_log().items() if in_text(tok, t)]

# ------------------------------------------------------------------ CHECK A
def check_A():
    """Angka koefisien dalam prosa harus bisa ditelusuri ke tabel atau ke satu log."""
    tabs = tab_corpus()
    tex = strip_comments(read(PAPER / "paper1_journal.tex"))
    prose = re.sub(r"\\input\{[^}]*\}", " ", tex)
    for tok in sorted(numbers_in(prose, 4)):
        if in_text(tok, tabs):
            continue
        hits = logs_containing(tok)
        ctx = ""
        m = re.search(r"[^\n]{0,70}" + re.escape(tok) + r"[^\n]{0,40}", prose)
        if m:
            ctx = re.sub(r"\s+", " ", m.group(0)).strip()
        if not hits:
            add("BLOCK", "A", f"{tok} tidak ada di tabel mana pun maupun log mana pun", f"...{ctx}...")
        elif len(hits) > 6:
            continue  # angka umum, bukan koefisien khas
        else:
            add("WARN", "A", f"{tok} hanya prosa; terlacak ke {', '.join(hits[:3])}", f"...{ctx}...")

# ------------------------------------------------------------------ CHECK B
# Header tabel boleh menyebut lebih dari satu do-file sumber; semua dipakai.
DO_HINT = re.compile(r"([0-9]{1,3}[a-z]?_[A-Za-z0-9_]+)\.do")
PY_HINT = re.compile(r"(build_[A-Za-z0-9_]+)\.py")

def check_B():
    """Angka dalam tabel harus muncul di log do-file yang membangkitkannya."""
    for p in sorted((PAPER / "tables").glob("*.tex")):
        txt = read(p)
        head = "\n".join(txt.split("\n")[:5])
        stems = list(dict.fromkeys(DO_HINT.findall(head)))
        pys = PY_HINT.findall(head)
        if not stems:
            if pys:
                add("WARN", "B",
                    f"{p.name}: sumbernya hanya skrip Python ({pys[0]}.py), tidak ada log Stata untuk diadu")
            else:
                add("WARN", "B", f"{p.name}: header tidak menyebut do-file sumber, tidak bisa diverifikasi")
            continue
        blobs, missing_logs = [], []
        for stem in stems:
            lp = LOGS / f"{stem}.log"
            if lp.exists():
                blobs.append(read(lp))
            else:
                missing_logs.append(stem)
        if missing_logs and not blobs:
            add("BLOCK", "B",
                f"{p.name}: menyebut sumber {', '.join(missing_logs)}.do tetapi lognya tidak ada")
            continue
        if missing_logs:
            add("WARN", "B", f"{p.name}: log tidak ada untuk sumber {', '.join(missing_logs)}.do")
        blob = "\n".join(blobs)
        bad = [t for t in sorted(numbers_in(txt, 4)) if not in_text(t, blob)]
        if not bad:
            continue
        # Bedakan dua hal yang sangat berbeda: angka yang tidak ada di log MANA PUN
        # (tabelnya salah atau diketik) versus angka yang ada di log lain (header
        # tabelnya saja yang tidak menyebut sumber yang benar).
        nowhere, elsewhere = [], {}
        for t in bad:
            hits = logs_containing(t)
            if hits:
                elsewhere[t] = hits
            else:
                nowhere.append(t)
        if nowhere:
            add("BLOCK", "B",
                f"{p.name}: {len(nowhere)} angka tidak ada di log MANA PUN: "
                + ", ".join(nowhere[:8]) + (" ..." if len(nowhere) > 8 else ""))
        if elsewhere:
            srcs = sorted({h for v in elsewhere.values() for h in v[:2]})
            add("WARN", "B",
                f"{p.name}: {len(elsewhere)} angka ada di log lain, header tabel tidak menyebutnya",
                "sumber sebenarnya antara lain: " + ", ".join(srcs[:4]))

# ------------------------------------------------------------------ CHECK C
def check_C():
    master = read(DOFILES / "00_master_paper1_nb2005.do")
    called = sorted(set(re.findall(r'"(1\.\s*dofiles/[^"]+\.do)"', master)))
    for rel in called:
        p = R / rel
        if not p.exists():
            add("BLOCK", "C", f"terdaftar di master tetapi berkasnya tidak ada: {rel}")
            continue
        src = read(p)
        if "log using" not in src:
            add("BLOCK", "C", f"tidak menulis log, angkanya tak terlacak: {rel}")

# ------------------------------------------------------------------ CHECK D
# ------------------------------------------------------------------ CHECK D
# [2026-09-13] check_D dulu memindai seluruh berkas sumber, komentar termasuk.
# Komentar penjelas di pembangkit justru sering memuat angka lama yang sedang
# didokumentasikan sebagai kesalahan ("dulu diketik 0.026; nilai pipeline 0.0240"),
# sehingga memperbaiki sebuah hardcode malah MENAMBAH temuan. Bug yang sama pernah
# diperbaiki di scan_stata_commands.py. String sengaja TIDAK dibuang: koefisien yang
# diketik di dalam f-string tabel persis kasus yang pemeriksaan ini ada untuk menangkap.
def _strip_py_comments(src):
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return src
    lines = src.split("\n")
    SKIP = {tokenize.NL, tokenize.NEWLINE, tokenize.INDENT,
            tokenize.DEDENT, tokenize.COMMENT, tokenize.ENCODING}

    def blank(tok):
        (r1, c1), (r2, c2) = tok.start, tok.end
        if r2 > len(lines):
            return
        if r1 == r2:
            lines[r1 - 1] = lines[r1 - 1][:c1] + " " * (c2 - c1) + lines[r1 - 1][c2:]
            return
        lines[r1 - 1] = lines[r1 - 1][:c1]
        for r in range(r1, r2 - 1):
            lines[r] = ""
        lines[r2 - 1] = lines[r2 - 1][c2:]

    prev = None
    for i, t in enumerate(toks):
        if t.type == tokenize.COMMENT:
            blank(t)
            continue
        # Docstring: sebuah string yang berdiri sendiri sebagai pernyataan, yaitu
        # didahului pembuka blok dan disusul NEWLINE. Docstring pembangun lazim
        # memuat angka lama yang sedang didokumentasikan sebagai kesalahan, persis
        # seperti komentar. String di dalam ekspresi tetap dipindai.
        if t.type == tokenize.STRING and prev in (None, tokenize.NEWLINE,
                                                  tokenize.INDENT, tokenize.DEDENT):
            nxt = next((u.type for u in toks[i + 1:] if u.type not in
                        (tokenize.COMMENT, tokenize.NL)), None)
            if nxt == tokenize.NEWLINE:
                blank(t)
        if t.type not in SKIP:
            prev = t.type
        elif t.type in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT):
            prev = t.type
    return "\n".join(lines)


def check_D():
    for p in sorted((DOFILES / "coverage").glob("build_*.py")):
        src = _strip_py_comments(read(p))
        if ".tex" not in src:
            continue
        reads = bool(re.search(r"2\.\s*log/|\.log['\"]|read_csv|\.csv['\"]", src))
        hard = [h for h in re.findall(r"[\s(,\[]-?[01]\.\d{3,4}", src)
                if not re.match(r"^\s*-?[01]\.0+$", h.strip())]
        if len(hard) >= 4:
            lvl = "WARN" if reads else "BLOCK"
            add(lvl, "D",
                f"{p.name}: {len(hard)} koefisien ditulis sebagai teks keras"
                + ("" if reads else ", dan tidak membaca log sama sekali"))

# ------------------------------------------------------------------ CHECK E
def check_E():
    for stem in MANUSCRIPTS:
        tex = strip_comments(read(PAPER / f"{stem}.tex"))
        lines = tex.split("\n")
        # posisi tiap label
        labpos = {}
        for i, ln in enumerate(lines):
            for m in re.finditer(r"\\label\{([^}]+)\}", ln):
                labpos.setdefault(m.group(1), i)
        # Batas wilayah label. Versi pertama memakai subseksi berikutnya sebagai batas
        # dan itu keliru: label bernama "subsec:" sering menempel pada \paragraph, jadi
        # wilayahnya menelan paragraf-paragraf sesudahnya dan setiap rujukan di sana
        # dilaporkan sebagai rujukan-diri. Diukur 2026-09-10: satu alarm palsu dari satu
        # alarm. Batas yang benar adalah perintah seksi berikutnya pada level yang sama
        # atau lebih tinggi daripada perintah yang label itu menempel padanya.
        LEVEL = {"section": 1, "subsection": 2, "subsubsection": 3, "paragraph": 4}
        secs = []   # (baris, level)
        for i, ln in enumerate(lines):
            m = re.match(r"\s*\\(subsubsection|subsection|section|paragraph)\b", ln)
            if m:
                secs.append((i, LEVEL[m.group(1)]))
        for lab, li in labpos.items():
            if not lab.startswith(("sec:", "app:", "subsec:")):
                continue
            own = next((lv for i, lv in reversed(secs) if i <= li), 1)
            nxt = next((i for i, lv in secs if i > li and lv <= own), len(lines))
            body = "\n".join(lines[li:nxt])
            if re.search(r"\\ref\{" + re.escape(lab) + r"\}", body):
                add("WARN", "E", f"{stem}: \\ref{{{lab}}} muncul di dalam seksi yang dilabelinya sendiri",
                    f"baris {li+1}")

# ------------------------------------------------------------------ CHECK F
def check_F():
    for stem in ["paper1_journal", "paper1_dissertation"]:
        tex = strip_comments(read(PAPER / f"{stem}.tex"))
        if "\\appendix" not in tex:
            continue
        i = tex.index("\\appendix")
        def sents(t):
            t = re.sub(r"\s+", " ", t)
            return [x.strip() for x in re.split(r"(?<=[.])\s+", t) if len(x.strip()) > 90]
        body = set(sents(tex[:i]))
        dup = [x for x in sents(tex[i:]) if x in body]
        for d in dup:
            add("WARN", "F", f"{stem}: kalimat apendiks identik dengan badan teks", d[:80] + "...")

# --------------------------------------------------------------------- main
def main():
    sel = "ABCDEF"
    if "--checks" in sys.argv:
        sel = sys.argv[sys.argv.index("--checks") + 1].upper()
    fns = {"A": check_A, "B": check_B, "C": check_C,
           "D": check_D, "E": check_E, "F": check_F}
    for k in sel:
        if k in fns:
            fns[k]()

    blocks = [f for f in findings if f[0] == "BLOCK"]
    warns = [f for f in findings if f[0] == "WARN"]
    NAMES = {"A": "angka prosa tanpa sumber", "B": "angka tabel tanpa log",
             "C": "do-file tanpa log", "D": "pembangkit berkoefisien keras",
             "E": "rujukan silang ke diri sendiri", "F": "duplikasi apendiks"}
    for lvl, group in (("BLOCK", blocks), ("WARN", warns)):
        if not group:
            continue
        print(f"\n{'='*78}\n{lvl}  ({len(group)})\n{'='*78}")
        for _, ck, msg, where in group:
            print(f"[{ck}] {NAMES[ck]}")
            print(f"     {msg}")
            if where:
                print(f"     {where}")
    print(f"\n{'-'*78}")
    print(f"BLOCK={len(blocks)}  WARN={len(warns)}")
    if not blocks and not warns:
        print("bersih.")
    return 1 if blocks else 0

if __name__ == "__main__":
    sys.exit(main())
