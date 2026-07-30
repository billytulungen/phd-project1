"""
Fill missing markitdown conversions for questionnaire_audit_markitdown folder.
Converts PODES (1990-2020 gaps) and Susenas (Kor missing years + special modules).
"""

import subprocess
import re
from pathlib import Path

KUESIONER_ROOT = Path("/Users/billytulungen/PhD Project/0. dataset/kuesioner")
OUTPUT_DIR = Path("/Users/billytulungen/PhD Project/2. paper 1/5. output/drafts/questionnaire_audit_markitdown")
MARKITDOWN = Path("/Users/billytulungen/PhD Project/.venv/bin/markitdown")

SKIP_PATTERNS = [".DS_Store", "~$", "Autosaved", "PENTING UNTUK DIBACA", "tidak didiseminasikan",
                 "tidak Didiseminasikan", "tidak didiseminasikan", "Downloads", "downloads"]
SKIP_EXTENSIONS = {".dta", ".csv", ".sav", ".sas7bdat", ".zip", ".rar", ".7z"}


def make_stem(source_path: Path) -> str:
    """Convert source path to output filename stem (underscore-separated, lowercase)."""
    rel = source_path.relative_to(KUESIONER_ROOT)
    parts = list(rel.parts)
    raw = "_".join(parts)
    raw = re.sub(r"[^\w\s]", "_", raw)
    raw = re.sub(r"\s+", "_", raw)
    raw = re.sub(r"_+", "_", raw)
    return raw.lower().strip("_")


def should_skip(p: Path) -> bool:
    if p.suffix.lower() in SKIP_EXTENSIONS:
        return True
    for pat in SKIP_PATTERNS:
        if pat.lower() in p.name.lower():
            return True
    return False


# Files to convert — grouped by survey/module
FILES_TO_CONVERT = []

# ─── PODES missing waves ──────────────────────────────────────────────────────
podes_root = KUESIONER_ROOT / "Pendataan Potensi Desa (PODES)"
for year in ["1990", "1993", "1996", "2000", "2019", "2020"]:
    year_dir = podes_root / year
    if year_dir.exists():
        for f in sorted(year_dir.iterdir()):
            if f.is_file() and not should_skip(f):
                FILES_TO_CONVERT.append(f)

# ─── Susenas Kor missing years ────────────────────────────────────────────────
sus_kor_root = KUESIONER_ROOT / "Susenas Kor (Individu & RT) + Modul Konsumsi"
for year in ["2010", "2012", "2013", "2015", "2016", "2017", "2019", "2020"]:
    year_dir = sus_kor_root / year
    if year_dir.exists():
        for f in sorted(year_dir.rglob("*")):
            if f.is_file() and not should_skip(f):
                FILES_TO_CONVERT.append(f)

# ─── Susenas Modul Ketahanan Sosial (entirely missing) ───────────────────────
for f in sorted((KUESIONER_ROOT / "Susenas Modul Ketahanan Sosial").rglob("*")):
    if f.is_file() and not should_skip(f):
        FILES_TO_CONVERT.append(f)

# ─── Susenas Modul Sosial Budaya dan Pendidikan (entirely missing) ────────────
for f in sorted((KUESIONER_ROOT / "Susenas Modul Sosial Budaya dan Pendidikan").rglob("*")):
    if f.is_file() and not should_skip(f):
        FILES_TO_CONVERT.append(f)

# ─── Susenas Modul Kesehatan dan Perumahan (entirely missing) ────────────────
for f in sorted((KUESIONER_ROOT / "Susenas Modul Kesehatan dan Perumahan").rglob("*")):
    if f.is_file() and not should_skip(f):
        FILES_TO_CONVERT.append(f)


# ─── Run conversions ─────────────────────────────────────────────────────────
already_done = {f.stem for f in OUTPUT_DIR.glob("*.md")}

success, skipped, failed = 0, 0, 0

for src in FILES_TO_CONVERT:
    stem = make_stem(src)
    out_path = OUTPUT_DIR / f"{stem}.md"

    if stem in already_done:
        print(f"[SKIP already exists] {src.name}")
        skipped += 1
        continue

    print(f"[CONVERT] {src.relative_to(KUESIONER_ROOT)}")
    try:
        result = subprocess.run(
            [str(MARKITDOWN), str(src), "-o", str(out_path)],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            print(f"  → OK: {out_path.name}")
            success += 1
        else:
            # markitdown sometimes writes output but exits non-zero
            if out_path.exists() and out_path.stat().st_size > 0:
                print(f"  → OK (non-zero exit but output written): {out_path.name}")
                success += 1
            else:
                print(f"  → FAILED: {result.stderr.strip()[:120]}")
                failed += 1
    except subprocess.TimeoutExpired:
        print(f"  → TIMEOUT: {src.name}")
        failed += 1
    except Exception as e:
        print(f"  → ERROR: {e}")
        failed += 1

print(f"\n{'='*60}")
print(f"Done: {success} converted | {skipped} skipped (already exist) | {failed} failed")
