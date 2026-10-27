"""01_keluarga_unit_a4.py (2026-10-26)
Number of families per a3 unit and PODES wave, for the composition (displacement) channel of the v4 redesign.
No conflict item is read.

Definitions (raw items checked against the layouts on 2026-10-26):
  fam      2005-2011: r401c (jumlah keluarga); 2014-2024: r501a1 + r501a2 + r501b (families using PLN, non-PLN,
           no electricity). The source item changes in 2014; within a stack the pool x wave FE absorbs a common
           level shift, and fam_elec gives a definition-stable check.
  fam_elec families with electricity, every wave: 2005/2008 r501b1 + r501b2; 2011 r501a + r501b;
           2014-2024 r501a1 + r501a2.
Raw keys follow 01_raw_outcomes.py. Raw villages are mapped to 2005 units with crosswalk_trace2005_a3.csv and
summed; a unit-wave is missing if any member village lacks the item. West Sumatra nagari 2011 are not in podes11.dta
and stay missing.

Input:  00. input/PODES/PODES <wave>/..., 4. cleandata/crosswalk_trace2005_a3.csv
Output: 4. cleandata/keluarga_unit_a4.csv (unit_id2005, year_podes, fam, fam_elec, n_member, n_member_fam)
"""
import os as _os
import sys as _sys
if _os.environ.get("PYTHONHASHSEED") != "0":
    _os.environ["PYTHONHASHSEED"] = "0"
    _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import glob
import logging
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
B = PROJECT_ROOT / "00. input" / "PODES"
OUT = PROJECT_ROOT / "4. cleandata" / "keluarga_unit_a4.csv"
W = {
    2005: dict(files=[B / "PODES 2005/podes05.dta"], key="id",
               fam=["r401c"], elec=["r501b1", "r501b2"]),
    2008: dict(files=[B / "PODES 2008/podes08.dta"], key="prop+kab+kec+desa",
               fam=["r401c"], elec=["r501b1", "r501b2"]),
    2011: dict(files=[B / "PODES 2011/podes11.dta"], key="iddesa",
               fam=["r401c"], elec=["r501a", "r501b"]),
    2014: dict(files=[B / "PODES 2014/podes14.dta"], key="r101+r102+r103+r104",
               fam=["r501a1", "r501a2", "r501b"], elec=["r501a1", "r501a2"]),
    2018: dict(files=[B / "PODES 2018/podes18.dta"], key="r101+r102+r103+r104",
               fam=["r501a1", "r501a2", "r501b"], elec=["r501a1", "r501a2"]),
    2021: dict(files=[Path(p) for p in sorted(glob.glob(str(B / "PODES 2021/podes21_desa_*.dta")))],
               key="r101+r102+r103+r104", fam=["r501a1", "r501a2", "r501b"], elec=["r501a1", "r501a2"]),
    2024: dict(files=[Path(p) for p in sorted(glob.glob(str(B / "PODES 2024/podes2024_desa_*.dta")))],
               key="r101+r102+r103+r104", fam=["r501a1", "r501a2", "r501b"], elec=["r501a1", "r501a2"]),
}


def make_key(df: pd.DataFrame, spec: str) -> pd.Series:
    """Raw village key, identical to 01_raw_outcomes.py."""
    if "+" in spec:
        k = pd.Series("", index=df.index)
        for p, z in zip(spec.split("+"), [2, 2, 3, 3]):
            k = k + df[p].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(z)
        return k
    return df[spec].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)


def read_wave(y: int, w: dict) -> pd.DataFrame:
    """Raw village rows with fam and fam_elec for one wave."""
    need = sorted(set(w["fam"] + w["elec"]))
    kc = w["key"].split("+")
    parts = []
    for f in w["files"]:
        with pd.io.stata.StataReader(f) as r:
            h = {c.lower(): c for c in r.variable_labels().keys()}
        tk = [h[c] for c in kc if c in h]
        tv = [h[c] for c in need if c in h]
        if len(tk) < len(kc) or not tv:
            continue
        d = pd.read_stata(f, columns=tk + tv, convert_categoricals=False)
        d.columns = [c.lower() for c in d.columns]
        d["id"] = make_key(d, w["key"])
        parts.append(d.drop(columns=[c for c in kc if c != "id"]))
    assert parts, f"{y}: no file has the key and family items"
    m = parts[0]
    for d in parts[1:]:
        m = m.merge(d, on="id", how="outer", suffixes=("", "_dup"))
        m = m[[c for c in m.columns if not c.endswith("_dup")]]
    for c in need:
        assert c in m.columns, f"{y}: item {c} missing"
        m[c] = pd.to_numeric(m[c], errors="coerce")
        m.loc[m[c] < 0, c] = np.nan
    m["fam"] = m[w["fam"]].sum(axis=1, min_count=len(w["fam"]))
    m["fam_elec"] = m[w["elec"]].sum(axis=1, min_count=len(w["elec"]))
    dup = m.id.duplicated(keep=False).sum()
    if dup:
        log.warning(f"{y}: {dup} rows with duplicated raw id dropped")
        m = m[~m.id.duplicated(keep=False)]
    log.info(f"{y}: {len(m):,} raw villages; fam missing {m.fam.isna().mean():.2%}; "
             f"median fam {m.fam.median():.0f}; median fam_elec {m.fam_elec.median():.0f}")
    return m.assign(wave=y)[["wave", "id", "fam", "fam_elec"]]


raw = pd.concat([read_wave(y, w) for y, w in W.items()], ignore_index=True)
C = pd.read_csv(PROJECT_ROOT / "4. cleandata" / "crosswalk_trace2005_a3.csv", dtype=str)
C["wave"] = C.wave.astype(int)
m = C.merge(raw, left_on=["wave", "id_raw"], right_on=["wave", "id"], how="left")
log.info(f"crosswalk rows {len(C):,}; matched to raw family data {m.fam.notna().mean():.2%}")
g = m.groupby(["unit_id2005", "wave"])
P = pd.DataFrame({
    "fam": g.fam.sum(min_count=1),
    "fam_elec": g.fam_elec.sum(min_count=1),
    "n_member": g.size(),
    "n_member_fam": g.fam.count(),
}).reset_index()
P.loc[P.n_member_fam < P.n_member, ["fam", "fam_elec"]] = np.nan   # incomplete unit-wave -> missing
P = P.rename(columns={"wave": "year_podes"})
for y, s in P.groupby("year_podes"):
    log.info(f"units {y}: {len(s):,}; fam observed {s.fam.notna().mean():.2%}; mean fam {s.fam.mean():.0f}; "
             f"mean fam_elec {s.fam_elec.mean():.0f}")
P.to_csv(OUT, index=False)
assert OUT.exists()
log.info(f"Saved: {OUT} ({len(P):,} rows x {P.shape[1]} cols)")
