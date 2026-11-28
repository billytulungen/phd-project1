#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""d09_level_per_gelombang_v3.py -- deviation D1 of log_deviasi_v3.md (exploratory, descriptive).

Share of treated and comparison units reporting a mass fight in every census wave up to the post-wave,
per main episode, on the v3 crosswalk. Levels only; no test, no p-value. Waves before the pre-wave use the
lead sample of PAP v3 section 7 (clean under the lead rule, observed in that wave and in the pre-wave); the
pre- and post-wave use the tau sample (observed in both). The script is written from the PAP text and does
not import the frozen scripts; it also checks its unit counts and lead contrasts against
d02_komposisi_lead_v3.csv and its tau_e against d02_per_episode_v3.csv.

Input : 4. cleandata/d01_{panel_satuan,satuan_episode,guncangan,episode}_v3.parquet
Output: 5. output/tables/d09_level_per_gelombang_v3.csv ; 2. log/d09_level_per_gelombang_v3.log
No village codes or unit numbers are written.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CL, TB, LG = ROOT / "4. cleandata", ROOT / "5. output" / "tables", ROOT / "2. log"
out_lines = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    out_lines.append(s)


ENUM = {2005: "2005-04-01", 2008: "2008-04-24", 2011: "2011-04-01", 2014: "2014-04-01",
        2018: "2018-05-01", 2021: "2021-06-01", 2024: "2024-05-02"}          # PAP v3 section 3.2
ENUM = {k: pd.Timestamp(v) for k, v in ENUM.items()}
WAVES = sorted(ENUM)
MAIN = ["Yogyakarta 2006", "Sumatera Barat 2009", "Pidie Jaya 2016", "Lombok 2018", "Palu 2018",
        "Cianjur 2022", "Maluku 2023"]
ep = pd.read_parquet(CL / "d01_episode_v3.parquet", columns=["ep", "label", "main_date"])
ep = ep[ep.label.isin(MAIN)].set_index("label").loc[MAIN]
ue = pd.read_parquet(CL / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "mmi", "adm1"])
sh = pd.read_parquet(CL / "d01_guncangan_v3.parquet")
sh = sh[sh.mmi >= 6]
pn = pd.read_parquet(CL / "d01_panel_satuan_v3.parquet", columns=["wave", "unit_id", "conf_any"])
Y = pn.pivot(index="unit_id", columns="wave", values="conf_any")


def hit(units, lo, hi, skip_ep=None):
    s = sh[(sh.date >= lo) & (sh.date <= hi)]
    if skip_ep is not None:
        s = s[s.ep != skip_ep]
    return set(s.unit_id) & set(units)


rows = []
for lab, r in ep.iterrows():
    e = int(r.ep)
    pre = max(w for w in WAVES if ENUM[w] < r.main_date)
    post = WAVES[WAVES.index(pre) + 1]
    u = ue[(ue.ep == e) & (ue.adm1 != "ID31")]
    u = u[~u.unit_id.isin(hit(u.unit_id, ENUM[pre] - pd.DateOffset(months=48), ENUM[post], skip_ep=e))]
    T = u[u.mmi >= 7]
    C = u[(u.mmi >= 4) & (u.mmi < 6) & u.adm1.isin(set(T.adm1))]
    for g, G in (("T", T), ("C", C)):
        d = Y.loc[G.unit_id, [pre, post]].dropna()
        for k, w in ((-1, pre), (0, post)):
            rows.append(dict(episode=lab, kelompok=g, gelombang=w, k=k, n=len(d), rata_pp=100 * d[w].mean()))
        for j in range(WAVES.index(pre) - 1, -1, -1):
            lw = WAVES[j]
            k = j - WAVES.index(pre) - 1
            bad = hit(G.unit_id, ENUM[lw] - pd.DateOffset(months=48), ENUM[pre])
            dl = Y.loc[G[~G.unit_id.isin(bad)].unit_id, [lw, pre]].dropna()
            rows.append(dict(episode=lab, kelompok=g, gelombang=lw, k=k, n=len(dl), rata_pp=100 * dl[lw].mean(),
                             rata_pra_sampel_sama_pp=100 * dl[pre].mean()))
L = pd.DataFrame(rows).sort_values(["episode", "kelompok", "gelombang"])
L["episode"] = pd.Categorical(L.episode, MAIN, ordered=True)
L = L.sort_values(["episode", "kelompok", "gelombang"]).reset_index(drop=True)
L.to_csv(TB / "d09_level_per_gelombang_v3.csv", index=False)

# ---- checks against the frozen pipeline ------------------------------------
ok = True
K = pd.read_csv(TB / "d02_komposisi_lead_v3.csv")
K = K[K.gelombang_lead != "R12 komposisi tetap"]
W = L.pivot_table(index=["episode", "k"], columns="kelompok", values=["n", "rata_pp", "rata_pra_sampel_sama_pp"],
                  observed=True)
for r in K.itertuples():
    w = W.loc[(r.label, r.k)]
    lead = (w[("rata_pp", "T")] - w[("rata_pra_sampel_sama_pp", "T")]) - (w[("rata_pp", "C")] - w[("rata_pra_sampel_sama_pp", "C")])
    good = (int(w[("n", "T")]) == r.nT_lead) and (int(w[("n", "C")]) == r.nC_lead) and abs(lead - r.lead_pp) < 5e-5
    ok &= good
    say(f"lead {r.label:22s} k={r.k:2d} nT {int(w[('n', 'T')]):4d}/{r.nT_lead:4d} nC {int(w[('n', 'C')]):5d}/{r.nC_lead:5d} "
        f"lead {lead:8.4f} / {r.lead_pp:8.4f} {'OK' if good else 'DIFF'}")
PE = pd.read_csv(TB / "d02_per_episode_v3.csv").set_index("label")
for lab in MAIN:
    t = (W.loc[(lab, 0), ("rata_pp", "T")] - W.loc[(lab, -1), ("rata_pp", "T")]) - \
        (W.loc[(lab, 0), ("rata_pp", "C")] - W.loc[(lab, -1), ("rata_pp", "C")])
    good = abs(t - PE.loc[lab, "tau_pp"]) < 5e-5 and abs(W.loc[(lab, -1), ("rata_pp", "T")] - PE.loc[lab, "dasar_tau_pp"]) < 5e-5
    ok &= good
    say(f"tau_e {lab:22s} {t:8.4f} / {PE.loc[lab, 'tau_pp']:8.4f}; T pre {W.loc[(lab, -1), ('rata_pp', 'T')]:.4f} "
        f"/ {PE.loc[lab, 'dasar_tau_pp']:.4f} {'OK' if good else 'DIFF'}")
say(f"all checks equal to 4 decimals: {ok}")
pd.set_option("display.width", 200)
say(L.round(3).to_string(index=False))
(LG / "d09_level_per_gelombang_v3.log").write_text("\n".join(out_lines) + "\n")
sys.exit(0 if ok else 1)
