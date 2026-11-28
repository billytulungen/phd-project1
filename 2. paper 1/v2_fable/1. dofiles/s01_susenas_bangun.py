"""
s01_susenas_bangun.py  (v2_fable; deviation D86a, logged in quality_reports/log_deviasi_v3.md before this code ran)
---------------------
Village-year and unit-year panel of household outcomes from Susenas Kor March 2012-2025. DATA BUILD ONLY (gate G1):
no exposure file is opened, nothing is merged, correlated or regressed against earthquake exposure.

Two stages (run in this order):
  python3 -I s01_susenas_bangun.py ekstrak 2013 2012 ...   read only the needed columns of each year's Susenas file.
        Data rule (Billy, 22 Nov 2026): raw Susenas files are NEVER opened from the Google Drive folder in Finder
        (~/Library/CloudStorage). Each raw file is copied with `rclone copyto gdrive:<path>` to a temporary file in
        3. temp/s01_unduh/, one file at a time, read there, and the temporary file is deleted at once (also on error).
        Free disk is checked against the file size before every copy; the run stops if less than MIN_FREE_GB would
        remain. Requires a live rclone token (`rclone config reconnect gdrive:` when it has expired).
        Output: 3. temp/s01_susenas_ekstrak/<year>_<part>.parquet (restricted microdata extract, local only, never
        synced: sinkron_drive.sh excludes 3. temp) + <year>_<part>_labels.json (value labels, non-confidential).
        History: the 21 Nov 2026 build read 2012-2014, 2016-2018 and 2024-2025 from the Drive mount (segments with
        eviction) and 2015, 2019-2023 with `rclone cat` into memory; that code was replaced by the rule above.
  python3 -I s01_susenas_bangun.py bangun    code outcomes per year (household level first), household-weighted
        village means, link villages to CAS26-R units, unit means, QA report.
  python3 -I s01_susenas_bangun.py hapus     delete the restricted extracts in 3. temp after the build is final.

Inputs (read only; Drive paths are fetched with rclone, never opened through Finder):
  My Drive/SUSENAS/<year>m.dta, 2012-2023 (merged Kor individual files; household items repeated on member rows)
  My Drive/PERMINTAAN DATA SUSENAS/SUSENAS 2024  - 2025 ID DESA/SUSENAS 2024/ssn202403_kor_{rt,ind1}_iddesa.dta
        (original BPS .dbf + rebuilt village id; no other merged variables)
  My Drive/PERMINTAAN DATA SUSENAS/SUSENAS 2024 - 2025/2025/SUSENAS 2025/{kor25rmt,kor25ind,mod430}.dta
  My Drive/PERMINTAAN DATA SUSENAS/SUSENAS 2024 - 2025/id_desa/id_desa_susenas2025_rt.dta (urut -> id_desa, flag)
  4. cleandata/crosswalk_cassidy_v3.parquet (CAS26-R, columns wave, code, unit_id)
  4. cleandata/d01_panel_satuan_v3.parquet (columns wave, unit_id only: B11 unit list for the coverage count)
Outputs:
  4. cleandata/s01_susenas_desa_tahun.parquet   village (BPS code) x year; RESTRICTED (contains village codes)
  4. cleandata/s01_susenas_satuan_tahun.parquet unit_id x year
  quality_reports/s01_susenas_qa.md             sources, rows, link rates, variable catalogue, coverage, means
  2. log/s01_susenas_bangun.log (bangun), 2. log/s01_susenas_bangun_ekstrak_<years>.log (ekstrak)
Notes:
  - Missing is not zero: an item not asked in a year is NaN for that year; a household with item non-response is
    left out of that item's mean (each outcome has its own household count n_<outcome>).
  - Household level first: one row per household (household items are constant within household; the code asserts
    this), individual items are aggregated to the household (any member / share of members) before village means.
  - Weight: the household weight (fwt / fwt_tahun / weind in 2012), constant within household (asserted).
  - Expenditure is nominal (no CPI/IHK source in the project); year effects absorb national inflation only.
"""
from __future__ import annotations

import glob
import json
import logging
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

# ── paths ──────────────────────────────────────────────────────────────────────────────────────────────────────────
ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CODE = ROOT / "1. dofiles"
LOGD = ROOT / "2. log"
TEMP = ROOT / "3. temp" / "s01_susenas_ekstrak"
CLEAN = ROOT / "4. cleandata"
QR = ROOT / "quality_reports"
GD = Path("/Users/billytulungen/Library/CloudStorage/GoogleDrive-billythandy@gmail.com/My Drive")  # path label only:
#      files under GD are mapped to the rclone remote gdrive: and fetched with rclone; they are never opened here.
REMOTE = "gdrive:"
UNDUH = ROOT / "3. temp" / "s01_unduh"     # one temporary raw file at a time, deleted right after reading
SUS = GD / "SUSENAS"
PDS = GD / "PERMINTAAN DATA SUSENAS"
S24 = PDS / "SUSENAS 2024  - 2025 ID DESA" / "SUSENAS 2024"
S25 = PDS / "SUSENAS 2024 - 2025" / "2025" / "SUSENAS 2025"
ID25 = PDS / "SUSENAS 2024 - 2025" / "id_desa" / "id_desa_susenas2025_rt.dta"
CROSSWALK = CLEAN / "crosswalk_cassidy_v3.parquet"
PANEL_B11 = CLEAN / "d01_panel_satuan_v3.parquet"
OUT_DESA = CLEAN / "s01_susenas_desa_tahun.parquet"
OUT_SAT = CLEAN / "s01_susenas_satuan_tahun.parquet"
OUT_QA = QR / "s01_susenas_qa.md"

MIN_FREE_GB = 6.0          # stop rule set by the instruction for D86a
MAX_UNLINKED_STOP = 0.20   # stop if more than 20% of a year's households fail to link to a unit
MAX_UNLINKED_LOOK = 0.05   # investigate (logged) above 5%

# ── column lists per source part (verified against each file header on 21 Nov 2026) ──────────────────────────────
R6 = [f"r6{i:02d}" for i in range(3, 21)]
SPEC: dict[str, tuple[Path, list[str]]] = {
    "2012_ind": (SUS / "2012m.dta", "urut1 urut b1r1 b1r2 B1R3 B1R4 b1r5 b1r7 b1r8 nks nusrt provno kabkotno kecno "
                 "desano IDDESA nart hb umur jahat1 jahat2 b5_tt1 b5_tt2 b5r24a1 b5r25 b5r30 exp_cap weind".split()),
    "2013_ind": (SUS / "2013m.dta", "urut1 b1r1 b1r2 B1R3 B1R4 b1r5 b1r7 b1r8 nks nusrt nart hb umur jahat1 jahat2 "
                 "b5_tt1 b5_tt2 b5r24a1 b5r25 b5r30 fwt exp_cap food_cap kabu id".split()),
    "2014_ind": (SUS / "2014m.dta", "urut b1r1 b1r2 b1r3 b1r4 b1r5 b1r7 b1r8 provno kabkotno kecno desano IDDESA nart "
                 "hb umur jahat1 jahat2 b5_tt1 b5_tt2 b5r24a1 b5r25 b5r30 fwt_tahu b6r3 b6r5 b6r6 b6r7 b7r1a b7r2a "
                 "b7r2c b1r11".split()),
    "2015_ind": (SUS / "2015m.dta", "urut1 urut r101 r102 R103 R104 r105 r107 r108 nusrt r401 r403 r407".split() + R6
                 + "r1003a r1003b r1101a r1102 r1103 fwt_tahun exp_cap".split()),
    "2016_ind": (SUS / "2016m.dta", "urut r101 r102 R103 R104 r105 r107 r108 kecno desano IDDESA r401 r403 r407".split()
                 + R6 + "r1003a r1003b r1101a r1102 r1103 fwt_tahun food expend exp_cap".split()),
    "2017_ind": (SUS / "2017m.dta", "idmatch urut renum r101 r102 R103 R104 r105 IDDESA r107 r108 R203 r401 r403 r407 "
                 "r506 r507 r606 r801_a r803 r804 r1602 r1607 r1608 r1609 r1801a r1801b r1802a r2001 r2005 r2006a "
                 "fwt food expend exp_cap WERT WEIND rtgl1 rbln1".split()),
    "2018_ind": (SUS / "2018m.dta", "urut r101 r102 r103 r104 r105 IDDESA r107 r108 r401 r403 r407 r604 r605 r801_a "
                 "r803 r804 r1502 r1507 r1508 r1509 r1601 r1604 r1608 r1609 r1611 fwt exp_cap".split()),
    "2019_ind": (SUS / "2019m.dta", "URUT R101 R102 R105 IDDESA R401 R403 R407 R604 R605 R701_A R703 R704 R901 R1802 "
                 "R1806 R1807 R1808 R2101 R2105 R2106 R2109 R2111 FWT exp_cap WI1 WI2".split()),
    "2020_ind": (SUS / "2020m.dta", "urut R101 R102 R105 IDDESA R401 R403 R407 R604 R605 R702_A R704 R705 R904 R1802 "
                 "R1806 R1807 R1808 R2202 R2203 R2206 R2209 FWT WI1 WI2".split()),
    "2021_ind": (SUS / "2021m.dta", "renum wi1 wi2 r101 r102 r105 IDDESA r401 r403 r407 r604 r605 r702_a r704 r705 "
                 "r904 fwt".split()),
    "2022_ind": (SUS / "2022m.dta", "urut wi1 wi2 r101 r102 r105 IDDESA r401 r403 r407 r603 r604 r605 r702_a r704 "
                 "r705 r905 fwt".split()),
    "2023_ind": (SUS / "2023m.dta", "urut wi1 wi2 r101 r102 r105 IDDESA r401 r403 r407 r603 r604 r605 r703_a r705 "
                 "r706 r905 fwt".split()),
    "2024_rt": (S24 / "ssn202403_kor_rt_iddesa.dta", "urut id_desa r105_beda_podes r101 r102 r105 r1802 r1806a "
                "r1807 r1808 r2202 r2203 r2207 r2209a r2209b r2209c fwt".split()),
    "2024_ind": (S24 / "ssn202403_kor_ind1_iddesa.dta", "urut id_desa r101 r102 r401 r403 r407 r603 r604 r605 r703_a "
                 "r705 r706 r905 fwt".split()),
    "2025_id": (ID25, "urut id_desa r105_beda_podes".split()),
    "2025_rt": (S25 / "kor25rmt.dta", "urut r101 r102 r105 r1602 r1606 r1607 r1608 r2002 r2005 r2007a r2007c "
                "fwt".split()),
    "2025_kp": (S25 / "mod430.dta", "urut food expend kapita wert weind".split()),
    "2025_ind": (S25 / "kor25ind.dta", "urut r101 r102 r401 r403 r407 r603 r604 r605 r703_a r704 r705 r905 "
                 "fwt".split()),
}


def get_log(name: str) -> logging.Logger:
    """File + console logger in 2. log."""
    LOGD.mkdir(parents=True, exist_ok=True)
    lg = logging.getLogger(name)
    lg.setLevel(logging.INFO)
    lg.handlers.clear()
    fmt = logging.Formatter("%(asctime)s  %(levelname)-7s  %(message)s", datefmt="%H:%M:%S")
    for h in (logging.FileHandler(LOGD / f"{name}.log", mode="w", encoding="utf-8"), logging.StreamHandler()):
        h.setFormatter(fmt)
        lg.addHandler(h)
    return lg


# ── stage 1: fetch one raw file with rclone to a temporary file, read the needed columns, delete ──────────────
def free_gb() -> float:
    """Free space on the system volume in GB (same figure as df -h /)."""
    return shutil.disk_usage("/").free / 1e9


def stata_header(path: Path) -> dict:
    """Header of a Stata 117-119 file: structured row dtype, row count, data offset, variable list, labels."""
    rd = pd.io.stata.StataReader(str(path))
    rd._ensure_open()
    info = dict(dt=rd._setup_dtype(), n=rd._nobs, loc=rd._data_location, varlist=list(rd._varlist),
                lbl=list(rd._lbllist), ver=rd._format_version)
    try:
        info["vlab"] = rd.value_labels()
    except Exception as e:  # noqa: BLE001  (labels are documentation only)
        info["vlab"] = {}
        info["vlab_err"] = repr(e)
    rd._path_or_buf.close()
    return info


def resolve(cols: list[str], varlist: list[str]) -> list[str]:
    """Exact name first, otherwise the unique case-insensitive match; fail loudly otherwise."""
    out = []
    for c in cols:
        if c in varlist:
            out.append(c)
            continue
        m = [v for v in varlist if v.lower() == c.lower()]
        if len(m) != 1:
            raise KeyError(f"column {c}: {len(m)} case-insensitive matches")
        out.append(m[0])
    return out


def remote_of(path: Path) -> str:
    """rclone remote path of a file under the Drive folder (the Finder path itself is never opened)."""
    return REMOTE + str(path.relative_to(GD))


def fetch(path: Path, log: logging.Logger) -> Path:
    """Copy one raw Drive file with rclone to 3. temp/s01_unduh/ after a disk check; return the local copy."""
    rem = remote_of(path)
    r = subprocess.run(["rclone", "lsjson", "--files-only", rem], capture_output=True, text=True, timeout=300)
    if r.returncode != 0 or not json.loads(r.stdout or "[]"):
        raise IOError(f"{rem}: rclone lsjson failed ({r.stderr.strip()[:200]}); token expired? "
                      "run `rclone config reconnect gdrive:`")
    size = json.loads(r.stdout)[0]["Size"]
    if free_gb() - size / 1e9 < MIN_FREE_GB:
        raise RuntimeError(f"{path.name}: {size / 1e9:.2f} GB would leave {free_gb() - size / 1e9:.2f} GB free "
                           f"(< {MIN_FREE_GB} GB): stopping")
    UNDUH.mkdir(parents=True, exist_ok=True)
    loc = UNDUH / path.name
    t0 = time.time()
    subprocess.run(["rclone", "copyto", rem, str(loc)], check=True)
    if loc.stat().st_size != size:
        loc.unlink()
        raise IOError(f"{path.name}: copied {loc.stat().st_size} of {size} bytes")
    log.info(f"{path.name}: {size / 1e9:.2f} GB copied with rclone in {time.time() - t0:.0f} s "
             f"(free disk {free_gb():.2f} GB)")
    return loc


def read_columns(path: Path, cols: list[str], log: logging.Logger) -> tuple[pd.DataFrame, dict]:
    """Read the named columns of a local Stata file in row chunks (structured dtype; only kept columns retained)."""
    h = stata_header(path)
    dt, n, loc, vl = h["dt"], h["n"], h["loc"], h["varlist"]
    real = resolve(cols, vl)
    fld = {c: f"s{vl.index(c)}" for c in real}
    log.info(f"{path.name}: format {h['ver']}, {n:,} rows, row width {dt.itemsize} B, "
             f"{n * dt.itemsize / 1e9:.2f} GB of data, {len(real)} columns kept")
    parts: dict[str, list[np.ndarray]] = {c: [] for c in real}
    chunk, done = 50_000, 0
    with open(path, "rb") as f:
        f.seek(loc)
        while done < n:
            k = min(chunk, n - done)
            buf = f.read(k * dt.itemsize)
            if len(buf) != k * dt.itemsize:
                raise IOError(f"short read at row {done}")
            a = np.frombuffer(buf, dtype=dt, count=k)
            for c in real:
                parts[c].append(a[fld[c]].copy())
            done += k
    df = _finish_columns(parts, real)
    labs = {c.lower(): {str(k): v for k, v in h["vlab"].get(lb, {}).items()}
            for c, lb in zip(vl, h["lbl"]) if c in real and lb}
    return df, labs


def read_drive_columns(path: Path, cols: list[str], log: logging.Logger) -> tuple[pd.DataFrame, dict]:
    """fetch() -> read_columns() -> delete the temporary copy (always, also when reading fails)."""
    loc = fetch(path, log)
    try:
        return read_columns(loc, cols, log)
    finally:
        loc.unlink(missing_ok=True)
        log.info(f"{path.name}: temporary copy deleted (free disk {free_gb():.2f} GB)")


def _finish_columns(parts: dict, real: list[str]) -> pd.DataFrame:
    """Concatenate row chunks and turn Stata missing codes into NaN."""
    df = {}
    for c in real:
        x = np.concatenate(parts.pop(c))
        t = x.dtype
        if t.kind in "iu":                       # Stata missing codes for byte/int/long
            m = x > {1: 100, 2: 32740, 4: 2147483620}[t.itemsize]
            x = x.astype("f8")
            x[m] = np.nan
        elif t.kind == "f":                      # Stata missing codes for float/double
            m = x >= (1.7e38 if t.itemsize == 4 else 8.98e307)
            x = x.astype("f8")
            x[m] = np.nan
        elif t.kind == "S":
            x = np.char.strip(np.char.decode(x, "latin-1")).astype(object)
        else:
            raise TypeError(f"{c}: unsupported dtype {t} (strL?)")
        df[c.lower()] = x
    return pd.DataFrame(df)


def ekstrak(years: list[str]) -> None:
    """Stage 1 for the given years (all parts of each year)."""
    TEMP.mkdir(parents=True, exist_ok=True)
    log = get_log("s01_susenas_bangun_ekstrak_" + "_".join(years))
    log.info(f"Python {sys.version.split()[0]}, pandas {pd.__version__}, numpy {np.__version__}")
    for y in years:
        for part, (path, cols) in SPEC.items():
            if not part.startswith(y):
                continue
            out = TEMP / f"{part}.parquet"
            if out.exists():
                log.info(f"{part}: extract exists, skipped ({out.stat().st_size / 1e6:.1f} MB)")
                continue
            log.info(f"{part}: free disk before {free_gb():.2f} GB (df -h / equivalent)")
            if free_gb() < MIN_FREE_GB:
                log.error("free disk below 6 GB before the year started: stopping as instructed")
                raise SystemExit(2)
            if str(path).startswith(str(GD)):
                df, labs = read_drive_columns(path, cols, log)
            else:
                df, labs = read_columns(path, cols, log)
            df.to_parquet(out, index=False)
            (TEMP / f"{part}_labels.json").write_text(json.dumps(labs, ensure_ascii=False, indent=0))
            log.info(f"{part}: {len(df):,} rows x {df.shape[1]} cols -> {out.name} "
                     f"({out.stat().st_size / 1e6:.1f} MB); free disk {free_gb():.2f} GB")
            del df




# ══ stage 2: build ═══════════════════════════════════════════════════════════════════════════════════════════════
YEARS = list(range(2012, 2026))
# PODES waves tried for each Susenas year, nearest code vintage first (PODES wave w carries the BPS master code list
# in force at its enumeration; Susenas March y uses the list in force at y). A household links through the first
# wave in this order in which its village code exists; the wave used is kept per village (link_wave).
WAVE_ORDER = {
    2012: [2011, 2014, 2008, 2018], 2013: [2014, 2011, 2018, 2008], 2014: [2014, 2011, 2018],
    2015: [2014, 2018, 2011], 2016: [2014, 2018, 2011], 2017: [2018, 2014, 2021], 2018: [2018, 2014, 2021],
    2019: [2018, 2021, 2014], 2020: [2021, 2018, 2024], 2021: [2021, 2018, 2024], 2022: [2021, 2024, 2018],
    2023: [2024, 2021, 2018], 2024: [2024, 2021], 2025: [2024, 2021],
}


def yn(x: pd.Series, yes: tuple, no: tuple) -> pd.Series:
    """1 for codes in yes, 0 for codes in no, NaN otherwise (non-response, not asked, out of range)."""
    out = pd.Series(np.nan, index=x.index)
    out[x.isin(yes)] = 1.0
    out[x.isin(no)] = 0.0
    return out


def load(part: str) -> pd.DataFrame:
    """Read one restricted extract."""
    return pd.read_parquet(TEMP / f"{part}.parquet")


def code10(p, k, kec, ds) -> pd.Series:
    """10-digit BPS village code from province, regency, district and village numbers (NaN if any is missing)."""
    ok = p.notna() & k.notna() & kec.notna() & ds.notna()
    s = pd.Series(pd.NA, index=p.index, dtype="string")
    s[ok] = (p[ok].astype("int64").astype(str).str.zfill(2) + k[ok].astype("int64").astype(str).str.zfill(2)
             + kec[ok].astype("int64").astype(str).str.zfill(3) + ds[ok].astype("int64").astype(str).str.zfill(3))
    return s


OUTCOMES = {   # name: (level of the raw item, description)
    "lexp": ("RT", "log monthly per-capita household expenditure, nominal Rp (BPS aggregate)"),
    "food_share": ("RT", "food share of monthly household expenditure"),
    "bs_raskin": ("RT", "household bought/received Raskin/Rastra (subsidised or social-assistance rice)"),
    "bs_kks": ("RT", "household holds KPS/KKS card (shown or not shown)"),
    "bs_pkh": ("RT", "household ever (2021+: in the last year) a PKH recipient"),
    "bs_bpnt": ("RT", "household ever a BPNT/Program Sembako recipient"),
    "bs_bltdesa": ("RT", "household member received BLT Desa (village-fund cash transfer), last year"),
    "bs_beras": ("RT", "household member received government rice aid (Bapanas), last year"),
    "bs_pemda": ("RT", "household received any assistance/subsidy from the regional government, last year"),
    "bs_any": ("RT", "any of the assistance items asked in that year (definition varies by year)"),
    "rumah_milik": ("RT", "dwelling owned by the household"),
    "atap_rapuh": ("RT", "main roof of bamboo/straw/palm fibre/leaves"),
    "dinding_tembok": ("RT", "main wall of masonry (tembok)"),
    "lantai_tanah": ("RT", "main floor of earth (2025: bamboo or earth)"),
    "bencana_alami": ("RT", "household (informant) experienced a natural disaster in the last year (Kor 2017)"),
    "bencana_trauma": ("RT", "trauma from that disaster (Kor 2017; 0 for households without a disaster)"),
    "korban_any": ("I->RT", "any household member victim of crime (recall window varies by year)"),
    "kerja_share": ("I->RT", "share of members aged 15+ employed last week (worked or temporarily absent)"),
    "tani_share": ("I->RT", "share of employed members aged 15+ whose main job is in agriculture"),
    "migran_kab_share": ("I->RT", "share of members aged 5+ living in another regency/city 5 years ago"),
    "migran_prov_share": ("I->RT", "share of members aged 5+ living in another province/country 5 years ago"),
}
OUT = list(OUTCOMES)
HH_DROPPED: dict[int, int] = {}


def hh_from_ind(d: pd.DataFrame, hhcols: list[str], log: logging.Logger, year: int) -> pd.DataFrame:
    """Collapse an individual file to one row per household.

    d must carry: hh, code, w, r105, age, and individual items victim/emp/agri/mig_kab/mig_prov (NaN where absent),
    plus household items listed in hhcols (repeated on member rows; constancy within household is asserted)."""
    g = d.groupby("hh", sort=False)
    badhh = set()
    for c in ("code", "w"):
        nun = g[c].nunique(dropna=False)
        badhh |= set(nun.index[nun > 1])
    if badhh:
        share = len(badhh) / d["hh"].nunique()
        log.warning(f"{year}: {len(badhh):,} households ({100 * share:.4f}%) have more than one village code or "
                    f"weight across member rows (key collision); dropped")
        if share > 0.001:
            raise AssertionError(f"{year}: too many inconsistent households")
        d = d[~d["hh"].isin(badhh)]
        g = d.groupby("hh", sort=False)
    HH_DROPPED[year] = len(badhh)
    for c in ["r105"] + hhcols:
        nun = g[c].nunique(dropna=False)
        bad = int((nun > 1).sum())
        if bad:
            log.warning(f"{year}: {c} varies within {bad:,} households (first non-missing value kept)")
    first = g[["code", "w", "r105"] + hhcols].first()
    a15 = d["age"] >= 15
    a5 = d["age"] >= 5
    ind = pd.DataFrame({
        "hh": d["hh"],
        "korban": d["victim"],
        "kerja": d["emp"].where(a15),
        "tani": d["agri"].where(a15 & (d["emp"] == 1)),
        "mk": d["mig_kab"].where(a5),
        "mp": d["mig_prov"].where(a5),
    })
    gi = ind.groupby("hh", sort=False)
    out = first.copy()
    out["hh_size"] = g.size()
    out["korban_any"] = gi["korban"].max()          # NaN only if no member has an answer
    out["kerja_share"] = gi["kerja"].mean()
    out["tani_share"] = gi["tani"].mean()
    out["migran_kab_share"] = gi["mk"].mean()
    out["migran_prov_share"] = gi["mp"].mean()
    return out.reset_index()


def agg_sums(hh: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Weighted sums per group: sw_<o> (weight of households answering o), swy_<o>, n_<o>; plus n_households."""
    h = hh.copy()
    cols = {"n_households": h.groupby(keys).size(), "sw_all": h.groupby(keys)["w"].sum()}
    for o in OUT:
        ok = h[o].notna()
        h[f"_sw_{o}"] = h["w"].where(ok, 0.0)
        h[f"_swy_{o}"] = (h["w"] * h[o]).where(ok, 0.0)
        h[f"_n_{o}"] = ok.astype("int64")
    g = h.groupby(keys)
    res = pd.DataFrame(cols)
    for o in OUT:
        res[f"sw_{o}"] = g[f"_sw_{o}"].sum()
        res[f"swy_{o}"] = g[f"_swy_{o}"].sum()
        res[f"n_{o}"] = g[f"_n_{o}"].sum()
    return res.reset_index()


def finish_means(s: pd.DataFrame) -> pd.DataFrame:
    """Turn weighted sums into weighted means (NaN where no household answered)."""
    for o in OUT:
        s[o] = np.where(s[f"n_{o}"] > 0, s[f"swy_{o}"] / s[f"sw_{o}"].where(s[f"sw_{o}"] > 0), np.nan)
    return s


def mig(p5, k5, p, k) -> tuple[pd.Series, pd.Series]:
    """Recent migrant flags from residence 5 years ago (province, regency codes) vs current; NaN if not answered."""
    p5 = pd.to_numeric(p5, errors="coerce")      # 2025 stores these as text with blanks for children under 5
    k5 = pd.to_numeric(k5, errors="coerce")
    ok = p5.notna() & (p5 > 0) & k5.notna()
    mk = pd.Series(np.nan, index=p5.index)
    mp = pd.Series(np.nan, index=p5.index)
    mk[ok] = ((p5[ok] != p[ok]) | (k5[ok] != k[ok])).astype(float)
    mp[ok] = (p5[ok] != p[ok]).astype(float)
    return mk, mp


def employed(work: pd.Series, temp: pd.Series, yes, no, tyes=(1,), tno=(5,)) -> pd.Series:
    """Employed last week (BPS): worked at least one hour, or has a job but was temporarily absent."""
    e = pd.Series(np.nan, index=work.index)
    e[work.isin(no) & temp.isin(tno)] = 0.0
    e[work.isin(no) & ~temp.isin(tyes + tno)] = 0.0   # 'worked' = no, absence item blank or 0 (not applicable)
    e[work.isin(yes) | temp.isin(tyes)] = 1.0
    return e


def agri(sector: pd.Series, codes, valid) -> pd.Series:
    """Main job in agriculture (crops, horticulture, estate crops, fisheries, livestock, forestry); codes outside the
    year's code list (e.g. 0 = not applicable in 2017-2018) are missing."""
    return yn(sector, tuple(codes), tuple(c for c in valid if c not in codes))


def any_of(df: pd.DataFrame, cols: list[str]) -> pd.Series:
    """1 if any listed item is 1, 0 if all listed items are 0, NaN otherwise."""
    m = df[cols]
    out = pd.Series(np.nan, index=df.index)
    out[(m == 0).all(axis=1)] = 0.0
    out[(m == 1).any(axis=1)] = 1.0
    return out


Y15 = (1,)
N15 = (5,)
AG6 = (1, 2, 3, 4, 5, 6)
VICTIM_1516 = "r608"            # 2015-2016 victim item (1/5; r609-r618 counts and places follow it)
# KKS answers 1/2 = card (shown / not shown), 5 = no: checked on the 2017, 2018 and 2024 extracts.
# 'Worked last week' is a multi-select letter ('A' ticked, '' not): checked on 2017, 2018, 2024, 2025.
# 2019-2023: codes taken from the questionnaires only; those years could not be extracted on 21 Nov 2026 (Drive
# stall) and must be checked on the data when they are (BELUM TERVERIFIKASI).
KKS_NO = {2017: (5,), 2018: (5,), 2019: (5,), 2020: (5,)}
WORK_YES = {y: ("A",) for y in range(2017, 2026)}
WORK_NO = {y: ("",) for y in range(2017, 2026)}


def prep_year(y: int, log: logging.Logger) -> tuple[pd.DataFrame, dict]:
    """Household-level frame for Susenas year y with the standard columns and every outcome (NaN if not asked)."""
    note: dict = {}
    hhcols: list[str] = []
    if y in (2012, 2013, 2014):
        d = load(f"{y}_ind")
        d["hh"] = d["urut"] if y != 2013 else d["id"]          # 2013: 'id' = URUT (unique per household head)
        d["code"] = code10(d["b1r1"], d["b1r2"], d["b1r3"], d["b1r4"])
        d["w"] = d["weind"] if y == 2012 else (d["fwt"] if y == 2013 else d["fwt_tahu"])
        d["r105"] = d["b1r5"]
        d["age"] = d["umur"]
        d["victim"] = yn(d["jahat1"], (1, 2, 3, 4, 5, 6), (7,))
        d["emp"] = employed(d["b5r24a1"], d["b5r25"], (1,), (2,), (1,), (2,))
        d["agri"] = agri(d["b5r30"], AG6, range(1, 20))
        d["mig_kab"], d["mig_prov"] = mig(d["b5_tt1"], d["b5_tt2"], d["b1r1"], d["b1r2"])
        d["urut13"] = d["hh"].astype(str).str[12]
        hhcols = ["urut13"]
        if y in (2012, 2013):
            d["lexp"] = np.log(d["exp_cap"])
            hhcols.append("lexp")
        if y == 2013:
            d["food_share"] = d["food_cap"] / d["exp_cap"]
            hhcols.append("food_share")
        if y == 2014:
            d["bs_raskin"] = yn(d["b7r1a"], (1,), (2,))
            d["bs_pkh"] = yn(d["b7r2a"], (1,), (2,))
            d["rumah_milik"] = yn(d["b6r3"], (1,), (2, 3, 4, 5, 6, 7))
            d["atap_rapuh"] = yn(d["b6r5"], (6,), (1, 2, 3, 4, 5, 7))
            d["dinding_tembok"] = yn(d["b6r6"], (1,), (2, 3, 4))
            d["lantai_tanah"] = yn(d["b6r7"], (5,), (1, 2, 3, 4, 6))
            hhcols += ["bs_raskin", "bs_pkh", "rumah_milik", "atap_rapuh", "dinding_tembok", "lantai_tanah"]
    elif y in (2015, 2016):
        d = load(f"{y}_ind")
        d["hh"] = d["urut"]
        d["code"] = code10(d["r101"], d["r102"], d["r103"], d["r104"])
        d["w"] = d["fwt_tahun"]
        d["r105"] = d["r105"]
        d["age"] = d["r407"]
        d["victim"] = yn(d[VICTIM_1516], Y15, N15)
        d["emp"] = employed(d["r1101a"], d["r1102"], Y15, N15)
        d["agri"] = agri(d["r1103"], (1,), range(0, 10))
        d["mig_kab"], d["mig_prov"] = mig(d["r1003a"], d["r1003b"], d["r101"], d["r102"])
        d["lexp"] = np.log(d["exp_cap"])
        hhcols = ["lexp"]
        if y == 2016:
            d["food_share"] = d["food"] / d["expend"]
            hhcols.append("food_share")
    elif y == 2017:
        d = load("2017_ind")
        d["hh"] = d["urut"]
        d["code"] = code10(d["r101"], d["r102"], d["r103"], d["r104"])
        d["w"] = d["fwt"]
        d["age"] = d["r407"]
        d["victim"] = yn(d["r606"], Y15, N15)
        d["emp"] = employed(d["r801_a"], d["r803"], WORK_YES[y], WORK_NO[y])
        d["agri"] = agri(d["r804"], (1,), range(1, 23))   # 2017 list: KBLI sections, 1 = pertanian (layout)
        d["mig_kab"], d["mig_prov"] = mig(d["r506"], d["r507"], d["r101"], d["r102"])
        d["lexp"] = np.log(d["exp_cap"])
        d["food_share"] = d["food"] / d["expend"]
        d["bs_raskin"] = yn(d["r2001"], Y15, N15)
        d["bs_kks"] = yn(d["r2005"], (1, 2), KKS_NO[2017])
        d["bs_pkh"] = yn(d["r2006a"], Y15, N15)
        d["rumah_milik"] = yn(d["r1602"], (1,), (2, 3, 4, 5))
        d["atap_rapuh"] = yn(d["r1607"], (5, 7), (1, 2, 3, 4, 6, 8))
        d["dinding_tembok"] = yn(d["r1608"], (1,), (2, 3, 4, 5, 6, 7))
        d["lantai_tanah"] = yn(d["r1609"], (8,), (1, 2, 3, 4, 5, 6, 7, 9))
        d["bencana_alami"] = yn(d["r1801a"], Y15, N15)
        tr = yn(d["r1801b"], Y15, N15)
        d["bencana_trauma"] = tr.where(d["bencana_alami"] != 0, 0.0).where(d["bencana_alami"].notna())
        d["month"] = d["rbln1"]
        hhcols = ["lexp", "food_share", "bs_raskin", "bs_kks", "bs_pkh", "rumah_milik", "atap_rapuh",
                  "dinding_tembok", "lantai_tanah", "bencana_alami", "bencana_trauma", "month"]
    elif y == 2018:
        d = load("2018_ind")
        d["hh"] = d["urut"]
        d["code"] = code10(d["r101"], d["r102"], d["r103"], d["r104"])
        d["w"] = d["fwt"]
        d["age"] = d["r407"]
        d["victim"] = np.nan                                   # crime block (Blok VII R701-R711) not in 2018m.dta
        d["emp"] = employed(d["r801_a"], d["r803"], WORK_YES[y], WORK_NO[y])
        d["agri"] = agri(d["r804"], AG6, range(1, 27))
        d["mig_kab"], d["mig_prov"] = mig(d["r604"], d["r605"], d["r101"], d["r102"])
        d["lexp"] = np.log(d["exp_cap"])
        d["bs_raskin"] = yn(d["r1601"], Y15, N15)
        d["bs_bpnt"] = yn(d["r1604"], Y15, N15)
        d["bs_kks"] = yn(d["r1608"], (1, 2), KKS_NO[2018])
        d["bs_pkh"] = yn(d["r1609"], Y15, N15)
        d["bs_pemda"] = yn(d["r1611"], Y15, N15)
        d["rumah_milik"] = yn(d["r1502"], (1,), (2, 3, 4, 5))
        d["atap_rapuh"] = yn(d["r1507"], (5, 7), (1, 2, 3, 4, 6, 8))
        d["dinding_tembok"] = yn(d["r1508"], (1,), (2, 3, 4, 5, 6, 7))
        d["lantai_tanah"] = yn(d["r1509"], (8,), (1, 2, 3, 4, 5, 6, 7, 9))
        hhcols = ["lexp", "bs_raskin", "bs_bpnt", "bs_kks", "bs_pkh", "bs_pemda", "rumah_milik", "atap_rapuh",
                  "dinding_tembok", "lantai_tanah"]
    elif y in (2019, 2020, 2021, 2022, 2023):
        d = load(f"{y}_ind")
        d["hh"] = d["renum"] if y == 2021 else d["urut"]
        d["code"] = iddesa_str(d["iddesa"])
        d["w"] = d["fwt"]
        d["age"] = d["r407"]
        vic = {2019: "r901", 2020: "r904", 2021: "r904", 2022: "r905", 2023: "r905"}[y]
        d["victim"] = yn(d[vic], Y15, N15)
        wk, tmp, sec = {2019: ("r701_a", "r703", "r704"), 2020: ("r702_a", "r704", "r705"),
                        2021: ("r702_a", "r704", "r705"), 2022: ("r702_a", "r704", "r705"),
                        2023: ("r703_a", "r705", "r706")}[y]
        d["emp"] = employed(d[wk], d[tmp], WORK_YES[y], WORK_NO[y])
        d["agri"] = agri(d[sec], AG6, range(1, 27))
        p5, k5 = ("r604", "r605") if y <= 2021 else ("r603", "r604")
        d["mig_kab"], d["mig_prov"] = mig(d[p5], d[k5], d["r101"], d["r102"])
        if y == 2019:
            d["lexp"] = np.log(d["exp_cap"])
            d["bs_raskin"] = yn(d["r2101"], Y15, N15)
            d["bs_kks"] = yn(d["r2105"], (1, 2), KKS_NO[2019])
            d["bs_pkh"] = yn(d["r2106"], Y15, N15)
            d["bs_bpnt"] = yn(d["r2109"], Y15, N15)
            d["bs_pemda"] = yn(d["r2111"], Y15, N15)
            hhcols = ["lexp", "bs_raskin", "bs_kks", "bs_pkh", "bs_bpnt", "bs_pemda"]
        if y == 2020:
            d["bs_kks"] = yn(d["r2202"], (1, 2), KKS_NO[2020])
            d["bs_pkh"] = yn(d["r2203"], Y15, N15)
            d["bs_bpnt"] = yn(d["r2206"], Y15, N15)
            d["bs_pemda"] = yn(d["r2209"], Y15, N15)
            hhcols = ["bs_kks", "bs_pkh", "bs_bpnt", "bs_pemda"]
        if y in (2019, 2020):
            d["rumah_milik"] = yn(d["r1802"], (1,), (2, 3, 4, 5))
            d["atap_rapuh"] = yn(d["r1806"], (5, 7), (1, 2, 3, 4, 6, 8))
            d["dinding_tembok"] = yn(d["r1807"], (1,), (2, 3, 4, 5, 6, 7))
            d["lantai_tanah"] = yn(d["r1808"], (8,), (1, 2, 3, 4, 5, 6, 7, 9))
            hhcols += ["rumah_milik", "atap_rapuh", "dinding_tembok", "lantai_tanah"]
    elif y == 2024:
        d = load("2024_ind")
        rt = load("2024_rt")
        d["hh"] = d["urut"]
        d["code"] = d["id_desa"]
        d["age"] = d["r407"]
        d["victim"] = yn(d["r905"], Y15, N15)
        d["emp"] = employed(d["r703_a"], d["r705"], WORK_YES[y], WORK_NO[y])
        d["agri"] = agri(d["r706"], AG6, range(1, 27))
        d["mig_kab"], d["mig_prov"] = mig(d["r603"], d["r604"], d["r101"], d["r102"])
        rt["bs_kks"] = yn(rt["r2202"], (1, 2), (5,))
        rt["bs_pkh"] = yn(rt["r2203"], Y15, N15)
        rt["bs_bpnt"] = yn(rt["r2207"], Y15, N15)
        rt["bs_bltdesa"] = yn(rt["r2209a"], Y15, N15)
        rt["bs_beras"] = yn(rt["r2209c"], Y15, N15)
        rt["rumah_milik"] = yn(rt["r1802"], (1,), (2, 3, 4, 5))
        rt["atap_rapuh"] = yn(rt["r1806a"], (5, 7), (1, 2, 3, 4, 6, 8))
        rt["dinding_tembok"] = yn(rt["r1807"], (1,), (2, 3, 4, 5, 6, 7))
        rt["lantai_tanah"] = yn(rt["r1808"], (8,), (1, 2, 3, 4, 5, 6, 7, 9))
        rt = rt.rename(columns={"r105_beda_podes": "beda_podes", "fwt": "w_rt"})
        hhcols = ["bs_kks", "bs_pkh", "bs_bpnt", "bs_bltdesa", "bs_beras", "rumah_milik", "atap_rapuh",
                  "dinding_tembok", "lantai_tanah", "beda_podes", "r105", "w_rt"]
        d = d.merge(rt[["urut"] + hhcols], on="urut", how="left", validate="m:1", indicator=True)
        note["2024 ind rows without rt row"] = int((d["_merge"] != "both").sum())
        d["w"] = d["fwt"]
        hhcols = [c for c in hhcols if c != "r105"]
    elif y == 2025:
        d = load("2025_ind")
        rt = load("2025_rt").merge(load("2025_id"), on="urut", how="left", validate="1:1", indicator=True)
        note["2025 rt rows without id"] = int((rt["_merge"] != "both").sum())
        rt = rt.drop(columns="_merge").merge(load("2025_kp"), on="urut", how="left", validate="1:1", indicator=True)
        note["2025 rt rows without KP summary"] = int((rt["_merge"] != "both").sum())
        rt["lexp"] = np.log(rt["kapita"])
        rt["food_share"] = rt["food"] / rt["expend"]
        rt["bs_pkh"] = yn(rt["r2002"], Y15, N15)
        rt["bs_bpnt"] = yn(rt["r2005"], Y15, N15)
        rt["bs_bltdesa"] = yn(rt["r2007a"], Y15, N15)
        rt["bs_beras"] = yn(rt["r2007c"], Y15, N15)
        rt["rumah_milik"] = yn(rt["r1602"], (1,), (2, 3, 4, 5))
        rt["atap_rapuh"] = yn(rt["r1606"], (6,), (1, 2, 3, 4, 5, 7))
        rt["dinding_tembok"] = yn(rt["r1607"], (1,), (2, 3, 4, 5))
        rt["lantai_tanah"] = yn(rt["r1608"], (6,), (1, 2, 3, 4, 5, 7))
        rt = rt.rename(columns={"r105_beda_podes": "beda_podes", "fwt": "w_rt", "id_desa": "code"})
        hhcols = ["lexp", "food_share", "bs_pkh", "bs_bpnt", "bs_bltdesa", "bs_beras", "rumah_milik", "atap_rapuh",
                  "dinding_tembok", "lantai_tanah", "beda_podes", "w_rt", "r105", "code"]
        d = d.merge(rt[["urut"] + hhcols], on="urut", how="left", validate="m:1", indicator=True)
        note["2025 ind rows without rt row"] = int((d["_merge"] != "both").sum())
        d["hh"] = d["urut"]
        d["w"] = d["fwt"]
        d["age"] = d["r407"]
        d["victim"] = yn(d["r905"], Y15, N15)
        d["emp"] = employed(d["r703_a"], d["r704"], WORK_YES[y], WORK_NO[y])
        d["agri"] = agri(d["r705"], AG6, range(1, 27))
        d["mig_kab"], d["mig_prov"] = mig(d["r603"], d["r604"], d["r101"], d["r102"])
        hhcols = [c for c in hhcols if c not in ("r105", "code")]
    else:
        raise ValueError(y)
    if "r105" not in d:
        d["r105"] = np.nan
    for c in ("month", "beda_podes", "urut13", "w_rt"):
        if c not in hhcols and c not in d:
            d[c] = np.nan
    hhcols = list(dict.fromkeys(hhcols + [c for c in ("month", "beda_podes", "urut13", "w_rt") if c not in hhcols]))
    if "iddesa" in d and y <= 2018:      # code built from prov/kab/kec/desa vs the IDDESA column of the file
        both = d["iddesa"].notna() & d["code"].notna()
        note["code = IDDESA (share of persons)"] = round(float((iddesa_str(d.loc[both, "iddesa"])
                                                                 == d.loc[both, "code"]).mean()), 5)
    if "w_rt" in d and d["w_rt"].notna().any():
        note["person weight = household weight (share)"] = round(float((d["w"] - d["w_rt"]).abs().lt(1e-3).mean()), 5)
    note["persons"] = len(d)
    note["persons without village code"] = int(d["code"].isna().sum())
    hh = hh_from_ind(d, hhcols, log, y)
    note["households dropped (key collision)"] = HH_DROPPED.get(y, 0)
    for o in OUT:
        if o not in hh:
            hh[o] = np.nan
    bs = [c for c in OUT if c.startswith("bs_") and c != "bs_any" and hh[c].notna().any()]
    hh["bs_any"] = any_of(hh, bs) if bs else np.nan
    note["bs_any components"] = bs
    hh["year"] = y
    return hh, note


def iddesa_str(x: pd.Series) -> pd.Series:
    """IDDESA of the merged files (numeric or string) as a 10-character code; NaN stays missing."""
    if x.dtype == object or str(x.dtype).startswith("str"):
        s = x.astype("string").str.strip()
        return s.where(s.str.fullmatch(r"\d{10}").fillna(False))   # 2023: some 8-byte non-numeric junk values
    ok = x.notna()
    s = pd.Series(pd.NA, index=x.index, dtype="string")
    s[ok] = x[ok].astype("int64").astype(str).str.zfill(10)
    return s


LINK_ORDER: dict[int, list[int]] = {}


def link(vil: pd.DataFrame, cw: pd.DataFrame, log: logging.Logger) -> pd.DataFrame:
    """Attach unit_id to village codes.

    Candidate PODES waves for year y are WAVE_ORDER[y]. They are tried in decreasing order of the share of the
    year's households whose village code exists in that wave (the effective code vintage of the Susenas file comes
    first; ties keep the WAVE_ORDER order); a village takes the unit of the first wave in which its code exists."""
    out = []
    for y, g in vil.groupby("year"):
        g = g.copy()
        g["unit_id"] = pd.NA
        g["link_wave"] = np.nan
        share = {w: float(g.loc[g.code.isin(set(cw.loc[cw.wave == w, "code"])), "n_households"].sum()
                          / g["n_households"].sum()) for w in WAVE_ORDER[y]}
        order = sorted(WAVE_ORDER[y], key=lambda w: (-round(share[w], 6), WAVE_ORDER[y].index(w)))
        LINK_ORDER[y] = order
        log.info(f"{y}: household share whose code exists per wave " +
                 ", ".join(f"{w}: {100 * share[w]:.2f}%" for w in WAVE_ORDER[y]) + f"; order used {order}")
        for w in order:
            m = cw[cw.wave == w].set_index("code")["unit_id"]
            todo = g["unit_id"].isna()
            hit = g.loc[todo, "code"].map(m)
            g.loc[todo & hit.notna().reindex(g.index, fill_value=False), "link_wave"] = w
            g.loc[todo, "unit_id"] = hit
        out.append(g)
    return pd.concat(out, ignore_index=True)


def wmean(v: pd.Series, w: pd.Series) -> float:
    """Weighted mean over non-missing values."""
    ok = v.notna() & w.notna()
    return float((v[ok] * w[ok]).sum() / w[ok].sum()) if ok.any() else np.nan


def bangun() -> None:
    """Stage 2: household frames -> village means -> unit means -> QA report."""
    log = get_log("s01_susenas_bangun")
    log.info(f"Python {sys.version.split()[0]}, pandas {pd.__version__}, numpy {np.__version__}")
    log.info("G1 data build: no exposure file is read; crosswalk and the unit list of d01 are the only project inputs")
    cw = pd.read_parquet(CROSSWALK, columns=["wave", "code", "unit_id"])
    assert not cw.duplicated(["wave", "code"]).any(), "crosswalk (wave, code) not unique"
    b11 = set(pd.read_parquet(PANEL_B11, columns=["unit_id"])["unit_id"].unique())
    log.info(f"crosswalk {len(cw):,} rows, waves {sorted(cw.wave.unique())}; d01 units {len(b11):,}")

    hhs, notes, src = [], {}, {}
    for y in YEARS:
        parts = [p for p in SPEC if p.startswith(str(y))]
        if not all((TEMP / f"{p}.parquet").exists() for p in parts):
            log.warning(f"{y}: extract missing ({parts}); year skipped")
            notes[y] = {"status": "extract missing"}
            continue
        src[y] = {p: (SPEC[p][0], len(pd.read_parquet(TEMP / f"{p}.parquet", columns=[SPEC[p][1][0].lower()])))
                  for p in parts}
        hh, note = prep_year(y, log)
        note["households"] = len(hh)
        note["households without code"] = int(hh["code"].isna().sum())
        notes[y] = note
        log.info(f"{y}: {note['persons']:,} persons, {len(hh):,} households, "
                 f"{hh['code'].nunique():,} villages; notes {note}")
        keep = ["year", "hh", "code", "w", "r105", "month", "beda_podes", "urut13", "hh_size"] + OUT
        hhs.append(hh[keep])
    hh = pd.concat(hhs, ignore_index=True)
    del hhs
    hh = hh[hh["code"].notna()].copy()
    hh["urban"] = yn(hh["r105"], (1,), (2,))
    hh["march"] = np.where(hh["month"].notna(), (hh["month"] == 3).astype(float), np.nan)

    # ── village x year ──
    vil = agg_sums(hh, ["year", "code"])
    extra = hh.groupby(["year", "code"]).agg(urban_share=("urban", "mean"), beda_podes_share=("beda_podes", "mean"),
                                             march_share=("march", "mean"), hh_size_mean=("hh_size", "mean"))
    vil = vil.merge(extra.reset_index(), on=["year", "code"], how="left", validate="1:1")
    vil = link(vil, cw, log)

    # ── link rates ──
    hh = hh.merge(vil[["year", "code", "unit_id", "link_wave"]], on=["year", "code"], how="left", validate="m:1")
    rates = []
    for y, g in hh.groupby("year"):
        nocode = int(notes[y].get("households without code", 0))   # counted as unlinked (no valid village code)
        r = dict(year=y, households=len(g) + nocode, hh_no_code=nocode, hh_linked=int(g.unit_id.notna().sum()),
                 villages=g.code.nunique(), vil_linked=g.loc[g.unit_id.notna(), "code"].nunique(),
                 units=g.unit_id.nunique())
        for w in LINK_ORDER[y]:
            r[f"hh_via_{w}"] = int((g.link_wave == w).sum())
        r["hh_unlinked_share"] = 1 - r["hh_linked"] / r["households"]
        r["vil_unlinked_share"] = 1 - r["vil_linked"] / r["villages"]
        rates.append(r)
        log.info(f"{y}: households linked {r['hh_linked']:,}/{r['households']:,} "
                 f"({100 * (1 - r['hh_unlinked_share']):.2f}%), villages {r['vil_linked']:,}/{r['villages']:,}; "
                 + ", ".join(f"via {w}: {r[f'hh_via_{w}']:,}" for w in LINK_ORDER[y]))
        if r["hh_unlinked_share"] > MAX_UNLINKED_LOOK:
            un = g[g.unit_id.isna()]
            top = un.code.str[:4].value_counts().head(10)
            log.warning(f"{y}: {100 * r['hh_unlinked_share']:.1f}% households unlinked; top regencies (prov+kab) of "
                        f"unlinked: {top.to_dict()}")
    rates = pd.DataFrame(rates)
    if (rates.hh_unlinked_share > MAX_UNLINKED_STOP).any():
        log.error(f"years above {MAX_UNLINKED_STOP:.0%} unlinked: "
                  f"{rates.loc[rates.hh_unlinked_share > MAX_UNLINKED_STOP, 'year'].tolist()}; outputs not written")
        raise SystemExit(3)

    # ── unit x year ──
    lk = vil[vil.unit_id.notna()].copy()
    sumcols = ["n_households", "sw_all"] + [f"{p}_{o}" for o in OUT for p in ("sw", "swy", "n")]
    sat = lk.groupby(["unit_id", "year"])[sumcols].sum()
    lk["_wu"] = lk["urban_share"] * lk["n_households"]
    lk["_wb"] = lk["beda_podes_share"] * lk["n_households"]
    sat["n_villages_in_unit"] = lk.groupby(["unit_id", "year"])["code"].nunique()
    sat["urban_share"] = lk.groupby(["unit_id", "year"])["_wu"].sum() / sat["n_households"]
    sat["beda_podes_share"] = (lk.groupby(["unit_id", "year"])["_wb"].sum(min_count=1) / sat["n_households"])
    sat["link_wave_min"] = lk.groupby(["unit_id", "year"])["link_wave"].min()
    sat["link_wave_max"] = lk.groupby(["unit_id", "year"])["link_wave"].max()
    sat = finish_means(sat.reset_index())
    vil = finish_means(vil)
    for t in (vil, sat):
        t["survey_month"] = np.where(t["year"] <= 2014, "pooled Q1-Q4 (quarter not identifiable)", "March")
        t["flag_pooled_quarters"] = (t["year"] <= 2014).astype("int8")
        t["flag_r105_beda_podes"] = np.where(t["year"] >= 2024, (t["beda_podes_share"] > 0).astype(float), np.nan)
    vil["march_share_2017"] = np.where(vil["year"] == 2017, vil["march_share"], np.nan)
    sat_cols = (["unit_id", "year", "survey_month", "n_households", "n_villages_in_unit"] + OUT
                + [f"n_{o}" for o in OUT] + ["urban_share", "beda_podes_share", "flag_r105_beda_podes",
                                              "flag_pooled_quarters", "link_wave_min", "link_wave_max"])
    vil_cols = (["code", "year", "unit_id", "link_wave", "survey_month", "n_households"] + OUT
                + [f"n_{o}" for o in OUT] + ["urban_share", "hh_size_mean", "beda_podes_share",
                                              "flag_r105_beda_podes", "flag_pooled_quarters", "march_share_2017"])
    sat = sat[sat_cols].sort_values(["unit_id", "year"]).reset_index(drop=True)
    vil = vil[vil_cols].sort_values(["year", "code"]).reset_index(drop=True)
    vil.to_parquet(OUT_DESA, index=False)
    sat.to_parquet(OUT_SAT, index=False)
    log.info(f"wrote {OUT_DESA.name}: {len(vil):,} rows x {vil.shape[1]}; {OUT_SAT.name}: {len(sat):,} rows x "
             f"{sat.shape[1]}")
    qa(log, src, notes, rates, hh, vil, sat, b11)


# Variable catalogue: outcome -> rows of (years, raw variable(s), coding). Codes checked against the questionnaire
# (VSEN K of each year) and against the value distribution of each extract (2. log/s01_susenas_bangun.log).
CATALOG = {
    "lexp": [("2012, 2013, 2015-2019", "exp_cap (BPS per-capita monthly expenditure in the merged file)", "log(Rp)"),
             ("2025", "kapita (mod430.dta, KP Blok 43 summary)", "log(Rp)"),
             ("2014, 2020-2024", "not in the files used", "missing")],
    "food_share": [("2013", "food_cap / exp_cap", "share"), ("2016, 2017", "food / expend", "share"),
                   ("2025", "food / expend (mod430)", "share"), ("other years", "no food total in file", "missing")],
    "bs_raskin": [("2014", "b7r1a (VII R.1.a)", "1 ya / 2 tidak"), ("2017", "r2001", "1 / 5"),
                  ("2018", "r1601 (4 months)", "1 / 5"), ("2019", "R2101 (bansos rastra)", "1 / 5"),
                  ("2012-2013, 2015-2016, 2020-2025", "block not in file or item not asked", "missing")],
    "bs_kks": [("2017", "r2005 (KPS/KKS)", "1,2 = yes (card shown/not shown), 5 = no"),
               ("2018", "r1608 (KPS/KKS)", "1,2 yes / 5 no"), ("2019", "R2105 (KKS)", "1,2 yes / 5 no"),
               ("2020", "R2202 (KKS)", "1,2 yes / 5 no"), ("2024", "r2202 (KKS)", "1,2 yes / 5 no"),
               ("2025", "not asked in Kor 2025", "missing"), ("2012-2016, 2021-2023", "not in file", "missing")],
    "bs_pkh": [("2014", "b7r2a", "1 / 2"), ("2017", "r2006a", "1 / 5"), ("2018", "r1609", "1 / 5"),
               ("2019", "R2106", "1 / 5"), ("2020", "R2203", "1 / 5"), ("2024", "r2203 (last year)", "1 / 5"),
               ("2025", "r2002 (last year)", "1 / 5")],
    "bs_bpnt": [("2018", "r1604", "1 / 5"), ("2019", "R2109", "1 / 5"), ("2020", "R2206", "1 / 5"),
                ("2024", "r2207 (BPNT/Program Sembako)", "1 / 5"), ("2025", "r2005", "1 / 5")],
    "bs_bltdesa": [("2024", "r2209a (BLT Desa, last year)", "1 / 5"), ("2025", "r2007a", "1 / 5")],
    "bs_beras": [("2024", "r2209c (beras Bapanas)", "1 / 5"), ("2025", "r2007c", "1 / 5")],
    "bs_pemda": [("2018", "r1611", "1 / 5"), ("2019", "R2111", "1 / 5"), ("2020", "R2209", "1 / 5")],
    "bs_any": [("each year", "any of the bs_* items available that year (component list in the QA notes)",
                "1 if any = 1, 0 if all = 0")],
    "rumah_milik": [("2014", "b6r3", "1 milik sendiri vs 2-7"), ("2017", "r1602", "1 vs 2-5"),
                    ("2018", "r1502", "1 vs 2-5"), ("2019-2020", "R1802", "1 vs 2-5"), ("2024", "r1802", "1 vs 2-5"),
                    ("2025", "r1602", "1 vs 2-5")],
    "atap_rapuh": [("2014", "b6r5", "6 ijuk/rumbia vs 1-5,7 (no bamboo category)"),
                   ("2017", "r1607", "5 bambu, 7 jerami/ijuk/daun/rumbia vs 1-4,6,8"),
                   ("2018", "r1507", "5, 7 vs rest"), ("2019-2020", "R1806", "5, 7 vs rest (2020 swaps seng/asbes 3/4)"),
                   ("2024", "r1806a", "5, 7 vs rest"), ("2025", "r1606", "6 bambu/jerami/ijuk/daun/rumbia vs rest")],
    "dinding_tembok": [("2014", "b6r6", "1 tembok vs 2-4"), ("2017", "r1608", "1 vs 2-7"),
                       ("2018", "r1508", "1 vs 2-7"), ("2019-2020", "R1807", "1 vs 2-7"), ("2024", "r1807", "1 vs 2-7"),
                       ("2025", "r1607", "1 vs 2-5")],
    "lantai_tanah": [("2014", "b6r7", "5 tanah vs 1-4,6"), ("2017", "r1609", "8 tanah vs 1-7,9"),
                     ("2018", "r1509", "8 vs rest"), ("2019-2020", "R1808", "8 vs rest"), ("2024", "r1808", "8 vs rest"),
                     ("2025", "r1608", "6 bambu/tanah vs rest (category merged in 2025)")],
    "bencana_alami": [("2017", "r1801a (Blok XVIII, informant)", "1 / 5")],
    "bencana_trauma": [("2017", "r1801b", "1 / 5; 0 where r1801a = 5")],
    "korban_any": [("2012-2014", "jahat1 (Blok IV.A col. 7, last 12 months)", "1-6 type of crime = yes, 7 = no"),
                   ("2015-2016", "r608 (Blok VI, Mar-Feb)", "1 / 5"), ("2017", "r606 (Mar 2016-Feb 2017)", "1 / 5"),
                   ("2018", "crime block not in 2018m.dta", "missing"), ("2019", "R901 (calendar 2018)", "1 / 5"),
                   ("2020-2021", "r904 (previous calendar year)", "1 / 5"),
                   ("2022-2025", "r905 (previous calendar year)", "1 / 5")],
    "kerja_share": [("2012-2014", "b5r24a1 worked / b5r25 temporarily absent", "1 / 2"),
                    ("2015-2016", "r1101a / r1102", "1 / 5"), ("2017-2018", "r801_a / r803", "'A' / '' ; 1,5"),
                    ("2019", "R701_A / R703", "'A' / '' ; 1,5"), ("2020-2022", "r702_a / r704", "'A' / '' ; 1,5"),
                    ("2023-2024", "r703_a / r705", "'A' / '' ; 1,5"), ("2025", "r703_a / r704", "'A' / '' ; 1,5")],
    "tani_share": [("2012-2014", "b5r30", "1-6 (padi-palawija ... kehutanan) of 19"),
                   ("2015-2016", "r1103", "1 Pertanian of 0-9"), ("2017", "r804", "1 Pertanian of 22 (KBLI sections, layout 2017)"),
                   ("2018", "r804", "1-6 of 26"),
                   ("2019", "R704", "1-6 of 26"), ("2020-2022", "r705", "1-6 of 26"), ("2023-2024", "r706", "1-6 of 26"),
                   ("2025", "r705", "1-6 of 26")],
    "migran_kab_share": [("2012-2014", "b5_tt1, b5_tt2 vs b1r1, b1r2", "differs = 1"),
                         ("2015-2016", "r1003a, r1003b", "differs = 1"), ("2017", "r506, r507", "differs = 1"),
                         ("2018-2021", "r604, r605", "differs = 1"), ("2022-2025", "r603, r604", "differs = 1")],
    "migran_prov_share": [("all years", "province part of the same items", "differs = 1 (abroad codes count as 1)")],
}


def md_table(df: pd.DataFrame, fmt: dict | None = None) -> str:
    """Small markdown table writer (no index)."""
    fmt = fmt or {}
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if c in ("tahun", "year", "tahun_minimal") and isinstance(v, (int, float, np.integer, np.floating)) \
                    and pd.notna(v):
                cells.append(str(int(v)))
            elif c in fmt and pd.notna(v):
                cells.append(fmt[c].format(v))
            elif isinstance(v, float):
                cells.append("" if np.isnan(v) else f"{v:,.3f}")
            elif isinstance(v, (int, np.integer)):
                cells.append(f"{v:,}")
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def qa(log, src, notes, rates, hh, vil, sat, b11) -> None:
    """Write quality_reports/s01_susenas_qa.md (aggregates only, no codes, no household rows)."""
    L = [f"# QA s01: panel Susenas 2012–2025 (D86a, G1 tanpa paparan)\n",
         f"Dibuat {time.strftime('%Y-%m-%d %H:%M')} oleh `1. dofiles/s01_susenas_bangun.py` (log "
         "`2. log/s01_susenas_bangun.log`; ekstraksi `2. log/s01_susenas_bangun_ekstrak_*.log`). Tidak ada berkas "
         "paparan yang dibaca, dan tidak ada penggabungan, korelasi, atau regresi dengan paparan.\n",
         "## 1. Sumber yang dibaca\n",
         "Setiap berkas mentah diambil dengan `rclone copyto` ke berkas sementara di `3. temp/s01_unduh/`, satu "
         "berkas per kali, dibaca kolom yang perlu saja, lalu berkas sementara langsung dihapus; berkas mentah tidak "
         "pernah dibuka dari folder Google Drive di Finder (aturan Billy, 22 Nov 2026). Riwayat: pembangunan 21 Nov "
         "2026 membaca 2012–2014, 2016–2018, 2024–2025 dari mount Drive per segmen dan 2015, 2019–2023 dengan "
         "`rclone cat` ke memori (tanpa label nilai; kode diverifikasi dari sebaran nilai di bagian 4b).\n"]
    miss = [y for y in YEARS if notes.get(y, {}).get("status") == "extract missing"]
    if miss:
        L.insert(2, f"**Tahun yang belum terbangun: {', '.join(map(str, miss))}.** Pembacaan dari mount Google Drive "
                 "macet pada 21 Nov 2026 (2015m.dta berhenti di baris 668.646 dari 1.097.719 sejak 08:48; 2023m.dta "
                 "tidak lewat header sejak 10:12; 2019–2022 belum dimulai), jadi ekstraksi dihentikan sesuai instruksi "
                 "dan tidak dipaksakan. Kode jawaban tahun-tahun itu di skrip berasal dari kuesioner dan belum dicek "
                 "pada data. Jalankan ulang `s01_susenas_bangun.py ekstrak <tahun>` lalu `bangun` bila Drive normal.\n")
    rows = []
    for y, parts in src.items():
        for p, (path, n) in parts.items():
            rows.append(dict(tahun=y, bagian=p.split("_", 1)[1], berkas=str(path).replace(str(GD), "My Drive"),
                             baris=n, kolom=len(SPEC[p][1])))
    L += [md_table(pd.DataFrame(rows)), ""]
    L += ["## 2. Baris per tahun\n"]
    rr = []
    for y in YEARS:
        n = notes.get(y, {})
        rr.append(dict(tahun=y, orang=n.get("persons", np.nan), rumah_tangga=n.get("households", np.nan),
                       rt_tanpa_kode_desa=n.get("households without code", np.nan),
                       desa=int(hh.loc[hh.year == y, "code"].nunique()) if (hh.year == y).any() else np.nan,
                       catatan="; ".join(f"{k}: {v}" for k, v in n.items()
                                       if k not in ("persons", "households", "households without code"))))
    L += [md_table(pd.DataFrame(rr), {"orang": "{:,.0f}", "rumah_tangga": "{:,.0f}", "rt_tanpa_kode_desa": "{:,.0f}",
                                      "desa": "{:,.0f}"}), ""]
    q = hh[hh.year <= 2014].groupby("year")["urut13"].value_counts(normalize=True).unstack()
    if len(q):
        L += ["Berkas 2012–2014 memuat sampel setahun penuh (empat triwulan digabung). Tidak ada variabel triwulan "
              "atau tanggal. Digit ke-13 URUT (2012, 2014) membagi rumah tangga ke empat kelompok hampir sama besar "
              "(kode 2/4/6/8), cocok dengan subsampel triwulan, tetapi artinya tidak didokumentasikan di layout "
              "(BELUM TERVERIFIKASI), sehingga Maret tidak dipisahkan dan semua rumah tangga dipakai. Pangsa per "
              "kode:\n", md_table(q.reset_index().rename(columns={"year": "tahun"})), ""]
    L += ["## 3. Tingkat tautan desa ke satuan CAS26-R\n",
          "Aturan: untuk tiap tahun y, gelombang calon adalah gelombang PODES dengan versi kode terdekat (daftar "
          "di skrip, WAVE_ORDER). Calon diurutkan menurut pangsa rumah tangga yang kode desanya ada di gelombang itu "
          "(versi kode efektif berkas Susenas tahun itu didahulukan); desa mengambil satuan dari gelombang pertama "
          "dalam urutan itu yang memuat kodenya, dan membawa link_wave. Urutan yang dipakai: " +
          "; ".join(f"{y}: {', '.join(map(str, w))}" for y, w in LINK_ORDER.items()) + ".\n"]
    rt = rates.copy()
    rt["rt_tertaut_%"] = 100 * (1 - rt.hh_unlinked_share)
    rt["desa_tertaut_%"] = 100 * (1 - rt.vil_unlinked_share)
    via = [c for c in rt.columns if c.startswith("hh_via_")]
    rt["lewat_gelombang"] = rt.apply(lambda r: ", ".join(f"{c[7:]}: {int(r[c]):,}" for c in via
                                                         if pd.notna(r[c]) and r[c] > 0), axis=1)
    L += [md_table(rt[["year", "households", "hh_no_code", "hh_linked", "rt_tertaut_%", "villages", "vil_linked", "desa_tertaut_%",
                       "units", "lewat_gelombang"]].rename(columns={"year": "tahun"}),
                   {"rt_tertaut_%": "{:.2f}", "desa_tertaut_%": "{:.2f}", "units": "{:,.0f}"}), ""]
    L += ["## 4. Katalog variabel\n"]
    cat = [dict(luaran=o, tingkat=OUTCOMES[o][0], definisi=OUTCOMES[o][1], tahun=yrs, variabel_mentah=v, kode=c)
           for o in OUT for (yrs, v, c) in CATALOG[o]]
    L += [md_table(pd.DataFrame(cat)), ""]
    av = (hh.groupby("year")[OUT].apply(lambda g: g.notna().mean()).T * 100).round(1)
    av.columns = [str(c) for c in av.columns]
    L += ["Ketersediaan (persen rumah tangga dengan nilai tidak kosong, per tahun):\n",
          md_table(av.reset_index().rename(columns={"index": "luaran"}), {c: "{:.1f}" for c in av.columns}), ""]
    comp = {y: n.get("bs_any components") for y, n in notes.items() if n.get("bs_any components") is not None}
    L += ["Komponen bs_any per tahun: " + "; ".join(f"{y}: {', '.join(c) if c else '(tidak ada)'}"
                                                   for y, c in comp.items()) + "\n"]
    L += kode_check()
    L += ["## 5. Cakupan satuan\n"]
    su = set(sat.unit_id)
    per = sat.groupby("year").unit_id.apply(lambda s: pd.Series(
        {"satuan": s.nunique(), "di_d01": len(set(s) & b11)})).unstack().reset_index().rename(columns={"year": "tahun"})
    cnt = sat.groupby("unit_id").year.nunique()
    cnt_b = cnt[cnt.index.isin(b11)]
    L += [f"Satuan di d01_panel_satuan_v3: {len(b11):,}. Satuan dengan sedikitnya satu rumah tangga Susenas: "
          f"{len(su):,}, dan {len(su & b11):,} di antaranya ada di d01 ({100 * len(su & b11) / len(b11):.1f}% "
          f"satuan d01). Satuan Susenas di luar d01: {len(su - b11):,}.\n", md_table(per), "",
          "Jumlah tahun Susenas per satuan (semua satuan / satuan d01):\n",
          md_table(pd.DataFrame({"tahun_minimal": [1, 2, 5, 10, 14],
                                 "semua": [int((cnt >= k).sum()) for k in (1, 2, 5, 10, 14)],
                                 "d01": [int((cnt_b >= k).sum()) for k in (1, 2, 5, 10, 14)]})), ""]
    L += ["## 6. Rata-rata luaran per tahun (sebaran saja)\n",
          "Rata-rata nasional berbobot penimbang rumah tangga (semua rumah tangga bergeocode, tertaut atau tidak):\n"]
    nat = hh.groupby("year").apply(lambda g: pd.Series({o: wmean(g[o], g["w"]) for o in OUT})).T
    nat.columns = [str(c) for c in nat.columns]
    L += [md_table(nat.reset_index().rename(columns={"index": "luaran"}), {c: "{:.3f}" for c in nat.columns}), ""]
    L += ["Sebaran rata-rata satuan × tahun (rata-rata, SD, p10, p50, p90 di antara satuan, tanpa bobot):\n"]
    dist = []
    for o in OUT:
        for y, g in sat.groupby("year"):
            v = g[o].dropna()
            if len(v):
                dist.append(dict(luaran=o, tahun=y, satuan=len(v), rata=v.mean(), sd=v.std(), p10=v.quantile(.1),
                                 p50=v.median(), p90=v.quantile(.9)))
    L += [md_table(pd.DataFrame(dist), {"satuan": "{:,.0f}"}), ""]
    L += ["Rumah tangga per satuan-tahun: " + ", ".join(
        f"{y}: median {g.n_households.median():.0f}, p90 {g.n_households.quantile(.9):.0f}"
        for y, g in sat.groupby("year")) + ".\n"]
    fl = vil[vil.year >= 2024].groupby("year").apply(lambda g: pd.Series(
        {"desa": len(g), "desa_r105_beda_podes": int((g.beda_podes_share > 0).sum())}))
    L += ["## 7. Penanda\n",
          "r105_beda_podes (r105 Susenas berbeda dengan PODES 2024 desa tertaut; dibawa sebagai pangsa rumah tangga "
          "beda_podes_share dan flag_r105_beda_podes, tidak dibuang):\n",
          md_table(fl.reset_index().rename(columns={"year": "tahun"})), "",
          "Kor 2017: pangsa rumah tangga dengan bulan kunjungan pertama (rbln1) = Maret: "
          f"{wmean(hh.loc[hh.year == 2017, 'march'], hh.loc[hh.year == 2017, 'w']):.3f}.\n"]
    L += ["## 8. Kerahasiaan\n",
          "- Mikrodata Susenas mentah diambil lewat rclone ke berkas sementara (satu berkas per kali) yang "
          "dihapus begitu kolomnya terbaca. Ekstrak kolom terbatas (baris individu) hanya di `3. temp/s01_susenas_ekstrak/` (tidak "
          "ikut sinkron ke Drive) dan dihapus dengan `s01_susenas_bangun.py hapus` sesudah pembangunan final.\n"
          "- `4. cleandata/s01_susenas_desa_tahun.parquet` memuat kode desa BPS: berkas terbatas, tidak untuk "
          "dibagikan. `s01_susenas_satuan_tahun.parquet` hanya memuat unit_id.\n"
          "- Laporan ini dan log tidak memuat kode desa, ID rumah tangga, nama, atau baris rumah tangga.\n"
          "- Satuan-tahun dengan sedikit rumah tangga (lihat n_households) adalah rata-rata dari sedikit responden; "
          "jangan diterbitkan per satuan.\n"]
    OUT_QA.write_text("\n".join(L), encoding="utf-8")
    log.info(f"wrote {OUT_QA}")


CHECK = {   # raw coded items whose value distribution is printed in the QA report (answer-code verification)
    2015: ["r608", "r1101a", "r1102", "r1103"],
    2017: ["r606", "r801_a", "r803", "r804", "r1602", "r1607", "r1608", "r1609", "r1801a", "r1801b", "r2001", "r2005",
           "r2006a", "rbln1"],
    2019: ["r901", "r701_a", "r703", "r704", "r1802", "r1806", "r1807", "r1808", "r2101", "r2105", "r2106", "r2109",
           "r2111"],
    2020: ["r904", "r702_a", "r704", "r705", "r1802", "r1806", "r1807", "r1808", "r2202", "r2203", "r2206", "r2209"],
    2021: ["r904", "r702_a", "r704", "r705"],
    2022: ["r905", "r702_a", "r704", "r705"],
    2023: ["r905", "r703_a", "r705", "r706"],
}


def kode_check() -> list[str]:
    """Value distributions (person rows) of the coded raw items listed in CHECK."""
    L = ["## 4b. Verifikasi kode jawaban pada data\n",
         "Sebaran nilai (baris orang; household items berulang di setiap anggota) untuk butir berkode, dibandingkan "
         "dengan kode kuesioner di katalog. '' = kotak pilihan tidak dicentang; NaN = tidak ditanyakan/di luar "
         "cakupan umur.\n"]
    for y, cols in CHECK.items():
        f = TEMP / f"{y}_ind.parquet"
        if not f.exists():
            continue
        d = pd.read_parquet(f, columns=cols)
        rows = []
        for c in cols:
            vc = d[c].value_counts(dropna=False)
            if len(vc) > 30:
                vc = vc.head(30)
            rows.append(dict(tahun=y, butir=c, sebaran="; ".join(
                f"{'NaN' if (isinstance(k, float) and np.isnan(k)) else (repr(k) if isinstance(k, str) else int(k))}: "
                f"{v:,}" for k, v in vc.sort_index(key=lambda i: i.astype(str)).items())))
        L += [md_table(pd.DataFrame(rows)), ""]
    return L


def hapus() -> None:
    """Delete the restricted extracts (and any leftover temporary raw copy) once the build is final."""
    for d in (TEMP, UNDUH):
        if d.exists():
            for f in d.glob("*"):
                f.unlink()
            d.rmdir()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "ekstrak":
        ekstrak(sys.argv[2:])
    elif len(sys.argv) > 1 and sys.argv[1] in ("bangun", "hapus"):
        {"bangun": bangun, "hapus": hapus}[sys.argv[1]]()
    else:
        raise SystemExit("usage: s01_susenas_bangun.py ekstrak <years> | bangun | hapus")
