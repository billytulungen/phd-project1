"""
m02_estimasi_bulanan.py  (v2_fable; monthly design, PAP_bulanan_v1.md, sha256 checked)
-----------------------
Estimation exactly as PAP_bulanan_v1 §5-§8 on m01_panel_bulanan.parquet:
  tau_e = [Y_T(0..11) - Y_T(-12..-1)] - [Y_C(0..11) - Y_C(-12..-1)], equal-weight mean over episodes;
  placebo pi_e = [Y(-12..-1) - Y(-24..-13)] T - C; event study in 6-month bins, reference [-6, -1];
  delete-one-episode jackknife (CV3), t(E-1); equivalence bound theta* = |pi| + t_.95 SE;
  reading rule §7; robustness R1-R8.
Output: 5. output/tables/m02_*.csv; log 2. log/m02_estimasi_bulanan.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("m02_estimasi_bulanan")
assert (K.QR / "PAP_bulanan_v1.sha256").read_text().split()[0] == K.sha256(K.QR / "PAP_bulanan_v1.md"), "PAP changed"
P = pd.read_parquet(K.CLEAN / "m01_panel_bulanan.parquet")
BINS = [(-24, -19), (-18, -13), (-12, -7), (-6, -1), (0, 5), (6, 11), (12, 17), (18, 23)]


def episode_stats(d: pd.DataFrame, ycol: str, post=(0, 11)) -> dict | None:
    T, C = d[d.T_], d[d.C_]
    if T.kec.nunique() < 5 or C.kec.nunique() < 5:
        return None

    def m(x, a, b):
        return x[(x.m >= a) & (x.m <= b)][ycol].mean()
    out = dict(nT=T.kec.nunique(), nC=C.kec.nunique(),
               tau=(m(T, *post) - m(T, -12, -1)) - (m(C, *post) - m(C, -12, -1)),
               pi=(m(T, -12, -1) - m(T, -24, -13)) - (m(C, -12, -1) - m(C, -24, -13)),
               dasar_T=m(T, -12, -1), dasar_C=m(C, -12, -1))
    ref = m(T, -6, -1) - m(C, -6, -1)
    for a, b in BINS:
        out[f"b{a}_{b}"] = (m(T, a, b) - m(C, a, b)) - ref
    return out


def cv3(v: np.ndarray, w: np.ndarray):
    E = len(v)
    est = np.average(v, weights=w)
    loo = np.array([np.average(np.delete(v, i), weights=np.delete(w, i)) for i in range(E)])
    return est, float(np.sqrt((E - 1) / E * ((loo - loo.mean()) ** 2).sum())), loo


def run(label: str, thr: float = 6.0, ycol: str = "y_main", comp: str = "c_prov", contam: str = "contam24",
        post=(0, 11), weight: str = "sama", src: str | None = None) -> tuple[dict, pd.DataFrame]:
    d = P.copy()
    if src:
        d = d[d.src == src]
    d = d[d[ycol].notna()]
    d["T_"] = (d.mmi >= thr) & ~d[contam]
    d["C_"] = (d.grp == "C") & (d[comp] if comp == "c_prov" else True) & ~d[contam]
    if thr != 6.0:   # comparison provinces follow the T kecamatan at this threshold, BEFORE contamination (as in m01)
        provT = d[d.mmi >= thr].groupby("ep").prov.agg(set)
        d["C_"] = (d.grp == "C") & ~d[contam] & np.array([p in provT.get(e, set()) for e, p in zip(d.ep, d.prov)])
    rows = []
    for (ep, s), g in d.groupby(["ep", "src"]):
        r = episode_stats(g, ycol, post)
        if r:
            rows.append(dict(ep=ep, src=s, **r))
    E_ = pd.DataFrame(rows)
    if len(E_) < 3:
        return dict(spek=label, E=len(E_)), E_
    w = np.ones(len(E_)) if weight == "sama" else E_.nT.to_numpy(float)
    df = len(E_) - 1
    tq, t95 = stats.t.ppf(0.975, df), stats.t.ppf(0.95, df)
    if np.allclose(E_.tau.to_numpy(), 0):     # e.g. no event in any treated or comparison kecamatan-month
        return dict(spek=label, E=len(E_), catatan="tau_e = 0 di semua episode; tau tak terestimasi dan plasebo tidak dilaporkan (aturan ini juga berlaku bila plasebo bervariasi)"), E_
    tau, se, loo = cv3(E_.tau.to_numpy(), w)
    pi, sep, _ = cv3(E_.pi.to_numpy(), w)
    res = dict(spek=label, E=len(E_), E_snpk=int((E_.src == "SNPK").sum()), E_acled=int((E_.src == "ACLED").sum()),
               nT=int(E_.nT.sum()), nC=int(E_.nC.sum()), dasar_T_pp=100 * np.average(E_.dasar_T, weights=w),
               tau_pp=100 * tau, se_pp=100 * se, ci_lo=100 * (tau - tq * se), ci_hi=100 * (tau + tq * se),
               p_tau=float(2 * stats.t.sf(abs(tau / se), df)) if se > 0 else np.nan,
               plasebo_pp=100 * pi, se_plasebo_pp=100 * sep,
               p_plasebo=float(2 * stats.t.sf(abs(pi / sep), df)) if sep > 0 else np.nan,
               theta_star_pp=100 * (abs(pi) + t95 * sep), loo_min=100 * loo.min(), loo_max=100 * loo.max())
    for a, b in BINS:
        v, s_, _ = cv3(E_[f"b{a}_{b}"].to_numpy(), w)
        res[f"bin_{a}_{b}"] = 100 * v
        res[f"bin_{a}_{b}_se"] = 100 * s_
    return res, E_


def bacaan(r: dict, r_s: dict, r_a: dict) -> dict:
    c1 = r["ci_lo"] > 0 or r["ci_hi"] < 0
    c2 = r["p_plasebo"] > 0.10
    c3 = r["theta_star_pp"] < abs(r["tau_pp"])
    c4 = (r["loo_min"] > 0) or (r["loo_max"] < 0)
    signs = [np.sign(x["tau_pp"]) for x in (r_s, r_a) if "tau_pp" in x]
    c5 = all(s == np.sign(r["tau_pp"]) for s in signs) or all(
        (x.get("ci_lo", -np.inf) <= r["tau_pp"] <= x.get("ci_hi", np.inf)) for x in (r_s, r_a) if "tau_pp" in x)
    return dict(s1_ci_tanpa_nol=c1, s2_plasebo_p_gt_010=c2, s3_ekuivalensi_lt_tau=c3, s4_tanda_stabil=c4,
                s5_kedua_sumber=c5, kausal_menurut_PAP=all([c1, c2, c3, c4, c5]))


# Amendment 13 Nov (Billy): SNPK and ACLED are never pooled; every specification and the reading rule run per
# source. The pooled row is computed once for the log only (marked "tidak dipakai").
pooled, _ = run("gabungan (TIDAK DIPAKAI, amandemen 13 Nov)")


def bacaan_sumber(r: dict) -> dict:
    c1 = r["ci_lo"] > 0 or r["ci_hi"] < 0
    c2 = r["p_plasebo"] > 0.10
    c3 = r["theta_star_pp"] < abs(r["tau_pp"])
    c4 = (r["loo_min"] > 0) or (r["loo_max"] < 0)
    return dict(sumber=r["spek"], s1_ci_tanpa_nol=bool(c1), s2_plasebo_p_gt_010=bool(c2),
                s3_ekuivalensi_lt_tau=bool(c3), s4_tanda_stabil=bool(c4), kausal_menurut_PAP=bool(c1 and c2 and c3 and c4),
                bukti_awal=bool(c1 and not (c2 and c3 and c4)))


specs, rules, per_ep = [], [], []
for src in ("SNPK", "ACLED"):
    m_, E_ = run(f"{src}: utama", src=src)
    E_["sumber"] = src; per_ep.append(E_)
    rules.append(bacaan_sumber(m_))
    specs.append(m_)
    for lab, kw in (("R1 ambang VII", dict(thr=7.0)), ("R2 jumlah kejadian", dict(ycol="n_main")),
                    ("R3 luaran luas", dict(ycol="y_broad")), ("R5 bobot n_T", dict(weight="nT")),
                    ("R6 horizon 12-23", dict(post=(12, 23))), ("R7 pembanding seluruh jejak", dict(comp="all")),
                    ("R8 pencemaran +-12", dict(contam="contam12"))):
        specs.append(run(f"{src}: {lab}", src=src, **kw)[0])
    if src == "SNPK":
        specs.append(run("SNPK: R4 konflik komunal sempit", ycol="y_komunal", src="SNPK")[0])
R = pd.DataFrame(specs)
R.to_csv(K.TAB / "m02_hasil_bulanan.csv", index=False)
pd.DataFrame(rules).to_csv(K.TAB / "m02_aturan_baca.csv", index=False)
Emain = pd.concat(per_ep, ignore_index=True)
Emain.to_csv(K.TAB / "m02_per_episode.csv", index=False)
pd.set_option("display.width", 260)
cols = ["spek", "E", "nT", "nC", "dasar_T_pp", "tau_pp", "ci_lo", "ci_hi", "p_tau", "plasebo_pp",
        "p_plasebo", "theta_star_pp", "loo_min", "loo_max"]
log.info("pooled (not used): " + str({k: round(v, 3) if isinstance(v, float) else v for k, v in pooled.items()
                                       if k in ("E", "tau_pp", "ci_lo", "ci_hi")}))
log.info("results by source (pp):\n" + R[cols].round(3).to_string(index=False))
bins = [c for c in R.columns if c.startswith("bin_") and not c.endswith("_se")]
for src in ("SNPK", "ACLED"):
    r = R[R.spek == f"{src}: utama"].iloc[0]
    log.info(f"event study bins, {src} (pp, reference [-6,-1]):\n" +
             pd.DataFrame({"bin": bins, "est": [r[c] for c in bins], "se": [r[c + "_se"] for c in bins]}).round(3).to_string(index=False))
log.info("reading rule per source (PAP §7 without condition 5):\n" + pd.DataFrame(rules).to_string(index=False))
log.info("# done")
