"""
p06_gambar_es_ide3.py  (v2_fable; deviation D45)
-----------------------------------------------
Tables and event-study figures from p05_estimator_ide3.do (sets B05, B08, B11). No estimation here.
Event time convention: 0 = first wave whose new-shock component crosses the p90 threshold; reference k = -1.
  TWFE ES, Sun-Abraham : F<k> -> -k, L<k> -> k (reference -1)
  CS (long2)           : Tm<k> -> -k, Tp<k> -> k  (pre-periods are long differences against g-1)
  dCdH                 : Effect_j -> j-1, Placebo_j -> -(j+1) (long difference against F-1)
  LP-DiD               : pre<k> -> -k (pre1 = reference 0), tau<k> -> k
  Stacked WFH          : Rm<k> -> -k, R<k> -> k
  BJS                  : tau<k> -> k; pre<k> -> -k (pre-trend coefficients of did_imputation, NOT normalised to -1)
  ETWFE, Gardner       : l<k> -> k (post only; Gardner has no s.e. here, its points equal BJS)
Intervals: estimate +/- 1.96 s.e. (kabupaten clusters, as estimated); with few effective earthquakes these are
too narrow, which the report states.
Output: 5. output/tables/p06_es_ide3.csv, p06_ringkas_ide3.csv; 5. output/figures/p06_es_ide3_{B05,B08,B11}.pdf,
        p06_kontinu_ide3.pdf; log 2. log/p06_gambar_es_ide3.log
"""
import logging
import re
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import os
TRV = os.environ.get("TR", "ide3")                       # D48b: ma / maall = ide 3 v3 (market access + BH)
TAG = "" if TRV == "ide3" else f"{TRV}_"
JUDUL = {"ide3": "ide 3 (M/d²)", "ide3v2": "ide 3 v2", "mmi": "MMI ShakeMap",
         "ma": "ide 3 v3 market access, sampel BH (hanya waktu)", "maall": "ide 3 v3 market access, semua satuan"}[TRV]
V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
TAB, FIG = V2 / "5. output/tables", V2 / "5. output/figures"
SETS = {"B05": "Baseline 2005 (2005–2024)", "B08": "Baseline 2008 (2008–2024)",
        "B11": "Baseline 2011 (2011–2024)"}
KMIN, KMAX = -4, 4
EST = ["TWFE ES", "Sun-Abraham", "CS notyet", "CS never", "dCdH", "BJS", "ETWFE Wooldridge", "Gardner 2S",
       "LP-DiD", "Stacked WFH"]
COL = dict(zip(EST, ["#3b4a6b", "#6a8caf", "#8a6a9e", "#b59ccc", "#2f7f6f", "#c07a3e", "#a3a3a3", "#d9b38c",
                     "#5b9b8f", "#7a5c3e"]))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / f"2. log/p06_gambar_es_{TAG}ide3.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p06")


def waktu(est: str, k: str) -> float:
    """Map a coefficient name to event time; NaN when it is not an event-time coefficient."""
    pats = [(r"^F(\d)$", -1), (r"^L(\d)$", 1), (r"^Tm(\d)$", -1), (r"^Tp(\d)$", 1), (r"^Rm(\d)$", -1),
            (r"^R(\d)$", 1), (r"^tau(\d)$", 1), (r"^pre(\d)$", -1), (r"^l(\d)$", 1)]
    if est == "dCdH":
        m = re.match(r"^Effect_(\d)$", k)
        if m:
            return int(m.group(1)) - 1
        m = re.match(r"^Placebo_(\d)$", k)
        return -(int(m.group(1)) + 1) if m else np.nan
    for p, s in pats:
        m = re.match(p, k)
        if m:
            return s * int(m.group(1))
    return np.nan


R = []
for s in SETS:
    d = pd.read_stata(TAB / "p05" / f"p05_{TAG}{s}.dta")
    d["set"] = s
    R.append(d)
R = pd.concat(R, ignore_index=True)
fail = R[R.koef.str.startswith("GAGAL")]
log.info(f"rows {len(R):,}; failed estimator runs: {len(fail)}" + ("" if fail.empty else "\n" + fail.to_string()))
R["k"] = [waktu(e, c) for e, c in zip(R.est, R.koef)]
ES = R[R.est.isin(EST) & R.k.notna()].copy()
# LP-DiD pre1 is the normalised reference (0, no s.e.); TWFE/SA/Stacked reference -1 is implicit: add it
ref = []
for (s, e, sp), g in ES.groupby(["set", "est", "spek"]):
    if e in ("TWFE ES", "Sun-Abraham", "Stacked WFH", "CS notyet", "CS never", "dCdH") and -1 not in set(g.k):
        ref.append(dict(set=s, est=e, spek=sp, koef="ref", b=0.0, se=0.0, k=-1.0))
ES = pd.concat([ES, pd.DataFrame(ref)], ignore_index=True)
ES.loc[(ES.est == "LP-DiD") & (ES.k == -1), "se"] = 0.0
ES["lo"], ES["hi"] = ES.b - 1.96 * ES.se, ES.b + 1.96 * ES.se
ES = ES.sort_values(["set", "spek", "est", "k"])
ES[["set", "spek", "est", "koef", "k", "b", "se", "lo", "hi", "N"]].to_csv(TAB / f"p06_es_{TAG}ide3.csv", index=False)

# summary (static / aggregate) per set and comparison
pick = [("TWFE kontinu", "statis", "TWFE, indeks kontinu (per 1 SD)"),
        ("TWFE statis", "statis", "TWFE biner statis"),
        ("ETWFE Wooldridge", "statis", "Wooldridge ETWFE"),
        ("Gardner 2S", "statis", "Gardner dua tahap"),
        ("CS notyet", "ATT", "Callaway–Sant'Anna (not yet)"),
        ("CS never", "ATT", "Callaway–Sant'Anna (never)"),
        ("dCdH", "Av_tot_eff", "de Chaisemartin–D'Haultfœuille"),
        ("Stacked WFH", "statis", "Stacked (WFH)")]
rows = []
for s in SETS:
    for sp in ("N", "P"):
        for e, k, nm in pick:
            r = R[(R.set == s) & (R.spek == sp) & (R.est == e) & (R.koef == k)]
            if len(r):
                r = r.iloc[0]
                rows.append(dict(set=s, spek=sp, estimator=nm, b=r.b, se=r.se, lo=r.b - 1.96 * r.se,
                                 hi=r.b + 1.96 * r.se, N=r.N))
S = pd.DataFrame(rows)
S.to_csv(TAB / f"p06_ringkas_{TAG}ide3.csv", index=False)
log.info("summary (pp):\n" + S.round(3).to_string())
W = R[R.est.isin(["TWFE bobot"]) & R.koef.isin(["n_positif", "n_negatif", "jumlah_negatif"])]
log.info("TWFE weights:\n" + W[["set", "spek", "koef", "b"]].round(3).to_string())
Bc = R[(R.est == "Bacon") & R.koef.isin(["Never_v_timing_bobot", "Never_v_timing_beta", "dd_total"])]
log.info("Bacon:\n" + Bc[["set", "koef", "b"]].round(3).to_string())
log.info("event-study coefficients, k in [-3, 2]:\n" + ES[ES.k.between(-3, 2)].pivot_table(
    index=["set", "spek", "est"], columns="k", values="b").round(2).to_string())

# ── figures: one per set, two panels (N, P) ─────────────────────────────────────────────────────────────────
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
for s, title in SETS.items():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, sp, lab in zip(axs, ("N", "P"), ("Unit + gelombang FE", "Unit + provinsi × gelombang FE")):
        g = ES[(ES.set == s) & (ES.spek == sp) & ES.k.between(KMIN, KMAX)]
        ests = [e for e in EST if e in set(g.est)]
        off = np.linspace(-0.36, 0.36, len(ests))
        for o, e in zip(off, ests):
            h = g[g.est == e]
            ax.errorbar(h.k + o, h.b, yerr=[h.b - h.lo, h.hi - h.b], fmt="o", ms=3, lw=0.9, capsize=0,
                        color=COL[e], label=e)
        ax.axhline(0, color="#777", lw=0.6)
        ax.axvline(-0.5, color="#bbb", lw=0.6, ls="--")
        ax.set_title(lab)
        ax.set_xlabel("Waktu peristiwa (gelombang PODES; 0 = gelombang pertama sesudah guncangan)")
        ax.set_xticks(range(KMIN, KMAX + 1))
    axs[0].set_ylabel("Konflik di satuan (poin persen)")
    axs[0].legend(fontsize=6.5, frameon=False, ncol=2, loc="lower left")
    fig.suptitle(f"{title}: {JUDUL}; KRB tinggi, satuan seimbang", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / f"p06_es_{TAG}ide3_{s}.pdf")
    fig.savefig(FIG / f"p06_es_{TAG}ide3_{s}.png", dpi=160)
    plt.close(fig)

# continuous distributed lag
fig, axs = plt.subplots(1, 3, figsize=(11, 3.4), sharey=True)
mp = {"F1": -1, "L0": 0, "L1": 1, "L2": 2}
for ax, (s, title) in zip(axs, SETS.items()):
    for o, sp, c in ((-0.08, "N", "#3b4a6b"), (0.08, "P", "#c07a3e")):
        h = R[(R.set == s) & (R.spek == sp) & (R.est == "TWFE kontinu DL")].copy()
        h["k"] = h.koef.map(mp)
        ax.errorbar(h.k + o, h.b, yerr=1.96 * h.se, fmt="o", ms=3.5, lw=1, color=c,
                    label="Unit + gelombang FE" if sp == "N" else "Unit + provinsi × gelombang FE")
    ax.axhline(0, color="#777", lw=0.6)
    ax.set_xticks([-1, 0, 1, 2])
    ax.set_xticklabels(["lead 1", "0", "lag 1", "lag 2"])
    ax.set_title(title)
axs[0].set_ylabel("Poin persen per 1 SD komponen baru")
axs[0].legend(fontsize=7, frameon=False)
fig.suptitle(f"TWFE distributed lag atas komponen baru (kontinu): {JUDUL}", fontsize=9)
fig.tight_layout()
fig.savefig(FIG / f"p06_kontinu_{TAG}ide3.pdf")
fig.savefig(FIG / f"p06_kontinu_{TAG}ide3.png", dpi=160)
plt.close(fig)
log.info("figures written")
