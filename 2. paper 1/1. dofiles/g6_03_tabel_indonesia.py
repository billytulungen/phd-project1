"""
g6_03_tabel_indonesia.py
------------------------
Tabel dan gambar untuk naskah Indonesia (keputusan 14, 8 Nov 2026) dari keluaran yang sudah ada; tidak ada estimasi
baru. Angka dalam poin persen (pp) = 100 x estimasi. Interval 95% dari inferensi randomisasi (RI) atas pasangan
gelombang plasebo, kecuali disebut lain.

Input : 5. output/tables/{g4_02_estimasi_indonesia, g5_04_estimator_alternatif, g5_05_eksplorasi_lanjutan,
        g5_07_acled_indonesia, g5_11_isolasi_indonesia, g5_12_dgp_linimasa, g5_12_dgp_indonesia,
        g5_12_keseimbangan, g5_13_wasit_indonesia, g5_13_per_episode, g5_13_bantuan, g5_13_covid,
        g5_14_wasit_sisa}.csv
Output: 5. output/tables/tab_id_{linimasa,keseimbangan,ancaman,estimator,acled,per_episode,tren,mekanisme}.tex,
        5. output/figures/fig_id_linimasa.pdf
"""
import logging
import sys
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PR = Path("/Users/billytulungen/PhD Project/2. paper 1")
TB, FG = PR / "5. output" / "tables", PR / "5. output" / "figures"
PROV = {"ID11": "Aceh", "ID12": "North Sumatra", "ID13": "West Sumatra", "ID32": "West Java",
        "ID34": "Yogyakarta", "ID35": "East Java", "ID52": "West Nusa Tenggara", "ID72": "Central Sulawesi",
        "ID81": "Maluku", "ID94": "Papua"}
EPNAME = {64: "Yogyakarta", 84: "West Sumatra", 121: "Aceh", 128: "Lombok", 129: "Palu", 148: "West Java",
          149: "Maluku", 150: "North Sumatra"}       # one name per primary episode, as in the text
COVID = (pd.Timestamp("2020-03-01"), pd.Timestamp("2021-12-31"))
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g6_03_tabel_indonesia.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g6_03")
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
INK, MUTED, ACC, WARM = "#2b3a4a", "#8a97a6", "#3d6f8e", "#c9a66b"


def pp(x: float, d: int = 2) -> str:
    if pd.isna(x):
        return ""
    v = round(100 * x, d) + 0.0          # + 0.0 turns -0.0 into 0.0
    return f"{v:.{d}f}".replace("-", "$-$")


def fp(p: float) -> str:
    """p-value: two decimals, three below 0.01."""
    if pd.isna(p):
        return ""
    return "$<$0.001" if p < 0.001 else (f"{p:.3f}" if p < 0.01 else f"{p:.2f}")


def ci(lo: float, hi: float, d: int = 2) -> str:
    return f"[{pp(lo, d)}, {pp(hi, d)}]"


def num(x: float, d: int = 1) -> str:
    return f"{x:.{d}f}".replace("-", "$-$")


def write(name: str, body: str) -> None:
    (TB / name).write_text(body)
    log.info(f"wrote {name}")


def tab_timeline(L: pd.DataFrame) -> None:
    rows = []
    for _, r in L.iterrows():
        yes = lambda b: "Yes" if b else "No"  # noqa: E731
        rows.append(f"{r.tanggal} & {PROV.get(r.provinsi, r.provinsi)} & {yes(r.utama)} & {r.gel_pra}--{r.gel_sesudah} & "
                    f"[{num(r.pra_dari)}, {num(r.pra_sampai)}] & [{num(r.sesudah_dari)}, {num(r.sesudah_sampai)}] & "
                    f"{yes(r.gempa_di_ingatan_bencana)} & {yes(r.covid_pra or r.covid_sesudah)} \\\\")
    write("tab_id_linimasa.tex", "\n".join([
        "\\begin{tabular}{llccccccc}", "\\toprule",
        "Earthquake & Province & Primary & Census & \\multicolumn{2}{c}{Mass-fight recall window} & Quake inside & Window \\\\",
        "\\cmidrule(lr){5-6}", " & & & pair & before & after & disaster recall & overlaps \\\\",
        " & & & & (months) & (months) & of census after & COVID-19 \\\\", "\\midrule", *rows,
        "\\bottomrule", "\\end{tabular}"]))


def fig_timeline(L: pd.DataFrame) -> None:
    L = L[L.utama].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(6.5, 3.2))
    for i, r in L.iterrows():
        y = len(L) - 1 - i
        t = pd.Timestamp(r.tanggal)
        a, b = ((COVID[0] - t).days / 30.44, (COVID[1] - t).days / 30.44)
        if b > -48 and a < 40:
            ax.barh(y, min(b, 40) - max(a, -48), left=max(a, -48), height=0.8, color=WARM, alpha=0.35, lw=0)
        ax.barh(y, r.pra_sampai - r.pra_dari, left=r.pra_dari, height=0.4, color=MUTED)
        ax.barh(y, r.sesudah_sampai - r.sesudah_dari, left=r.sesudah_dari, height=0.4, color=ACC)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_yticks(range(len(L)))
    ax.set_yticklabels([f"{PROV.get(p, p)} {str(d)[:4]}" for p, d in zip(L.provinsi[::-1], L.tanggal[::-1])])
    ax.set_xlim(-48, 40)
    ax.set_xlabel("Months relative to the earthquake")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=MUTED, label="Recall window, census before"),
                       Patch(color=ACC, label="Recall window, census after"),
                       Patch(color=WARM, alpha=0.35, label="COVID-19 period (Mar 2020 to Dec 2021)")],
              frameon=False, fontsize=7, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3)
    fig.tight_layout()
    fig.savefig(FG / "fig_id_linimasa.pdf", metadata={"CreationDate": None})
    plt.close(fig)
    log.info("wrote fig_id_linimasa.pdf")


def tab_balance(B: pd.DataFrame) -> None:
    rows = []
    for _, r in B.iterrows():
        d = 1 if "km" in r.variabel else 3
        rows.append(f"{r.variabel} & {num(r.rata_T, d)} & {num(r.rata_C, d)} & {num(r.beda_standar, 2)} & {int(r.n_episode)} \\\\")
    write("tab_id_keseimbangan.tex", "\n".join([
        "\\begin{tabular}{lcccc}", "\\toprule",
        " & Damaging & Felt & Standardized & Episodes \\\\", " & villages & villages & difference & \\\\", "\\midrule",
        *rows, "\\bottomrule", "\\end{tabular}"]))


def tab_threats(I, X5, X11, X12, A, X13, CV, X14) -> None:
    U = {**{k: ("ri", r) for k, r in I.set_index("estimand").iterrows()},
         **{k: ("x", r) for k, r in X5.set_index("estimand").iterrows()},
         **{k: ("x", r) for k, r in X11.set_index("estimand").iterrows()},
         **{k: ("x", r) for k, r in X12.set_index("estimand").iterrows()},
         **{k: ("x", r) for k, r in X13.set_index("estimand").iterrows()},
         **{k: ("x", r) for k, r in CV.set_index("estimand").iterrows()},
         **{k: ("x", r) for k, r in X14.set_index("estimand").iterrows()},
         **{k: ("a", r) for k, r in A.set_index("estimand").iterrows()}}
    groups = [
        ("A. Reference", [("I_H_konflik", "Primary estimate (pre-specified)"),
                          ("E58a_bobot_desa_T", "Primary sample, episodes weighted by damaging villages")]),
        ("B. Unobserved differences between damaging and felt villages", [
            ("E26_I_PT_pasangan_sebelumnya_RI_sendiri", "Placebo: same comparison in the preceding census pair"),
            ("E54a_estimasi_minus_plasebo", "Primary minus placebo, episodes with a preceding pair$^{e}$"),
            ("E18_indonesia_es_m2", "Stacked event study: two censuses before, relative to one before$^{c}$"),
            ("E58c_cocok_penduduk_2005", "Felt villages matched on province, fight history and 2005 population"),
            ("E47_pembanding_dicocokkan", "Same, matched on mean population of the 2005--2011 censuses"),
            ("I_R_provinsi_sama", "Felt villages in the same province only"),
            ("E58b_bukan_pesisir", "Non-coastal damaging and felt villages only"),
            ("E58b_standar_pesisir", "Felt villages reweighted to the coastal share of damaging villages")]),
        ("C. Coincident shocks and census timing", [
            ("E50_tanpa_covid", "Episodes whose recall windows avoid COVID-19 (Yogyakarta, West Sumatra, Aceh)"),
            ("E46_tanpa_lombok_palu", "Excluding Lombok and Palu 2018"),
            ("E46_tanpa_desa_pesisir_palu", "Excluding coastal villages of Palu 2018 (tsunami)"),
            ("I_R_tanpa_padang", "Excluding West Sumatra 2009 (2011 nagari questionnaire)"),
            ("E57_pasangan_2018_2021", "Census pair 2018--2021 on other earthquakes' villages$^{f}$"),
            ("E57_pasangan_2021_2024", "Census pair 2021--2024 on other earthquakes' villages$^{f}$")]),
        ("D. Measurement of exposure and outcome", [
            ("E45_2SLS_per_MMI_desa", "2SLS per MMI unit, instrument: log hypocentral distance$^{d}$"),
            ("E49_kontras_conf_kosong", "Change in missing mass-fight answers"),
            ("E51_tahap_pertama_gempa_dalam_ingatan", "First stage, episodes inside the disaster recall window"),
            ("I_R_kematian", "Mass fight with deaths"),
            ("E53_satu_desa_pra_sesudah", "Units with one member village in both censuses")]),
        ("E. Spillovers", [("I_P5_terasa_vs_luar", "Felt villages vs villages outside the felt area")])]
    rows = []
    for gi, (title, items) in enumerate(groups):
        rows += (["\\addlinespace"] if gi else []) + [f"\\multicolumn{{4}}{{l}}{{\\textit{{{title}}}}} \\\\"]
        for k, text in items:
            src, r = U[k]
            if src == "ri":
                est, cc, n = r.estimasi, (r.ci_ri_lo, r.ci_ri_hi), r.n_episode
            elif src == "a":
                est, cc, n = r.b, (r.lo, r.hi), 8
            else:
                est, cc = r.estimasi, (r.ci_lo, r.ci_hi)
                n = r.n_episode if "n_episode" in r and pd.notna(r.get("n_episode")) else r.get("n")
            if k == "E45_2SLS_per_MMI_desa":
                n = 8
            rows.append(f"\\quad {text} & {pp(est)} & {ci(*cc)} & {int(n)} \\\\")
    write("tab_id_ancaman.tex", "\n".join(["\\begin{tabular}{lccc}", "\\toprule",
                                         " & Estimate (pp) & 95\\% CI & Episodes \\\\", "\\midrule", *rows,
                                         "\\bottomrule", "\\end{tabular}"]))


def tab_estimators(A: pd.DataFrame, X14: pd.DataFrame) -> None:
    X = X14.set_index("estimand")
    extra = pd.DataFrame([
        dict(estimand="E58d_jk", b=X.loc["E58d_jackknife_episode_CV3", "estimasi"],
             lo=X.loc["E58d_jackknife_episode_CV3", "ci_lo"], hi=X.loc["E58d_jackknife_episode_CV3", "ci_hi"],
             p=X.loc["E58d_jackknife_episode_CV3", "p_ri"]),
        dict(estimand="E58d_fisher", b=X.loc["E58_ref_utama", "estimasi"], lo=X.loc["E58_ref_utama", "fisher_lo"],
             hi=X.loc["E58_ref_utama", "fisher_hi"], p=X.loc["E58_ref_utama", "p_ri"])])
    U = pd.concat([A, extra]).set_index("estimand")
    groups = [
        ("A. Stacked episodes (unit $\\times$ episode and episode $\\times$ census fixed effects)", [
            ("E17_indonesia_tumpukan_klaster_episode", "Equal weight per episode, cluster by episode (8)"),
            ("E17_indonesia_wcb_episode", "Equal weight per episode, wild cluster bootstrap by episode"),
            ("E17_indonesia_tumpukan_klaster_kab", "Equal weight per episode, cluster by district"),
            ("E58d_jk", "Equal-weight mean, jackknife over episodes ($t_7$)"),
            ("E58d_fisher", "Equal-weight mean, randomization test inverted (Fisher)"),
            ("E18_indonesia_es_m2", "Event study: two censuses before (reference: one before)"),
            ("E18_indonesia_es_p0", "Event study: first census after"),
            ("E18_indonesia_es_p1", "Event study: second census after")]),
        ("B. Staggered adoption: villages first shaken at MMI $\\geq$ VII vs never shaken at MMI $\\geq$ VI", [
            ("E19_CS_never_simple", "Callaway--Sant'Anna, never-treated controls, average"),
            ("E19_CS_notyet_simple", "Callaway--Sant'Anna, not-yet-treated controls, average"),
            ("E19_CS_never_ev_Tm3", "Callaway--Sant'Anna, three censuses before"),
            ("E19_CS_never_ev_Tm2", "Callaway--Sant'Anna, two censuses before"),
            ("E19_CS_never_ev_Tm1", "Callaway--Sant'Anna, one census before"),
            ("E20_BJS_tau0", "Borusyak--Jaravel--Spiess, first census after"),
            ("E20_BJS_rata_rata", "Borusyak--Jaravel--Spiess, average over all post censuses"),
            ("E21_dCdH_Effect_1", "de Chaisemartin--D'Haultf\\oe{}uille, first census after"),
            ("E21_dCdH_Av_tot_eff", "de Chaisemartin--D'Haultf\\oe{}uille, average total effect"),
            ("E21_dCdH_Placebo_1", "de Chaisemartin--D'Haultf\\oe{}uille, placebo 1"),
            ("E22_SA_F0", "Sun--Abraham, first census after"),
            ("E22_SA_L5", "Sun--Abraham, five censuses before"),
            ("E22_SA_L4", "Sun--Abraham, four censuses before"),
            ("E22_SA_L3", "Sun--Abraham, three censuses before"),
            ("E22_SA_L2", "Sun--Abraham, two censuses before")])]
    rows = []
    for gi, (title, items) in enumerate(groups):
        rows += (["\\addlinespace"] if gi else []) + [f"\\multicolumn{{4}}{{l}}{{\\textit{{{title}}}}} \\\\"]
        for k, text in items:
            r = U.loc[k]
            rows.append(f"\\quad {text} & {pp(r.b)} & {ci(r.lo, r.hi)} & {fp(r.p)} \\\\")
    write("tab_id_estimator.tex", "\n".join(["\\begin{tabular}{lccc}", "\\toprule",
                                           " & Estimate (pp) & 95\\% CI & $p$ \\\\", "\\midrule", *rows,
                                           "\\bottomrule", "\\end{tabular}"]))


def tab_acled(Id: pd.DataFrame) -> None:
    lab = [("E27_ACLED_semua", "All events"), ("E28_ACLED_kekerasan_kolektif", "Collective violence"),
           ("E29_ACLED_protes", "Protests"), ("E30_ACLED_pra_tren", "Pre-trend placebo, all events")]
    U = Id.set_index("estimand")
    rows = []
    for k, t in lab:
        r = U.loc[k]
        rows.append(f"{t} & {pp(r.estimasi)} & {ci(r.ci_lo, r.ci_hi)} & [{pp(r.loo_min)}, {pp(r.loo_max)}] & "
                    f"{int(r.n_episode)} \\\\")
    write("tab_id_acled.tex", "\n".join(["\\begin{tabular}{lcccc}", "\\toprule",
                                       " & Estimate (pp) & 95\\% CI (RI) & Leave-one-out (pp) & Episodes \\\\",
                                       "\\midrule", *rows, "\\bottomrule", "\\end{tabular}"]))


def tab_per_episode(PE: pd.DataFrame) -> None:
    rows = []
    for _, r in PE.iterrows():
        rows.append(f"{EPNAME[int(r.ep)]} {str(r.tanggal)[:4]} & {r.pasangan.replace('-', '--')} & "
                    f"{int(r.n_T):,} & {int(r.n_C):,} & {pp(r.dY_T)} & {pp(r.dY_C)} & {pp(r.kontras)} & "
                    f"{pp(r.plasebo_sebelumnya)} & {pp(r.tahap_pertama)} & [{pp(r.nonaktual_min)}, "
                    f"{pp(r.nonaktual_maks)}] & {int(r.peringkat_aktual)} of {int(r.n_pasangan_nonaktual) + 1} \\\\")
    write("tab_id_per_episode.tex", "\n".join([
        "\\begin{tabular}{llrrrrrrrcc}", "\\toprule",
        "Earthquake & Census & Damaging & Felt & $\\Delta$ fight & $\\Delta$ fight & Contrast & Placebo & First & "
        "Other pairs & Rank of \\\\",
        " & pair & villages & villages & damaging & felt & & & stage & (min, max) & actual \\\\", "\\midrule", *rows,
        "\\bottomrule", "\\end{tabular}"]))


def tab_trend(X13: pd.DataFrame, base: float) -> None:
    U = X13.set_index("estimand")
    rows = []
    for M in ("0", "0.5", "1", "1.5", "2"):
        r = U.loc[f"E54b_magnitudo_relatif_M{M}"]
        rows.append(f"{M} & [{pp(r.loo_min)}, {pp(r.loo_max)}] & {ci(r.ci_lo, r.ci_hi)} & "
                    f"{round(100 * r.ci_hi / base):d}\\% \\\\")
    write("tab_id_tren.tex", "\n".join([
        "\\begin{tabular}{cccc}", "\\toprule",
        "$M$ & Identified set (pp) & 95\\% CI (pp) & Upper bound \\\\",
        " & & & relative to baseline \\\\", "\\midrule", *rows, "\\bottomrule", "\\end{tabular}"]))


def tab_reversal(X15: pd.DataFrame, C15: pd.DataFrame) -> None:
    """E59: placebo-pair contrasts, reversal of pre-wave gaps, 2011-2014 wording change (g5_15)."""
    U = X15.set_index("estimand")
    lab = [("E59a_plasebo_sebelum_gempa", "Census pairs before the earthquake"),
           ("E59a_plasebo_semua", "All census pairs except the actual one"),
           ("E59b_kemiringan_kontras_atas_beda_pra", "Slope on the gap in the census before$^{a}$"),
           ("E59b_ref_kontras_utama", "Primary estimate"),
           ("E59b_kontras_strata_pra", "Same report in the census before$^{b}$"),
           ("E59c_perubahan_kata_2011_2014", "Wording change: 2011--2014 minus other pairs$^{c}$")]
    rows = []
    for k, text in lab:
        r = U.loc[k]
        if k.startswith("E59b_kemiringan"):
            est, cc = num(r.estimasi, 2), f"[{num(r.ci_lo, 2)}, {num(r.ci_hi, 2)}]"
        else:
            est, cc = pp(r.estimasi), (ci(r.ci_lo, r.ci_hi) if pd.notna(r.ci_lo) else "")
        cells = int(r.n_sel) if k.startswith("E59a") or k.startswith("E59b_kemiringan") else ""
        rows.append(f"{text} & {est} & {cc} & {fp(r.p)} & {int(r.n_episode)} & {cells} \\\\")
    write("tab_id_pembalikan.tex", "\n".join([
        "\\begin{tabular}{lccccc}", "\\toprule",
        " & Estimate & 95\\% CI & $p$ & Episodes & Census \\\\", " & & & & & pairs \\\\", "\\midrule", *rows,
        "\\bottomrule", "\\end{tabular}"]))
    A = C15[C15.posisi == "aktual"]
    rows = [f"{EPNAME[int(r.ep)]} & {r.pasangan.replace('-', '--')} & {pp(r.beda_level_pra)} & {pp(r.kontras)} & "
            f"{pp(r.kontras_strata_pra)} \\\\" for _, r in A.iterrows()]
    write("tab_id_pembalikan_ep.tex", "\n".join([
        "\\begin{tabular}{llccc}", "\\toprule",
        "Earthquake & Census & Gap in the & Contrast & Contrast, same \\\\",
        " & pair & census before & & report before \\\\", "\\midrule", *rows, "\\bottomrule", "\\end{tabular}"]))


def tab_validation(V: pd.DataFrame) -> None:
    """E61: census mass-fight reports against news-based conflict records (g5_17)."""
    U = V.set_index(["sumber", "x", "fe"])
    spec = [("SNPK", "x_any", "At least one conflict incident"), ("SNPK", "x_log", "log(1 + conflict incidents)"),
            ("ACLED", "x_any", "At least one event"), ("ACLED", "x_viol", "At least one violent event")]
    fe = {"SNPK": ("prov_x_wave", "kec_plus_prov_x_wave"), "ACLED": ("prov_x_wave", "unit_plus_prov_x_wave")}
    rows, cur = [], None
    for src, x, text in spec:
        if src != cur:
            head = ("Panel A. SNPK, subdistrict $\\times$ census (2008, 2011, 2014)" if src == "SNPK"
                    else "Panel B. ACLED, village unit $\\times$ census (2018, 2021, 2024)")
            rows += (["\\addlinespace"] if cur else []) + [f"\\multicolumn{{3}}{{l}}{{\\textit{{{head}}}}} \\\\"]
            cur = src
        a, b = U.loc[(src, x, fe[src][0])], U.loc[(src, x, fe[src][1])]
        rows.append(f"\\quad {text} & {pp(a.b)} ({pp(a.se)}) & {pp(b.b)} ({pp(b.se)}) \\\\")
        if x in ("x_log", "x_viol"):
            rows.append(f"\\quad Mean of outcome (\\%); observations; districts & \\multicolumn{{2}}{{c}}"
                        f"{{{pp(a.mean_y)}; {int(a.N):,}; {int(a.ncl)}}} \\\\")
    write("tab_id_validasi.tex", "\n".join([
        "\\begin{tabular}{lcc}", "\\toprule",
        " & Across units & Within units \\\\", " & (province $\\times$ census FE) & (+ unit FE) \\\\",
        "\\midrule", *rows, "\\bottomrule", "\\end{tabular}"]))


def tab_mechanisms(AD: pd.DataFrame, X13: pd.DataFrame) -> None:
    lab = {"aid_comm": "Aid from residents", "aid_vgov": "Aid from village government",
           "aid_kab": "Aid from district government", "aid_prov": "Aid from provincial government",
           "aid_center": "Aid from central government", "aid_nongov": "Aid from non-government sources",
           "dis_any": "Any disaster with losses (past 3 years)", "aid_worst_eq": "Worst disaster was an earthquake"}
    A = AD[(AD.bagian == "E56a") & (AD.ukuran == "level_sesudah")]
    rows = ["\\multicolumn{5}{l}{\\textit{A. Disaster relief reported in the census after (share of villages)}} \\\\",
            " & \\multicolumn{2}{c}{Yogyakarta 2006 (2008)} & \\multicolumn{2}{c}{West Sumatra 2009 (2011)} \\\\",
            " & Damaging & Felt & Damaging & Felt \\\\"]
    for k, t in lab.items():
        a = A[(A.butir == k) & (A.ep == 64)]
        b = A[(A.butir == k) & (A.ep == 84)]
        f = lambda d, c: num(d[c].iat[0], 2) if len(d) else ""  # noqa: E731
        rows.append(f"\\quad {t} & {f(a, 'rata_T')} & {f(a, 'rata_C')} & {f(b, 'rata_T')} & {f(b, 'rata_C')} \\\\")
    B = AD[AD.bagian == "E56b"]
    rows += ["\\addlinespace",
             "\\multicolumn{5}{l}{\\textit{B. Change in mass fights, damaging villages by government aid, relative to "
             "felt villages (pp)}} \\\\",
             " & \\multicolumn{2}{c}{Yogyakarta 2006} & \\multicolumn{2}{c}{West Sumatra 2009} \\\\",
             " & Estimate & Villages & Estimate & Villages \\\\"]
    for k, t in (("T_bantuan_pemerintah_vs_C", "Damaging, with government aid"),
                 ("T_tanpa_bantuan_pemerintah_vs_C", "Damaging, without government aid")):
        a, b = B[(B.ukuran == k) & (B.ep == 64)].iloc[0], B[(B.ukuran == k) & (B.ep == 84)].iloc[0]
        g = lambda r: f"{pp(r.beda)} {ci(r.ci_lo, r.ci_hi)}" if pd.notna(r.beda) else "--"  # noqa: E731
        rows.append(f"\\quad {t} & {g(a)} & {int(a.n_T)} & {g(b)} & {int(b.n_T)} \\\\")
    U = X13.set_index("estimand")
    rows += ["\\addlinespace",
             "\\multicolumn{5}{l}{\\textit{C. Change in mass fights by reported cause, damaging vs felt (pp), seven "
             "episodes with a census before from 2008}} \\\\",
             " & Estimate & 95\\% CI (RI) & $p$ (RI) & \\\\"]
    for c, t in (("prop", "Property"), ("power", "Power"), ("love", "Romance"), ("ideo", "Ideology or belief"),
                 ("crowd", "Crowds or sport"), ("oth", "Other")):
        r = U.loc[f"E56c_sebab_{c}"]
        rows.append(f"\\quad {t} & {pp(r.estimasi)} & {ci(r.ci_lo, r.ci_hi)} & {r.p_ri:.2f} & \\\\")
    write("tab_id_mekanisme.tex", "\n".join(["\\begin{tabular}{lcccc}", "\\toprule", *rows, "\\bottomrule",
                                             "\\end{tabular}"]))


def main() -> None:
    L = pd.read_csv(TB / "g5_12_dgp_linimasa.csv")
    tab_timeline(L)
    fig_timeline(L)
    tab_balance(pd.read_csv(TB / "g5_12_keseimbangan.csv"))
    A = pd.read_csv(TB / "g5_04_estimator_alternatif.csv")
    X13 = pd.read_csv(TB / "g5_13_wasit_indonesia.csv")
    X14 = pd.read_csv(TB / "g5_14_wasit_sisa.csv")
    tab_threats(pd.read_csv(TB / "g4_02_estimasi_indonesia.csv"), pd.read_csv(TB / "g5_05_eksplorasi_lanjutan.csv"),
                pd.read_csv(TB / "g5_11_isolasi_indonesia.csv"), pd.read_csv(TB / "g5_12_dgp_indonesia.csv"), A,
                X13, pd.read_csv(TB / "g5_13_covid.csv"), X14)
    tab_per_episode(pd.read_csv(TB / "g5_13_per_episode.csv"))
    I = pd.read_csv(TB / "g4_02_estimasi_indonesia.csv").set_index("estimand")
    tab_trend(X13, float(I.loc["I_H_konflik", "dasar_pra_T"]))         # pre-earthquake mean, damaging villages
    tab_mechanisms(pd.read_csv(TB / "g5_13_bantuan.csv"), X13)
    tab_estimators(A, X14)
    tab_acled(pd.read_csv(TB / "g5_07_acled_indonesia.csv"))
    tab_reversal(pd.read_csv(TB / "g5_15_artefak.csv"), pd.read_csv(TB / "g5_15_artefak_sel.csv"))
    tab_validation(pd.read_csv(TB / "g5_17_validasi.csv"))


if __name__ == "__main__":
    main()
