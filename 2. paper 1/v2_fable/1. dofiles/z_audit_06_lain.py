"""
z_audit_06_lain.py  (v2_fable, independent estimator audit, 13 Nov 2026)
-----------------
Tasks 8 and 9: missing data, weighting and other possible bugs.
  (a) number of episodes behind each placebo lead (the RI covariance handed to the Wald test and HonestDiD);
  (b) blank is not zero: item non-response by wave, SILASTIK 2008 villages, partially answered multi-member units,
      share of T/C units lost to the strict rule; places where the pipeline turns a blank into 0 (nan_to_num);
  (c) episodes whose main shock lies close to an enumeration start or inside an enumeration month;
  (d) rows of c02_estimasi whose RI columns are borrowed from tau;
  (e) multi-member units among T and C (mean-of-members matters where).

Input:  z_audit_00_inti; c02_estimasi{suf}.csv; c01_panel_satuan{suf}.parquet (pipeline panel, for st_kel only)
Output: 5. output/tables/z_audit_06_*_{CW}.csv; log 2. log/z_audit_06_lain_{CW}.log
"""
from __future__ import annotations

import itertools
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import z_audit_00_inti as Z  # noqa: E402

WHICH = sys.argv[1] if len(sys.argv) > 1 else "CAS26"
suf = Z.SRC[WHICH]["suf"]
log = Z.get_log(f"z_audit_06_lain_{WHICH}")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 300)

D = Z.Desain(WHICH, log)
U = D.utama()
eps = U[U.utama].ep.tolist()
ja = {ep: int(D.E.j_act[ep]) for ep in eps}
cells = D.sel_plasebo(eps)
W = D.waves

# (a) episodes behind each lead, actual vs placebo assignments
el = {ep: cells[(cells.ep == ep) & ~cells.aktual & cells.layak].j.tolist() for ep in eps}
has = {ep: {j: [not np.isnan(D.lead(ep, j, k)["lead"]) for k in (-4, -3, -2)] + [j >= 1] for j in el[ep] + [ja[ep]]} for ep in eps}
act_n = np.sum([has[ep][ja[ep]] for ep in eps], axis=0)
cnt = np.array([np.sum([has[ep][j] for ep, j in zip(eps, c)], axis=0) for c in itertools.product(*[el[ep] for ep in eps])])
tab = pd.DataFrame({"koef": ["lead_m4", "lead_m3", "lead_m2", "tau_lead7"], "n_episode_aktual": act_n,
                    "plasebo_rata": cnt.mean(axis=0), "plasebo_min": cnt.min(axis=0), "plasebo_maks": cnt.max(axis=0),
                    "pangsa_penugasan_dgn_n_sama_aktual": (cnt == act_n).mean(axis=0),
                    "pangsa_penugasan_dgn_n<=2": (cnt <= 2).mean(axis=0)})
tab.to_csv(Z.TAB / f"z_audit_06_komposisi_ri_lead_{WHICH}.csv", index=False)
log.info(f"[{WHICH}] (a) number of episodes that enter each coefficient: actual vs the {len(cnt):,} placebo assignments\n" + tab.round(3).to_string(index=False))

# (b) blanks
V = pd.read_parquet(Z.OLD / "podes_desa_gelombang.parquet", columns=["wave", "code", "conf_any"])
V = V[V.wave.isin(W)]
log.info(f"[{WHICH}] (b) village file: rows by wave {V.groupby('wave').size().to_dict()}; conf_any blank by wave "
         f"{V[V.conf_any.isna()].groupby('wave').size().reindex(W, fill_value=0).to_dict()}; values {sorted(V.conf_any.dropna().unique().tolist())}")
p08 = V[(V.wave == 2008) & V.code.str.startswith("9411")]
log.info(f"[{WHICH}] 2008 rows with kabupaten code 9411 (Puncak Jaya) in the village file: {len(p08)}; conf_any non-missing {int(p08.conf_any.notna().sum())}")
M = D.M
norow = M[M.rec & ~M.inV]
log.info(f"[{WHICH}] member records without an outcome row: {norow.groupby(['wave', norow.code.str[:4]]).size().to_dict()}")
if WHICH == "CAS26":
    u = norow[norow.wave == 2008].unit_id.unique()
    log.info(f"[{WHICH}] units holding the SILASTIK-only 2008 records: {len(u)}; their strict 2008 outcome non-missing: "
             f"{int(D.Ystrict.loc[D.Ystrict.index.intersection(u), 2008].notna().sum())} (must be 0)")
rows = []
for ep in eps:
    j = ja[ep]
    d = D.sel(ep, j)
    d = d[d["T"] | d["C"]]
    for grp in ("T", "C"):
        g = d[d[grp]]
        y0, y1 = g.unit_id.map(D.Ystrict[W[j]]), g.unit_id.map(D.Ystrict[W[j + 1]])
        n0, n1 = g.unit_id.map(D.nvil[W[j]]), g.unit_id.map(D.nvil[W[j + 1]])
        frac = ((y0 % 1 != 0) & y0.notna()) | ((y1 % 1 != 0) & y1.notna())
        rows.append(dict(label=Z.MAIN_LABEL[ep], grup=grp, n_bersih=len(g), hilang_pra=int(y0.isna().sum()), hilang_sesudah=int(y1.isna().sum()),
                         n_dipakai=int((y0.notna() & y1.notna()).sum()), multi_anggota=int(((n0 > 1) | (n1 > 1)).sum()),
                         luaran_pecahan=int(frac.sum()), anggota_maks=int(np.nanmax([n0.max(), n1.max()]))))
Bk = pd.DataFrame(rows)
Bk.to_csv(Z.TAB / f"z_audit_06_kosong_{WHICH}.csv", index=False)
log.info(f"[{WHICH}] (b,e) clean T and C units at the actual pair: lost to a missing outcome, multi-member units, fractional outcomes\n" + Bk.to_string(index=False))
# differential missingness T vs C
t, c = Bk[Bk.grup == "T"], Bk[Bk.grup == "C"]
log.info(f"[{WHICH}] share of clean units lost to missing outcome: T {1 - t.n_dipakai.sum() / t.n_bersih.sum():.4f}, C {1 - c.n_dipakai.sum() / c.n_bersih.sum():.4f}")
# pipeline's nan_to_num on st_kel (R2) and on the history flag: how many T/C units are affected
try:
    Pp = pd.read_parquet(Z.NEW / f"c01_panel_satuan{suf}.parquet", columns=["unit_id", "wave", "st_kel", "conf_any"])
    k = []
    for ep in eps:
        j = ja[ep]
        d = D.sel(ep, j); d = d[d["T"] | d["C"]]
        s = d.unit_id.map(Pp[Pp.wave == W[j]].set_index("unit_id").st_kel)
        hist = Pp[(Pp.wave < W[j]) & Pp.unit_id.isin(d.unit_id)].groupby("unit_id").conf_any.agg(n="size", ok="count")
        part = hist[(hist.ok > 0) & (hist.ok < j)] if j > 0 else hist.iloc[0:0]
        k.append(dict(label=Z.MAIN_LABEL[ep], n=len(d), st_kel_kosong_dibaca_bukan_kelurahan=int(s.isna().sum()),
                      riwayat_sebagian_kosong_dibaca_nol=len(part)))
    log.info(f"[{WHICH}] pipeline blanks read as 0 by np.nan_to_num (c02 lines 447 and 213 in c11_estimasi_cas26.py; R2 and HET_riwayat only):\n"
             + pd.DataFrame(k).to_string(index=False))
except Exception as e:      # the pipeline panel is optional for this check
    log.warning(f"pipeline panel not read: {e}")

# (c) main shocks near an enumeration start / inside the enumeration month
J = D.J
c7 = D.UE[D.UE.mmi >= Z.T_MIN].groupby("ep").size()
near = []
for ep, r in D.E.iterrows():
    if c7.get(ep, 0) == 0 or not (J.enum_start.iloc[0] - pd.Timedelta(days=90) < r.main_date < J.enum_start.iloc[-1] + pd.Timedelta(days=90)):
        continue
    for w in J.itertuples():
        dd = (r.main_date - w.enum_start).days
        if -45 <= dd <= 45:
            near.append(dict(ep=ep, main_date=r.main_date.date(), n_T_mentah=int(c7[ep]), gelombang=w.wave, hari_dari_awal_pencacahan=dd))
log.info(f"[{WHICH}] (c) episodes with >= 1 unit at MMI >= 7 whose main shock is within 45 days of an enumeration start:\n"
         + (pd.DataFrame(near).to_string(index=False) if near else "none"))
m = D.E.loc[eps]
log.info(f"[{WHICH}] main episodes: main date, last event, post window start, months from last event to window start:\n" + pd.DataFrame({
    "label": [Z.MAIN_LABEL[e] for e in eps], "main": m.main_date.dt.date.to_numpy(), "akhir": m.end_date.dt.date.to_numpy(), "n_gempa": m.n_events.to_numpy(),
    "awal_jendela_sesudah": [pd.Timestamp(D.win[ja[e] + 1]).date() for e in eps],
    "h_bulan": [round((pd.Timestamp(D.win[ja[e] + 1]) - m.end_date[e]).days / 30.4375, 1) for e in eps],
    "awal_jendela_pra": [pd.Timestamp(D.win[ja[e]]).date() for e in eps]}).to_string(index=False))

# (d) rows whose RI columns equal tau's
ES = pd.read_csv(Z.TAB / f"c02_estimasi{suf}.csv")
t0 = ES[ES.estimand == "tau"].iloc[0]
same = ES[(ES.estimand != "tau") & np.isclose(ES.sd_ri_pp, t0.sd_ri_pp) & np.isclose(ES.rata_plasebo_pp, t0.rata_plasebo_pp)]
log.info(f"[{WHICH}] (d) rows of c02_estimasi{suf}.csv whose RI mean and sd are exactly tau's (reference distribution borrowed from tau):\n"
         + same[["estimand", "estimasi_pp", "n_episode", "p_ri", "ci95_fisher_lo_pp", "ci95_fisher_hi_pp", "sd_ri_pp"]].round(4).to_string(index=False))
nori = ES[ES.p_ri.isna()].estimand.tolist()
log.info(f"[{WHICH}] rows without an RI p-value: {nori}")
log.info("done")
