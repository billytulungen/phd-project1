"""
p10b_gambar_dcdh_dosis.py  (v2_fable; deviation D49)
---------------------------------------------------
Event-study figure of the dCdH continuous-dose estimates (did_multiplegt_dyn, continuous(1)) read from the p10
Stata logs: blocks in run order = non-normalized ("dasar"), normalized ("norm", per 1 SD of cumulative dose),
with the Borusyak-Hull expected dose as control ("kontrol"), and the bootstrap run ("boot") when finished.
Event time: Effect_l -> l-1 (0 = first wave whose dose rose); Placebo_l -> -(l+1); reference -1 = 0.
Output: 5. output/tables/p10b_dcdh_es.csv, 5. output/figures/p10b_dcdh_dosis.pdf/.png
"""
import re
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import os
V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
TAG = os.environ.get("TAG", "")                          # "" = v3 dose (p09), "v4_" = v4 ground-motion dose (p12)
NUM = r"(-?\d*\.\d+(?:e-?\d+)?|-?\d+)"
pat = re.compile(rf"^\s*(Effect_\d|Placebo_\d)\s*\|\s*{NUM}\s+{NUM}\s+{NUM}\s+{NUM}\s+(\d+)\s*$")
rows = []
for s in ("B05", "B08", "B11"):
    blocks, cur, seen = ["dasar", "norm", "kontrol", "boot"], -1, set()
    for line in (V2 / f"2. log/p10/p10_{TAG}{s}.log").read_text().splitlines():
        m = pat.match(line)
        if not m:
            continue
        k = m.group(1)
        if k == "Effect_1" and ("Effect_1" in seen or cur < 0):
            cur += 1
            seen = set()
        seen.add(k)
        b, se, lo, hi = map(float, m.group(2, 3, 4, 5))
        e = int(k.split("_")[1]) - 1 if k.startswith("Effect") else -(int(k.split("_")[1]) + 1)
        rows.append(dict(set=s, versi=blocks[cur], koef=k, e=e, b=b, se=se, lo=lo, hi=hi))
R = pd.DataFrame(rows)
R.to_csv(V2 / f"5. output/tables/p10b_{TAG}dcdh_es.csv", index=False)
print(R.pivot_table(index=["set", "versi"], columns="e", values="b").round(2).to_string())
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
lab = {"dasar": "dCdH dosis (tak dinormalkan)", "norm": "dCdH dosis per 1 SD (dinormalkan)",
       "kontrol": "dCdH dosis + kontrol dosis harapan BH", "boot": "dCdH dosis, SE bootstrap"}
col = {"dasar": "#3b4a6b", "norm": "#2f7f6f", "kontrol": "#c07a3e", "boot": "#8a6a9e"}
fig, axs = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
for ax, s in zip(axs, ("B05", "B08", "B11")):
    vs = [v for v in lab if v in set(R[R.set == s].versi)]
    for o, v in zip([-0.18, -0.06, 0.06, 0.18], vs):
        h = R[(R.set == s) & (R.versi == v)]
        h = pd.concat([h, pd.DataFrame([dict(e=-1, b=0.0, lo=0.0, hi=0.0)])])
        ax.errorbar(h.e + o, h.b, yerr=[h.b - h.lo, h.hi - h.b], fmt="o", ms=3.5, lw=1, color=col[v], label=lab[v])
    ax.axhline(0, color="#777", lw=0.6)
    ax.axvline(-0.5, color="#bbb", lw=0.6, ls="--")
    ax.set_title({"B05": "Baseline 2005", "B08": "Baseline 2008", "B11": "Baseline 2011"}[s])
    ax.set_xlabel("Gelombang relatif terhadap kenaikan dosis pertama")
axs[0].set_ylabel("Konflik (poin persen)")
axs[0].legend(fontsize=6.5, frameon=False, loc="lower left")
fig.suptitle(("dCdH dosis kontinu, paparan v4 (PGA Zhao 2006 + jenis gempa + ps2ff + Vs30)" if TAG else "dCdH dosis kontinu (dosis kumulatif market access ide 3 v3)") + ", KRB tinggi, satuan seimbang", fontsize=9)
fig.tight_layout()
fig.savefig(V2 / f"5. output/figures/p10b_{TAG}dcdh_dosis.pdf")
fig.savefig(V2 / f"5. output/figures/p10b_{TAG}dcdh_dosis.png", dpi=150)
