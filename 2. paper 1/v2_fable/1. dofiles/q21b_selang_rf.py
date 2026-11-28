"""
q21b_selang_rf.py  (v2_fable; deviation D140a, logged BEFORE this code)
-----------------
RI confidence sets for the q21 reduced form by test inversion. Runs the q21 front unchanged (D139 calendar, D142
populations, same processes and seeds, so the permutation draws are identical to q21), restricted to spec 2 (unit +
province x wave FE), base variant, populations PU040 (main), KRB, GSHAP, U0.
  Null model: constant additive effect b per 1 SD of the stock, y - b*x fixed under the permutation (mu is fixed, so
  this is the same null as y - b*z fixed). Statistic: RF coefficient of y - b*x on the drawn recentred exposure,
  z_k'(y - b x) / z_k'z_k; observed value b_rf - b*pi. Set = {b on the -40..40 grid (step 0.01): p > 0.05}.
  The unnormalised statistic z_k'(y - b x) (the q21 "IV" set) is recomputed alongside and must equal q21.
Checks: b_rf, p RI of the RF and the q21 IV set reproduce q21_0_utama exactly (identical draws).
Modes: Q21_SMOKE=1 (10 draws; reproduction checks of p and sets skipped).
Usage : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q21b_selang_rf.py"
Output: 5. output/tables/q21b[_smoke]/q21b_{selang,kurva_p,cek}.*; 2. log/q21b_selang_rf[_smoke].log
"""
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
Q21 = (HERE / "q21_desain_utama.py").read_text()
SRC21 = Q21[:Q21.index("# ═════ draws")]
R21 = {
    "'log = K.get_log(\"q21_desain_utama\" + SUF)'": "'log = K.get_log(\"q21b_selang_rf\" + SUF)'",
    "'OUT = TAB / f\"q21{SUF}\"'": "'OUT = TAB / f\"q21b{SUF}\"'",
    "'pd.DataFrame(CEK).to_csv(OUT / \"q21_cek.csv\", index=False)'": "'pd.DataFrame(CEK).to_csv(OUT / \"q21b_cek.csv\", index=False)'",
    'exec(compile(SRC, "q18_front_q21", "exec"), globals())':
        'exec(compile(SRC, "q18_front_q21", "exec"), globals())\nSPECS = (2,)\nVAR = ("dasar",)',
    '"P6": dict(gr=GRP6, pops=ALLP)': '"P6": dict(gr=GRP6, pops=[K_MAIN, K_KRB, K_GS, K_U0])',
    "PO = {k: Pop(m) for k, m in MASK.items() if k is not None}":
        "PO = {k: Pop(m) for k, m in MASK.items() if k in (K_MAIN, K_KRB, K_GS, K_U0)}",
}
assert os.environ.get("Q21_REPRO", "0") != "1", "q21b has no REPRO mode"
assert all(SRC21.count(a) == 1 for a in R21), [a[:60] for a in R21 if SRC21.count(a) != 1]
for a, b in R21.items():
    SRC21 = SRC21.replace(a, b)
__file__ = str(HERE / "q21_desain_utama.py")  # the q21 front resolves HERE from __file__ (same folder)
exec(compile(SRC21, "q21_front", "exec"), globals())
assert SPECS == (2,) and VAR == ("dasar",)
log.info("D140a: q21 front executed (spec 2, base; PU040, KRB, GSHAP, U0); q21 log and outputs untouched")

# ═════ draws (identical to q21: same seeds, groups and draw(); rng is used only by draw()) ═══════════════════════════
ST = {}
for pn, P in PROC.items():
    rng = np.random.default_rng(SEEDS[pn])
    for b in range(NRI):
        Gs = np.asarray(KER @ wf(draw(P["gr"], rng)), float)
        for k in P["pops"]:
            p = PO[k]
            Zd = (Gs[p.m] - P["MU"][p.m]) / p.sd
            for sn, c in SAMP.items():
                d = PRE[pn, k, 2, sn, "dasar"]
                zr = d["res"](p.fe(Zd[:, c], 2).ravel())
                ST.setdefault((pn, k, sn), []).append((zr @ d["y"], zr @ d["x"], zr @ zr))
        if (b + 1) % 200 == 0 or SMOKE:
            log.info(f"  draws {pn}: {b + 1}/{NRI}, {time.time() - T_START:.0f} s")
ST = {kk: np.array(v) for kk, v in ST.items()}
exec(compile(Q18[Q18.index("def cl_se(X, e, gi):"):Q18.index("# ═════ design checks: balance and process")], "q18_inference", "exec"), globals())


def ci_inv_rf(c0, d0, s0, A):
    """RF-statistic confidence set by test inversion over GRID."""
    T0 = (c0 - GRID * d0) / s0
    Ts = (A[:, 0, None] - GRID[None, :] * A[:, 1, None]) / A[:, 2, None]
    pv = (np.abs(Ts) >= np.abs(T0)[None, :] - 1e-12).mean(0)
    acc = np.flatnonzero(pv > 0.05)
    if len(acc) == 0:
        return pv, np.nan, np.nan, False, False
    return pv, GRID[acc[0]], GRID[acc[-1]], bool((np.diff(acc) == 1).all()), bool(acc[0] == 0 or acc[-1] == len(GRID) - 1)


Q = pd.read_csv(TAB / "q21" / "q21_0_utama.csv")
RA, KV = [], []
for pn, P in PROC.items():
    for k in P["pops"]:
        p = PO[k]
        for sn, c in SAMP.items():
            d = PRE[pn, k, 2, sn, "dasar"]
            z, y, x = d["z"], d["y"], d["x"]
            A = ST[pn, k, sn]
            b_rf, b_iv, pi = (z @ y) / (z @ z), (z @ y) / (z @ x), (z @ x) / (z @ z)
            p_rf = ptwo(A[:, 0] / A[:, 2], b_rf)
            pv, lo, hi, conn, edge = ci_inv_rf(z @ y, z @ x, z @ z, A)
            pvi, loi, hii, conni, edgei = ci_inv(z @ y, z @ x, A[:, 0], A[:, 1])
            i0 = int(np.argmin(np.abs(GRID)))
            r = dict(proses=pn, populasi=k, sampel=sn, b_rf=b_rf, se_rf_kab=cl_se(z, y - b_rf * z, np.repeat(p.gi, len(c)))[0],
                     p_ri_rf=p_rf, pi=pi, b_iv=b_iv,
                     ci_rf_bawah=lo, ci_rf_atas=hi, ci_rf_tersambung=conn, ci_rf_batas_grid=edge,
                     b_pmaks_rf=float(GRID[np.argmax(pv)]), pmaks_rf=float(pv.max()), p_rf_b0_grid=float(pv[i0]),
                     ci_iv_bawah=loi, ci_iv_atas=hii, ci_iv_tersambung=conni, ci_iv_batas_grid=edgei,
                     rata_y=p.y[:, c].mean(), n_satuan=p.n, n_kab=int(p.gi.max() + 1), n_tarikan=NRI)
            RA.append(r)
            KV.append(pd.DataFrame(dict(proses=pn, populasi=k, sampel=sn, b=GRID, p_rf=pv, p_iv=pvi)))
            cek(f"Q0 {pn} | {k} | {sn}: p at b=0 on grid = p RI RF", f"{pv[i0]:.4f} vs {p_rf:.4f}", abs(pv[i0] - p_rf) < 1e-12)
            q = Q[(Q.proses == pn) & (Q.populasi == k) & (Q.sampel == sn)]
            cek(f"Q1 {pn} | {k} | {sn}: cell in q21", len(q), len(q) == 1)
            q = q.iloc[0]
            cek(f"Q2 {pn} | {k} | {sn}: b_rf = q21", f"{b_rf:.8f} vs {q.b_rf:.8f}", abs(b_rf - q.b_rf) < 1e-9)
            if not SMOKE:
                cek(f"Q3 {pn} | {k} | {sn}: p RI RF and IV set = q21 (identical draws)",
                    f"p {p_rf:.4f}/{q.p_ri_rf:.4f}; IV [{loi}, {hii}] / [{q.ci_iv_bawah}, {q.ci_iv_atas}]",
                    abs(p_rf - q.p_ri_rf) < 1e-12 and abs(loi - q.ci_iv_bawah) < 1e-9 and abs(hii - q.ci_iv_atas) < 1e-9)
DA = pd.DataFrame(RA)
DA.to_csv(OUT / "q21b_selang.csv", index=False)
pd.concat(KV, ignore_index=True).to_parquet(OUT / "q21b_kurva_p.parquet", index=False)
pd.set_option("display.width", 250)
log.info("RF RI SETS (spec 2, base; per SD of the stock):\n" + DA[["proses", "populasi", "sampel", "b_rf", "se_rf_kab", "p_ri_rf", "pi",
         "ci_rf_bawah", "ci_rf_atas", "ci_rf_tersambung", "ci_rf_batas_grid", "b_pmaks_rf", "b_iv", "ci_iv_bawah", "ci_iv_atas",
         "n_satuan"]].round(4).to_string(index=False))
log.info(f"# done (D140a) in {time.time() - T_START:.0f} s")
