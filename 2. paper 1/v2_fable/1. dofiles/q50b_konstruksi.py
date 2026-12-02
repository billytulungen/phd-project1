"""
q50b_konstruksi.py  (v2_fable; deviations D186 stage B and D186b, logged BEFORE this code; RESTRICTED output)
------------------
Construction employment share of Susenas villages, built with the s01 code itself (module import, no copy):
  1. for every year, s01.prep_year runs unchanged (gate: rebuilt village-year tani_share = s01_susenas_desa_tahun);
     the individual frame is captured to tabulate the raw sector code among employed members aged 15+ (weights w);
  2. the construction code per year follows the D186b rule, fixed before the distribution was seen:
       documented: 2019 r704 and 2020 r705 value labels (11 = Konstruksi), 2024 questionnaire VSEN24.K (item 706, 11);
       same 26-category list (2018, 2021-2023, 2025): code 11 if its weighted share among employed is 3-12% and within
         3 points of the nearest documented year;
       2017 KBLI-section list: section F = code 6 under the same share test;
       2012-2016 (19- and 10-category lists, position of construction not documented): missing, not guessed;
  3. s01.prep_year runs again with s01.agri replaced by the construction indicator, so the household 'tani_share'
     slot carries the construction share; village x year weighted means exactly as s01.agg_sums / finish_means.
Output: 4. cleandata/q50b_konstruksi_desa_tahun.parquet (code, year, konstruksi_share, n_konstruksi_share;
        RESTRICTED, village codes); 5. output/tables/q50/q50b_{sebaran,kode,cek}.csv (aggregates); 2. log/q50b_konstruksi.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q50b_konstruksi.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import s01_susenas_bangun as S  # noqa: E402

V2 = HERE.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
OUT = TAB / "q50"
OUT.mkdir(parents=True, exist_ok=True)
log = S.get_log("q50b_konstruksi")
log.info("# q50b started (D186 stage B, D186b)")
YEARS = list(range(2012, 2026))
SEC = {2012: "b5r30", 2013: "b5r30", 2014: "b5r30", 2015: "r1103", 2016: "r1103", 2017: "r804", 2018: "r804",
       2019: "r704", 2020: "r705", 2021: "r705", 2022: "r705", 2023: "r706", 2024: "r706", 2025: "r705"}
DOC = {2019: 11, 2020: 11, 2024: 11}
LIST26 = (2018, 2021, 2022, 2023, 2025)
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q50b_cek.csv", index=False)
    assert lolos, nama


def village_means(hh: pd.DataFrame, col: str) -> pd.DataFrame:
    """s01.agg_sums + finish_means for one household column, keys (year, code)."""
    h = hh[hh["code"].notna()][["year", "code", "w", col]].copy()
    ok = h[col].notna()
    h["sw"] = h["w"].where(ok, 0.0)
    h["swy"] = (h["w"] * h[col]).where(ok, 0.0)
    h["n"] = ok.astype("int64")
    g = h.groupby(["year", "code"])[["sw", "swy", "n"]].sum().reset_index()
    g[col] = np.where(g["n"] > 0, g["swy"] / g["sw"].where(g["sw"] > 0), np.nan)
    return g.rename(columns={"n": f"n_{col}"})[["year", "code", col, f"n_{col}"]]


# ═════ pass 1: unchanged s01 + capture of the individual frame ══════════════════════════════════════════════════
CAP = {}
_orig_hfi = S.hh_from_ind


def _capture(d, hhcols, lg, year):
    CAP[year] = d[[SEC[year], "emp", "age", "w"]].copy()
    return _orig_hfi(d, hhcols, lg, year)


S.hh_from_ind = _capture
HH0 = []
for y in YEARS:
    hh, _ = S.prep_year(y, log)
    hh["year"] = y
    HH0.append(hh[["year", "code", "w", "tani_share"]])
S.hh_from_ind = _orig_hfi
V0 = village_means(pd.concat(HH0, ignore_index=True), "tani_share")
S01 = pd.read_parquet(S.OUT_DESA, columns=["year", "code", "tani_share"])
V0["code"] = V0["code"].astype(S01["code"].dtype)
m = S01.merge(V0, on=["year", "code"], how="outer", suffixes=("_s01", "_q50b"), indicator=True)
d_ = (m.tani_share_s01 - m.tani_share_q50b).abs()
cek("C1 rebuilt village-year tani_share = s01 (all years)",
    f"rows s01 {len(S01):,}, rebuilt {len(V0):,}, unmatched {int((m._merge != 'both').sum())}, max |diff| {d_.max():.2e}",
    (m._merge == "both").all() and (d_.fillna(0) < 1e-9).all() and (m.tani_share_s01.isna() == m.tani_share_q50b.isna()).all())

# ═════ distribution of the raw sector code among employed members aged 15+ ═══════════════════════════════════
SB = []
for y in YEARS:
    c = CAP[y]
    e = c[(c.age >= 15) & (c.emp == 1)]
    code = pd.to_numeric(e[SEC[y]], errors="coerce")
    tot = e.w[code.notna()].sum()
    for k, wsum in e.w.groupby(code).sum().items():
        SB.append(dict(year=y, kolom=SEC[y], kode=int(k), pangsa=float(wsum / tot), n=int((code == k).sum())))
SB = pd.DataFrame(SB)
SB.to_csv(OUT / "q50b_sebaran.csv", index=False)
with pd.option_context("display.width", 200, "display.max_rows", 400):
    log.info("weighted share of each sector code among employed 15+ (code 11 and 6 rows):\n"
             + SB[SB.kode.isin([6, 11])].round(4).to_string(index=False))

# ═════ D186b rule ════════════════════════════════════════════════════════════════════════════════════════════
def share(y, k):
    r = SB[(SB.year == y) & (SB.kode == k)]
    return float(r.pangsa.iloc[0]) if len(r) else np.nan


KONS, KROW = {}, []
for y in YEARS:
    s11 = share(y, 11)
    if y in DOC:
        KONS[y], why = DOC[y], "documented"
    elif y in LIST26 or y == 2017:
        k = 11 if y in LIST26 else 6
        nb = min(DOC, key=lambda z: abs(z - y))
        sk, sn = share(y, k), share(nb, 11)
        okk = 0.03 <= sk <= 0.12 and abs(sk - sn) < 0.03
        KONS[y] = k if okk else None
        why = f"share {sk:.4f} vs {nb} {sn:.4f}: {'pass' if okk else 'FAIL -> missing'}"
    else:
        KONS[y], why = None, "position not documented -> missing"
    KROW.append(dict(year=y, kolom=SEC[y], kode_konstruksi=KONS[y], alasan=why, pangsa_kode=share(y, KONS[y]) if KONS[y] else np.nan,
                     pangsa_kode11=s11))
K_ = pd.DataFrame(KROW)
K_.to_csv(OUT / "q50b_kode.csv", index=False)
log.info("construction code by year:\n" + K_.to_string(index=False))
for y in DOC:
    cek(f"C2 documented code {y} has a positive share", f"{share(y, 11):.4f}", share(y, 11) > 0)

# ═════ pass 2: s01 with the construction indicator in the agriculture slot ══════════════════════════════════════
_orig_agri = S.agri
HH1 = []
for y in YEARS:
    if KONS[y] is None:
        continue
    S.agri = lambda sector, codes, valid, _k=KONS[y]: _orig_agri(sector, (_k,), tuple(valid))
    hh, _ = S.prep_year(y, log)
    hh["year"] = y
    HH1.append(hh[["year", "code", "w", "tani_share"]].rename(columns={"tani_share": "konstruksi_share"}))
S.agri = _orig_agri
V1 = village_means(pd.concat(HH1, ignore_index=True), "konstruksi_share")
V1["code"] = V1["code"].astype(S01["code"].dtype)
cek("C3 construction share within [0, 1]", f"[{V1.konstruksi_share.min():.3f}, {V1.konstruksi_share.max():.3f}]",
    V1.konstruksi_share.dropna().between(0, 1).all())
_mm = V1.merge(S01[["year", "code"]], on=["year", "code"], how="left", indicator=True)
_nin = int((_mm._merge != "both").sum())
cek("C4 one row per village-year present in s01", f"{len(V1):,} rows; not in s01 {_nin}",
    not V1.duplicated(["year", "code"]).any() and _nin == 0)
V1.to_parquet(CLEAN / "q50b_konstruksi_desa_tahun.parquet", index=False)
yr = V1.groupby("year").agg(desa=("code", "size"), rata=("konstruksi_share", "mean")).round(4)
log.info("village-year construction share by year (unweighted mean over villages):\n" + yr.to_string())
log.info(f"checks: {len(CEK)} passed\n# done (D186 stage B)")
