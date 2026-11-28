"""
d45_angka_naskah_v4.py  (v2_fable; D29, logged in log_deviasi_v3.md before this code)
----------------------
Logs descriptive numbers printed in the WD manuscript that had no log line (number audit, 15 Nov 2026), plus the
arithmetic the referee simulation asked for. No estimation of effects; outcome used only for descriptive rates.
  (a) months from the defining shock to the opening of the recall window of wave F and of wave F+1 (switchers, KRB)
  (b) share of multi-village units by wave; (c) Jakarta and other-province mass-fight reporting by wave
  (d) earthquake concentration of switching units (count, >= 20, inverse Herfindahl, West Sumatra 2009)
  (e) repeated shaking (non-absorbing VI definition) and transience of the outcome (KRB)
  (f) districts that used the 2011 nagari form (BPS file codes)
  (g) main estimator: cohort composition per horizon, counterfactual level, bounds relative to it (d43),
      and the RI intervals under t_6 instead of t_16 (d39, overlap 30)
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d45_angka_naskah_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

sys.path.insert(0, str(K.P / "1. dofiles" / "indonesia" / "02_podes"))
log = K.get_log("d45_angka_naskah_v4")

L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
LK = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])

# (a) recall-window timing
D = LK.pivot(index="uid", columns="t", values="d_fe")
sw = D.index[(D[1] == 0) & (D.max(axis=1) > 0)]
S = LK[LK.uid.isin(sw)].groupby("uid").agg(G=("G_fe", "max"), h=("h_fe", "max"))
S["F"] = S.G.astype(int) - 1                                          # 0-based wave index of the first wave after
WS = K.WIN_START.to_numpy()
gap = np.array([(WS[f + 1] - WS[f]) / np.timedelta64(1, "D") / (365.25 / 12) if f + 1 < len(WS) else np.nan
                for f in S.F])
S["h1"] = S.h + gap
log.info(f"(a) switchers {len(S)}; months shock -> window of wave F: min {S.h.min():.2f}, median {S.h.median():.2f}, "
         f"max {S.h.max():.2f}")
s1 = S.h1.dropna()
log.info(f"(a) months shock -> window of wave F+1 (switchers with F+1 <= 2024, n {len(s1)}): min {s1.min():.1f} "
         f"({s1.min() / 12:.2f} y), median {s1.median():.1f} ({s1.median() / 12:.2f} y), max {s1.max():.1f} "
         f"({s1.max() / 12:.2f} y)")

# (b), (c) unit panel (all units)
P = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet")
mv = P.groupby("wave").n_vil.apply(lambda s: (s > 1).mean())
log.info("(b) share of units with more than one village: " + ", ".join(f"{w} {100 * v:.2f}" for w, v in mv.items()))
adm = pd.read_parquet(K.CLEAN / "c11_units_titik_CAS26.parquet").set_index("unit_id").adm1   # includes Jakarta
P["adm1"] = P.unit_id.map(adm)
jk = P[P.adm1 == "ID31"]
log.info(f"(c) Jakarta units {jk.unit_id.nunique()}; reporting by wave: "
         + ", ".join(f"{w} {100 * v:.2f}" for w, v in jk.groupby("wave").conf_any.mean().items()))
oth = P[P.adm1.notna() & (P.adm1 != "ID31")].groupby("wave").conf_any.mean()
log.info("(c) other provinces, reporting by wave: " + ", ".join(f"{w} {100 * v:.2f}" for w, v in oth.items()))

# (d) concentration
ep = LK[LK.uid.isin(sw)].groupby("uid").ep_fe.max()
c = ep.value_counts()
s = c / c.sum()
log.info(f"(d) switchers {len(ep)} from {len(c)} earthquakes; >= 20 units {int((c >= 20).sum())}; inverse Herfindahl "
         f"{1 / (s ** 2).sum():.2f}; largest episode {c.index[0]} with {c.iloc[0]} ({100 * s.iloc[0]:.1f} percent)")

# (e) repeated shaking and transience
na = LK.groupby("uid").d_na.sum()
log.info(f"(e) KRB units shaken >= VI in some interval (non-absorbing): {int((na > 0).sum())}; in more than one: "
         f"{int((na > 1).sum())}; unit-waves {int(na.sum())}")
Y = LK.pivot(index="uid", columns="t", values="y").to_numpy(float)
a, b = Y[:, :-1].ravel(), Y[:, 1:].ravel()
ok = np.isin(a, [0, 1]) & np.isin(b, [0, 1])
a, b = a[ok], b[ok]
log.info(f"(e) consecutive-wave pairs {ok.sum():,}: P(y=1) {100 * b.mean():.2f}; P(next=1 | y=1) "
         f"{100 * b[a == 1].mean():.2f}; P(next=1 | y=0) {100 * b[a == 0].mean():.2f}")

# (f) nagari districts
import podes2011_nagari as n11  # noqa: E402
kab = pd.Index(n11.nagari().index.astype(str).str[:4]).unique()
log.info(f"(f) districts with the 2011 nagari form: {len(kab)} ({kab.min()}-{kab.max()})")

# (g) main estimator composition and arithmetic
T = pd.read_csv(K.TAB / "d43_tren_paralel_v4.csv").set_index(["kolom", "horizon"])
for h in ("k=-3", "k=-2", "l=0", "l=1"):
    r = T.loc[("R2", h)]
    log.info(f"(g) R2 {h}: N {r.N}, cohorts {r.kohort}")
r = T.loc[("R2", "l=0")]
obs = r.dasar + r.ubah_berpindah
cf = obs - r.tau_rc
log.info(f"(g) R2 l=0: pre-wave level {r.dasar:.2f}; observed level at F {obs:.2f}; counterfactual {cf:.2f}; "
         f"upper bound {r.hi:.2f} = {100 * r.hi / cf:.0f}% of counterfactual, {100 * r.hi / r.dasar:.0f}% of pre-wave")
E40 = pd.read_csv(K.TAB / "d40_nol_kausal_v4.csv")
log.info("(g) d40 columns: " + ", ".join(E40.columns))
D39 = pd.read_csv(K.TAB / "d39_tangga_v4.csv")
D39 = D39[(D39.aturan_overlap == 30) & (D39.anak_tangga == "R2")].set_index("horizon")
t16, t6 = stats.t.ppf(0.975, 16), stats.t.ppf(0.975, 6)
for h in ("k=-2", "l=0", "l=1", "ATT"):
    x = D39.loc[h]
    sd = (x.hi - x.lo) / (2 * t16)
    log.info(f"(g) R2 {h}: {x.tau_rc:.2f} [{x.lo:.2f}; {x.hi:.2f}] with t16; with t6 "
             f"[{x.tau_rc - t6 * sd:.2f}; {x.tau_rc + t6 * sd:.2f}]")

# (h) why redraws produce more switching units than observed (D29 addendum, 15 Nov night)
E = pd.read_parquet(K.CLEAN / "c11_satuan_episode_CAS26.parquet")
krb_units = set(LK.unit_id)
v = E[(E.mmi >= 6) & E.unit_id.isin(krb_units)]
fp = v.groupby("ep").agg(n=("unit_id", "size"), start=("start", "first"))
pre = fp.start < pd.Timestamp("2005-04-01")
log.info(f"(h) episodes with a hazard-zone footprint at >= VI: {len(fp)}; before Apr 2005 {int(pre.sum())}; "
         f"footprint unit-episodes before {int(fp.n[pre].sum())}, after {int(fp.n[~pre].sum())} "
         f"(share before {fp.n[pre].sum() / fp.n.sum():.3f}); largest before: "
         + ", ".join(f"ep {e} {int(r.n)} units {str(r.start)[:10]}" for e, r in fp[pre].nlargest(2, "n").iterrows()))
# (i) equivalence bound for l=0 under t6 instead of t16 (one-sided 5 percent)
x = D39.loc["l=0"]
sd = (x.hi - x.lo) / (2 * t16)
for df in (16, 6):
    eps = abs(x.tau_rc) + stats.t.ppf(0.95, df) * sd
    log.info(f"(i) l=0 equivalence bound with t{df}: {eps:.2f} ({100 * eps / x.dasar:.0f}% of pre-wave baseline)")
log.info("# done")
