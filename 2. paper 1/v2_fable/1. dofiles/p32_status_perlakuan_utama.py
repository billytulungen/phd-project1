"""
p32_status_perlakuan_utama.py  (v2_fable; deviation D69, logged before this code; descriptive, no estimation)
-----------------------------
Treatment status in the main design (D22/A1: KRB 3-4, MMI >= VI, first exposure FE of d10, DKI out).
Rules of d10 (PAP v4): cohort = first wave seeing the first >= VI shaking AFTER the 2005 enumeration; units shaken
>= VI from Apr 2001 to enum2005 + 61 days dropped (pre-panel); units whose first in-panel shaking is ambiguous or
straddles a recall window dropped; units censored from the wave that sees the next >= VI shaking.
Reports per wave: dropped (pre-panel / ambiguous), never, not yet, treated (uncensored), censored; units shaken
>= VI before Apr 2001 that stay as untreated; effective units in the D22 contrasts (switchers and comparators with
y_fe observed); outcome means by cohort.
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d01_guncangan_v3.parquet,
        c11_episode_CAS26.parquet, d24_kovariat2005_v3.dta}
Output: 5. output/tables/p32_status_utama.csv, p32_rerata_kohort_utama.csv; 2. log/p32_status_perlakuan_utama.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p32_status_perlakuan_utama")
W = list(K.WAVES)
L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta",
                  columns=["uid", "unit_id", "wave", "t", "y", "y_fe", "d_fe", "G_fe", "drop_fe", "prov"])
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
U = L[L.t == 1].set_index("unit_id")
log.info(f"A1 units {len(U):,}; switchers (G_fe > 0) {int((U.G_fe > 0).sum()):,}; drop_fe {int(U.drop_fe.sum()):,}")

# pre-panel and pre-2001 shaking from the shock file (same windows as d10)
SH = pd.read_parquet(K.CLEAN / "d01_guncangan_v3.parquet")
EPI = pd.read_parquet(K.CLEAN / "c11_episode_CAS26.parquet", columns=["ep", "start", "end"])
SH = SH.merge(EPI, on="ep", how="left").query("mmi >= 6")
SH = SH[SH.unit_id.isin(U.index)]
pre_lo, pre_hi = pd.Timestamp("2001-04-01"), K.ENUM_START[2005] + pd.Timedelta(days=61)
prepanel = set(SH[(SH.end >= pre_lo) & (SH.start <= pre_hi)].unit_id)
early = set(SH[SH.end < pre_lo].unit_id)
U["prepanel"] = U.index.isin(prepanel)
U["early"] = U.index.isin(early)
U["ambig"] = U.drop_fe.astype(bool) & ~U.prepanel
assert (U.drop_fe.astype(bool) == (U.prepanel | U.ambig)).all()
log.info(f"dropped pre-panel (>= VI Apr 2001 - enum2005+61d): {int(U.prepanel.sum()):,}; dropped for an ambiguous or "
         f"straddling first in-panel shaking: {int(U.ambig.sum()):,}")
ke = U[~U.drop_fe.astype(bool)]
log.info(f"kept units shaken >= VI 1990 - Mar 2001 (and not Apr 2001-2005): {int(ke.early.sum()):,} "
         f"(never {int((ke.early & (ke.G_fe == 0)).sum()):,}, later switchers {int((ke.early & (ke.G_fe > 0)).sum()):,})")
ey = SH[SH.end < pre_lo].groupby(SH.date.dt.year).unit_id.nunique()
log.info("units with >= VI shaking before Apr 2001, by year:\n" + ey.to_string())

# per-wave status among kept units (G_fe on the 1..7 index; y_fe missing after censoring)
Yfe = L.pivot(index="unit_id", columns="t", values="y_fe").reindex(U.index)
rows = []
for t, w in enumerate(W, start=1):
    g = U.G_fe
    keep = ~U.drop_fe.astype(bool)
    obs = Yfe[t].notna()
    rec = dict(gelombang=w, dibuang_prapanel=int(U.prepanel.sum()), dibuang_ambigu=int(U.ambig.sum()),
               never=int((keep & (g == 0)).sum()), not_yet=int((keep & (g > t)).sum()),
               treated_teramati=int((keep & (g > 0) & (g <= t) & obs).sum()),
               treated_disensor=int((keep & (g > 0) & (g <= t) & ~obs).sum()),
               baru_treated=int((keep & (g == t)).sum()),
               never_disensor=int((keep & (g == 0) & ~obs).sum()),
               early_dalam_never=int((keep & (g == 0) & U.early).sum()),
               early_dalam_not_yet=int((keep & (g > t) & U.early).sum()))
    rows.append(rec)
S = pd.DataFrame(rows)
S.to_csv(K.TAB / "p32_status_utama.csv", index=False)
with pd.option_context("display.width", 220):
    log.info("status by wave (kept units unless stated):\n" + S.to_string(index=False))

# effective units: switchers and comparators with y_fe observed in the waves of at least one D22 contrast
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid")
covok = X.notna().all(1)
uid_of = U.uid
xok = covok.reindex(uid_of.to_numpy()).fillna(False).to_numpy()
Ya = Yfe.to_numpy()
G = U.G_fe.to_numpy()
used = np.zeros(len(U), bool)
for f in np.unique(G[G > 0]):
    a = f - 1                                   # F-1 column index (0-based) = t (1-based) f-1 ... cohort index on 1..7
    for b in (f - 1, f, f - 3):                 # l = 0 (F), l = 1 (F+1), placebo (F-2), 0-based columns
        cols = sorted({a - 1, b})
        if min(cols) < 0 or max(cols) >= len(W):
            continue
        ok = np.isfinite(Ya[:, cols]).all(1) & xok
        lim = max(cols)
        sw = (G == f) & ok
        cp = ((G == 0) | (G - 1 > lim)) & ok
        used |= sw | cp
log.info(f"units with complete 2005 covariates (A1 minus missing): {int(xok.sum()):,}; of these dropped (drop_fe): "
         f"{int((xok & U.drop_fe.astype(bool).to_numpy()).sum()):,}; units entering at least one D22 contrast "
         f"(before the province x F-2 cell and overlap rules): {int(used.sum()):,}")

# outcome means by cohort (uncensored y_fe), wave
lab = {0: "never", 2: "2008", 3: "2011", 4: "2014", 5: "2018", 6: "2021", 7: "2024"}
Lk = L[~L.drop_fe.astype(bool)].copy()
Lk["kohort"] = Lk.G_fe.map(lab)
M = Lk.pivot_table(index="kohort", columns="wave", values="y_fe", aggfunc="mean") * 100
M = M.join(Lk[Lk.t == 1].kohort.value_counts().rename("n_satuan"))
Lp = L[L.unit_id.isin(prepanel)]
M.loc["dibuang pra-panel"] = list(Lp.pivot_table(columns="wave", values="y", aggfunc="mean").iloc[0] * 100) + [len(prepanel)]
M.to_csv(K.TAB / "p32_rerata_kohort_utama.csv")
with pd.option_context("display.width", 220):
    log.info("mean outcome (pp; y_fe, censored after the next shaking) by cohort x wave:\n" + M.round(2).to_string())
log.info("# done")
