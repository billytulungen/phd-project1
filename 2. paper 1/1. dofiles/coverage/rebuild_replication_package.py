#!/usr/bin/env python3
"""
rebuild_replication_package.py - bangun ulang replication_package/ dari pohon hidup.

MASALAH. Paket sebelumnya adalah snapshot beku 2026-07-27: 21 tabel tertinggal,
tiga varian judul yang sudah dipensiunkan, dan code/00_master.do yang merupakan
pipeline berbeda. Paket yang disinkronkan tangan akan membeku lagi, jadi ini
skrip, bukan prosedur. Didaftarkan sebagai langkah master Z.1c-pkg (2026-09-21).

AUDIT REPLIKASI 2026-09-21 (gaya AEA) menemukan lapisan cacat kedua, semuanya
akibat "salin apa adanya":
  1. master deposit memanggil "1. dofiles/..." 204 kali padahal skripnya dikirim
     di code/ -> tiap anak gagal diam-diam r(601) di bawah `capture noisily`;
  2. 16 langkah terdaftar tidak ada di deposit (deposit dibangun sebelum
     langkahnya didaftarkan), termasuk satu-satunya produser tabel yang di-\\input;
  3. dokumen menyuruh menyunting code/config.do dan menjalankan setup.do yang
     tidak ada;
  4. \\graphicspath naskah menunjuk ../5. output/figures/ padahal gambar dikirim
     di paper/figures/;
  5. angka headline di dokumen diketik tangan dan tidak cocok dengan log mana pun.
Karena itu skrip ini kini MENULIS ULANG jalur saat menyalin (1. dofiles/ -> code/,
6. paper/ -> paper/, jalur absolut penulis -> $root / $GIS_PYTHON), MEMBANGKITKAN
config.do, setup.do dan run.sh, mengisi blok dokumen dari numbers_auto.tex dan
dari master, dan GAGAL KERAS bila ada langkah terdaftar yang tidak tersalin atau
sisa jalur penulis yang tertinggal.

YANG DISALIN
  paper/    paper1_journal.{tex,pdf,bbl}, paper1_supplement.{tex,pdf,bbl},
            references.bib, numbers_auto.tex, tables/, figures/
  code/     setiap skrip yang terdaftar di master (+ penutupan transitif: helper
            yang di-`do` anak, _reassert_pystep, 99_cleanup_temp, skrip R),
            coverage/, config.do, setup.do, README_ENV.md
  root      run.sh; blok bertanda di README/REPLICATION/ASSEMBLY/DATA_AVAILABILITY

YANG TIDAK DISALIN
  Mikrodata BPS rahasia, raster ShakeMap, dan berkas ber-ID desa. Paket hanya
  memuat kode dan keluaran agregat; lihat DATA_AVAILABILITY.md.
"""
import datetime as _dt
import os
import re
import shutil
import sys
from pathlib import Path

R    = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
PKG  = R / "replication_package"
MAIN = R / "6. paper/paper1_journal.tex"
SUPP = R / "6. paper/paper1_supplement.tex"
MANUSCRIPTS = ["paper1_journal", "paper1_supplement"]
MASTER_LIVE = R / "1. dofiles/00_master_paper1_nb2005.do"
TODAY = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")

AUTHOR_ROOT   = "/Users/billytulungen/PhD Project/2. paper 1"
AUTHOR_PYTHON = "/Users/billytulungen/gis-env/bin/python3"
AUTHOR_SHELL_PY = re.compile(
    r"""shell bash -c "source '/Users/billytulungen/gis-env/bin/activate' && python3 (.*)"\s*$""", re.M)

# Judul yang pernah dipakai dan sudah pensiun; diganti persis, bukan dengan pola rakus.
RETIRED_TITLES = [
    "Motive Without Mobilization: Earthquakes and Communal Conflict in Indonesia",
    "Earthquakes and the Composition of Village Disorder: Theft, Communal Violence, and the Capacity to Organise",
]

problems = []          # asersi yang gagal; skrip keluar 1 kalau tidak kosong
def fail(msg):
    problems.append(msg); print(f"  !! {msg}")

# ── judul hidup, diambil dari halaman judul supaya tidak pernah menyimpang ──
_src = MAIN.read_text(errors="ignore")
_PATTERNS = [
    r"\\large\\bfseries\s+(.+?)\\par\}.*?\\large\\bfseries\s+(.+?)\\par\}",
    r"\\Large\\bfseries\s+(.+?)\\\\\[0\.4em\]\s*\n\s*(.+?)\\par",
]
m = None
for _p in _PATTERNS:
    m = re.search(_p, _src, re.DOTALL)
    if m:
        break
if not m:
    sys.exit("GAGAL: judul tidak terbaca dari halaman judul paper1_journal.tex")
TITLE = f"{m.group(1).strip()} {m.group(2).strip()}"
print(f"[judul] {TITLE}")
_mv = re.search(r"This version:\s*(.+?)\.?\\par", _src)
VERSION_DATE = _mv.group(1).strip() if _mv else "(tanggal versi tidak terbaca)"

# ── master: langkah terdaftar (baris _step/_pystep yang TIDAK dikomentari) ─────
master_txt = MASTER_LIVE.read_text(errors="ignore")
REG = []                                   # (tag, rel_path) dalam urutan master
for ln in master_txt.splitlines():
    s = ln.strip()
    if s.startswith(("*", "//")):
        continue
    mm = re.match(r'^\s*_(?:py)?step\s+"([^"]+)"(?:\s+"[^"]*")?\s+"(1\.\s*dofiles/[^"]+)"', ln)
    if mm:
        REG.append((mm.group(1), mm.group(2)))
reg_paths = [p for _, p in REG]
print(f"[master] {len(REG)} langkah terdaftar, {len(set(reg_paths))} skrip unik")

# ── penutupan transitif: helper yang dipanggil anak ────────────────────────
# [2026-09-23] Lima skrip R ditambahkan. Master menjalankan R secara MANUAL
# (lihat komentar B2.6c dan B7.9b), sehingga skrip R tidak pernah muncul sebagai
# langkah terdaftar dan karenanya tidak ikut terkirim. Deposit lalu MENYEBUT
# skrip yang tidak ada di dalamnya, yang persis kegagalan yang membuat deposit
# memanggil "1. dofiles/" 204 kali. Sekarang dikirim eksplisit.
EXTRA = ["1. dofiles/_reassert_pystep.do", "1. dofiles/99_cleanup_temp.py",
         "1. dofiles/08_honestdid_r_dcdh_nb2005.R",
         "1. dofiles/37b_honestdid_signrestrict.R",
         "1. dofiles/37c_honestdid_refine_ceiling.R",
         "1. dofiles/37e_honestdid_signrestrict_noctrl.R",
         "1. dofiles/37f_honestdid_refine_noctrl.R",
         "1. dofiles/38_pretrends_power_nb2005.R",
         "1. dofiles/40_honestdid_figure_nb2005.R",
         "1. dofiles/42_honest_contrast_nb2005.R",
         "1. dofiles/42b_honest_contrast_refine.R"]
ship, queue = [], list(dict.fromkeys(reg_paths + EXTRA))
seen = set()
while queue:
    rel = queue.pop(0)
    if rel in seen:
        continue
    seen.add(rel)
    src = R / rel
    if not src.exists():
        fail(f"terdaftar di master tapi tidak ada di disk: {rel}")
        continue
    ship.append(rel)
    if src.suffix != ".do":
        continue
    t = src.read_text(errors="ignore")
    for ref in re.findall(r"1\.\s?dofiles/([^\"'\s]+)", t):
        cand = R / "1. dofiles" / ref
        if cand.suffix == "" and (cand.with_suffix(".do")).exists():
            cand = cand.with_suffix(".do")
        if cand.is_file() and "_archive" not in cand.parts:
            queue.append(str(cand.relative_to(R)))
    # pola `dodir': local dodir "1. dofiles/auxiliary"  +  do "`dodir'/name"
    dodirs = set(re.findall(r'local dodir\s+"1\.\s?dofiles/([^"]+)"', t))
    for d in dodirs:
        for nm in re.findall(r"""do\s+"?`dodir'/([A-Za-z0-9_]+)"?""", t):
            cand = R / "1. dofiles" / d / f"{nm}.do"
            if cand.is_file():
                queue.append(str(cand.relative_to(R)))
            else:
                fail(f"{rel} memanggil `dodir'/{nm} yang tidak ada ({cand})")
closure = [p for p in ship if p not in set(reg_paths) and p not in EXTRA]
print(f"[kode] {len(ship)} skrip dikirim: {len(set(reg_paths))} terdaftar + {len(EXTRA)} eksplisit + {len(closure)} penutupan")
for c in closure:
    print(f"        + {c}")

# ── salin paper/ ───────────────────────────────────────────────────────────
def fresh(d):
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)

fresh(PKG / "paper"); fresh(PKG / "paper/tables"); fresh(PKG / "paper/figures"); fresh(PKG / "code")

for f in ["references.bib", "numbers_auto.tex", "STRUKTUR_NASKAH.md"]:
    src = R / "6. paper" / f
    if src.exists():
        shutil.copy2(src, PKG / "paper" / f)
    else:
        fail(f"6. paper/{f} tidak ada")

GRAPHICSPATH_OLD = r"\graphicspath{{../5. output/figures/}}"
GRAPHICSPATH_NEW = r"\graphicspath{{figures/}}"
for stem in MANUSCRIPTS:
    for ext in ("tex", "pdf", "bbl"):
        src = R / "6. paper" / f"{stem}.{ext}"
        if not src.exists():
            (fail if ext == "tex" else print)(f"  PERINGATAN: {stem}.{ext} tidak ada")
            continue
        dst = PKG / "paper" / f"{stem}.{ext}"
        if ext == "tex":
            txt = src.read_text(errors="ignore")
            if GRAPHICSPATH_OLD not in txt and GRAPHICSPATH_NEW not in txt:
                fail(f"{stem}.tex: \\graphicspath tidak dikenali; gambar tidak akan ditemukan")
            dst.write_text(txt.replace(GRAPHICSPATH_OLD, GRAPHICSPATH_NEW))
        else:
            shutil.copy2(src, dst)

n_tab = 0
for t in (R / "6. paper/tables").glob("*.tex"):
    shutil.copy2(t, PKG / "paper/tables" / t.name); n_tab += 1

def inputs_of(tex):
    s = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in tex.read_text(errors="ignore").split("\n"))
    return re.findall(r"\\input\{tables/([A-Za-z0-9_]+)(?:\.tex)?\}", s)

def figs_of(tex):
    s = "\n".join(re.sub(r"(?<!\\)%.*$", "", l) for l in tex.read_text(errors="ignore").split("\n"))
    return re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", s)

DOCS = {"J": MAIN, "S": SUPP}
wanted_tabs = {}
for k, tex in DOCS.items():
    for nm in inputs_of(tex):
        wanted_tabs.setdefault(nm, set()).add(k)
wanted_figs = {}
for k, tex in DOCS.items():
    for nm in figs_of(tex):
        wanted_figs.setdefault(nm, set()).add(k)

n_fig = 0
for name in wanted_figs:
    for cand in (R / "5. output/figures" / name, R / "6. paper/figures" / name):
        if cand.exists():
            shutil.copy2(cand, PKG / "paper/figures" / name); n_fig += 1
            break
    else:
        fail(f"gambar yang di-include naskah tidak ada: {name}")
for nm in wanted_tabs:
    if not (PKG / "paper/tables" / f"{nm}.tex").exists():
        fail(f"tabel yang di-\\input naskah tidak ada di deposit: {nm}.tex")

# ── salin code/ dengan penulisan ulang jalur ────────────────────────────────
RE_DOFILES = re.compile(r"1\.\s?dofiles(?=[/\"'])")
RE_PAPER   = re.compile(r"6\.\s?paper(?=[/\"'])")
RE_ROOT    = re.compile(re.escape(AUTHOR_ROOT))
PYSTEP_SHELL_OLD = 'shell "`pyexe\'" "`file\'" || touch "`pyfail\'"'
PYSTEP_SHELL_NEW = 'shell PROJECT_ROOT="`c(pwd)\'" "`pyexe\'" "`file\'" || touch "`pyfail\'"'

def portable(text, suffix, is_master=False, name=""):
    text = RE_DOFILES.sub("code", text)
    text = RE_PAPER.sub("paper", text)
    text = text.replace("00_master_paper1_nb2005.do", "00_master.do")
    if suffix == ".do":
        text = AUTHOR_SHELL_PY.sub(r'shell "$GIS_PYTHON" \1', text)
        text = text.replace(f'"{AUTHOR_PYTHON}"', '"$GIS_PYTHON"')
        text = RE_ROOT.sub("$root", text)
    if name in ("00_master.do", "_reassert_pystep.do"):
        if text.count(PYSTEP_SHELL_OLD) != 1:
            fail(f"{name}: baris shell _pystep tidak ditemukan tepat sekali; PROJECT_ROOT tidak diteruskan")
        text = text.replace(PYSTEP_SHELL_OLD, PYSTEP_SHELL_NEW)
    if is_master:
        anchor = "* -- Portable paths (EDIT for your machine) -----------------------------------\n"
        if text.count(anchor) != 1:
            fail("master: blok 'Portable paths' tidak ditemukan; config.do tidak dimuat")
        text = text.replace(anchor, anchor +
            '* DEPOSIT: paths are set ONLY in code/config.do (globals root, GIS_PYTHON).\n'
            '* Works when launched from the deposit root or from code/.\n'
            'capture do "code/config.do"\n'
            'if _rc capture do "config.do"\n'
            'if "$root" == "" | "$GIS_PYTHON" == "" {\n'
            '    di as error "code/config.do must set the globals root and GIS_PYTHON (see README.md)."\n'
            '    exit 601\n'
            '}\n')
        # Z.1c-pkg membangun ulang deposit dari pohon penulis; tidak berlaku di dalam deposit.
        pk = '_pystep "Z.1c-pkg" "`GIS_PYTHON\'" "code/coverage/rebuild_replication_package.py"\n'
        if text.count(pk) != 1:
            fail("master: baris Z.1c-pkg tidak ditemukan tepat sekali")
        text = text.replace(pk, "* (deposit) Z.1c-pkg rebuilds this package from the author's tree; not run here.\n* " + pk)
    return text

n_code = 0
for rel in ship:
    src = R / rel
    dst = PKG / "code" / Path(rel).relative_to("1. dofiles")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix in (".do", ".py", ".R"):
        dst.write_text(portable(src.read_text(errors="ignore"), src.suffix, name=dst.name))
    else:
        shutil.copy2(src, dst)
    n_code += 1
(PKG / "code/00_master.do").write_text(portable(master_txt, ".do", is_master=True, name="00_master.do"))
env_doc = R / "1. dofiles/README_ENV.md"
if env_doc.exists():
    (PKG / "code/README_ENV.md").write_text(portable(env_doc.read_text(errors="ignore"), ".md"))
cov = PKG / "code/coverage"; cov.mkdir(exist_ok=True)
for b in (R / "1. dofiles/coverage").glob("*.py"):
    (cov / b.name).write_text(portable(b.read_text(errors="ignore"), ".py", name=b.name))
gis_req = R / "1. dofiles/gis/requirements.txt"
if gis_req.exists():
    shutil.copy2(gis_req, PKG / "code/gis/requirements.txt")

# asersi: setiap langkah terdaftar ada di deposit; tidak ada sisa jalur penulis
for tag, rel in REG:
    if not (PKG / "code" / Path(rel).relative_to("1. dofiles")).exists():
        fail(f"langkah {tag} ({rel}) tidak tersalin ke deposit")
dep_master = (PKG / "code/00_master.do").read_text()
for pat, what in [('"1. dofiles/', 'master deposit masih memanggil "1. dofiles/'),
                  (AUTHOR_ROOT, "master deposit masih memuat jalur absolut penulis"),
                  ("gis-env", "master deposit masih memuat gis-env penulis")]:
    n = dep_master.count(pat)
    if n:
        fail(f"{what} ({n}x)")
resid = {"1. dofiles": 0, "6. paper": 0, "author_root_do": 0, "gis-env_do": 0}
for f in (PKG / "code").rglob("*"):
    if f.suffix not in (".do", ".py", ".R", ".md") or f.name in ("config.do", "setup.do"):
        continue          # keduanya dibangkitkan di bawah; config.do sengaja memuat petunjuk "gis-env"
    t = f.read_text(errors="ignore")
    resid["1. dofiles"] += len(RE_DOFILES.findall(t))
    resid["6. paper"] += len(RE_PAPER.findall(t))
    if f.suffix == ".do":
        live = [l for l in t.splitlines() if not l.lstrip().startswith(("*", "//"))]
        resid["author_root_do"] += sum(l.count(AUTHOR_ROOT) for l in live)
        resid["gis-env_do"] += sum(l.count("gis-env") for l in live)
for k, v in resid.items():
    if v:
        fail(f"sisa rujukan '{k}' di code/: {v}")
print(f"[salin] tabel {n_tab}, gambar {n_fig}, skrip {n_code} (+ master, coverage/, README_ENV.md)")

# ── config.do / setup.do / run.sh ──────────────────────────────────────────
(PKG / "code/config.do").write_text(f'''* config.do - the ONLY file a replicator edits.
* Sets two Stata globals read by code/00_master.do and by every child do-file.
*   root        the deposit root: the folder that holds code/, paper/, 2. log/,
*               3. temp/, 4. cleandata/, 5. output/ (and 00. rawdata/ for Tier A)
*   GIS_PYTHON  a Python 3 interpreter with geopandas, rasterio, rasterstats,
*               numpy, pandas, scipy, scikit-learn, matplotlib
*               (pip install -r code/gis/requirements.txt)
* Tier A (raw -> panel) additionally reads the environment variables
* SHAKEMAP_ROOT and KRB_ROOT; see code/README_ENV.md.
global root       "/path/to/replication_package"
global GIS_PYTHON "/path/to/gis-env/bin/python3"
''')

PKGS = [  # (installation name, command checked with -which-, source)
    ("reghdfe", "reghdfe", "ssc"), ("ftools", "ftools", "ssc"), ("estout", "esttab", "ssc"),
    ("csdid", "csdid", "ssc"), ("drdid", "drdid", "ssc"), ("coefplot", "coefplot", "ssc"),
    ("boottest", "boottest", "ssc"), ("wyoung", "wyoung", "ssc"), ("ppmlhdfe", "ppmlhdfe", "ssc"),
    ("eventstudyinteract", "eventstudyinteract", "ssc"), ("avar", "avar", "ssc"),
    ("did_imputation", "did_imputation", "ssc"), ("did_multiplegt_dyn", "did_multiplegt_dyn", "ssc"),
    ("bacondecomp", "bacondecomp", "ssc"), ("psacalc", "psacalc", "ssc"), ("unique", "unique", "ssc"),
    ("reclink2", "reclink2", "ssc"),
    ("honestdid", "honestdid", "github:mcaceresb/stata-honestdid"),
]
setup_lines = ['''* setup.do - install and verify every community-contributed Stata package the
* pipeline calls. Generated by code/coverage/rebuild_replication_package.py from a
* scan of the registered do-files (commands: reghdfe, esttab/eststo/estadd, csdid,
* boottest, wyoung, ppmlhdfe, eventstudyinteract, did_imputation,
* did_multiplegt_dyn, honestdid, bacondecomp, psacalc, unique, reclink2, plus the
* dependencies ftools, drdid, coefplot, avar).
* Installs only what is missing, prints every version, and EXITS WITH AN ERROR if
* any package is still absent, so run.sh stops before the eight-hour master.
version 19
set more off
di as text "Stata " c(stata_version) " " c(edition_real) "  (" c(os) ")"
if c(stata_version) < 19 di as error "WARNING: the do-files declare version 19; older Stata may fail."
local missing ""
''']
for pkg, cmd, srcx in PKGS:
    if srcx == "ssc":
        inst = f'ssc install {pkg}, replace'
    else:
        repo = srcx.split(":", 1)[1]
        inst = f'net install {pkg}, from("https://raw.githubusercontent.com/{repo}/main") replace'
    setup_lines.append(f'''capture which {cmd}
if _rc {{
    di as text "installing {pkg} ..."
    capture noisily {inst}
}}
capture noisily which {cmd}
if _rc local missing "`missing' {pkg}"
''')
setup_lines.append('''* HonestDiD ships a compiled plugin; report (non-fatal) whether it loads.
capture noisily honestdid _plugin_check
if "`missing'" != "" {
    di as error _newline "setup.do: the following packages could NOT be installed:`missing'"
    di as error "Install them by hand (internet access is required for ssc/net install) and re-run."
    exit 601
}
di as text _newline "setup.do: all packages present."
''')
(PKG / "code/setup.do").write_text("".join(setup_lines))

(PKG / "run.sh").write_text('''#!/usr/bin/env bash
# run.sh - reproduce the paper from this deposit. See README.md, "Instructions".
#   bash run.sh                      # default Stata binary below
#   STATA=/path/to/stata-mp bash run.sh
# Steps: cd to the deposit root (Stata batch mode cannot take a do-file path that
# contains spaces, and "1. dofiles"-style folder names do), export PROJECT_ROOT,
# run code/setup.do (packages), then code/00_master.do, then FAIL LOUDLY if the
# batch log shows any r(#) error or FAILED step, or lacks the success sentinel.
# `stata -b` itself exits 0 whatever happened, so the log is the only signal.
set -u
cd "$(dirname "$0")" || exit 2
export PROJECT_ROOT="$(pwd)"
STATA="${STATA:-/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp}"
if [ ! -x "$STATA" ]; then
  for c in stata-mp stata-se stata StataMP StataSE Stata; do
    if command -v "$c" >/dev/null 2>&1; then STATA="$(command -v "$c")"; break; fi
  done
fi
[ -x "$STATA" ] || { echo "run.sh: Stata binary not found; set STATA=/path/to/stata-mp" >&2; exit 2; }
[ -f code/config.do ] || { echo "run.sh: code/config.do missing" >&2; exit 2; }
if grep -q '/path/to/' code/config.do; then
  echo "run.sh: edit code/config.do first (root and GIS_PYTHON still hold placeholders)" >&2; exit 2
fi

check_log () {   # $1 = batch log, $2 = required sentinel ("" = none)
  local log="$1" sentinel="$2" bad=0
  [ -f "$log" ] || { echo "run.sh: $log was not produced" >&2; return 1; }
  if grep -nE '^r\\([0-9]+\\);' "$log"; then echo "run.sh: r(#) error(s) in $log" >&2; bad=1; fi
  if grep -n 'FAILED' "$log"; then echo "run.sh: FAILED step(s) in $log" >&2; bad=1; fi
  if [ -n "$sentinel" ] && ! grep -q "$sentinel" "$log"; then
    echo "run.sh: sentinel \\"$sentinel\\" absent from $log" >&2; bad=1
  fi
  return $bad
}

echo "== setup.do (Stata packages) =="
"$STATA" -b do code/setup.do
check_log setup.log "setup.do: all packages present." || exit 1

echo "== 00_master.do (this takes hours; log: 00_master.log and 2. log/) =="
"$STATA" -b do code/00_master.do
check_log 00_master.log "All steps completed with rc=0." || exit 1
echo "run.sh: master completed with no r(#) errors and no FAILED steps."
''')
os.chmod(PKG / "run.sh", 0o755)

# ── dokumen: judul, dan blok yang dibangkitkan ──────────────────────────────
def fill(text, block, body):
    beg, end = f"<!-- {block}:BEGIN -->", f"<!-- {block}:END -->"
    if beg not in text or end not in text:
        return text, False
    pre, rest = text.split(beg, 1)
    _, post = rest.split(end, 1)
    return f"{pre}{beg}\n{body.rstrip()}\n{end}{post}", True

# numbers_auto.tex -> makro per blok
na = (R / "6. paper/numbers_auto.tex").read_text(errors="ignore")
NA, blocks, cur = {}, [], ("(tanpa blok)", "")
for ln in na.splitlines():
    mb = re.match(r"%\s*Blok:\s*(.+?)\s*\((\S+)\)", ln)
    if mb:
        cur = (mb.group(1), mb.group(2)); continue
    mc = re.match(r"\\newcommand\{\\(\w+)\}\{([^}]*)\}", ln)
    if mc:
        NA[mc.group(1)] = mc.group(2); blocks.append((cur[0], cur[1], mc.group(1), mc.group(2)))
if not NA:
    fail("numbers_auto.tex tidak memuat satu pun \\newcommand")

def cells(line):
    return [c.strip() for c in re.sub(r"\\\\\s*$", "", line.strip()).split("&")]
NUM = re.compile(r"-?\d+\.\d+")
def tab_lines(name):
    p = PKG / "paper/tables" / name
    return p.read_text(errors="ignore").splitlines() if p.exists() else []

def row_after(lines, prefix, col, nxt=False):
    """koefisien (nxt=False) atau SE di baris berikutnya (nxt=True) pada kolom col."""
    for i, l in enumerate(lines):
        if l.lstrip().startswith(prefix):
            c = cells(lines[i + 1] if nxt else l)
            mm = NUM.search(c[col]) if col < len(c) else None
            return mm.group() if mm else None
    return None

head_rows = []
# 1) headline TWFE / CS pada ambang MMI>=VI, sumber blok "Headline ATT" numbers_auto
tl = tab_lines("tab_robust_mmi_nb2005.tex")
tw_b, tw_se = row_after(tl, "TWFE $D_{treat}$", 2), row_after(tl, "TWFE $D_{treat}$", 2, nxt=True)
cs_b, cs_se = row_after(tl, "CS(2021) overall ATT", 2), row_after(tl, "CS(2021) overall ATT", 2, nxt=True)
n_obs = next((cells(l)[2] for l in tl if l.lstrip().startswith("Observations")), None)
n_ever = next((cells(l)[2] for l in tl if l.lstrip().startswith("Ever-treated villages")), None)
for macro, val in [("attHeadlineTwfe", tw_b), ("attHeadline", cs_b)]:
    if macro in NA and val is not None and float(NA[macro]) != float(val):
        fail(f"numbers_auto \\{macro}={NA[macro]} tidak sama dengan tab_robust_mmi kolom (2) = {val}")
if tw_b and tw_se and cs_b and cs_se and n_obs:
    head_rows.append(("Absorbing TWFE `D_treat` on `conflict_any` (MMI≥VI, village + wave FE, baseline-2002×wave controls)",
                      f"{tw_b} ({tw_se})", n_obs, "tab_robust_mmi_nb2005.tex col. 2; `\\attHeadlineTwfe`"))
    head_rows.append(("CS(2021) overall ATT on `conflict_any` (MMI≥VI)",
                      f"{cs_b} ({cs_se})", n_obs, "tab_robust_mmi_nb2005.tex col. 2; `\\attHeadline`"))
else:
    fail("headline TWFE/CS tidak terbaca dari tab_robust_mmi_nb2005.tex")
# 2) komposisi: communal vs theft pada sampel bersama
cl = tab_lines("tab_composition_common_nb2005.tex")
hdr = next((l for l in cl if "Communal" in l and "Theft" in l), None)
if hdr:
    names = [re.sub(r"\\multicolumn\{1\}\{c\}\{(.*?)\}", r"\1", c) for c in cells(hdr)[1:]]
    n_cc = next((cells(l)[1] for l in cl if l.lstrip().startswith("Observations")), None)
    for nm, macro in [("Communal", "ccCommunal"), ("Theft", "ccTheft"), ("Warga", "ccWarga")]:
        if nm in names:
            col = names.index(nm) + 1
            b, se = row_after(cl, "Absorbing $D_{treat}$", col), row_after(cl, "Absorbing $D_{treat}$", col, nxt=True)
            if macro in NA and b is not None and float(NA[macro]) != float(b):
                fail(f"numbers_auto \\{macro}={NA[macro]} tidak sama dengan tab_composition_common {nm} = {b}")
            if b and se:
                head_rows.append((f"Absorbing `D_treat` on {nm.lower()} (common seven-wave crime-module sample, no controls)",
                                  f"{b} ({se})", n_cc or "", f"tab_composition_common_nb2005.tex; `\\{macro}`"))
# 3) spesifikasi preferensi (prov x wave FE): koefisien dari numbers_auto saja
for macro, lab in [("prefCov", "Preferred specification, province×wave FE, with controls: `conflict_any`"),
                   ("prefCovWarga", "Preferred specification, province×wave FE, with controls: `conflict_warga`")]:
    if macro in NA:
        head_rows.append((lab, NA[macro], "", f"tab_preferred_nb2005.tex; `\\{macro}`"))

HEAD = [f"**Headline numbers (generated {TODAY} from `paper/numbers_auto.tex` and the shipped tables; SEs clustered by village, in parentheses).** "
        f"The always-treated 2005 cohort is excluded; {n_ever or '(see table)'} ever-treated villages in the MMI≥VI sample. "
        "Do not edit by hand: `code/coverage/rebuild_replication_package.py` rewrites this block on every master run.", "",
        "| Quantity | Estimate (SE) | N | Source |", "|---|---|---|---|"]
HEAD += [f"| {q} | {v} | {n} | {s} |" for q, v, n, s in head_rows]
HEAD = "\n".join(HEAD)

NUMBERS = ["| Macro | Value | Block | Source table |", "|---|---|---|---|"]
NUMBERS += [f"| `\\{m}` | {v} | {b} | `{s}` |" for b, s, m, v in blocks]
NUMBERS = f"Copied from `paper/numbers_auto.tex` ({len(NA)} macros) on {TODAY}.\n\n" + "\n".join(NUMBERS)

# produsen tabel/gambar (logika check_table_provenance.py)
WRITES = re.compile(r"(file write|export delimited|outsheet|esttab|estout|write_text|\.write\(|open\([^)]*['\"]w['\"]|shutil\.copy|graph export|savefig|to_csv)")
prod_tab, prod_fig = {}, {}
# Hanya skrip yang DIKIRIM di deposit yang bisa disebut produsen: skrip terdaftar
# dan penutupannya, plus pembangun tabel coverage/build_*.py. Master, skrip ini
# sendiri, dan penyalin tabel (sync_paper_tables.py) dikecualikan: ketiganya
# menyebut nama tabel tanpa menghasilkannya.
SKIP_AS_PRODUCER = {"00_master_paper1_nb2005.do", "rebuild_replication_package.py", "sync_paper_tables.py"}
scan_files = [R / rel for rel in ship] + list((R / "1. dofiles/coverage").glob("build_*.py"))
scan_files = [f for f in scan_files if f.suffix in (".do", ".py") and f.name not in SKIP_AS_PRODUCER]
for f in scan_files:
    try:
        t = f.read_text(errors="ignore")
    except OSError:
        continue
    if not WRITES.search(t):
        continue
    # tabel: do-file Stata mana pun yang menulis, atau pembangun coverage/build_*.py;
    # skrip Python lain (mis. pembangun gambar) hanya MEMBACA tabel.
    if f.suffix == ".do" or (f.parent.name == "coverage" and f.name.startswith("build_")):
        for mt in re.finditer(r"\b(tab_[A-Za-z0-9_]+)\.tex", t):
            ln = t[t.rfind("\n", 0, mt.start()) + 1: mt.start()]
            if not ln.lstrip().startswith(("*", "#", "//")):
                prod_tab.setdefault(mt.group(1), set()).add(f)
    for mf in re.finditer(r"\b(fig_[A-Za-z0-9_]+)\b", t):
        ln = t[t.rfind("\n", 0, mf.start()) + 1: mf.start()]
        if not ln.lstrip().startswith(("*", "#", "//")) and re.search(r"graph export|savefig|export_graph|to_file", t):
            prod_fig.setdefault(mf.group(1), set()).add(f)
tag_of = {}
for tag, rel in REG:
    tag_of.setdefault(Path(rel).name, []).append(tag)

def describe(files):
    out = []
    for f in sorted(files, key=lambda x: x.name):
        rel = str(f.relative_to(R / "1. dofiles"))
        if f.parent.name == "coverage" and f.suffix == ".py":
            tags = ["Z.1c"] if f.name.startswith("build_") else ["-"]
        else:
            tags = tag_of.get(f.name, ["**UNREGISTERED**"])
        out.append(f"`code/{rel}` [{', '.join(tags)}]")
    return "; ".join(out)

TABLEMAP = [f"Generated {TODAY}. J = paper1_journal.tex, S = paper1_supplement.tex. Tags refer to `code/00_master.do`; "
            "Python builders in `code/coverage/` run under Z.1c.", "",
            "| Table (`paper/tables/`) | In | Producer(s) [master step] |", "|---|---|---|"]
n_orphan = 0
for nm in sorted(wanted_tabs):
    pr = prod_tab.get(nm)
    if not pr:
        n_orphan += 1
        TABLEMAP.append(f"| `{nm}.tex` | {'/'.join(sorted(wanted_tabs[nm]))} | **NO PRODUCER FOUND** |")
    else:
        TABLEMAP.append(f"| `{nm}.tex` | {'/'.join(sorted(wanted_tabs[nm]))} | {describe(pr)} |")
TABLEMAP = "\n".join(TABLEMAP)
FIGMAP = ["| Figure (`paper/figures/`) | In | Producer(s) [master step] |", "|---|---|---|"]
for nm in sorted(wanted_figs):
    stem = Path(nm).stem
    pr = prod_fig.get(stem)
    FIGMAP.append(f"| `{nm}` | {'/'.join(sorted(wanted_figs[nm]))} | {describe(pr) if pr else '**NO PRODUCER FOUND**'} |")
FIGMAP = "\n".join(FIGMAP)
if n_orphan:
    print(f"  PERINGATAN: {n_orphan} tabel tanpa produsen terdeteksi (lihat TABLEMAP); gerbang Z.1h yang memutus")

# Tier A: blok [A] master (dari `if `run_tierA' {` sampai `}` di kolom 0)
TIERA = ["| Step | Script (deposit path) | What it does |", "|---|---|---|"]
inA = False
for ln in master_txt.splitlines():
    if re.match(r"^if `run_tierA' \{", ln):
        inA = True; continue
    if inA and ln.startswith("}"):
        break
    if inA:
        mm = re.match(r'^\s*_(?:py)?step\s+"([^"]+)"(?:\s+"[^"]*")?\s+"1\.\s*dofiles/([^"]+)"\s*(?://\s*(.*))?$', ln)
        if mm:
            TIERA.append(f"| {mm.group(1)} | `code/{mm.group(2)}` | {(mm.group(3) or '').strip()} |")
TIERA = "\n".join(TIERA)

# isi paket
def count(globpat):
    return sum(1 for _ in (PKG / "code").rglob(globpat))
CONTENTS = f"""```text
replication_package/                 (rebuilt {TODAY})
├── README.md              Deposit README (overview, requirements, instructions)
├── DATA_AVAILABILITY.md   Source-by-source provenance, license, access
├── REPLICATION.md         Replication guide: exhibit map, Tier A, in-text numbers (generated blocks)
├── ASSEMBLY.md            This file (structure, portability, how to run)
├── LICENSE.txt            Code license (BSD-3-Clause); data not re-licensed
├── codebook.md            Variable codebook for the analysis panel
├── code-check.csv         Legacy exhibit map (July 2026); superseded by REPLICATION.md
├── run.sh                 cd to root -> setup.do -> 00_master.do -> fail on r(#)/FAILED
├── code/                  {count('*.do')} .do + {count('*.py')} .py + {count('*.R')} .R, paths rewritten for this layout
│   ├── config.do          <- EDIT: $root and $GIS_PYTHON (the only file to edit)
│   ├── setup.do           install + verify the {len(PKGS)} community Stata packages; fails if one is absent
│   ├── 00_master.do       run this ({len(REG)} registered steps; Tier A off by default)
│   ├── clean_raw/ auxiliary/ 12_reanchor2005/ 12_reanchor_native/   Tier-A cleaning, crosswalks, canonical panel
│   ├── gis/ gis2025/ mechanism/                                        Python spatial joins and intermediate builders
│   ├── audit/ diagnostics/                                              verification do-files run by the master ([V])
│   ├── coverage/          table builders, numbers_auto builder, verification gates (Z.1b-Z.1i)
│   └── *.do               analysis, robustness, mechanisms, figures (Tier B)
└── paper/                 manuscript as submitted; \\graphicspath rewritten to figures/

**Compiling the manuscripts.** `paper1_journal.tex` and `paper1_supplement.tex`
reference each other through `xr`, so the order matters: compile the supplement
first, then the journal, then repeat once. Compiling the journal on its own
leaves roughly sixty cross-references undefined, because the supplement's `.aux`
does not yet exist. Both files compile with zero undefined references in that
order.
    ├── paper1_journal.{{tex,pdf,bbl}}     main text + appendix
    ├── paper1_supplement.{{tex,pdf,bbl}}  supplementary material
    ├── references.bib, numbers_auto.tex, STRUKTUR_NASKAH.md
    ├── tables/            {n_tab} tables (every table either manuscript \\input{{}}s)
    └── figures/           {n_fig} figures (every figure either manuscript includes)
```"""

PKGVERSION = (f"**Package rebuilt:** {TODAY} by `code/coverage/rebuild_replication_package.py` (master step Z.1c-pkg) "
              f"from the live tree. Manuscript title page: \"This version: {VERSION_DATE}\". "
              f"Master: {len(REG)} registered steps; code shipped: {n_code} scripts + coverage/.")

n_doc = 0
for doc in sorted(PKG.glob("*.md")):
    txt = doc.read_text(errors="ignore"); new = txt
    for old in RETIRED_TITLES:
        new = new.replace(old, TITLE)
    for block, body in [("PKGVERSION", PKGVERSION), ("HEADLINE", HEAD), ("NUMBERS", NUMBERS),
                        ("TABLEMAP", TABLEMAP), ("FIGMAP", FIGMAP), ("TIERA", TIERA), ("CONTENTS", CONTENTS)]:
        new, _ = fill(new, block, body)
    if new != txt:
        doc.write_text(new); n_doc += 1
    for old in RETIRED_TITLES:
        if old in new:
            fail(f"{doc.name} masih memuat judul lama")
print(f"[dokumen] {n_doc} berkas diperbarui; judul: {TITLE}")

if problems:
    print(f"\n[GAGAL] {len(problems)} masalah:")
    for p_ in problems:
        print(f"   - {p_}")
    sys.exit(1)
print("[DONE] paket dibangun ulang dari pohon hidup")
