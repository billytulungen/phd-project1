"""
d35_snpk_pelaporan_v4.py  (v2_fable; PAP v4 §5, frozen 15 Nov 2026 07:48, sha256 548f1983...)
------------------------
Reporting check: PODES mass-fight reports against SNPK-recorded conflict, on the A1 design (threat 4d).

S_iw = 1 if SNPK records >= 1 incident with jenis_kek == 1 (conflict) whose kecamatan code (kodebpskec1, non-zero)
equals one of unit i's kecamatan codes at wave w (first 7 digits of member village codes in the Cassidy crosswalk at
w), dated in the PODES recall window [WIN_START_w, ENUM_START_w). S is defined only when the unit's province is one of
the 18 SNPK provinces of PAP_bulanan_v1 AND SNPK covers the province throughout the window (province minimum
incident date <= window start and maximum >= window end; fix 07:57, logged); otherwise missing. Common sample: unit-waves where the A1 outcome (y_fe) and S are
both observed. Estimates (A1 formula: dCdH, province cells, minc 0 and 30, l = 0, 1, placebo 1) for Y (PODES),
S (SNPK) and Y - S, with leave-one-earthquake-out CV3, t(E_s* - 1). Gate: E_s* >= 5 and >= 100 switchers in the
l = 0 common sample, else only counts are reported.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, crosswalk_cassidy_v3.parquet},
        ../0. dataset/non-gis/SNPK/DATA SNPK *.dta
Output: 5. output/tables/d35_snpk_pelaporan_v4.csv, d35_cakupan_v4.csv; log 2. log/d35_snpk_pelaporan_v4.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d35_snpk_pelaporan_v4.py"
"""
from __future__ import annotations

import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d31_endogenitas_v3 import dcdh_g  # noqa: E402

log = K.get_log("d35_snpk_pelaporan_v4")
assert (K.QR / "PAP_v4.sha256").read_text().split()[0] == K.sha256(K.QR / "PAP_v4.md"), "PAP v4 changed"
T, MINC, TOL = 7, 30, 1e-8
SNPK_PROV = {"11", "12", "18", "31", "32", "35", "36", "52", "53", "61", "62", "71", "72", "73", "81", "82", "91", "94"}

# ── A1 panel ────────────────────────────────────────────────────────────────────────────────────────────────────
L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())
n = len(uids)


def wide(col: str) -> np.ndarray:
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov = U1.prov.to_numpy(int)
pcode = U1.adm1.str.replace("ID", "", regex=False).to_numpy()
unit = U1.unit_id.to_numpy()
Y, D = wide("y_fe"), wide("d_fe").astype(int)
G, ep = U1.G_fe.to_numpy(int), U1.ep_fe.to_numpy(int)
log.info(f"A1 units {n:,}; in SNPK provinces {int(np.isin(pcode, list(SNPK_PROV)).sum()):,}")

# ── SNPK conflict incidents ─────────────────────────────────────────────────────────────────────────────────────
fs = sorted(glob.glob(str(K.P.parent / "0. dataset/non-gis/SNPK/DATA SNPK *.dta")))
S = pd.concat([pd.read_stata(f, convert_categoricals=False,
                             columns=["tanggal_kejadian", "kodebpsprop", "kodebpskec1", "jenis_kek"]) for f in fs],
              ignore_index=True)
S["date"] = pd.to_datetime(S.tanggal_kejadian, format="%d/%m/%Y", errors="coerce")
S["prov"] = pd.to_numeric(S.kodebpsprop, errors="coerce").astype("Int64").astype(str)
kc = pd.to_numeric(S.kodebpskec1, errors="coerce")
S["kec"] = kc.where(kc > 0).astype("Int64").astype(str).where(kc > 0)
pmin = S.groupby("prov").date.min()
pmax = S.groupby("prov").date.max()
log.info(f"SNPK incidents {len(S):,}; date parsed {S.date.notna().mean():.4f}; conflict (jenis_kek 1) "
         f"{int((S.jenis_kek == 1).sum()):,}; of which kecamatan code non-zero {(S[S.jenis_kek == 1].kec.notna()).mean():.4f}")
SC = S[(S.jenis_kek == 1) & S.kec.notna() & S.date.notna()]

# ── unit kecamatan codes per wave ────────────────────────────────────────────────────────────────────────────────
CW = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "unit_id"])
CW = CW[CW.unit_id.isin(set(unit))]
CW["kec"] = CW.code.astype(str).str[:7]
upos = pd.Series(np.arange(n), index=unit)
Sx = np.full((n, T), np.nan)
cov = []
for w, wv in enumerate(K.WAVES):
    lo, hi = K.WIN_START[wv], K.ENUM_START[wv]
    okp = {p for p in SNPK_PROV if p in pmin.index and pmin[p] <= lo and pmax[p] >= hi}   # covered throughout
    ev = set(SC[(SC.date >= lo) & (SC.date < hi)].kec)
    c = CW[CW.wave == wv].drop_duplicates(["unit_id", "kec"])
    c = c[np.isin(pcode[upos[c.unit_id].to_numpy()], list(okp))]
    hit = c.assign(h=c.kec.isin(ev)).groupby("unit_id").h.max()
    Sx[upos[hit.index].to_numpy(), w] = hit.to_numpy(float)
    cov.append(dict(gelombang=wv, jendela=f"{lo.date()}..{hi.date()}", provinsi_tercakup=len(okp),
                    satuan_dengan_S=int(len(hit)), pangsa_S1=float(hit.mean()) if len(hit) else np.nan,
                    kecamatan_berkejadian=len(ev)))
COV = pd.DataFrame(cov)
COV.to_csv(K.TAB / "d35_cakupan_v4.csv", index=False)
log.info("SNPK coverage of PODES recall windows (A1 units):\n" + COV.to_string(index=False))

both = np.isfinite(Y) & np.isfinite(Sx)
Ys, Ss = np.where(both, Y, np.nan), np.where(both, Sx, np.nan)
Gap = Ys - Ss


def contrib(Yv: np.ndarray) -> np.ndarray:
    """switchers with Y observed at F and F-1 (l = 0 sample)"""
    return np.array([g > 1 and np.isfinite(Yv[i, g - 1]) and np.isfinite(Yv[i, g - 2]) for i, g in enumerate(G)])


ok0 = contrib(Ys)
nsw = int(ok0.sum())
epc = pd.Series(ep[ok0]).value_counts()
Es = max(int((epc >= 20).sum()), 2)
eplist = sorted(int(e) for e in epc.index)
log.info(f"common sample: unit-waves {int(both.sum()):,}; l = 0 switchers {nsw}; defining earthquakes {len(eplist)}; "
         f"E_s* (>= 20 switchers) {Es}; switchers by earthquake: {epc.to_dict()}; cohorts: "
         f"{pd.Series(G[ok0]).map(lambda g: K.WAVES[g - 1]).value_counts().sort_index().to_dict()}")
gate = (Es >= 5) and (nsw >= 100)
log.info(f"gate (E_s* >= 5 and switchers >= 100): {'PASS' if gate else 'FAIL - counts only'}")
rows = []
if gate:
    tq = stats.t.ppf(0.975, Es - 1)
    for nm, Yv in (("PODES (Y)", Ys), ("SNPK (S)", Ss), ("selisih Y - S", Gap)):
        for minc in (0, MINC):
            full = dcdh_g(Yv, D, prov, minc=minc, L_=2, P_=1)
            reps = []
            for e in eplist:
                Yk = Yv.copy()
                Yk[ep == e] = np.nan
                reps.append(dcdh_g(Yk, D, prov, minc=minc, L_=2, P_=1))
            R = pd.DataFrame(reps)
            for k, h in (("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")):
                b = full[k]
                v = R[k].to_numpy(float)
                v = v[np.isfinite(v)]
                c = v[np.abs(v - b) > TOL]
                E = len(c)
                se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
                rows.append(dict(luaran=nm, aturan_overlap=minc, horizon=h, b=100 * b, se=100 * se,
                                 lo=100 * (b - tq * se), hi=100 * (b + tq * se),
                                 p=float(2 * stats.t.sf(abs(b / se), Es - 1)) if se and se > 0 else np.nan,
                                 N_berpindah=int(full[f"N_{k}"]), dasar_T=100 * full[f"Ybase_{k}"],
                                 sel_dibuang=full["n_sel_dibuang"], E=E, E_star=Es,
                                 tanda_stabil=bool(E > 0 and np.all(np.sign(c) == np.sign(b)))))
else:
    rows.append(dict(luaran="gerbang gagal", N_berpindah=nsw, E_star=Es))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d35_snpk_pelaporan_v4.csv", index=False)
log.info("PODES vs SNPK on the A1 common sample (pp; CV3 leave-one-earthquake-out):\n" + R.round(3).to_string(index=False))
log.info("# done")
