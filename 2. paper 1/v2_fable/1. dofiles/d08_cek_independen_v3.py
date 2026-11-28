#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""d08_cek_independen_v3.py -- independent recomputation of the PAP v3 headline numbers.

Purpose: recompute tau, tau_e for the seven main episodes, the CV3 standard error with its
t(6) interval and p-value, and lead -2 on the L1 episode set, WITHOUT importing any of the
frozen scripts (d00-d04), the CAS26 copies (c11_*) or the audit scripts (z_audit_*).
Everything below is written from the text of PAP v3 (sections 2, 3.2, 4, 5.1, 5.2, 6.1, 7).

Inputs (data only): d01_panel_satuan_v3, d01_satuan_episode_v3 (columns unit_id, ep, mmi, adm1
only), d01_guncangan_v3, d01_episode_v3 (ep, label, main_date only);
5. output/tables/d02_estimasi_v3.csv, d02_per_episode_v3.csv, d04_boottest_v3.csv for comparison.
Outputs: 5. output/tables/d08_cek_independen_v3.csv ; 2. log/d08_cek_independen_v3.log
No village codes or unit numbers are written.

Run: cd /private/tmp && env PYTHONHASHSEED=0 <python> -I d08_cek_independen_v3.py
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
CL, TB, LG = ROOT / "4. cleandata", ROOT / "5. output" / "tables", ROOT / "2. log"
lines = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    lines.append(s)


# PAP v3 section 3.2: first day of enumeration of each wave
ENUM = {2005: "2005-04-01", 2008: "2008-04-24", 2011: "2011-04-01", 2014: "2014-04-01",
        2018: "2018-05-01", 2021: "2021-06-01", 2024: "2024-05-02"}
ENUM = {k: pd.Timestamp(v) for k, v in ENUM.items()}
WAVES = sorted(ENUM)
MAIN = ["Yogyakarta 2006", "Sumatera Barat 2009", "Pidie Jaya 2016", "Lombok 2018",
        "Palu 2018", "Cianjur 2022", "Maluku 2023"]          # PAP v3 section 4

ep = pd.read_parquet(CL / "d01_episode_v3.parquet", columns=["ep", "label", "main_date"])
ep = ep[ep.label.isin(MAIN)].set_index("label").loc[MAIN]
ue = pd.read_parquet(CL / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "mmi", "adm1"])
sh = pd.read_parquet(CL / "d01_guncangan_v3.parquet")
sh = sh[sh.mmi >= 6]
pn = pd.read_parquet(CL / "d01_panel_satuan_v3.parquet", columns=["wave", "unit_id", "conf_any"])
Y = pn.pivot(index="unit_id", columns="wave", values="conf_any")   # strict member mean; NaN kept


def pair_of(date):
    pre = max(w for w in WAVES if ENUM[w] < date)
    return pre, WAVES[WAVES.index(pre) + 1]


def shaken(units, own_ep, lo, hi, include_own=False):
    """units hit at MMI >= 6 by an episode (other than own_ep) dated within [lo, hi]."""
    s = sh[(sh.date >= lo) & (sh.date <= hi)]
    if not include_own:
        s = s[s.ep != own_ep]
    return set(s.unit_id) & set(units)


def contrast(yT, yC):
    return 100 * (yT.mean() - yC.mean())


rows, tau_e, lead2 = [], {}, {}
for lab, r in ep.iterrows():
    e, d0 = int(r.ep), r.main_date
    pre, post = pair_of(d0)
    u = ue[(ue.ep == e) & (ue.adm1 != "ID31")].copy()            # rule 5: no DKI Jakarta
    # rule 6: other episode at MMI >= 6 within [start of pre recall window - 36 months, start of post enumeration]
    lo = ENUM[pre] - pd.DateOffset(months=12) - pd.DateOffset(months=36)
    bad = shaken(u.unit_id, e, lo, ENUM[post])
    u = u[~u.unit_id.isin(bad)]
    T = u[u.mmi >= 7]
    C = u[(u.mmi >= 4) & (u.mmi < 6) & u.adm1.isin(set(T.adm1))]  # same-province comparison
    dT = (Y.loc[T.unit_id, post] - Y.loc[T.unit_id, pre]).dropna()
    dC = (Y.loc[C.unit_id, post] - Y.loc[C.unit_id, pre]).dropna()
    tau_e[lab] = contrast(dT, dC)
    rows.append(dict(besaran=f"tau_e {lab}", independen=tau_e[lab], nT=len(dT), nC=len(dC)))
    # lead -2 (PAP section 7): wave before the pre wave; clean if no MMI >= 6 shock from any
    # episode within [start of the lead wave's recall window - 36 months, start of pre enumeration]
    if WAVES.index(pre) >= 1:
        lw = WAVES[WAVES.index(pre) - 1]
        lo2 = ENUM[lw] - pd.DateOffset(months=12) - pd.DateOffset(months=36)
        bad2 = shaken(u.unit_id, e, lo2, ENUM[pre], include_own=True)
        Tl, Cl = T[~T.unit_id.isin(bad2)], C[~C.unit_id.isin(bad2)]
        lT = (Y.loc[Tl.unit_id, lw] - Y.loc[Tl.unit_id, pre]).dropna()
        lC = (Y.loc[Cl.unit_id, lw] - Y.loc[Cl.unit_id, pre]).dropna()
        lead2[lab] = contrast(lT, lC)
        rows.append(dict(besaran=f"lead_m2_e {lab}", independen=lead2[lab], nT=len(lT), nC=len(lC)))

v = np.array([tau_e[l] for l in MAIN])
E = len(v)
tau = v.mean()
loo = np.array([np.delete(v, i).mean() for i in range(E)])
se = np.sqrt((E - 1) / E * ((loo - loo.mean()) ** 2).sum())       # PAP eq. (6a)
tcrit = stats.t.ppf(0.975, E - 1)
p = 2 * stats.t.sf(abs(tau / se), E - 1)
rows += [dict(besaran="tau", independen=tau), dict(besaran="se_cv3", independen=se),
         dict(besaran="ci95_lo", independen=tau - tcrit * se), dict(besaran="ci95_hi", independen=tau + tcrit * se),
         dict(besaran="p_cv3", independen=p), dict(besaran="loo_min", independen=loo.min()),
         dict(besaran="loo_max", independen=loo.max())]
l = np.array(list(lead2.values()))
n1 = len(l)
se_l = l.std(ddof=1) / np.sqrt(n1)
rows += [dict(besaran="lead_m2 (L1)", independen=l.mean()), dict(besaran="lead_m2 se_cv3", independen=se_l),
         dict(besaran="lead_m2 p t(5)", independen=2 * stats.t.sf(abs(l.mean() / se_l), n1 - 1)),
         dict(besaran="n_episode L1", independen=n1)]

# ---- comparison with the frozen pipeline ----------------------------------
est = pd.read_csv(TB / "d02_estimasi_v3.csv").set_index("estimand")
pe = pd.read_csv(TB / "d02_per_episode_v3.csv").set_index("label")
bt = pd.read_csv(TB / "d04_boottest_v3.csv").set_index("estimand")
ref = {"tau": est.loc["tau", "estimasi_pp"], "se_cv3": est.loc["tau", "se_cv3_pp"],
       "ci95_lo": est.loc["tau", "ci95_cv3_lo_pp"], "ci95_hi": est.loc["tau", "ci95_cv3_hi_pp"],
       "p_cv3": est.loc["tau", "p_cv3"], "loo_min": est.loc["tau", "loo_min_pp"],
       "loo_max": est.loc["tau", "loo_max_pp"], "lead_m2 (L1)": est.loc["lead_m2", "estimasi_pp"],
       "lead_m2 se_cv3": est.loc["lead_m2", "se_cv3_pp"], "lead_m2 p t(5)": est.loc["lead_m2", "p_cv3"],
       "n_episode L1": est.loc["lead_m2", "n_episode"]}
for lab in MAIN:
    ref[f"tau_e {lab}"] = pe.loc[lab, "tau_pp"]
    if lab in lead2:
        ref[f"lead_m2_e {lab}"] = pe.loc[lab, "lead_m2_pp"]
out = pd.DataFrame(rows)
out["d02"] = out.besaran.map(ref)
out["selisih"] = out.independen - out.d02
out["sama_4_desimal"] = out.selisih.abs() < 5e-5
nref = {l: (pe.loc[l, "n_T_bersih"], pe.loc[l, "n_C_bersih"]) for l in MAIN}
out["n_sama"] = [(r.nT, r.nC) == nref[r.besaran[6:]] if r.besaran.startswith("tau_e ") else np.nan
                 for r in out.itertuples()]
extra = pd.DataFrame([dict(besaran="tau: Stata d04 vs Python d02", independen=bt.loc["tau", "tau_pp"],
                           d02=est.loc["tau", "estimasi_pp"]),
                      dict(besaran="se_cv3: Stata d04 vs Python d02", independen=bt.loc["tau", "se_cv3_pp"],
                           d02=est.loc["tau", "se_cv3_pp"]),
                      dict(besaran="tau: Stata d04 vs this script", independen=bt.loc["tau", "tau_pp"], d02=tau)])
extra["selisih"] = extra.independen - extra.d02
extra["sama_4_desimal"] = extra.selisih.abs() < 5e-5
out = pd.concat([out, extra], ignore_index=True)
pd.set_option("display.width", 250)
say("# d08_cek_independen_v3", pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"))
say(out.to_string(index=False, float_format=lambda x: f"{x:.6f}"))
ok = bool(out.sama_4_desimal.all())
say(f"all equal to 4 decimals: {ok} ({int(out.sama_4_desimal.sum())}/{len(out)})")
out.to_csv(TB / "d08_cek_independen_v3.csv", index=False)
(LG / "d08_cek_independen_v3.log").write_text("\n".join(lines) + "\n")
sys.exit(0 if ok else 1)
