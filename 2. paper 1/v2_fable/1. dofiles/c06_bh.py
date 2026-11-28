"""
c06_bh.py  (v2_fable, Stage C2)
-------------------------------
Benjamini-Hochberg q-values for the two pre-registered families (PAP v2 §10, §11, §14.3) and the mechanical
application of the PAP §14 interpretation rules to the actual-mode outputs of c02, c03, c04.

Families (frozen PAP):
  mechanisms   : M-A, M-B, M-C   (M-D is descriptive per §10/§13; not in the family)
  heterogeneity: prior conflict, multi-ethnic   (KRB descriptive per §11.3 because the map vintage is unverified)
Rule §14.3: a family member "holds" only if q < 0.10 AND the sign matches the prediction AND the leave-one-episode-out
range does not change sign; otherwise "tidak terbukti".

Input:  5. output/tables/c02_estimasi.csv, c02_pratren_wald.csv, c02_daya_pratren.csv, c03_honestdid.csv,
        c03_honestdid_titik_patah.csv, c04_boottest.csv
Output: 5. output/tables/c06_bh.csv, c06_aturan_tafsir.csv; log 2. log/c06_bh.log
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
TAB, LOG = V2 / "5. output/tables", V2 / "2. log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG / "c06_bh.log", mode="w"), logging.StreamHandler(sys.stdout)],
                    force=True)
log = logging.getLogger("c06")
Q = 0.10

FAMILIES = {
    "mekanisme": [("MA_pencurian_minus_penganiayaan", "M-A", +1),
                  ("MB_sebab_harta_kebijakan", "M-B", +1),
                  ("MC_C_dekat_vs_jauh", "M-C", +1)],
    "heterogenitas": [("HET_riwayat_selisih", "H1 riwayat konflik", +1),
                      ("HET_multietnis_selisih", "H2 multietnis", +1)],
}


def bh(p: np.ndarray) -> np.ndarray:
    """Benjamini-Hochberg adjusted p-values (q-values), monotone."""
    p = np.asarray(p, float)
    m = len(p)
    order = np.argsort(p)
    q = np.empty(m)
    prev = 1.0
    for rank, i in enumerate(order[::-1], start=0):
        k = m - rank
        prev = min(prev, p[i] * m / k)
        q[i] = prev
    return q


def main() -> None:
    E = pd.read_csv(TAB / "c02_estimasi.csv").set_index("estimand")
    rows = []
    for fam, members in FAMILIES.items():
        names = [m[0] for m in members]
        p = E.loc[names, "p_ri"].to_numpy()
        q = bh(p)
        for (name, label, sign), pi, qi in zip(members, p, q):
            est = E.loc[name, "estimasi_pp"]
            lo, hi = E.loc[name, "loo_min_pp"], E.loc[name, "loo_max_pp"]
            sign_ok = np.sign(est) == sign
            loo_ok = (np.sign(lo) == np.sign(hi)) and (np.sign(lo) == np.sign(est))
            holds = (qi < Q) and sign_ok and loo_ok
            rows.append(dict(keluarga=fam, kode=label, estimand=name, estimasi_pp=est, p_ri=pi, q_bh=qi,
                             tanda_prediksi="+" if sign > 0 else "-", tanda_sesuai=bool(sign_ok),
                             loo_min_pp=lo, loo_max_pp=hi, loo_tanda_tetap=bool(loo_ok),
                             status="terbukti (q<0,10, tanda sesuai, buang-satu setanda)" if holds else "tidak terbukti"))
    B = pd.DataFrame(rows)
    B.to_csv(TAB / "c06_bh.csv", index=False)
    log.info("BH families:\n" + B.round(4).to_string(index=False))

    # ── PAP §14 interpretation rules, applied mechanically ─────────────────────────────────────────────────────
    W = pd.read_csv(TAB / "c02_pratren_wald.csv").iloc[0]
    PW = pd.read_csv(TAB / "c02_daya_pratren.csv").set_index("tren_pct_dasar")
    H = pd.read_csv(TAB / "c03_honestdid.csv")
    HP = pd.read_csv(TAB / "c03_honestdid_titik_patah.csv").set_index("kovarians")
    C4 = pd.read_csv(TAB / "c04_boottest.csv").iloc[0]
    tau, tauA = E.loc["tau"], E.loc["tau_A"]
    base = tau.dasar_pra_pp

    def contains0(r):
        return r.ci95_fisher_lo_pp <= 0 <= r.ci95_fisher_hi_pp

    out = []
    # §14.1-14.2 bracket
    same_sign = np.sign(tau.estimasi_pp) == np.sign(tauA.estimasi_pp)
    c0_tau, c0_A = contains0(tau), contains0(tauA)
    if same_sign and c0_tau and c0_A:
        wide = tau if (tau.ci95_fisher_hi_pp - tau.ci95_fisher_lo_pp) >= (tauA.ci95_fisher_hi_pp - tauA.ci95_fisher_lo_pp) else tauA
        verdict = (f"null berbatas; batas dari selang yang lebih lebar ({wide.name}): "
                   f"[{wide.ci95_fisher_lo_pp:.2f}; {wide.ci95_fisher_hi_pp:.2f}] pp")
    elif same_sign:
        verdict = f"bukti awal bertanda {'negatif' if tau.estimasi_pp < 0 else 'positif'} (satu selang tidak memuat nol), bukan 'efek'"
    else:
        verdict = "tanda efek tidak teridentifikasi oleh data ini (tau dan tau^A berbeda tanda)"
    out.append(dict(aturan="14.2 pengapit", nilai=f"tau {tau.estimasi_pp:.2f} [{tau.ci95_fisher_lo_pp:.2f}; {tau.ci95_fisher_hi_pp:.2f}]; "
                    f"tau_A {tauA.estimasi_pp:.2f} [{tauA.ci95_fisher_lo_pp:.2f}; {tauA.ci95_fisher_hi_pp:.2f}]", keputusan=verdict))
    # §14.4 pre-trend / power -> lead with HonestDiD?
    reject = W.p < 0.05
    low_power = PW.loc[100, "daya"] < 0.5
    out.append(dict(aturan="14.4 pra-tren", nilai=f"Wald W={W.nilai:.3f}, p={W.p:.3f}; daya vs tren 100% dasar {PW.loc[100, 'daya']:.2f}",
                    keputusan=("teks utama memimpin dengan HonestDiD" if (reject or low_power)
                               else "HonestDiD dilaporkan, tidak wajib memimpin (uji tidak menolak, daya >= 0,5)")))
    # §14.5 leave-one-out vs main interval, for tau and for the bracket tau^A (both are "estimand utama" in §6.4)
    for nm, r_, c0 in (("tau", tau, c0_tau), ("tau_A", tauA, c0_A)):
        loo_cross = r_.loo_min_pp <= 0 <= r_.loo_max_pp
        out.append(dict(aturan=f"14.5 buang-satu ({nm})",
                        nilai=f"rentang buang-satu [{r_.loo_min_pp:.2f}; {r_.loo_max_pp:.2f}]; selang RI memuat nol: {c0}",
                        keputusan=("abstrak menyebut ketergantungan episode: " +
                                   ("rentang buang-satu melintasi nol padahal selang tidak" if loo_cross else
                                    "semua estimasi buang-satu setanda padahal selang memuat nol")
                                   if loo_cross != c0 else "tidak ada pertentangan antara rentang buang-satu dan selang RI")))
    # §14.6 first stage
    FT = E.loc["F_T"]
    out.append(dict(aturan="14.6 tahap pertama", nilai=f"F_T {FT.estimasi_pp:.2f} pp atas {int(FT.n_episode)} episode, p RI {FT.p_ri}",
                    keputusan=("paparan tervalidasi oleh laporan desa (F positif)" if FT.estimasi_pp > 0
                               else "paparan TIDAK tervalidasi; klaim diturunkan ke 'intensitas yang dimodelkan'")))
    # §14.7 sentence inputs: ruled-out range and HonestDiD at Mbar 0.5 and 1 (RI covariance)
    hi_pct = 100 * tau.ci95_fisher_hi_pp / base
    lo_inf = tau.ci95_fisher_lo_pp <= -base
    h = H[(H.kovarians == "ri") & (H.delta == "rm")].set_index("mbar")
    out.append(dict(aturan="14.7 kalimat hasil", nilai=f"dasar {base:.2f} pp; u/dasar {hi_pct:.0f}%; l {'di bawah' if lo_inf else 'di atas'} -dasar",
                    keputusan=(f"rules out increases above {hi_pct:.0f}% of baseline; "
                               + ("lower bound not informative" if lo_inf else f"rules out decreases larger than {abs(tau.ci95_fisher_lo_pp):.2f} pp")
                               + f"; HonestDiD RM (6 lead episodes, RI cov) Mbar 0.5: [{100 * h.loc[0.5, 'lb']:.2f}; {100 * h.loc[0.5, 'ub']:.2f}], "
                               + f"Mbar 1: [{100 * h.loc[1.0, 'lb']:.2f}; {100 * h.loc[1.0, 'ub']:.2f}] pp; breakdown Mbar (contains 0): {HP.loc['ri', 'mbar_patah_nol']}")))
    out.append(dict(aturan="6.3 WCR", nilai=f"Stata tau {C4.tau_pp:.4f} pp; WCR-C p {C4.p_wcr_c:.3f} [{C4.ci_wcr_c_lo_pp:.2f}; {C4.ci_wcr_c_hi_pp:.2f}]; WCR-S p {C4.p_wcr_s:.3f}",
                    keputusan="pelengkap RI (7 klaster)"))
    A = pd.DataFrame(out)
    A.to_csv(TAB / "c06_aturan_tafsir.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 200)
    log.info("PAP §14 rules:\n" + A.to_string(index=False))


if __name__ == "__main__":
    main()
