"""
p30_mmi_biner_krb.py  (v2_fable; deviation D68, logged before this code; display only, no estimation)
--------------------
Binary MMI >= VI design of D46 shown on its own: balanced units, krb_high = 1, quakes since 1 Jan 2000, baselines
2005, 2008, 2011. Event = first wave whose new quakes give the unit a ShakeMap MMI >= 6.0 (absorbing); units treated
at or before the baseline are dropped (drop_bin = 1). Estimates come from p05_estimator_ide3.do (tr = mmi), run
16 Nov 2026 (inputs older than outputs).
Input : 5. output/tables/p05/p05_mmi_B{05,08,11}.dta, 4. cleandata/p04_mmi_krb_B{05,08,11}.dta
Output: 5. output/tables/p30_mmi_biner_att.csv, p30_mmi_biner_es.csv, p30_mmi_biner_kohort.csv;
        5. output/figures/p30_es_mmi_biner_{B05,B08,B11}.pdf/.png, p30_twfe_es_mmi_biner.pdf/.png;
        2. log/p30_mmi_biner_krb.log
"""
import re
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p30_mmi_biner_krb")
SETS = {"B05": 2005, "B08": 2008, "B11": 2011}
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
XLAB = "Gelombang PODES relatif terhadap gempa (0 = gelombang pertama sesudah guncangan MMI ≥ VI)"


def waktu(est: str, k: str) -> float:
    """Coefficient name -> event time (same mapping as p06/p06b)."""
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


R, KO = [], []
for s, base in SETS.items():
    d = pd.read_stata(K.TAB / "p05" / f"p05_mmi_{s}.dta")
    d["set"] = s
    R.append(d)
    P = pd.read_stata(K.CLEAN / f"p04_mmi_krb_{s}.dta", columns=["uid", "t", "wave", "y", "G", "drop_bin"])
    u = P[P.t == 1]
    w = sorted(P.wave.unique())
    for g, n in u[u.drop_bin == 0].G.value_counts().sort_index().items():
        KO.append(dict(set=s, kohort="tidak pernah" if g == 0 else str(w[int(g) - 1]), n_satuan=int(n)))
    KO.append(dict(set=s, kohort="dibuang (terguncang s.d. baseline)", n_satuan=int((u.drop_bin == 1).sum())))
    ybar = P[(P.drop_bin == 0) & (P.t == 1)].y.mean()
    KO.append(dict(set=s, kohort="rerata y baseline (sampel biner)", n_satuan=round(float(ybar), 3)))
R = pd.concat(R, ignore_index=True)
assert not R.koef.str.startswith("GAGAL").any(), "a failed estimator run"
KO = pd.DataFrame(KO)
KO.to_csv(K.TAB / "p30_mmi_biner_kohort.csv", index=False)
log.info("units by cohort (binary sample):\n" + KO.to_string(index=False))

# aggregate effects
PICK = [("TWFE statis", "statis", "TWFE"), ("ETWFE Wooldridge", "statis", "ETWFE (Wooldridge)"),
        ("Gardner 2S", "statis", "Gardner 2 tahap"), ("Stacked WFH", "statis", "Stacked"),
        ("CS notyet", "ATT", "Callaway–Sant'Anna (belum)"), ("CS never", "ATT", "Callaway–Sant'Anna (tidak pernah)"),
        ("dCdH", "Av_tot_eff", "de Chaisemartin–D'Haultfœuille"), ("BJS", "tau0", "BJS (ℓ = 0)"),
        ("Sun-Abraham", "L0", "Sun–Abraham (ℓ = 0)"), ("LP-DiD", "tau0", "LP-DiD (ℓ = 0)")]
rows = []
for s in SETS:
    for sp in ("N", "P"):
        for e, k, nm in PICK:
            x = R[(R.set == s) & (R.spek == sp) & (R.est == e) & (R.koef == k)]
            if len(x):
                x = x.iloc[0]
                rows.append(dict(set=s, spek=sp, estimator=nm, b=x.b, se=x.se, lo=x.b - 1.96 * x.se,
                                 hi=x.b + 1.96 * x.se, p=2 * stats.norm.sf(abs(x.b / x.se))))
A = pd.DataFrame(rows)
A.to_csv(K.TAB / "p30_mmi_biner_att.csv", index=False)
with pd.option_context("display.width", 200):
    log.info("aggregate effects (pp):\n" + A.round(3).to_string(index=False))
W = R[R.est == "TWFE bobot"].pivot_table(index=["set", "spek"], columns="koef", values="b")
log.info("TWFE weights (twowayfeweights):\n" + W.round(3).to_string())

# event study
ES_EST = ["TWFE ES", "Sun-Abraham", "CS notyet", "CS never", "dCdH", "BJS", "LP-DiD", "Stacked WFH"]
NAMA = {"TWFE ES": "TWFE event study", "Sun-Abraham": "Sun–Abraham", "CS notyet": "Callaway–Sant'Anna (belum)",
        "CS never": "Callaway–Sant'Anna (tidak pernah)", "dCdH": "de Chaisemartin–D'Haultfœuille", "BJS": "BJS",
        "LP-DiD": "LP-DiD", "Stacked WFH": "Stacked"}
R["k"] = [waktu(e, c) for e, c in zip(R.est, R.koef)]
ES = R[R.est.isin(ES_EST) & R.k.notna()].copy()
ref = [dict(set=s, est=e, spek=sp, koef="ref", b=0.0, se=0.0, k=-1.0)
       for (s, e, sp), g in ES.groupby(["set", "est", "spek"]) if e != "BJS" and -1 not in set(g.k)]
ES = pd.concat([ES, pd.DataFrame(ref)], ignore_index=True)
ES["lo"], ES["hi"] = ES.b - 1.96 * ES.se, ES.b + 1.96 * ES.se
ES[["set", "spek", "est", "koef", "k", "b", "se", "lo", "hi"]].sort_values(["set", "spek", "est", "k"]).to_csv(
    K.TAB / "p30_mmi_biner_es.csv", index=False)
for s in SETS:
    log.info(f"{s}, unit + wave FE, event time:\n" + ES[(ES.set == s) & (ES.spek == "N")]
             .pivot_table(index="est", columns="k", values="b").round(2).to_string())

plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
COL = {"N": "#1B3A5C", "P": "#8c6d31"}
FE = {"N": "Efek tetap desa + gelombang", "P": "Efek tetap desa + provinsi × gelombang"}
for s, base in SETS.items():
    fig, axs = plt.subplots(2, 4, figsize=(13, 6.2), sharey=True)
    for ax, e in zip(axs.ravel(), ES_EST):
        for o, sp in zip((-0.1, 0.1), ("N", "P")):
            h = ES[(ES.set == s) & (ES.spek == sp) & (ES.est == e) & ES.k.between(-5, 4)].sort_values("k")
            if len(h):
                ax.errorbar(h.k + o, h.b, yerr=1.96 * h.se, fmt="o-" if e == "TWFE ES" else "o", ms=3.2, lw=0.9,
                            color=COL[sp], label=FE[sp], capsize=2)
        ax.axhline(0, color="#777", lw=0.6)
        ax.axvline(-0.5, color="#bbb", lw=0.6, ls="--")
        ax.set_title(NAMA[e], fontweight="bold" if e == "TWFE ES" else "normal")
        ks = sorted(ES[(ES.set == s) & ES.k.between(-5, 4)].k.unique())
        ax.set_xticks([int(k) for k in ks])
    axs[0, 0].legend(fontsize=7, frameon=False, loc="lower left")
    for ax in axs[:, 0]:
        ax.set_ylabel("Perkelahian massal (poin persen)")
    fig.supxlabel(XLAB, fontsize=8)
    fig.suptitle(f"Baseline {base}: MMI ≥ VI biner, KRB tinggi, panel seimbang, gempa sejak 2000 "
                 f"(interval 95%, klaster kabupaten; −1 = acuan)", fontsize=9)
    fig.tight_layout()
    fig.savefig(K.FIG / f"p30_es_mmi_biner_{s}.pdf")
    fig.savefig(K.FIG / f"p30_es_mmi_biner_{s}.png", dpi=150)
    plt.close(fig)

# TWFE event study, three baselines side by side
fig, axs = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
for ax, (s, base) in zip(axs, SETS.items()):
    for o, sp in zip((-0.08, 0.08), ("N", "P")):
        h = ES[(ES.set == s) & (ES.spek == sp) & (ES.est == "TWFE ES")].sort_values("k")
        ax.errorbar(h.k + o, h.b, yerr=1.96 * h.se, fmt="o-", ms=3.5, lw=0.9, color=COL[sp], label=FE[sp], capsize=2)
    ax.axhline(0, color="#777", lw=0.6)
    ax.axvline(-0.5, color="#bbb", lw=0.6, ls="--")
    ax.set_xticks([int(k) for k in sorted(ES[(ES.set == s) & (ES.est == "TWFE ES")].k.unique())])
    ax.set_title(f"Baseline {base}")
axs[0].set_ylabel("Perkelahian massal (poin persen)")
axs[0].legend(fontsize=7, frameon=False, loc="lower left")
fig.supxlabel(XLAB, fontsize=8)
fig.tight_layout()
fig.savefig(K.FIG / "p30_twfe_es_mmi_biner.pdf")
fig.savefig(K.FIG / "p30_twfe_es_mmi_biner.png", dpi=150)
log.info("figures written")
log.info("# done")
