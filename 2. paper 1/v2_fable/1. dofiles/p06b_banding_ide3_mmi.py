"""
p06b_banding_ide3_mmi.py  (v2_fable; deviation D46)
---------------------------------------------------
Side-by-side comparison of the two shaking measures run through the identical D45 chain:
ide 3 (M/d^2 with time discount; event = new component >= p90) and MMI (ShakeMap stock; event = new MMI >= VI).
No estimation here: reads p05 outputs (ide3: p05_B*.dta, mmi: p05_mmi_B*.dta), p07 HonestDiD CSVs and
p04b_banding_paparan.parquet (both measures per unit-wave, for the descriptive comparison).
Output: 5. output/tables/p06b_att_banding.csv, p06b_es_banding.csv, p06b_deskriptif.csv;
        5. output/figures/p06b_es_banding_{B05,B08,B11}.pdf/.png; log 2. log/p06b_banding_ide3_mmi.log
"""
import logging
import re
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
TAB, FIG, CLEAN = V2 / "5. output/tables", V2 / "5. output/figures", V2 / "4. cleandata"
SETS = {"B05": "Baseline 2005", "B08": "Baseline 2008", "B11": "Baseline 2011"}
TR = {"ide3": ("Ide 3 (M/d², diskonto)", "#3b4a6b"), "ide3v2": ("Ide 3 v2 (intensitas prediksi)", "#2f7f6f"),
      "mmi": ("MMI ≥ VI (ShakeMap)", "#c07a3e")}
ES_EST = ["TWFE ES", "Sun-Abraham", "CS notyet", "dCdH", "BJS", "Stacked WFH"]

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p06b_banding_ide3_mmi.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p06b")
pd.set_option("display.width", 220)


def waktu(est: str, k: str) -> float:
    """Coefficient name -> event time (same mapping as p06)."""
    if est == "dCdH":
        m = re.match(r"^Effect_(\d)$", k)
        if m:
            return int(m.group(1)) - 1
        m = re.match(r"^Placebo_(\d)$", k)
        return -(int(m.group(1)) + 1) if m else np.nan
    for p, s in [(r"^F(\d)$", -1), (r"^L(\d)$", 1), (r"^Tm(\d)$", -1), (r"^Tp(\d)$", 1), (r"^Rm(\d)$", -1),
                 (r"^R(\d)$", 1), (r"^tau(\d)$", 1), (r"^pre(\d)$", -1), (r"^l(\d)$", 1)]:
        m = re.match(p, k)
        if m:
            return s * int(m.group(1))
    return np.nan


R = []
for tr in TR:
    for s in SETS:
        f = TAB / "p05" / (f"p05_{s}.dta" if tr == "ide3" else f"p05_{tr}_{s}.dta")
        d = pd.read_stata(f)
        d["tr"], d["set"] = tr, s
        R.append(d)
R = pd.concat(R, ignore_index=True)
assert not R.koef.str.startswith("GAGAL").any(), "a failed estimator run"
R["p"] = 2 * stats.norm.sf((R.b / R.se).abs())

# ── aggregate ATT side by side ─────────────────────────────────────────────────────────────────────────────
pick = [("TWFE kontinu", "statis", "TWFE kontinu (per 1 SD)"), ("TWFE statis", "statis", "TWFE biner"),
        ("CS notyet", "ATT", "CS not yet"), ("dCdH", "Av_tot_eff", "dCdH"), ("ETWFE Wooldridge", "statis", "ETWFE"),
        ("Stacked WFH", "statis", "Stacked")]
rows = []
for s in SETS:
    for sp in ("N", "P"):
        for e, k, nm in pick:
            r = {"set": s, "spek": sp, "estimator": nm}
            for tr in TR:
                x = R[(R.tr == tr) & (R.set == s) & (R.spek == sp) & (R.est == e) & (R.koef == k)]
                if len(x):
                    x = x.iloc[0]
                    r[f"{tr}_b"], r[f"{tr}_se"], r[f"{tr}_p"] = x.b, x.se, x.p
            if len(r) > 3:
                rows.append(r)
A = pd.DataFrame(rows)
A.to_csv(TAB / "p06b_att_banding.csv", index=False)
log.info("ATT side by side (pp):\n" + A.round(3).to_string(index=False))

# ── event-study coefficients ───────────────────────────────────────────────────────────────────────────────
R["k"] = [waktu(e, c) for e, c in zip(R.est, R.koef)]
ES = R[R.est.isin(ES_EST) & R.k.notna()].copy()
ref = [dict(tr=tr, set=s, est=e, spek=sp, koef="ref", b=0.0, se=0.0, k=-1.0)
       for (tr, s, e, sp), g in ES.groupby(["tr", "set", "est", "spek"]) if e != "BJS" and -1 not in set(g.k)]
ES = pd.concat([ES, pd.DataFrame(ref)], ignore_index=True)
ES[["tr", "set", "spek", "est", "koef", "k", "b", "se"]].to_csv(TAB / "p06b_es_banding.csv", index=False)
for s in SETS:
    log.info(f"{s}, unit + wave FE, event time -3..3:\n" + ES[(ES.set == s) & (ES.spek == "N") & ES.k.between(-3, 3)]
             .pivot_table(index=["est", "tr"], columns="k", values="b").round(2).to_string())

# joint pre-trend (kab-cluster) of leads k <= -2, per estimator with s.e., as a share of failing (p < .05) leads
pre = ES[(ES.k <= -2) & (ES.se > 0)].copy()
pre["p"] = 2 * stats.norm.sf((pre.b / pre.se).abs())
log.info("leads k <= -2 with p < 0.05 (count / total) by treatment and set, unit + wave FE:\n" + pre[pre.spek == "N"]
         .groupby(["tr", "set"]).p.agg(lambda v: f"{int((v < .05).sum())}/{len(v)}").to_string())

# HonestDiD B11
for tr, f in (("ide3", "p07_honestdid_b11.csv"), ("ide3v2", "p07_honestdid_b11_ide3v2.csv"),
              ("mmi", "p07_honestdid_b11_mmi.csv")):
    h = pd.read_csv(TAB / f)
    h = h[h.mbar.isin([0, 0.5, 1])]
    log.info(f"HonestDiD B11 {tr}:\n" + h.round(2).to_string(index=False))

# frequency regressions (ide3v2)
F = R[R.est.isin(["TWFE frekuensi", "TWFE stok+frekuensi"])]
log.info("frequency (ide3v2), pp per 1 SD:\n" + F[["set", "spek", "est", "koef", "b", "se", "p"]].round(3).to_string(index=False))

# ── descriptive comparison of the two measures ──────────────────────────────────────────────────────────────
C = pd.read_parquet(CLEAN / "p04b_banding_paparan.parquet")
u = C.drop_duplicates("uid")
ct = pd.crosstab(u.G_wave_ide3 > 0, u.G_wave_mmi > 0, rownames=["ide3 pernah"], colnames=["mmi pernah"])
log.info("units ever treated (2005-2024), ide3 x mmi:\n" + ct.to_string())
same = (u.G_wave_ide3 == u.G_wave_mmi) & (u.G_wave_ide3 > 0)
log.info(f"both treated in the same first wave: {int(same.sum()):,}; ide3 only: "
         f"{int(((u.G_wave_ide3 > 0) & (u.G_wave_mmi == 0)).sum()):,}; mmi only: "
         f"{int(((u.G_wave_mmi > 0) & (u.G_wave_ide3 == 0)).sum()):,}")
w24 = C[C.wave == 2024]
D = pd.DataFrame({
    "n_vi15 (gempa MMI>=VI dlm 15 th, 2024)": w24.n_vi15.value_counts().sort_index(),
})
log.info("frequency of MMI >= VI quakes in the 15-year window, 2024 wave (units):\n" + D.to_string())
fq = w24.groupby(w24.n_vi15.clip(upper=3)).ide3.median()
log.info("median ide3 index (2024) by number of MMI >= VI quakes in the window (3 = 3+):\n" + fq.round(4).to_string())
rho = C.groupby("wave").apply(lambda d: d.ide3.corr(d.mmi_stok, method="spearman")).round(3)
pd.DataFrame({"spearman_ide3_mmi": rho}).to_csv(TAB / "p06b_deskriptif.csv")

# ── figures: one per baseline, unit + wave FE, panels per estimator, both measures overlaid ─────────────────
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
for s, title in SETS.items():
    fig, axs = plt.subplots(2, 3, figsize=(11, 6), sharey=True)
    for ax, e in zip(axs.ravel(), ES_EST):
        for o, (tr, (lab, col)) in zip((-0.15, 0.0, 0.15), TR.items()):
            h = ES[(ES.tr == tr) & (ES.set == s) & (ES.spek == "N") & (ES.est == e) & ES.k.between(-4, 3)]
            ax.errorbar(h.k + o, h.b, yerr=1.96 * h.se, fmt="o", ms=3.2, lw=0.9, color=col, label=lab)
        ax.axhline(0, color="#777", lw=0.6)
        ax.axvline(-0.5, color="#bbb", lw=0.6, ls="--")
        ax.set_title(e)
        ax.set_xticks(range(-4, 4))
    axs[0, 0].legend(fontsize=7, frameon=False)
    for ax in axs[:, 0]:
        ax.set_ylabel("Konflik (poin persen)")
    for ax in axs[1]:
        ax.set_xlabel("Waktu peristiwa (gelombang PODES)")
    fig.suptitle(f"{title}: ide 3, ide 3 v2, MMI ≥ VI, KRB tinggi, satuan seimbang, unit + gelombang FE", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / f"p06b_es_banding_{s}.pdf")
    fig.savefig(FIG / f"p06b_es_banding_{s}.png", dpi=150)
    plt.close(fig)
log.info("figures written")
