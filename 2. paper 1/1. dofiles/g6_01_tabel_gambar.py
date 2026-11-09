"""
g6_01_tabel_gambar.py
---------------------
Tabel LaTeX dan gambar naskah dari keluaran G2/G4/G5 (tidak ada estimasi baru). Angka dalam poin persen (pp) =
100 x estimasi. Interval 95%: inferensi randomisasi (RI) dan bootstrap urutan, sesuai PAP v1 bagian 5.

Input : 5. output/tables/{g2_02_pilihan_daya_global, g2_03_keseimbangan_global, g2_03_urutan_global,
        g2_04_episode_indonesia, g4_01_estimasi_global, g4_01_per_urutan, g4_02_estimasi_indonesia,
        g4_02_per_episode, g5_01_honestdid, g5_02_eksplorasi, g5_04_estimator_alternatif,
        g5_05_eksplorasi_lanjutan, g5_06_honestdid_halus}.csv; 4. cleandata/global_atribut_sel.parquet (peta);
        00. input/usgs_comcat_global_m55_1989_2024/aux_naturalearth/ne_50m_admin_0_countries.zip
Output: 5. output/tables/tab_*.tex, 5. output/figures/fig_*.pdf (disalin ke 6. paper/ oleh 00_master)
"""
import logging
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PR = Path("/Users/billytulungen/PhD Project/2. paper 1")
TB, FG = PR / "5. output" / "tables", PR / "5. output" / "figures"
NE = PR / "00. input" / "usgs_comcat_global_m55_1989_2024" / "aux_naturalearth" / "ne_50m_admin_0_countries.zip"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g6_01_tabel_gambar.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g6_01")
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
INK, MUTED, ACC = "#2b3a4a", "#8a97a6", "#3d6f8e"


def pp(x: float, d: int = 2) -> str:
    return "" if pd.isna(x) else f"{100 * x:.{d}f}".replace("-", "$-$")


def ci(lo: float, hi: float, d: int = 2) -> str:
    return f"[{pp(lo, d)}, {pp(hi, d)}]"


def write(name: str, body: str) -> None:
    (TB / name).write_text(body)
    log.info(f"wrote {name}")


def tab_main(G: pd.DataFrame) -> None:
    lab = [("utama", "H1_utama", "Main estimate (H1)"),
           ("utama", "PT_pra_tren", "Pre-trend placebo: months $[-18,-1]$ vs $[-36,-19]$"),
           ("utama", "R1_lp12_Y1", "R1. Events located within 25 km"),
           ("utama", "R2_lp12_bulanan_0_36", "R2. Monthly indicator, located within 25 km, months 0--36$^{a}$"),
           ("utama", "R3_pembanding_jauh", "R3. Comparison: felt cells not adjacent to damaging cells"),
           ("utama", "R4_bobot_penduduk", "R4. Population-weighted cells and sequences"),
           ("utama", "R5_era_atlas", "R5a. ShakeMap Atlas era sequences"),
           ("utama", "R5_era_realtime", "R5b. ShakeMap real-time era sequences"),
           ("R6_sel_1_derajat", "H1_utama", "R6. 1$^\\circ$ cells"),
           ("R7_semua_negara", "H1_utama", "R7. All countries, including OECD")]
    rows = []
    for sp, est, text in lab:
        r = G[(G.spesifikasi == sp) & (G.estimand == est)].iloc[0]
        # baseline only where g4_01 computed it for this outcome and sample (main, pre-trend, R3, R6, R7)
        own = (sp != "utama") or est in ("H1_utama", "PT_pra_tren", "R3_pembanding_jauh")
        base = r.dasar_Y1_T if own else np.nan
        rows.append(f"{text} & {pp(r.estimasi)} & {ci(r.ci_ri_lo, r.ci_ri_hi)} & {ci(r.ci_boot_lo, r.ci_boot_hi)} & "
                    f"{r.p_ri:.2f} & {int(r.n_urutan)} & {pp(base, 1)} \\\\")
    body = "\n".join([
        "\\begin{tabular}{lcccccc}", "\\toprule",
        " & Estimate & 95\\% CI & 95\\% CI & RI & Sequences & Pre-period \\\\",
        " & (pp) & (RI) & (bootstrap) & $p$-value &  & mean (\\%) \\\\", "\\midrule",
        rows[0], rows[1], "\\addlinespace", "\\multicolumn{7}{l}{\\textit{Robustness}} \\\\", *rows[2:],
        "\\bottomrule", "\\end{tabular}"])
    write("tab_utama.tex", body)


def tab_mech(G: pd.DataFrame) -> None:
    lab = [("P1_darurat", "P1. Emergency phase, months 0--6 (pred.\\ $<0$)", "m"),
           ("P2_rekonstruksi", "Reconstruction phase, months 7--36", "m"),
           ("P2_selisih_rek_dar", "P2. Reconstruction minus emergency (pred.\\ $>0$)", "m"),
           ("S_gabung_bulanan_0_36", "Pooled months 0--36 (descriptive)", "m"),
           ("P3_tetangga_darurat", "P3. Adjacent vs far felt cells, months 0--6 (pred.\\ $>0$)", "m"),
           ("P3_tetangga_Y1", "Adjacent vs far felt cells, H1 outcome", "y"),
           ("P5_terasa_vs_luar_Y1", "P5. Felt vs unshaken ring cells, H1 outcome (pred.\\ $=0$)", "y"),
           ("P5_terasa_vs_luar_darurat", "Felt vs unshaken ring cells, months 0--6", "m"),
           ("M_rawan_Y1", "Conflict-prone cells, H1 outcome", "y"),
           ("M_tidak_rawan_Y1", "Other cells, H1 outcome", "y"),
           ("M_selisih_Y1", "Difference, prone minus other", "y"),
           ("M_selisih_P2", "Moderator of P2: difference, prone minus other (pred.\\ $>0$)", "m"),
           ("D_VI_vs_C", "Band VI (6--7) vs felt", "y"), ("D_VII_vs_C", "Band VII (7--8) vs felt", "y"),
           ("D_VIII_vs_C", "Band VIII+ ($\\geq 8$) vs felt", "y"),
           ("J_state_based", "State-based violence", "y"), ("J_non_state", "Non-state violence", "y"),
           ("J_one_sided", "One-sided violence", "y")]
    U = G[G.spesifikasi == "utama"].set_index("estimand")
    groups = {0: "\\textit{A. Timing (monthly indicator)}", 4: "\\textit{B. Space}",
              8: "\\textit{C. Prior organized violence}", 12: "\\textit{D. Dose (H1 outcome)}",
              15: "\\textit{E. Type of violence (H1 outcome)}"}
    rows = []
    for i, (k, text, kind) in enumerate(lab):
        if i in groups:
            rows += (["\\addlinespace"] if i else []) + [f"\\multicolumn{{7}}{{l}}{{{groups[i]}}} \\\\"]
        r = U.loc[k]
        q = "" if pd.isna(r.q_bh_mekanisme) else f"{r.q_bh_mekanisme:.2f}"
        rows.append(f"{text} & {pp(r.estimasi)} & {ci(r.ci_ri_lo, r.ci_ri_hi)} & {ci(r.ci_boot_lo, r.ci_boot_hi)} & "
                    f"{r.p_ri:.2f} & {q} & {int(r.n_urutan)} \\\\")
    body = "\n".join(["\\begin{tabular}{lcccccc}", "\\toprule",
                      " & Estimate & 95\\% CI & 95\\% CI & RI & BH & Sequences \\\\",
                      " & (pp) & (RI) & (bootstrap) & $p$ & $q$ &  \\\\", "\\midrule", *rows,
                      "\\bottomrule", "\\end{tabular}"])
    write("tab_mekanisme.tex", body)


def tab_indonesia(I: pd.DataFrame, E26: pd.DataFrame, felt_base: float) -> None:
    lab = [("I_H_konflik", "Mass fight reported (primary; 8 episodes)"),
           ("I_PT_pasangan_sebelumnya", "Placebo: preceding wave pair"),
           ("I_F_laporan_gempa", "First stage: earthquake with losses reported"),
           ("I_P4_pencurian", "P4. Theft reported"), ("I_P4_penganiayaan", "P4. Assault reported"),
           ("I_P5_terasa_vs_luar", "P5. Felt vs unshaken villages, mass fight"),
           ("I_R_kematian", "Mass fight with deaths"),
           ("I_S_semua_episode", "All 11 episodes, equal weights"),
           ("I_S_bobot_desa_T", "All 11 episodes, weighted by damaged villages"),
           ("I_R_provinsi_sama", "Comparison villages in the same province"),
           ("I_R_tanpa_padang", "Excluding West Sumatra 2009")]
    U = I.set_index("estimand")
    rows = []
    for i, (k, text) in enumerate(lab):
        if i == 2:
            rows += ["\\addlinespace", "\\multicolumn{7}{l}{\\textit{Other outcomes}} \\\\"]
        if i == 7:
            rows += ["\\addlinespace", "\\multicolumn{7}{l}{\\textit{Secondary samples and robustness}} \\\\"]
        r = U.loc[k].copy()
        if k == "I_PT_pasangan_sebelumnya":   # E26: RI distribution of the placebo statistic itself (log_deviasi)
            e = E26.set_index("estimand").loc["E26_I_PT_pasangan_sebelumnya_RI_sendiri"]
            assert abs(e.estimasi - r.estimasi) < 1e-9
            r["ci_ri_lo"], r["ci_ri_hi"], r["p_ri"] = e.ci_lo, e.ci_hi, e.p_ri
            text = text + "$^{b}$"
        if k == "I_P5_terasa_vs_luar":   # P5 compares felt villages: report their pre-wave mean (g5_12 balance)
            r["dasar_pra_T"] = felt_base
        pv = "$<$0.001" if r.p_ri < 0.001 else (f"{r.p_ri:.3f}" if r.p_ri < 0.01 else f"{r.p_ri:.2f}")   # 3 decimals below 0.01 (never print 0.00)
        rows.append(f"{text} & {pp(r.estimasi)} & {ci(r.ci_ri_lo, r.ci_ri_hi)} & {pv} & "
                    f"[{pp(r.loo_min)}, {pp(r.loo_max)}] & {int(r.n_episode)} & {pp(r.dasar_pra_T, 1)} \\\\")
    body = "\n".join(["\\begin{tabular}{lcccccc}", "\\toprule",
                      " & Estimate & 95\\% CI & RI & Leave-one-out & Episodes & Pre-wave \\\\",
                      " & (pp) & (RI) & $p$ & range (pp) &  & mean (\\%) \\\\", "\\midrule", *rows,
                      "\\bottomrule", "\\end{tabular}"])
    write("tab_indonesia.tex", body)


def tab_sample(B: pd.DataFrame, Q: pd.DataFrame) -> None:
    rows = []
    names = {"log(1 + penduduk 2005)": "log(1 + population, 2005)", "porsi daratan": "Land share",
             "|lintang|": "Absolute latitude", "jarak ke episentrum (km)": "Distance to epicentre (km)"}
    pairs = {"T - C": "Damaging vs felt", "C - R": "Felt vs unshaken ring", "C tetangga - C jauh": "Adjacent vs far felt"}
    for kk, lab in pairs.items():
        rows.append(f"\\multicolumn{{5}}{{l}}{{\\textit{{{lab}}}}} \\\\")
        for _, r in B[B.kontras == kk].iterrows():
            rows.append(f"\\quad {names[r.kovariat]} & {r.rata_A:.2f} & {r.rata_B:.2f} & "
                        f"{r.selisih_dalam_urutan:.2f} & {r.selisih_baku:.2f} \\\\".replace("-", "$-$"))
    body = "\n".join(["\\begin{tabular}{lcccc}", "\\toprule",
                      " & Mean, first & Mean, second & Within-sequence & Standardized \\\\",
                      " & group & group & difference & difference \\\\", "\\midrule", *rows,
                      "\\bottomrule", "\\end{tabular}"])
    write("tab_keseimbangan.tex", body)


def tab_gate(P: pd.DataFrame) -> None:
    g = P[P.estimand == "gabung"].copy()
    pref = [("0.5", "semua", "ind_lp12"), ("0.5", "semua", "any36_all"), ("1", "semua", "ind_lp12"),
            ("1", "semua", "any36_all"), ("0.5", "semua", "count_lp12"), ("1", "semua", "count_lp12"),
            ("0.5", "rawan", "ind_lp12"), ("0.5", "rawan", "any36_all"), ("1", "rawan", "ind_lp12"),
            ("1", "rawan", "any36_all"), ("0.5", "rawan", "count_lp12"), ("1", "rawan", "count_lp12")]
    yl = {"ind_lp12": "Monthly indicator, $\\leq$25 km", "any36_all": "Any event in 36 months",
          "count_lp12": "Monthly count, $\\leq$25 km"}
    rows = []
    g["unit"] = g.unit.astype(str)
    for i, (u, s, y) in enumerate(pref, 1):
        r = g[(g.unit.astype(float).astype(str) == str(float(u))) & (g.sampel == s) & (g.luaran == y)].iloc[0]
        ok = (r.mde_pct_dasar <= 50) and (r.bias_per_se <= 0.25)
        rows.append(f"{i} & {u}$^\\circ$ & {'All' if s == 'semua' else 'Prone'} & {yl[y]} & "
                    f"{r.n_urutan_rata2:.0f} & {r.mde_pct_dasar:.1f} & {r.bias_per_se:.3f} & "
                    f"{'Yes' if ok else 'No'}{' (selected)' if i == 2 else ''} \\\\")
    body = "\n".join(["\\begin{tabular}{clllcccc}", "\\toprule",
                      "Rank & Unit & Cells & Outcome & Sequences & MDE (\\% of & $|$Placebo mean$|$ & Passes \\\\",
                      " & & & & & baseline) & / SE & \\\\", "\\midrule", *rows, "\\bottomrule", "\\end{tabular}"])
    write("tab_gerbang.tex", body)


def tab_honest(H: pd.DataFrame) -> None:
    rows = []
    for _, r in H.iterrows():
        m = "Original" if pd.isna(r.mbar) else f"{r.mbar:.1f}"
        rows.append(f"{m} & {ci(r.lb, r.ub)} \\\\")
    write("tab_honestdid.tex", "\n".join(["\\begin{tabular}{cc}", "\\toprule",
                                          "$\\bar{M}$ & 95\\% robust CI (pp) \\\\", "\\midrule", *rows,
                                          "\\bottomrule", "\\end{tabular}"]))


PROV = {"ID11": "Aceh", "ID12": "North Sumatra", "ID13": "West Sumatra", "ID32": "West Java",
        "ID34": "Yogyakarta", "ID35": "East Java", "ID52": "West Nusa Tenggara", "ID72": "Central Sulawesi",
        "ID81": "Maluku", "ID94": "Papua"}


def tab_episodes(E: pd.DataFrame, PE: pd.DataFrame) -> None:
    sys.path.insert(0, str(PR / "1. dofiles"))
    import indonesia_desain as idd
    S = idd.bangun()
    R = S.rows
    prov = R[R.band == "T"].groupby("e").adm1.agg(lambda x: x.mode().iat[0])
    S.eps["prov"] = prov.reindex(range(len(S.eps))).map(PROV).to_numpy()
    E = E.merge(PE[["ep", "d_konflik", "d_laporan_gempa", "n_T_bersih"]], on="ep").merge(S.eps[["ep", "prov"]], on="ep")
    rows = []
    for _, r in E.iterrows():
        prim = "Yes" if (r["T"] >= 10 and r.horizon_bln >= 6) else "No"
        rows.append(f"{pd.Timestamp(r.start):%Y-%m-%d} & {r.prov} & {r.mag:.1f} & {r.pra}--{r.sesudah} & {r.horizon_bln:.1f} & "
                    f"{int(r['T'])} & {int(r.C)} & {prim} & {pp(r.d_laporan_gempa, 1)} & {pp(r.d_konflik, 1)} \\\\")
    write("tab_episode.tex", "\n".join([
        "\\begin{tabular}{llcccccccc}", "\\toprule",
        "Start & Province & $M$ & Waves & Horizon & Damaging & Felt & Primary & First stage & Mass fight \\\\",
        " & (damaging villages) & & & (months) & villages & villages & & (pp) & (pp) \\\\", "\\midrule", *rows,
        "\\bottomrule", "\\end{tabular}"]))


def tab_influence(P: pd.DataFrame) -> None:
    P = P[P.d_H1.notna()].copy()
    m, n = P.d_H1.mean(), len(P)
    P["loo"] = (m * n - P.d_H1) / (n - 1)
    P["infl"] = (P.loo - m).abs()
    rows = []
    for _, r in P.sort_values("infl", ascending=False).head(5).iterrows():
        country = str(r.place).split(",")[-1].strip()
        dfmt = f"{r.d_H1:.2f}".replace("-", "$-$")
        rows.append(f"{pd.Timestamp(r.time):%Y-%m} & {country} & {r.mag:.1f} & {int(r.n_T)} & {dfmt} & "
                    f"{pp(r.loo)} \\\\")
    write("tab_pengaruh.tex", "\n".join([
        "\\begin{tabular}{llcccc}", "\\toprule",
        "Date & Country & $M$ & Damaging & Sequence & Estimate without \\\\",
        " & & & cells & contrast $d_s$ & this sequence (pp) \\\\", "\\midrule", *rows,
        "\\bottomrule", "\\end{tabular}"]))
    log.info(f"LOO range pp: {100 * P.loo.min():.2f} to {100 * P.loo.max():.2f}; share d=0 {np.mean(P.d_H1 == 0):.3f}")


def tab_explore(X: pd.DataFrame) -> None:
    """Exploratory analyses E1-E12 (log_deviasi.md, 8 Nov 2026)."""
    lab = [("E1_18bln_tanpa_penyesuaian", "E1. Four 18-month windows, unadjusted", "seq"),
           ("E1_18bln_disesuaikan_tren", "E1. Four 18-month windows, linear pre-trend removed", "seq"),
           ("E2_uji_gabungan_bin_pra", "E2. Joint test of the five pre-earthquake bins ($\\chi^2_5$)", "chi"),
           ("E3_RI_tanpa_tumpang_tindih_72bln", "E3. RI with placebo dates $\\geq$ 72 months from actual date", "seq"),
           ("E4_bootstrap_negara", "E4. Bootstrap over countries (percentile)", "ctry"),
           ("E5_pembanding_satu_negara", "E5. Felt cells in the same country only", "seq"),
           ("E6_T_mayoritas_penduduk_VII", "E6. Damaging cells: population majority at MMI $\\geq$ VII", "seq"),
           ("E7_urutan_100rb_terpapar_VII", "E7. Destructive sequences ($\\geq$ 100,000 exposed to MMI $\\geq$ VII)", "seq"),
           ("E8_urutan_3_sel_T", "E8. Sequences with $\\geq$ 3 damaging cells", "seq"),
           ("E10_urutan_jejak_rawan", "E10. Sequences whose footprint had violence in months $-120$ to $-37$", "seq"),
           ("E11_log_jumlah_kejadian", "E11. Log number of events (log points)", "log"),
           ("E12_P4_pencurian_minus_penganiayaan", "E12. Indonesia: theft minus assault (P4)", "ep"),
           ("E23_pembanding_sejarak", "E23. Felt cells no farther from the epicentre than damaging cells", "seq"),
           ("E24_pembanding_pita_VI", "E24. Comparison: MMI VI cells instead of felt cells", "seq"),
           ("E35_H1_indonesia", "E35. Global design, Indonesian sequences only (Indonesian cells)", "seq"),
           ("E37_pratren_indonesia", "E37. Same, pre-trend placebo", "seq"),
           ("E25_rm", "E25. HonestDiD $\\Delta^{RM}$: largest $\\bar{M}$ excluding $-$1.9 / $+$1.9 pp per month", "hd"),
           ("E25_sd", "E25. HonestDiD $\\Delta^{SD}$, $M=0$ (linear trends allowed), pp per month", "hd")]
    U = X.set_index("estimand")
    rows = []
    for k, text, kind in lab:
        if k not in U.index:
            continue
        r = U.loc[k]
        if kind == "hd":
            rows.append(f"{text} & {r.estimasi} & {r.catatan} & & \\\\")
            continue
        if kind == "chi":
            rows.append(f"{text} & {r.estimasi:.2f} & & {r.p_ri:.2f} & \\\\")
        elif kind == "log":
            rows.append(f"{text} & {r.estimasi:.3f} & [{r.ci_lo:.3f}, {r.ci_hi:.3f}] & {r.p_ri:.2f} & {int(r.n)} \\\\"
                        .replace("-", "$-$"))
        else:
            p = "" if pd.isna(r.p_ri) else f"{r.p_ri:.2f}"
            unit = {"ctry": " countries", "ep": " episodes"}.get(kind, "")
            rows.append(f"{text} & {pp(r.estimasi)} & {ci(r.ci_lo, r.ci_hi)} & {p} & {int(r.n)}{unit} \\\\")
    write("tab_eksplorasi.tex", "\n".join(["\\begin{tabular}{lcccc}", "\\toprule",
                                            " & Estimate & 95\\% CI & $p$ & Sequences \\\\", "\\midrule", *rows,
                                            "\\bottomrule", "\\end{tabular}"]))


def honest_rows(H: pd.DataFrame) -> pd.DataFrame:
    """E25 summaries from the fine HonestDiD grid (proportions; monthly baseline 1.92 pp)."""
    rm = H[(H.jenis == "rm") & H.mbar.notna()].sort_values("mbar")
    base = 0.0192
    lo_ok = rm[rm.lb > -base].mbar.max()
    hi_ok = rm[rm.ub < base].mbar.max()
    sd0 = H[(H.jenis == "sd") & (H.mbar == 0)].iloc[0]
    return pd.DataFrame([dict(estimand="E25_rm", estimasi=f"{lo_ok:.2f} / {hi_ok:.2f}", catatan=""),
                         dict(estimand="E25_sd", estimasi="", catatan=ci(sd0.lb, sd0.ub))])


def tab_estimators(A: pd.DataFrame) -> None:
    """Alternative estimators E13-E22 (log_deviasi.md, 8 Nov 2026)."""
    U = A.set_index("estimand")
    groups = [
        ("\\textit{A. Global, stacked regressions (cell $\\times$ sequence and sequence $\\times$ period fixed effects)}", [
            ("E13_global_tumpukan_bobot_klaster_urutan", "Equal weight per sequence, cluster by sequence", "pp"),
            ("E13_global_tumpukan_bobot_klaster_negara", "Equal weight per sequence, cluster by country", "pp"),
            ("E13_global_wcb_negara", "Equal weight per sequence, wild cluster bootstrap by country", "pp"),
            ("E14_global_tumpukan_tanpa_bobot", "Each cell weighted equally, cluster by sequence", "pp"),
            ("E15_global_ppml_jumlah_kejadian", "Poisson (PPML) on event counts, effect in percent", "pct"),
            ("E16_global_dosis_mmi_per_unit", "Dose: per MMI unit, all footprint cells", "pp")]),
        ("\\textit{B. Indonesia, stacked episodes (unit $\\times$ episode and episode $\\times$ wave fixed effects)}", [
            ("E17_indonesia_tumpukan_klaster_episode", "Equal weight per episode, cluster by episode (8)", "pp"),
            ("E17_indonesia_wcb_episode", "Equal weight per episode, wild cluster bootstrap by episode", "pp"),
            ("E17_indonesia_tumpukan_klaster_kab", "Equal weight per episode, cluster by district", "pp"),
            ("E18_indonesia_es_m2", "Event study: two censuses before (reference: one before)", "pp"),
            ("E18_indonesia_es_p0", "Event study: first census after", "pp"),
            ("E18_indonesia_es_p1", "Event study: second census after", "pp")]),
        ("\\textit{C. Indonesia, staggered adoption: villages first shaken at MMI $\\geq$ VII vs never shaken at MMI $\\geq$ VI}", [
            ("E19_CS_never_simple", "Callaway--Sant'Anna, never-treated controls, average", "pp"),
            ("E19_CS_notyet_simple", "Callaway--Sant'Anna, not-yet-treated controls, average", "pp"),
            ("E19_CS_never_ev_Pre_avg", "Callaway--Sant'Anna, average of pre-period coefficients", "pp"),
            ("E20_BJS_tau0", "Borusyak--Jaravel--Spiess, first census after", "pp"),
            ("E20_BJS_tau1", "Borusyak--Jaravel--Spiess, second census after", "pp"),
            ("E20_BJS_rata_rata", "Borusyak--Jaravel--Spiess, average over all post censuses", "pp"),
            ("E20_BJS_pre1", "Borusyak--Jaravel--Spiess, pre-trend coefficient 1", "pp"),
            ("E21_dCdH_Effect_1", "de Chaisemartin--D'Haultf\\oe{}uille, first census after", "pp"),
            ("E21_dCdH_Av_tot_eff", "de Chaisemartin--D'Haultf\\oe{}uille, average total effect", "pp"),
            ("E21_dCdH_Placebo_1", "de Chaisemartin--D'Haultf\\oe{}uille, placebo 1", "pp"),
            ("E22_SA_F0", "Sun--Abraham, first census after", "pp"),
            ("E22_SA_L2", "Sun--Abraham, two censuses before", "pp")])]
    rows = []
    for gi, (title, items) in enumerate(groups):
        rows += (["\\addlinespace"] if gi else []) + [f"\\multicolumn{{4}}{{l}}{{{title}}} \\\\"]
        for k, text, kind in items:
            r = U.loc[k]
            if kind == "pct":
                est = f"{100 * r.b:.0f}".replace("-", "$-$")
                cc = f"[{100 * r.lo:.0f}, {100 * r.hi:.0f}]".replace("-", "$-$")
            else:
                est, cc = pp(r.b), ci(r.lo, r.hi)
            p = "" if pd.isna(r.p) else f"{r.p:.2f}"
            rows.append(f"\\quad {text} & {est} & {cc} & {p} \\\\")
    write("tab_estimator.tex", "\n".join(["\\begin{tabular}{lccc}", "\\toprule",
                                          " & Estimate (pp) & 95\\% CI & $p$ \\\\", "\\midrule", *rows,
                                          "\\bottomrule", "\\end{tabular}"]))


def tab_acled(Gl: pd.DataFrame, Id: pd.DataFrame) -> None:
    """ACLED as outcome (exploratory E27-E34)."""
    rows = ["\\multicolumn{6}{l}{\\textit{A. Global: 0.5$^\\circ$ cells, 33 sequences covered by ACLED, months 0--35 vs $-36$ to $-1$}} \\\\"]
    lab = [("E31_ACLED_global_semua", "All events"), ("E32_ACLED_global_kekerasan_politik", "Political violence"),
           ("E33_ACLED_global_demonstrasi", "Protests and riots"), ("E34_ACLED_global_pra_tren", "Pre-trend placebo, all events")]
    U = Gl.set_index("estimand")
    for k, t in lab:
        r = U.loc[k]
        rows.append(f"\\quad {t} & {pp(r.estimasi)} & {ci(r.ci_ri_lo, r.ci_ri_hi)} & {ci(r.ci_boot_lo, r.ci_boot_hi)} & "
                    f"{pp(r.mean_plasebo)} & {int(r.n_urutan)} \\\\")
    rows += ["\\addlinespace", "\\multicolumn{6}{l}{\\textit{B. Indonesia: village units, 5 episodes, months 0--23 vs $-24$ to $-1$}} \\\\"]
    lab = [("E27_ACLED_semua", "All events"), ("E28_ACLED_kekerasan_kolektif", "Collective violence"),
           ("E29_ACLED_protes", "Protests"), ("E30_ACLED_pra_tren", "Pre-trend placebo, all events")]
    U = Id.set_index("estimand")
    for k, t in lab:
        r = U.loc[k]
        rows.append(f"\\quad {t} & {pp(r.estimasi)} & {ci(r.ci_lo, r.ci_hi)} & [{pp(r.loo_min)}, {pp(r.loo_max)}] & & "
                    f"{int(r.n_episode)} \\\\")
    write("tab_acled.tex", "\n".join(["\\begin{tabular}{lccccc}", "\\toprule",
                                     " & Estimate & 95\\% CI & Bootstrap CI / & Mean of & Sequences / \\\\",
                                     " & (pp) & (RI) & leave-one-out & placebos (pp) & episodes \\\\", "\\midrule",
                                     *rows, "\\bottomrule", "\\end{tabular}"]))


def tab_isolation(Gl: pd.DataFrame, Id: pd.DataFrame) -> None:
    """Isolating the effect of shaking (exploratory E38-E47)."""
    U, V = Gl.set_index("estimand"), Id.set_index("estimand")
    rows = ["\\multicolumn{4}{l}{\\textit{A. Global design}} \\\\"]
    lab = [("E38_2SLS_per_MMI", "Threat 1. 2SLS per MMI unit, instrument: log hypocentral distance", "iv"),
           ("E39_bentuk_tereduksi_jarak", "Threat 1. Damaging vs felt as predicted from distance alone", "c"),
           ("E40_tanpa_tsunami", "Threat 2. Excluding sequences flagged for tsunami potential", "c"),
           ("E41_tanpa_covid", "Threat 2. Excluding sequences whose window overlaps 2020--21", "c"),
           ("E42_indonesia_tanpa_aceh_nias", "Threat 2. Indonesian sequences, excluding Aceh 2004 and Nias 2005", "c"),
           ("E43_pembanding_dicocokkan", "Threat 3. Matched felt cells (country, conflict history, population)", "c"),
           ("E44_pelaporan_src", "Threat 4. Change in sources per event (number)", "rep"),
           ("E44_pelaporan_prec", "Threat 4. Change in share of precisely located events", "rep")]
    for k, t, kind in lab:
        r = U.loc[k]
        est = f"{r.estimasi:.2f}".replace("-", "$-$") if kind == "rep" and "src" in k else pp(r.estimasi)
        cc = (f"[{r.ci_lo:.2f}, {r.ci_hi:.2f}]".replace("-", "$-$") if kind == "rep" and "src" in k
              else ci(r.ci_lo, r.ci_hi))
        rows.append(f"\\quad {t} & {est} & {cc} & {int(r.n)} \\\\")
    rows += ["\\addlinespace", "\\multicolumn{4}{l}{\\textit{B. Indonesian villages (PODES)}} \\\\"]
    lab = [("E45_2SLS_per_MMI_desa", "Threat 1. 2SLS per MMI unit, instrument: log hypocentral distance"),
           ("E46_tanpa_lombok_palu", "Threat 2. Excluding Lombok and Palu 2018 (post census in 2021)"),
           ("E46_tanpa_desa_pesisir_palu", "Threat 2. Excluding coastal villages of Palu 2018 (tsunami)"),
           ("E47_pembanding_dicocokkan", "Threat 3. Matched felt villages (province, fight history, population)")]
    for k, t in lab:
        r = V.loc[k]
        rows.append(f"\\quad {t} & {pp(r.estimasi)} & {ci(r.ci_lo, r.ci_hi)} & {int(r.n)} \\\\")
    write("tab_isolasi.tex", "\n".join(["\\begin{tabular}{lccc}", "\\toprule",
                                       " & Estimate & 95\\% CI & Sequences / episodes \\\\", " & (pp) & & (villages for 2SLS) \\\\",
                                       "\\midrule", *rows, "\\bottomrule", "\\end{tabular}"]))


def fig_event(G: pd.DataFrame) -> None:
    U = G[(G.spesifikasi == "utama") & G.estimand.str.startswith("ES_")].copy()
    U["b"] = U.estimand.str[3:].astype(int)
    U = pd.concat([U, pd.DataFrame([dict(b=-1, estimasi=0.0, ci_ri_lo=0.0, ci_ri_hi=0.0)])]).sort_values("b")
    x = U.b * 6 + 2.5
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    ax.axhline(0, color=MUTED, lw=0.8)
    ax.axvline(-0.5, color=MUTED, lw=0.8, ls="--")
    ax.errorbar(x, 100 * U.estimasi, yerr=[100 * (U.estimasi - U.ci_ri_lo), 100 * (U.ci_ri_hi - U.estimasi)],
                fmt="o", color=INK, ecolor=ACC, elinewidth=1.2, capsize=2, ms=4)
    ax.set_xlabel("Months since main shock (6-month bins; reference: months $-6$ to $-1$)")
    ax.set_ylabel("Damaging minus felt cells (pp)")
    ax.set_xticks(range(-36, 37, 6))
    fig.tight_layout()
    fig.savefig(FG / "fig_studi_peristiwa.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def fig_coef(G: pd.DataFrame, I: pd.DataFrame) -> None:
    items = [("utama", "H1_utama", "H1: damaging vs felt (global)"),
             ("utama", "R1_lp12_Y1", "R1: located within 25 km"),
             ("utama", "R2_lp12_bulanan_0_36", "R2. Monthly indicator, located within 25 km, months 0--36$^{a}$"),
           ("utama", "R3_pembanding_jauh", "R3: far felt cells only"),
             ("utama", "R4_bobot_penduduk", "R4: population-weighted"),
             ("utama", "R5_era_atlas", "R5a: Atlas era"),
             ("R6_sel_1_derajat", "H1_utama", "R6: 1-degree cells"),
             ("R7_semua_negara", "H1_utama", "R7: all countries")]
    rows = []
    for sp, k, lab in items:
        r = G[(G.spesifikasi == sp) & (G.estimand == k)].iloc[0]
        rows.append((lab, r.estimasi / r.dasar_Y1_T, r.ci_ri_lo / r.dasar_Y1_T, r.ci_ri_hi / r.dasar_Y1_T))
    r = I.set_index("estimand").loc["I_H_konflik"]
    rows.append(("Indonesia: mass fight (PODES)", r.estimasi / r.dasar_pra_T, r.ci_ri_lo / r.dasar_pra_T,
                 r.ci_ri_hi / r.dasar_pra_T))
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    y = np.arange(len(rows))[::-1]
    ax.axvline(0, color=MUTED, lw=0.8)
    for yi, (lab, e, lo, hi) in zip(y, rows):
        ax.plot([100 * lo, 100 * hi], [yi, yi], color=ACC, lw=1.4)
        ax.plot(100 * e, yi, "o", color=INK, ms=4)
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in rows])
    ax.set_xlabel("Effect relative to the pre-period mean (%), with 95% RI interval")
    fig.tight_layout()
    fig.savefig(FG / "fig_koefisien.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def fig_map(Q: pd.DataFrame, per: pd.DataFrame) -> None:
    w = gpd.read_file(f"zip://{NE}")
    Q = Q.merge(per[["seq_id", "d_H1"]], on="seq_id")
    use = Q[Q.d_H1.notna()]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    w.plot(ax=ax, color="#e6eaee", edgecolor="#c5ccd3", lw=0.3)
    ax.scatter(use.lon, use.lat, s=6 + 3 * np.sqrt(use.n_T), color=ACC, alpha=0.75, edgecolor=INK, lw=0.3)
    ax.set_xlim(-180, 180)
    ax.set_ylim(-60, 80)
    ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(FG / "fig_peta_urutan.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def main() -> None:
    G = pd.read_csv(TB / "g4_01_estimasi_global.csv")
    I = pd.read_csv(TB / "g4_02_estimasi_indonesia.csv")
    tab_main(G)
    tab_mech(G)
    bal = pd.read_csv(TB / "g5_12_keseimbangan.csv").set_index("variabel")
    tab_indonesia(I, pd.read_csv(TB / "g5_05_eksplorasi_lanjutan.csv"),
                  float(bal.loc["Mass fight in the pre-wave year", "rata_C"]))
    tab_sample(pd.read_csv(TB / "g2_03_keseimbangan_global.csv"), pd.read_csv(TB / "g2_03_urutan_global.csv"))
    tab_gate(pd.read_csv(TB / "g2_02_pilihan_daya_global.csv"))
    tab_honest(pd.read_csv(TB / "g5_01_honestdid.csv"))
    tab_episodes(pd.read_csv(TB / "g2_04_episode_indonesia.csv"), pd.read_csv(TB / "g4_02_per_episode.csv"))
    per = pd.read_csv(TB / "g4_01_per_urutan.csv")
    tab_influence(per)
    g9 = pd.read_csv(TB / "g5_09_global_indonesia.csv").rename(columns={"ci_ri_lo": "ci_lo", "ci_ri_hi": "ci_hi",
                                                                        "n_urutan": "n"})
    tab_explore(pd.concat([pd.read_csv(TB / "g5_02_eksplorasi.csv"), pd.read_csv(TB / "g5_05_eksplorasi_lanjutan.csv"), g9,
                           honest_rows(pd.read_csv(TB / "g5_06_honestdid_halus.csv"))], ignore_index=True))
    tab_estimators(pd.read_csv(TB / "g5_04_estimator_alternatif.csv"))
    tab_acled(pd.read_csv(TB / "g5_08_acled_global.csv"), pd.read_csv(TB / "g5_07_acled_indonesia.csv"))
    tab_isolation(pd.read_csv(TB / "g5_10_isolasi_global.csv"), pd.read_csv(TB / "g5_11_isolasi_indonesia.csv"))
    fig_event(G)
    fig_coef(G, I)
    fig_map(pd.read_csv(TB / "g2_03_urutan_global.csv"), per)
    log.info("done")


if __name__ == "__main__":
    main()
