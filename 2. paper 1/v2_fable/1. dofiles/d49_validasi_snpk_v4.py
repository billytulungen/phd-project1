"""
d49_validasi_snpk_v4.py  (v2_fable; deviation D32(g), logged in log_deviasi_v3.md 01:00 before this code)
-----------------------
Descriptive validation of the PODES mass-fight item against SNPK: does a village head report a mass fight more often
when SNPK records at least one conflict incident (jenis_kek 1) in the village's kecamatan during the same recall
window? Waves 2008, 2011, 2014 (SNPK ends Dec 2014), SNPK provinces covered throughout the window (rule of d35).
PODES and SNPK are compared, never pooled into one outcome. Unit: hazard-zone (KRB 3-4) unit-wave, raw outcome y.
Reports P(y=1 | S=1), P(y=1 | S=0), their raw difference, and the difference within province x wave (OLS of y on S
with province-wave fixed effects; standard errors clustered by kecamatan of the unit's first member village).
Input : as d35 (d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, crosswalk_cassidy_v3.parquet, SNPK .dta)
Output: 5. output/tables/d49_validasi_snpk_v4.csv
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d49_validasi_snpk_v4.py"
"""
from __future__ import annotations

import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d49_validasi_snpk_v4")
T = 7
SNPK_PROV = {"11", "12", "18", "31", "32", "35", "36", "52", "53", "61", "62", "71", "72", "73", "81", "82", "91", "94"}
L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())
n = len(uids)
U1 = L[L.t == 1].set_index("uid").reindex(uids)
pcode = U1.adm1.str.replace("ID", "", regex=False).to_numpy()
unit = U1.unit_id.to_numpy()
Y = L.pivot(index="uid", columns="t", values="y").reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)

fs = sorted(glob.glob(str(K.P.parent / "0. dataset/non-gis/SNPK/DATA SNPK *.dta")))
S = pd.concat([pd.read_stata(f, convert_categoricals=False,
                             columns=["tanggal_kejadian", "kodebpsprop", "kodebpskec1", "jenis_kek"]) for f in fs],
              ignore_index=True)
S["date"] = pd.to_datetime(S.tanggal_kejadian, format="%d/%m/%Y", errors="coerce")
S["prov"] = pd.to_numeric(S.kodebpsprop, errors="coerce").astype("Int64").astype(str)
kc = pd.to_numeric(S.kodebpskec1, errors="coerce")
S["kec"] = kc.where(kc > 0).astype("Int64").astype(str).where(kc > 0)
pmin, pmax = S.groupby("prov").date.min(), S.groupby("prov").date.max()
SC = S[(S.jenis_kek == 1) & S.kec.notna() & S.date.notna()]
CW = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "unit_id"])
CW = CW[CW.unit_id.isin(set(unit))]
CW["kec"] = CW.code.astype(str).str[:7]
upos = pd.Series(np.arange(n), index=unit)
rows = []
for wv in (2008, 2011, 2014):
    w = K.WIDX[wv]
    lo, hi = K.WIN_START[wv], K.ENUM_START[wv]
    okp = {p for p in SNPK_PROV if p in pmin.index and pmin[p] <= lo and pmax[p] >= hi}
    ev = set(SC[(SC.date >= lo) & (SC.date < hi)].kec)
    c = CW[CW.wave == wv].drop_duplicates(["unit_id", "kec"])
    c = c[np.isin(pcode[upos[c.unit_id].to_numpy()], list(okp))]
    g = c.assign(h=c.kec.isin(ev)).groupby("unit_id").agg(S=("h", "max"), kec=("kec", "first"))
    i = upos[g.index].to_numpy()
    d = pd.DataFrame({"wave": wv, "prov": pcode[i], "kec": g.kec.to_numpy(), "S": g.S.to_numpy(int), "y": Y[i, w]})
    rows.append(d[np.isfinite(d.y)])
A = pd.concat(rows, ignore_index=True)
log.info(f"unit-waves with both PODES and SNPK: {len(A):,}; provinces {A.prov.nunique()}; share S=1 {A.S.mean():.4f}")
out = []
for wv, g in list(A.groupby("wave")) + [("pooled", A)]:
    p1, p0 = g.loc[g.S == 1, "y"].mean(), g.loc[g.S == 0, "y"].mean()
    # within province x wave: demean y and S by cell
    cellid = g.prov + "_" + g.wave.astype(str)
    yd = g.y - g.y.groupby(cellid).transform("mean")
    sd = g.S - g.S.groupby(cellid).transform("mean")
    b = float((yd * sd).sum() / (sd ** 2).sum())
    e = yd - b * sd
    sc = (sd * e).groupby(g.kec).sum()
    se = float(np.sqrt((sc ** 2).sum()) / (sd ** 2).sum())
    out.append(dict(gelombang=wv, n=len(g), n_S1=int(g.S.sum()), p_y_S1=100 * p1, p_y_S0=100 * p0,
                    beda_mentah=100 * (p1 - p0), beda_dalam_prov_gel=100 * b, se=100 * se,
                    lo=100 * (b - 1.96 * se), hi=100 * (b + 1.96 * se), rasio=p1 / p0 if p0 > 0 else np.nan))
O = pd.DataFrame(out)
O.to_csv(K.TAB / "d49_validasi_snpk_v4.csv", index=False)
log.info("PODES mass-fight report by SNPK conflict incident in the kecamatan (percent; percentage points):\n"
         + O.round(3).to_string(index=False))
log.info("# done")
