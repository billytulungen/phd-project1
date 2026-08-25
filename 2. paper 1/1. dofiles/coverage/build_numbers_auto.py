#!/usr/bin/env python3
"""
build_numbers_auto.py — bangkitkan 6. paper/numbers_auto.tex dari tabel otoritatif.

Setiap makro diekstrak dari tabel yang sudah dibangkitkan skrip Stata, sehingga
angka di prosa dan angka di tabel berasal dari SATU sumber. Kalau pipeline
dijalankan ulang, jalankan skrip ini dan seluruh angka prosa ikut mutakhir.

GAGAL KERAS bila sebuah pola tidak ditemukan: lebih baik berhenti daripada
diam-diam menulis nilai basi. Itu persis kegagalan yang membuat 48 angka di
main.tex tertinggal dari pipeline.
"""
import os
import re, sys, datetime
from pathlib import Path

ROOT = Path(os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1"))
T    = ROOT / "6. paper/tables"
OUT  = ROOT / "6. paper/numbers_auto.tex"

def cells(fn, row_pat, n=None):
    """Ambil angka bertanda dari baris pertama yang cocok row_pat."""
    txt = (T / fn).read_text(errors="ignore")
    for line in txt.split("\n"):
        if re.search(row_pat, line):
            v = re.findall(r'-?\d+\.\d+', line)
            if n is not None and len(v) < n:
                continue
            return v
    sys.exit(f"GAGAL: pola /{row_pat}/ tidak ditemukan di {fn}")

M, blocks = {}, []
def block(title, src, pairs):
    blocks.append((title, src, pairs))
    for k, v in pairs: M[k] = v

# ── ambang MMI ───────────────────────────────────────────────────────────────
tw = cells("tab_robust_mmi_nb2005.tex", r'TWFE.*absorbing')
cs = cells("tab_robust_mmi_nb2005.tex", r'CS\(2021\) overall ATT')
block("Ambang MMI", "tab_robust_mmi_nb2005.tex", [
    ("mmiTwfeV",  tw[0]), ("mmiTwfeVI",  tw[1]), ("mmiTwfeVII",  tw[2]),
    ("mmiCsV",    cs[0]), ("mmiCsVI",    cs[1]), ("mmiCsVII",    cs[2]),
])

# Headline ATT: sel yang sama dengan kolom MMI>=VI pada tabel ambang, diberi
# nama eksplisit karena prosa merujuknya sebagai estimasi utama, bukan sebagai
# salah satu baris tangga ambang.
block("Headline ATT", "tab_robust_mmi_nb2005.tex", [
    ("attHeadline", cs[1]), ("attHeadlineTwfe", tw[1]),
])

# ── spesifikasi preferensi (provinsi x gelombang) ────────────────────────────
pn = cells("tab_preferred_nb2005.tex", r'no covariates')
pc = cells("tab_preferred_nb2005.tex", r'baseline covariates')
p0 = cells("tab_preferred_nb2005.tex", r'wave of exposure')
p1 = cells("tab_preferred_nb2005.tex", r'one wave after')
block("Spesifikasi preferensi", "tab_preferred_nb2005.tex", [
    ("prefNoCov", pn[0]), ("prefNoCovWarga", pn[1]),
    ("prefCov",   pc[0]), ("prefCovWarga",   pc[1]),
    ("prefEsTzero", p0[0]), ("prefEsTone",   p1[0]),
])

# ── sampel bersama (komposisi) ───────────────────────────────────────────────
cc = cells("tab_composition_common_nb2005.tex", r'Absorbing \$D_\{treat\}\$|Absorbing .D_\{treat')
block("Komposisi sampel bersama", "tab_composition_common_nb2005.tex", [
    ("ccCommunal", cc[0]), ("ccTheft", cc[1]),
    ("ccRobbery",  cc[2]), ("ccAssault", cc[3]), ("ccWarga", cc[4]),
])

# ── province x wave vs wave FE ───────────────────────────────────────────────
pw_base = cells("tab_robust_extra_summary.tex", r'Village \+ wave FE \(baseline\)')
pw_prov = cells("tab_robust_extra_summary.tex", r'province\$?\\?times\$?wave FE|province.*wave FE')
block("FE provinsi x gelombang", "tab_robust_extra_summary.tex", [
    ("waveFeMain", pw_base[0]), ("provWaveMain", pw_prov[0]),
])

# ── gotong royong (uji kapasitas langsung) ───────────────────────────────────
gh = cells("tab_gotong_nb2005.tex", r'Public-purpose.*high involvement')
block("Gotong royong", "tab_gotong_nb2005.tex", [
    ("gotongHighWaveFe", gh[0]), ("gotongHighProvWave", gh[1]),
    ("gotongHighMean",   gh[-1]),
])

# ── tulis ────────────────────────────────────────────────────────────────────
L = ["% " + "="*70,
     "% numbers_auto.tex - DIBANGKITKAN OTOMATIS. JANGAN DIEDIT TANGAN.",
     "% Sumber: 1. dofiles/coverage/build_numbers_auto.py",
     f"% Dibangkitkan: {datetime.date.today().isoformat()}",
     "% Jalankan ulang skrip ini setiap kali pipeline dijalankan ulang.",
     "% " + "="*70, ""]
# blok warisan yang belum punya tabel sumber, dipertahankan apa adanya
L += ["% Blok warisan: drop G6 / Aceh (tab_dropaceh_g6_nb2005.tex; belum diparsing)",
      r"\newcommand{\attDAMain}{-0.0150}",
      r"\newcommand{\attDAMainWarga}{-0.0060}",
      r"\newcommand{\attDADropGsix}{-0.0172}",
      r"\newcommand{\attDADropGsixWarga}{-0.0074}",
      r"\newcommand{\attDADropAceh}{-0.0157}",
      r"\newcommand{\attDADropAcehWarga}{-0.0059}",
      r"\newcommand{\attDADropBoth}{-0.0170}",
      r"\newcommand{\attDADropBothWarga}{-0.0070}", ""]
for title, src, pairs in blocks:
    L.append(f"% Blok: {title}  ({src})")
    for k, v in pairs:
        if not k.isalpha():
            sys.exit(f"GAGAL: nama makro '{k}' mengandung non-huruf; LaTeX hanya menerima huruf")
        L.append(r"\newcommand{\%s}{%s}" % (k, v))
    L.append("")
OUT.write_text("\n".join(L) + "\n")
print(f"ditulis: {OUT.name}  ({sum(len(p) for _,_,p in blocks)} makro baru + 8 warisan)")
for title, src, pairs in blocks:
    print(f"  {title:28s} {', '.join(f'{k}={v}' for k,v in pairs)}")
