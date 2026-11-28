"""
p45_tabel_naskah.py  (v2_fable; tables, figures and in-text numbers of the v5 manuscript)
-------------------
Reads the result files of p29, p34, p39, p40, p41, p42, p43, p44 and d38 and writes every table body, two figures and
a macro file with every number quoted in the text of 6. paper/v5_indeks. No estimation is done here and no number is
typed by hand: each cell and each macro is read from a CSV or log written by the script named beside it.
No significance stars; standard errors in parentheses.
Input : 5. output/tables/{p29_*_bulan_hipo_r100_2000, p29_ri*, p29_deskripsi_bulan_r100_2000, p34_*, p39_kelengkapan,
        p40_*, p41_*, p42_*, p43_*, p44_*, d38_gabungan_v4}.csv; 2. log/{p43_d85b_bobot, p29_bobot}.log
Output: 5. output/tables/tab_v5_*.tex; 5. output/tables/angka_v5.tex; 5. output/figures/fig_v5_{dl,kepekaan}.pdf;
        2. log/p45_tabel_naskah.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I p45_tabel_naskah.py
"""
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p45_tabel_naskah")
T = K.TAB
INK, SOFT, C1, C2 = "#2f3e4e", "#9aa7b4", "#33658a", "#c0553a"
plt.rcParams.update({"font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})


def rd(name: str) -> pd.DataFrame:
    return pd.read_csv(T / f"{name}.csv")


def f(x: float, d: int = 2) -> str:
    """Number with d decimals and a typographic minus."""
    if pd.isna(x):
        return "--"
    s = str(Decimal(repr(abs(float(x)))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))   # half-up on the printed value
    return ("$-$" if (x < 0 and float(s) != 0) else "") + s


def n(x: float) -> str:
    return f"{int(round(x)):,}".replace(",", "{,}")


def se(x: float, d: int = 2) -> str:
    return "(" + f(x, d) + ")"


def ci(lo: float, hi: float, d: int = 2) -> str:
    return f"[{f(lo, d)}; {f(hi, d)}]"


def write(name: str, lines: list) -> None:
    (T / f"tab_v5_{name}.tex").write_text("\n".join(lines) + "\n")
    log.info(f"table tab_v5_{name}.tex ({len(lines)} lines)")


MAC = {}


def M(name: str, val: str) -> None:
    assert re.fullmatch(r"[A-Za-z]+", name), name
    assert name not in MAC, name
    MAC[name] = val


# ════ load ══════════════════════════════════════════════════════════════════════════════════════════════════
E41 = rd("p41_estimasi").set_index("spek")
D41 = rd("p41_dl").set_index(["spek", "koef"])
B41 = rd("p41_keseimbangan").set_index("variabel")
B40 = rd("p40_keseimbangan")
R40 = rd("p40_rekentering").set_index("spek")
RK = rd("p40_rekentering_k").set_index("spek")
RA = rd("p40_rekentering_tanpaaceh").set_index("spek")
BA = rd("p40_keseimbangan_tanpaaceh")
DL40 = rd("p40_dl").set_index(["spek", "koef"])
LOO = rd("p40_buangsatu")
DY = rd("p42_daya").set_index("spek")
V1 = rd("p42_v1_shakemap").set_index(["pembanding", "indeks"])
V2 = rd("p42_v2_laporan").set_index(["set", "indeks"])
EX = rd("p42_eksogenitas").set_index(["sampel", "variabel"])
S43 = rd("p43_statis").set_index(["varian", "spek"])
FD = rd("p43_fd").set_index("spek")
DL43 = rd("p43_dl").set_index(["varian", "spek", "koef"])
GEL = rd("p44_gelombang")
VARI = rd("p44_varians").set_index("butir").nilai
VARN = rd("p44_varian").set_index("varian")
KAT = rd("p44_katalog").set_index("butir").nilai
MAG = rd("p44_magnitudo")
P29D = rd("p29_deskripsi_bulan_hipo_r100_2000").set_index(["set", "varian"])
P29E = rd("p29_deskripsi_bulan_r100_2000").set_index(["set", "varian"])
P29R = rd("p29_radius_bulan_hipo_r100_2000").set_index("radius")
P29RI = rd("p29_ri_bulan_hipo_r100_2000")
CAK = rd("p34_cakupan_per_magnitudo")
KOR = rd("p34_korelasi_promotor").set_index("kedalaman")
REG = rd("p34_regresi_mmi").set_index("model")
KEL = rd("p39_kelengkapan")
D38 = rd("d38_gabungan_v4").set_index(["aturan_overlap", "horizon"])

SPECS = ["B11_N", "B11_N_C", "B11_P_C", "B11_N_C_tanpa2021"]
SPLAB = ["(1)", "(2)", "(3)", "(4)"]

# ════ Table: the index by wave ════════════════════════════════════════════════════════════════════════════════
L = [r"\begin{tabular}{lcccccccc}", r"\toprule",
     r"Wave & Mean & SD & Median & 90th pct. & 99th pct. & Zero (\%) & New component & Fell (\%) \\", r"\midrule"]
for _, r in GEL.iterrows():
    lab = "All waves" if r.gelombang == "semua" else str(r.gelombang)
    if r.gelombang == "semua":
        L.append(r"\midrule")
    L.append(" & ".join([lab, f(r.rerata), f(r.sd), f(r["median"]), f(r.p90), f(r.p99), f(r.pct_nol, 1), f(r.rerata_baru),
                         f(r.pct_turun, 1)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("deskripsi", L)

# ════ Table: validation ═══════════════════════════════════════════════════════════════════════════════════════
L = [r"\begin{tabular}{lcccc}", r"\toprule",
     r"\multicolumn{5}{l}{\textit{Panel A. Correlation with accumulated ShakeMap intensity}} \\",
     r" & \multicolumn{2}{c}{$\sum w \max(\mathrm{MMI}-4,0)$} & \multicolumn{2}{c}{$\sum w\,\mathbf{1}\{\mathrm{MMI}\geq \mathrm{V}\}$} \\",
     r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}", r" & Levels & Within village & Levels & Within village \\", r"\midrule"]
for nm, lab in (("promotor", "Exposure index"), ("allen", "Intensity-based sibling"),
                ("promotor_gempa_shakemap", "Exposure index, earthquakes with a ShakeMap only")):
    L.append(" & ".join([lab, f(V1.loc[("shakemap_A1", nm), "r_tingkat"]), f(V1.loc[("shakemap_A1", nm), "r_dalam_desa"]),
                         f(V1.loc[("shakemap_A2", nm), "r_tingkat"]), f(V1.loc[("shakemap_A2", nm), "r_dalam_desa"])]) + r" \\")
L += [r"\midrule", r"\multicolumn{5}{l}{\textit{Panel B. Village head reports an earthquake disaster (share), per SD of the new component}} \\",
      r" & \multicolumn{2}{c}{Waves 2011--2024} & \multicolumn{2}{c}{Waves 2005--2024} \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}",
      r" & Coefficient & Within $R^2$ & Coefficient & Within $R^2$ \\", r"\midrule"]
for nm, lab in (("promotor", "Exposure index"), ("allen", "Intensity-based sibling"), ("shakemap_A1", "ShakeMap accumulation")):
    a, b = V2.loc[("B11", nm)], V2.loc[("B05", nm)]
    L.append(" & ".join([lab, f(a.b_per_sd, 3), f(a.r2_dalam, 3), f(b.b_per_sd, 3), f(b.r2_dalam, 3)]) + r" \\")
    L.append(" & ".join(["", se(a.se_kab, 3), "", se(b.se_kab, 3), ""]) + r" \\")
a, b = V2.loc[("B11", "promotor")], V2.loc[("B05", "promotor")]
L.append(" & ".join(["Mean of the dependent variable", f(a.rerata_eq_rep, 3), "", f(b.rerata_eq_rep, 3), ""]) + r" \\")
L.append(" & ".join(["Villages; districts", f"{n(a.n_satuan)}; {n(a.n_kab)}", "", f"{n(b.n_satuan)}; {n(b.n_kab)}", ""]) + r" \\")
L += [r"\midrule", r"\multicolumn{5}{l}{\textit{Panel C. ShakeMap intensity minus catalogue-predicted intensity, village--earthquake pairs}} \\",
      r" & \multicolumn{2}{c}{Epicentre within 100 km} & \multicolumn{2}{c}{Epicentre within 200 km} \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}",
      r" & Coefficient & SE & Coefficient & SE \\", r"\midrule"]
for v, lab in (("log_pop", "Log population, 2005"), ("urban", "Urban, 2005"), ("log_jarak", "Log epicentral distance")):
    a, b = EX.loc[("<= 100 km", v)], EX.loc[("semua <= 200 km", v)]
    L.append(" & ".join([lab, f(a.b, 3), se(a.se_gempa, 3), f(b.b, 3), se(b.se_gempa, 3)]) + r" \\")
a, b = EX.loc[("<= 100 km", "urban")], EX.loc[("semua <= 200 km", "urban")]
L.append(" & ".join(["Pairs; earthquakes", f"{n(a.n_pasangan)}; {n(a.n_gempa)}", "", f"{n(b.n_pasangan)}; {n(b.n_gempa)}", ""]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("validasi", L)

# ════ Table: balance ══════════════════════════════════════════════════════════════════════════════════════════
LABV = {"k05": "Mass fight reported, 2005", "k08": "Mass fight reported, 2008", "dk": "Change in report, 2005 to 2008",
        "log_pop": "Log population", "urban": "Urban", "st_kel": "Urban ward (\\textit{kelurahan})",
        "multi_ethnic": "More than one ethnic group", "coastal": "Coastal", "agri_main": "Agriculture is main income",
        "fac_pusk": "Health centre", "fac_market": "Market", "fac_sd_n": "Primary schools (number)",
        "n_vil": "Member villages (number)", "crime_theft": "Theft reported", "crime_assault": "Assault reported",
        "R2_gabungan": "Joint $R^2$"}
b40 = B40[B40.paparan == "terekentering"].set_index("variabel")
L = [r"\begin{tabular}{lcccc}", r"\toprule",
     r" & \multicolumn{2}{c}{Exposure path} & \multicolumn{2}{c}{Exposure path net of $C\times$wave} \\",
     r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}", r"Village characteristic, 2005 unless dated & Correlation & RI $p$ & Correlation & RI $p$ \\", r"\midrule"]
for v in ["k05", "k08", "dk", "log_pop", "urban", "st_kel", "multi_ethnic", "coastal", "agri_main", "fac_pusk", "fac_market",
          "fac_sd_n", "n_vil", "crime_theft", "crime_assault", "R2_gabungan"]:
    if v == "R2_gabungan":
        L.append(r"\midrule")
    a = b40.loc[v]
    if v in B41.index:
        c = B41.loc[v]
        right = [f(c.statistik, 3), f(c.p_ri, 3)]
    else:
        right = ["in $C$" if v != "dk" else "spanned by $C$", ""]
    L.append(" & ".join([LABV[v], f(a.statistik, 3), f(a.p_ri, 3)] + right) + r" \\")
L.append(" & ".join(["Villages", n(b40.n_satuan.iloc[0]), "", n(E41.loc["B11_N_C", "n_satuan"]), ""]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("keseimbangan", L)


# ════ Table: main results ═════════════════════════════════════════════════════════════════════════════════════
def est_block(rows: list, with_cond: bool = True) -> list:
    """rows: list of Series with b, se_kab, pct_dasar, p_ri, lo_ri, hi_ri, p_ri_bersyarat."""
    out = [" & ".join(["Exposure index (per SD)"] + [f(r.b) for r in rows]) + r" \\",
           " & ".join([""] + [se(r.se_kab) for r in rows]) + r" \\",
           " & ".join(["Randomization-inference $p$"] + [f(r.p_ri, 3) for r in rows]) + r" \\",
           " & ".join(["Randomization-inference 95\\% set"] + [ci(r.lo_ri, r.hi_ri) for r in rows]) + r" \\"]
    if with_cond:
        out.append(" & ".join(["Conditional randomization-inference $p$"] + [f(r.p_ri_bersyarat, 3) for r in rows]) + r" \\")
    out.append(" & ".join(["Estimate as \\% of the outcome mean"] + [f(r.pct_dasar, 1) for r in rows]) + r" \\")
    return out


rows = [E41.loc[s] for s in SPECS]
L = [r"\begin{tabular}{lcccc}", r"\toprule", " & " + " & ".join(SPLAB) + r" \\", r"\midrule"] + est_block(rows)
L += [r"\midrule",
      " & ".join(["Outcome mean (percent)"] + [f(100 * r.b / r.pct_dasar) for r in rows]) + r" \\",
      r"Village effects & Yes & Yes & Yes & Yes \\",
      r"Wave effects & Yes & Yes & Province $\times$ wave & Yes \\",
      r"Pre-panel characteristics $C$ $\times$ wave & No & Yes & Yes & Yes \\",
      r"Waves & 2011--2024 & 2011--2024 & 2011--2024 & Without 2021 \\",
      " & ".join(["Villages"] + [n(r.n_satuan) for r in rows]) + r" \\",
      " & ".join(["Village-waves"] + [n(r.n_satuan * r.n_gelombang) for r in rows]) + r" \\",
      " & ".join(["Districts (clusters)"] + [n(r.n_kab) for r in rows]) + r" \\",
      r"\bottomrule", r"\end{tabular}"]
write("utama", L)

# ════ Table: dynamics and placebo ═════════════════════════════════════════════════════════════════════════════
KLAB = {"F1": "Earthquakes after the census (placebo)", "L0": "Earthquakes since the previous census",
        "L1": "Earthquakes one census interval earlier", "L2": "Earthquakes two census intervals earlier"}
L = [r"\begin{tabular}{lcccccc}", r"\toprule",
     r" & \multicolumn{3}{c}{Village and wave effects} & \multicolumn{3}{c}{Village and province $\times$ wave effects} \\",
     r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
     r"New component of the index (per SD) & Estimate & RI $p$ & Cond. RI $p$ & Estimate & RI $p$ & Cond. RI $p$ \\", r"\midrule"]
for k in ("F1", "L0", "L1", "L2"):
    a, b = D41.loc[("N_C", k)], D41.loc[("P_C", k)]
    L.append(" & ".join([KLAB[k], f(a.b), f(a.p_ri, 3), f(a.p_ri_bersyarat, 3), f(b.b), f(b.p_ri, 3), f(b.p_ri_bersyarat, 3)]) + r" \\")
    L.append(" & ".join(["", se(a.se_kab), "", "", se(b.se_kab), "", ""]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("dinamika", L)

# ════ Table: power ════════════════════════════════════════════════════════════════════════════════════════════
L = [r"\begin{tabular}{lcc}", r"\toprule", r" & Waves 2011--2024 & Without 2021 \\", r"\midrule"]
a, b = DY.loc["D83"], DY.loc["D83_tanpa2021"]
for lab, col, d in (("Estimate (per SD)", "b_teramati", 2), ("SD of the estimate over counterfactual catalogues", "sd_nol", 2),
                    ("Critical value, 5\\% two-sided", "batas_kritis_ri", 2),
                    ("Minimum detectable effect, 80\\% power", "mde_80_empiris", 2),
                    ("\\quad as \\% of the outcome mean", None, 1),
                    ("Power against an effect of $-0.58$", "daya_-0.58", 2), ("Power against an effect of $-0.71$", "daya_-0.71", 2),
                    ("Power against an effect of $-1.00$", "daya_-1.0", 2)):
    if col is None:
        L.append(" & ".join([lab, f(100 * a.mde_80_empiris / a.rerata_y, 1), f(100 * b.mde_80_empiris / b.rerata_y, 1)]) + r" \\")
    else:
        L.append(" & ".join([lab, f(a[col], d), f(b[col], d)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("daya", L)

# ════ Table: estimator and functional form (D85a, D85c) ═══════════════════════════════════════════════════════
L = [r"\begin{tabular}{lcccc}", r"\toprule", " & " + " & ".join(SPLAB) + r" \\", r"\midrule",
     r"\multicolumn{5}{l}{\textit{Panel A. Exposure index, within estimator (Table~\ref{tab:main})}} \\"]
L += est_block([S43.loc[("dasar", s)] for s in SPECS])
L += [r"\midrule", r"\multicolumn{5}{l}{\textit{Panel B. Exposure index, first differences}} \\"]
fdrows = [FD.loc["FD_tanpaC"], FD.loc["FD_C"], None, FD.loc["FD_C_tanpa2021"]]


def cell(r, fn) -> str:
    return "" if r is None else fn(r)


L += [" & ".join(["Exposure index (per SD)"] + [cell(r, lambda r: f(r.b)) for r in fdrows]) + r" \\",
      " & ".join([""] + [cell(r, lambda r: se(r.se_kab)) for r in fdrows]) + r" \\",
      " & ".join(["Randomization-inference $p$"] + [cell(r, lambda r: f(r.p_ri, 3)) for r in fdrows]) + r" \\",
      " & ".join(["Randomization-inference 95\\% set"] + [cell(r, lambda r: ci(r.lo_ri, r.hi_ri)) for r in fdrows]) + r" \\",
      " & ".join(["Conditional randomization-inference $p$"] + [cell(r, lambda r: f(r.p_ri_bersyarat, 3)) for r in fdrows]) + r" \\",
      " & ".join(["Estimate as \\% of the outcome mean"] + [cell(r, lambda r: f(r.pct_dasar, 1)) for r in fdrows]) + r" \\"]
L += [r"\midrule", r"\multicolumn{5}{l}{\textit{Panel C. Intensity-based sibling, within estimator}} \\"]
blk = est_block([S43.loc[("allen", s)] for s in SPECS])
blk[0] = blk[0].replace("Exposure index (per SD)", "Sibling index (per SD)")
L += blk
L += [r"\midrule", r"Wave (period) effects & Yes & Yes & Province $\times$ wave & Yes \\",
      r"Pre-panel characteristics $C$ $\times$ wave & No & Yes & Yes & Yes \\",
      r"Waves & 2011--2024 & 2011--2024 & 2011--2024 & Without 2021 \\",
      " & ".join(["Villages"] + [n(S43.loc[("dasar", s), "n_satuan"]) for s in SPECS]) + r" \\",
      r"\bottomrule", r"\end{tabular}"]
write("alternatif", L)

# ════ Table: half-life and window (D85d) ══════════════════════════════════════════════════════════════════════
VLAB = [("hl3", "Half-life 3 years, window 15 years"), ("dasar", "Half-life 6 years, window 15 years (index)"),
        ("hl12", "Half-life 12 years, window 15 years"), ("tanpa_peluruhan", "No decay, window 15 years"),
        ("jendela120", "Half-life 6 years, window 10 years")]
L = [r"\begin{tabular}{lccccc}", r"\toprule", r" & Within corr. & \multicolumn{4}{c}{Estimate per SD of each version} \\",
     r"\cmidrule(lr){3-6}", r"Version of the index & with index & (1) & (2) & (3) & (4) \\", r"\midrule"]
for nm, lab in VLAB:
    rr = [S43.loc[(nm, s)] for s in SPECS]
    L.append(" & ".join([lab, f(VARN.loc[nm, "r_dalam"])] + [f(r.b) for r in rr]) + r" \\")
    L.append(" & ".join(["", ""] + [se(r.se_kab) for r in rr]) + r" \\")
    L.append(" & ".join([r"\quad randomization-inference $p$", ""] + [f(r.p_ri, 3) for r in rr]) + r" \\")
    L.append(" & ".join([r"\quad randomization-inference 95\% set", ""] + [ci(r.lo_ri, r.hi_ri) for r in rr]) + r" \\")
L += [r"\midrule", r"Wave effects & & Yes & Yes & Province $\times$ wave & Yes \\",
      r"$C$ $\times$ wave & & No & Yes & Yes & Yes \\", r"Waves & & 2011--2024 & 2011--2024 & 2011--2024 & Without 2021 \\",
      r"\bottomrule", r"\end{tabular}"]
write("kepekaan", L)


# ════ Table: TWFE weights (D85b; parsed from the Stata logs) ══════════════════════════════════════════════════
def parse_weights(text: str) -> dict:
    t = text.replace("\n> ", "")
    g = lambda pat: re.search(pat, t, flags=re.S)  # noqa: E731
    out = dict(beta=float(g(r"beta, equal to\s+(-?[\d.]+)").group(1)),
               n_att=int(g(r"weighted sum of\s+(\d+)\s+ATTs").group(1)),
               n_pos=int(g(r"(\d+) ATTs receive a positive weight").group(1)),
               n_neg=int(g(r"and (\d+) receive a negative\s+weight").group(1)),
               sum_neg=float(g(r"Negative weights\s+\d+\s+(-?[\d.]+)").group(1)),
               sig0=float(g(r"compatible with β_fe and Δ_TR = 0:\s+([\d.]+)").group(1)),
               sig_opp=float(g(r"opposite sign than β_fe in all \(g,\s*t\) cells:\s+([\d.]+)").group(1)))
    return out


wlog = (K.LOG / "p43_d85b_bobot.log")
if wlog.exists():
    blocks = lambda t: re.findall(r"Under the common trends assumption.*?Reference:", t.replace("\n> ", ""), flags=re.S)  # noqa: E731
    b43 = blocks(wlog.read_text())
    b29 = blocks((K.LOG / "p29_bobot.log").read_text())
    assert len(b43) == 2 and len(b29) == 1, (len(b43), len(b29))      # p43: no controls, then C x wave controls
    W3, W4, W0 = parse_weights(b43[0]), parse_weights(b43[1]), parse_weights(b29[0])
    L = [r"\begin{tabular}{lccc}", r"\toprule",
         r" & All balanced villages & \multicolumn{2}{c}{Villages of Table~\ref{tab:main}} \\", r"\cmidrule(lr){3-4}",
         r" & No controls & No controls & $C\times$wave \\", r"\midrule"]
    for lab, key, fn in (("TWFE coefficient (index not recentred)", "beta", lambda v: f(v, 2)),
                         ("Village-waves with positive exposure and nonzero weight", "n_att", n),
                         ("\\quad with positive weight", "n_pos", n), ("\\quad with negative weight", "n_neg", n),
                         ("Sum of negative weights", "sum_neg", lambda v: f(v, 2)),
                         ("Minimum SD of effects compatible with a zero average effect", "sig0", lambda v: f(v, 2)),
                         ("Minimum SD of effects compatible with all effects of opposite sign", "sig_opp", lambda v: f(v, 2))):
        L.append(" & ".join([lab, fn(W0[key]), fn(W3[key]), fn(W4[key])]) + r" \\")
    L += [r"\bottomrule", r"\end{tabular}"]
    write("bobot", L)
    M("WNegShare", f(100 * W4["n_neg"] / W4["n_att"], 0))
    M("WNegSum", f(W4["sum_neg"], 2))
    M("WSigZero", f(W4["sig0"], 2))
    M("WSigOpp", f(W4["sig_opp"], 2))
    M("WNeg", n(W4["n_neg"]))
    M("WAll", n(W4["n_att"]))
else:
    log.warning("p43_d85b_bobot.log not found: weights table not written")

# ════ Appendix tables ═════════════════════════════════════════════════════════════════════════════════════════
# catalogue by magnitude class
L = [r"\begin{tabular}{lccccc}", r"\toprule",
     r"Magnitude & Earthquakes & Enter the index & Median depth (km) & \multicolumn{2}{c}{Share of the summed exposure} \\",
     r"\cmidrule(lr){5-6}", r" & & & & Exposure index & Sibling \\", r"\midrule"]
for _, r in MAG.iterrows():
    L.append(" & ".join([r.kelas_m.replace("-", "--"), n(r.n_gempa), n(r.n_masuk_indeks), f(r.median_kedalaman, 0),
                         f(r.porsi_indeks_promotor, 3), f(r.porsi_indeks_allen, 3)]) + r" \\")
L += [r"\midrule", " & ".join(["All", n(MAG.n_gempa.sum()), n(MAG.n_masuk_indeks.sum()), f(KAT["median depth, km"], 0), "1.000", "1.000"]) + r" \\",
      r"\bottomrule", r"\end{tabular}"]
write("A_katalog", L)

# completeness
L = [r"\begin{tabular}{lccccc}", r"\toprule",
     r"Period & $M\geq 4.5$ & $M\geq 5$ & Completeness magnitude & $b$-value above 5 & Share on the $m_b$ scale \\", r"\midrule"]
for _, r in KEL.iterrows():
    if r.periode.startswith("2025"):
        continue
    L.append(" & ".join([r.periode.replace("-", "--"), n(r.n_m45), n(r.n_m5), f(r.mc, 1), f(r.b_di_atas_5, 2), f(r.porsi_mb, 2)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_kelengkapan", L)

# coverage of the radius by magnitude class
L = [r"\begin{tabular}{lcccccccc}", r"\toprule",
     r" & & & \multicolumn{6}{c}{Share of pairs at MMI $\geq$ VI within an epicentral distance of} \\", r"\cmidrule(lr){4-9}",
     r"Magnitude & Earthquakes & Pairs & 25 km & 50 km & 75 km & 100 km & 150 km & 200 km \\", r"\midrule"]
KM_ = {"<6": "Below 6", "6-6,5": "6.0--6.4", "6,5-7": "6.5--6.9", "7-7,5": "7.0--7.4", "7,5-8": "7.5--7.9", ">=8": "8 and above"}
for _, r in CAK[CAK.ambang == "MMI>=6"].iterrows():
    L.append(" & ".join([KM_[r.kelas_m], n(r.n_gempa), n(r.n_pasangan)] + [f(r[f"cakupan_{k}"], 2) for k in (25, 50, 75, 100, 150, 200)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_cakupan", L)

# element by element
L = [r"\begin{tabular}{lcccccc}", r"\toprule",
     r" & \multicolumn{2}{c}{Correlation with the index} & & & & \\", r"\cmidrule(lr){2-3}",
     r"Version & Levels & Within village & Zero (\%) & Max / median & Top 1\% share & Fell (\%) \\", r"\midrule"]
for nm, lab in [("dasar", "Exposure index")] + [v for v in VLAB if v[0] != "dasar"] + [("allen", "Intensity-based sibling")]:
    r = VARN.loc[nm]
    L.append(" & ".join([lab.replace(" (index)", ""), f(r.r_tingkat), f(r.r_dalam), f(r.pct_nol, 1), f(r.maks_per_median, 0),
                         f(r.porsi_1pct, 2), f(r.pct_turun, 1)]) + r" \\")
L += [r"\midrule", r"\multicolumn{7}{l}{\textit{Distance in the denominator (all balanced villages, 2011--2024)}} \\"]
for (fr, key), lab in (((P29D, ("B11", "utama")), "Hypocentral (index)"), ((P29E, ("B11", "lantai10")), "Epicentral, at least 10 km"),
                       ((P29E, ("B11", "utama")), "Epicentral, no lower bound")):
    r = fr.loc[key]
    L.append(" & ".join([lab, "", "", f(r.pct_nol, 1), f(r.maks_per_median, 0), f(r.porsi_1pct, 2), f(r.pct_turun, 1)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_unsur", L)

# panels and fixed effects without C (D82), without Aceh (D82a)
L = [r"\begin{tabular}{lcccccc}", r"\toprule",
     r"Sample and specification & Estimate & SE & RI $p$ & RI 95\% set & Outcome mean & Villages \\", r"\midrule"]
PL = [("B11_N", "Waves 2011--2024, wave effects"), ("B11_P", "Waves 2011--2024, province $\\times$ wave"),
      ("B08_N", "Waves 2008--2024, wave effects"), ("B08_P", "Waves 2008--2024, province $\\times$ wave"),
      ("B05_N", "Waves 2005--2024, wave effects"), ("B05_P", "Waves 2005--2024, province $\\times$ wave"),
      ("B11_N_X", "Waves 2011--2024, wave effects, 15 characteristics $\\times$ wave"),
      ("B11_P_X", "Waves 2011--2024, province $\\times$ wave, 15 characteristics $\\times$ wave"),
      ("B11_N_tanpa2021", "Waves 2011--2024 without 2021, wave effects")]
L.append(r"\multicolumn{7}{l}{\textit{Panel A. All balanced high-hazard villages}} \\")
for s, lab in PL:
    r = R40.loc[s]
    L.append(" & ".join([lab, f(r.b_rekentering), se(r.se_kab), f(r.p_ri, 3), ci(r.lo_ri, r.hi_ri), f(r.rerata_y), n(r.n_satuan)]) + r" \\")
r = RK.loc["B11_N_k0508"]
L.append(" & ".join(["Waves 2011--2024, wave effects, reports of 2005 and 2008 $\\times$ wave", f(r.b_rekentering), se(r.se_kab), f(r.p_ri, 3),
                     ci(r.lo_ri, r.hi_ri), f(r.rerata_y), n(r.n_satuan)]) + r" \\")
L += [r"\midrule", r"\multicolumn{7}{l}{\textit{Panel B. Without Aceh}} \\"]
for s, lab in PL:
    r = RA.loc[s]
    L.append(" & ".join([lab, f(r.b_rekentering), se(r.se_kab), f(r.p_ri, 3), ci(r.lo_ri, r.hi_ri), f(r.rerata_y), n(r.n_satuan)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_panel", L)

# leave one sequence out
L = [r"\begin{tabular}{lccccc}", r"\toprule",
     r"Sequence dropped (main shock) & Magnitude & Share of exposure & Estimate & SE & RI $p$ \\", r"\midrule"]
for _, r in LOO.iterrows():
    L.append(" & ".join([pd.Timestamp(r.waktu).strftime("%-d %B %Y"), f(r.magnitudo, 1), f(r.porsi_sumbangan, 3), f(r.b_rekentering),
                         se(r.se_kab), f(r.p_ri, 3)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_buangsatu", L)

# radius and frequency (D80), earlier specification without C
L = [r"\begin{tabular}{lccccccc}", r"\toprule",
     r" & & \multicolumn{3}{c}{Index alone} & Count alone & \multicolumn{2}{c}{Both together} \\",
     r"\cmidrule(lr){3-5}\cmidrule(lr){6-6}\cmidrule(lr){7-8}",
     r"Radius (km) & Zero (\%) & Estimate & RI $p$ & Placebo RI $p$ & Estimate & Count & Index \\", r"\midrule"]
for R_, r in P29R.iterrows():
    L.append(" & ".join([str(int(R_)), f(r.pct_tanpa_gempa, 1), f(r.b_N), f(r.ri_p_statis, 3), f(r.ri_p_F1, 3), f(r.b_frekuensi),
                         f(r.b_frek_bersama), f(r.b_G_bersama)]) + r" \\")
    L.append(" & ".join(["", "", se((r.hi_N - r.lo_N) / (2 * 1.970377)), "", "", se(r.se_frekuensi), se(r.se_frek_bersama), se(r.se_G_bersama)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_radius", L)

# history of index versions (B11, village + wave effects, no controls; 2,000 draws)
HIST = [("p29_ri", "lantai10", "Annual blocks, epicentral distance of at least 10 km, no radius, since 1990"),
        ("p29_ri", "hiposentral", "Annual blocks, hypocentral distance, no radius, since 1990"),
        ("p29_ri", "utama", "Annual blocks, epicentral distance without lower bound, no radius, since 1990"),
        ("p29_ri_bulan", "lantai10", "Monthly blocks, epicentral distance of at least 10 km, no radius, since 1990"),
        ("p29_ri_bulan", "utama", "Monthly blocks, epicentral distance without lower bound, no radius, since 1990"),
        ("p29_ri_bulan_hipo", "utama", "Monthly blocks, hypocentral distance, no radius, since 1990"),
        ("p29_ri_bulan_hipo_ipeV", "utama", "Monthly, hypocentral, magnitude-dependent radius (predicted MMI V), since 1990"),
        ("p29_ri_bulan_hipo_r100", "utama", "Monthly, hypocentral, 100 km, since 1990"),
        ("p29_ri_bulan_hipo_r100_2000", "utama", "Monthly, hypocentral, 100 km, since 2000 (the index)"),
        ("p29_ri_bulan_r100_2000", "lantai10", "Monthly, epicentral of at least 10 km, 100 km, since 2000"),
        ("p29_ri_bulan_r100_2000", "utama", "Monthly, epicentral without lower bound, 100 km, since 2000")]
L = [r"\begin{tabular}{p{9.6cm}ccc}", r"\toprule", r"Version of the exposure measure & Estimate & Recentred & RI $p$ \\", r"\midrule"]
hp = []
for fn_, var, lab in HIST:
    d = rd(fn_)
    r = d[(d.set == "B11") & (d.varian.astype(str) == var) & (d.spek == "N") & (d.koef == "statis")].iloc[0]
    hp.append(r.p_ri)
    L.append(" & ".join([lab, f(r.b_teramati), f(r.b_rekentering), f(r.p_ri, 3)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_riwayat", L)
M("HistN", str(len(HIST)))
M("HistPMin", f(min(hp), 3))
M("HistPMax", f(max(hp), 3))

# distributed lag: sibling (D85c) and unconditional (D82)
L = [r"\begin{tabular}{lcccccc}", r"\toprule",
     r" & \multicolumn{2}{c}{Index, no $C$} & \multicolumn{2}{c}{Index, $C\times$wave} & \multicolumn{2}{c}{Sibling, $C\times$wave} \\",
     r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}\cmidrule(lr){6-7}", r"New component (per SD) & Estimate & RI $p$ & Estimate & RI $p$ & Estimate & RI $p$ \\", r"\midrule"]
for k in ("F1", "L0", "L1", "L2"):
    a, b, c = DL40.loc[("N", k)], D41.loc[("N_C", k)], DL43.loc[("allen", "N_C", k)]
    L.append(" & ".join([KLAB[k], f(a.b), f(a.p_ri, 3), f(b.b), f(b.p_ri, 3), f(c.b), f(c.p_ri, 3)]) + r" \\")
    L.append(" & ".join(["", se(a.se_kab), "", se(b.se_kab), "", se(c.se_kab), ""]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_dl", L)

# pre-registered analysis (PAP v4, D22)
L = [r"\begin{tabular}{lcccccc}", r"\toprule",
     r" & \multicolumn{3}{c}{Overlap rule (pre-specified main column)} & \multicolumn{3}{c}{All cells} \\",
     r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}", r"Horizon & Estimate & 95\% set & $p$ & Estimate & 95\% set & $p$ \\", r"\midrule"]
HL = {"k=-2": "Placebo, two waves before", "l=0": "First wave after first shaking", "l=1": "Second wave after first shaking",
      "ATT": "Average of the two waves"}
for h, lab in HL.items():
    a, b = D38.loc[(30, h)], D38.loc[(0, h)]
    L.append(" & ".join([lab, f(a.rc_bersyarat), ci(a.lo_bersyarat, a.hi_bersyarat), f(a.p_bersyarat, 2), f(b.rc_bersyarat),
                         ci(b.lo_bersyarat, b.hi_bersyarat), f(b.p_bersyarat, 3)]) + r" \\")
a, b = D38.loc[(30, "l=0")], D38.loc[(0, "l=0")]
L.append(" & ".join(["Switching villages, first wave", n(a.N), "", "", n(b.N), "", ""]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_pap4", L)

# full balance without Aceh is reported through macros only
ba = BA[BA.paparan == "terekentering"].set_index("variabel")

# ════ macros for the text ═════════════════════════════════════════════════════════════════════════════════════
h = E41.loc["B11_N_C"]
M("MainB", f(h.b)); M("MainSE", f(h.se_kab)); M("MainPct", f(abs(h.pct_dasar), 0)); M("MainP", f(h.p_ri, 2))
M("MainPthree", f(h.p_ri, 3))
M("MainLo", f(h.lo_ri)); M("MainHi", f(h.hi_ri)); M("MainPc", f(h.p_ri_bersyarat, 2))
M("MainLoK", f(h.lo_kab)); M("MainHiK", f(h.hi_kab))
M("MainLoPct", f(abs(100 * h.lo_ri / (100 * h.b / h.pct_dasar)), 0)); M("MainHiPct", f(100 * h.hi_ri / (100 * h.b / h.pct_dasar), 0))
M("YBar", f(100 * h.b / h.pct_dasar)); M("NUnits", n(h.n_satuan)); M("NKab", n(h.n_kab))
M("NObs", n(h.n_satuan * h.n_gelombang))
u = E41.loc["B11_N"]
M("UncB", f(u.b)); M("UncP", f(u.p_ri, 2)); M("UncLo", f(u.lo_ri)); M("UncHi", f(u.hi_ri)); M("UncPct", f(abs(u.pct_dasar), 0))
M("UncLoK", f(u.lo_kab)); M("UncHiK", f(u.hi_kab))
p_ = E41.loc["B11_P_C"]
M("ProvB", f(p_.b)); M("ProvP", f(p_.p_ri, 2)); M("ProvSE", f(p_.se_kab))
w = E41.loc["B11_N_C_tanpa2021"]
M("NoCovB", f(w.b)); M("NoCovP", f(w.p_ri, 2)); M("NoCovLo", f(w.lo_ri)); M("NoCovHi", f(w.hi_ri)); M("NoCovSE", f(w.se_kab))
M("NoCovPct", f(abs(w.pct_dasar), 0))
M("PlacB", f(D41.loc[("N_C", "F1"), "b"])); M("PlacP", f(D41.loc[("N_C", "F1"), "p_ri"], 2))
M("PlacSE", f(D41.loc[("N_C", "F1"), "se_kab"]))
M("LzeroB", f(D41.loc[("N_C", "L0"), "b"])); M("LzeroP", f(D41.loc[("N_C", "L0"), "p_ri"], 3))
M("LzeroPc", f(D41.loc[("N_C", "L0"), "p_ri_bersyarat"], 2))
M("LoneB", f(D41.loc[("N_C", "L1"), "b"])); M("LtwoB", f(D41.loc[("N_C", "L2"), "b"]))
M("BalP", f(B41.loc["R2_gabungan", "p_ri"], 2))
M("BalAgriP", f(B41.loc["agri_main", "p_ri"], 3)); M("BalPuskP", f(B41.loc["fac_pusk", "p_ri"], 3))
M("BalRawP", f(b40.loc["R2_gabungan", "p_ri"], 3)); M("BalKdelapanR", f(b40.loc["k08", "statistik"], 2))
M("BalKdelapanP", f(b40.loc["k08", "p_ri"], 3)); M("BalKlimaR", f(b40.loc["k05", "statistik"], 2)); M("BalKlimaP", f(b40.loc["k05", "p_ri"], 3))
M("BalDkP", f(b40.loc["dk", "p_ri"], 3)); M("BalPopR", f(b40.loc["log_pop", "statistik"], 2)); M("BalPopP", f(b40.loc["log_pop", "p_ri"], 3))
M("BalAcehP", f(ba.loc["R2_gabungan", "p_ri"], 3)); M("BalAcehKdelapanP", f(ba.loc["k08", "p_ri"], 3))
d = DY.loc["D83"]
M("Mde", f(d.mde_80_empiris)); M("MdeNormal", f(d.mde_80)); M("MdePct", f(100 * d.mde_80_empiris / d.rerata_y, 0))
M("MdePctNormal", f(d.mde_80_pct, 0))
M("PowMain", f(d["daya_-0.58"], 2)); M("PowUnc", f(d["daya_-0.71"], 2)); M("PowOne", f(d["daya_-1.0"], 2)); M("NullSD", f(d.sd_nol))
M("CritRI", f(d.batas_kritis_ri))
M("VoneWithin", f(V1.loc[("shakemap_A1", "promotor"), "r_dalam_desa"])); M("VoneLevel", f(V1.loc[("shakemap_A1", "promotor"), "r_tingkat"]))
M("VoneWithinSib", f(V1.loc[("shakemap_A1", "allen"), "r_dalam_desa"])); M("VoneLevelSib", f(V1.loc[("shakemap_A1", "allen"), "r_tingkat"]))
M("VoneNewWithin", f(V1.loc[("shakemap_A1", "promotor"), "r_baru_dalam"])); M("VoneNewWithinSib", f(V1.loc[("shakemap_A1", "allen"), "r_baru_dalam"]))
a = V2.loc[("B11", "promotor")]
M("VtwoB", f(a.b_per_sd, 3)); M("VtwoSE", f(a.se_kab, 3)); M("VtwoT", f(a.t, 1)); M("VtwoMean", f(a.rerata_eq_rep, 3))
M("VtwoPct", f(100 * a.b_per_sd / a.rerata_eq_rep, 0)); M("VtwoPp", f(100 * a.b_per_sd, 1)); M("VtwoMeanPct", f(100 * a.rerata_eq_rep, 1))
M("VtwoBSib", f(V2.loc[("B11", "allen"), "b_per_sd"], 3)); M("VtwoBSm", f(V2.loc[("B11", "shakemap_A1"), "b_per_sd"], 3))
M("VtwoRsq", f(a.r2_dalam, 3)); M("VtwoRsqSm", f(V2.loc[("B11", "shakemap_A1"), "r2_dalam"], 3))
M("VtwoBLong", f(V2.loc[("B05", "promotor"), "b_per_sd"], 3)); M("VtwoBSmLong", f(V2.loc[("B05", "shakemap_A1"), "b_per_sd"], 3))
a = EX.loc[("<= 100 km", "urban")]
M("ExUrb", f(a.b, 3)); M("ExUrbSE", f(a.se_gempa, 3)); M("ExPairs", n(a.n_pasangan)); M("ExQuakes", n(a.n_gempa))
M("ExMeanRes", f(a.rerata_selisih, 2)); M("ExSDRes", f(a.sd_selisih, 2))
a = EX.loc[("<= 100 km", "log_pop")]
M("ExPop", f(a.b, 3)); M("ExPopSE", f(a.se_gempa, 3))
M("ExUrbWide", f(EX.loc[("semua <= 200 km", "urban"), "b"], 3)); M("ExUrbWideSE", f(EX.loc[("semua <= 200 km", "urban"), "se_gempa"], 3))
M("ExPopWide", f(EX.loc[("semua <= 200 km", "log_pop"), "b"], 3)); M("ExPopWideSE", f(EX.loc[("semua <= 200 km", "log_pop"), "se_gempa"], 3))
ptxt = (K.LOG / "p42_daya_validasi.log").read_text()
mm = re.search(r"ShakeMap pairs ([\d,]+); on panel units and in the M >= 5 catalogue ([\d,]+); quakes ([\d,]+)", ptxt)
M("SmPairsAll", mm.group(1).replace(",", "{,}")); M("SmPairs", mm.group(2).replace(",", "{,}")); M("SmQuakes", mm.group(3).replace(",", "{,}"))
M("RhoPair", f(KOR.loc["semua", "rho_hipo"])); M("RsqLog", f(REG.loc["hiposentral", "r2"])); M("PairN", n(KOR.loc["semua", "n"]))
M("RegM", f(REG.loc["hiposentral", "b_mag"])); M("RegR", f(abs(REG.loc["hiposentral", "b_lnr"]))); M("RegC", f(REG.loc["hiposentral", "b_konstanta"]))
# first differences, sibling, variants
a = FD.loc["FD_C"]
M("FdB", f(a.b)); M("FdSE", f(a.se_kab)); M("FdP", f(a.p_ri, 2)); M("FdLo", f(a.lo_ri)); M("FdHi", f(a.hi_ri)); M("FdPc", f(a.p_ri_bersyarat, 2))
M("FdNoCB", f(FD.loc["FD_tanpaC", "b"])); M("FdNoCP", f(FD.loc["FD_tanpaC", "p_ri"], 2))
M("FdNoCovB", f(FD.loc["FD_C_tanpa2021", "b"])); M("FdNoCovP", f(FD.loc["FD_C_tanpa2021", "p_ri"], 2))
a = S43.loc[("allen", "B11_N_C")]
M("SibB", f(a.b)); M("SibSE", f(a.se_kab)); M("SibP", f(a.p_ri, 2)); M("SibLo", f(a.lo_ri)); M("SibHi", f(a.hi_ri)); M("SibPct", f(abs(a.pct_dasar), 0))
M("SibUncB", f(S43.loc[("allen", "B11_N"), "b"])); M("SibUncP", f(S43.loc[("allen", "B11_N"), "p_ri"], 2))
M("SibNoCovB", f(S43.loc[("allen", "B11_N_C_tanpa2021"), "b"])); M("SibNoCovP", f(S43.loc[("allen", "B11_N_C_tanpa2021"), "p_ri"], 2))
M("SibProvB", f(S43.loc[("allen", "B11_P_C"), "b"])); M("SibProvP", f(S43.loc[("allen", "B11_P_C"), "p_ri"], 2))
M("SibPlacB", f(DL43.loc[("allen", "N_C", "F1"), "b"])); M("SibPlacP", f(DL43.loc[("allen", "N_C", "F1"), "p_ri"], 2))
M("SibLzeroB", f(DL43.loc[("allen", "N_C", "L0"), "b"])); M("SibLzeroP", f(DL43.loc[("allen", "N_C", "L0"), "p_ri"], 2))
M("SibWithin", f(VARN.loc["allen", "r_dalam"])); M("SibLevel", f(VARN.loc["allen", "r_tingkat"])); M("SibZero", f(VARN.loc["allen", "pct_nol"], 0))
for nm, tag in (("hl3", "HlThree"), ("hl12", "HlTwelve"), ("tanpa_peluruhan", "NoDecay"), ("jendela120", "WinTen")):
    a = S43.loc[(nm, "B11_N_C")]
    M(tag + "B", f(a.b)); M(tag + "P", f(a.p_ri, 2)); M(tag + "Within", f(VARN.loc[nm, "r_dalam"]))
    M(tag + "NoCovB", f(S43.loc[(nm, "B11_N_C_tanpa2021"), "b"]))
vb = [S43.loc[(nm, "B11_N_C"), "b"] for nm, _ in VLAB]
vp = [S43.loc[(nm, "B11_N_C"), "p_ri"] for nm, _ in VLAB]
ap = vp + [FD.loc["FD_C", "p_ri"], S43.loc[("allen", "B11_N_C"), "p_ri"]]
M("AltPMin", f(min(ap), 2)); M("AltPMax", f(max(ap), 2))
M("SibUncLo", f(S43.loc[("allen", "B11_N"), "lo_ri"])); M("SibUncHi", f(S43.loc[("allen", "B11_N"), "hi_ri"]))
M("SibLzeroPc", f(DL43.loc[("allen", "N_C", "L0"), "p_ri_bersyarat"], 2))
M("SibPc", f(S43.loc[("allen", "B11_N_C"), "p_ri_bersyarat"], 2))
an = [S43.loc[(nm, "B11_N_C_tanpa2021"), "b"] for nm, _ in VLAB] + [FD.loc["FD_C_tanpa2021", "b"], S43.loc[("allen", "B11_N_C_tanpa2021"), "b"]]
anp = [S43.loc[(nm, "B11_N_C_tanpa2021"), "p_ri"] for nm, _ in VLAB] + [FD.loc["FD_C_tanpa2021", "p_ri"], S43.loc[("allen", "B11_N_C_tanpa2021"), "p_ri"]]
M("AltNoCovMin", f(min(an))); M("AltNoCovMax", f(max(an))); M("AltNoCovPMin", f(min(anp), 2)); M("AltNoCovPMax", f(max(anp), 2))
M("HlThreeUncHi", f(S43.loc[("hl3", "B11_N"), "hi_ri"], 3)); M("HlThreeUncP", f(S43.loc[("hl3", "B11_N"), "p_ri"], 2))
M("VarBMin", f(min(vb))); M("VarBMax", f(max(vb))); M("VarPMin", f(min(vp), 2)); M("VarPMax", f(max(vp), 2))
# descriptives
ga = GEL[GEL.gelombang.astype(str) == "semua"].iloc[0]
M("ZeroPct", f(ga.pct_nol, 1)); M("FellPct", f(ga.pct_turun, 0)); M("IdxMedian", f(ga["median"])); M("IdxPninetynine", f(ga.p99, 1))
M("IdxMeanFirst", f(GEL.rerata.iloc[0])); M("IdxMeanLast", f(GEL.rerata.iloc[4]))
M("VarBetween", f(100 * VARI["share of variance between units"], 0)); M("VarWithin", f(100 * VARI["share of variance within units"], 0))
M("VarResid", f(100 * VARI["share of variance left after unit and wave effects"], 0))
M("SdResid", f(VARI["SD of the index after unit and wave effects (panel SD units)"]))
M("CorrNewWithin", f(VARI["within correlation, index and new component"]))
M("MuWithinRsq", f(VARI["within R2, index on expected exposure mu"], 3)); M("MuLevel", f(VARI["level correlation, index and expected exposure mu"]))
M("ZeroUnits", n(VARI["units at zero in every wave"]))
M("NQuakes", n(KAT["quakes M >= 5 from 1 Jan 2000 to the 2024 enumeration"]))
M("NQuakesEnter", n(KAT["... with epicentre within 100 km of a sample unit and positive weight in a 2011-2024 wave"]))
M("NSeq", n(KAT["sequences (Gardner-Knopoff) among quakes since 2000"])); M("NSeqEnter", n(KAT["sequences among quakes that enter the index"]))
M("NZones", n(KAT["zones (Slab2 zones and one residual zone)"]))
M("ShareBelowSix", f(100 * KAT["share of quakes since 2000 with M < 6"], 0)); M("ShareBelowSeven", f(100 * KAT["share of quakes since 2000 with M < 7"], 1))
M("DepthMedian", f(KAT["median depth, km"], 0)); M("ShareDeep", f(100 * KAT["share with depth > 70 km"], 0))
M("ShareShallow", f(100 * KAT["share with depth <= 35 km"], 0))
M("QuakesPerUW", f(KAT["median number of quakes within 100 km with positive weight, per unit-wave"], 0))
M("MagShareSmall", f(100 * MAG.porsi_indeks_promotor.iloc[:2].sum(), 0)); M("MagShareSmallSib", f(100 * MAG.porsi_indeks_allen.iloc[:2].sum(), 0))
M("MagShareBig", f(100 * MAG.porsi_indeks_promotor.iloc[3:].sum(), 0)); M("MagShareBigSib", f(100 * MAG.porsi_indeks_allen.iloc[3:].sum(), 0))
M("MaxMedHypo", f(P29D.loc[("B11", "utama"), "maks_per_median"], 0)); M("MaxMedEpi", n(P29E.loc[("B11", "utama"), "maks_per_median"]))
M("TopOneHypo", f(100 * P29D.loc[("B11", "utama"), "porsi_1pct"], 0)); M("TopOneEpi", f(100 * P29E.loc[("B11", "utama"), "porsi_1pct"], 0))
c6 = CAK[CAK.ambang == "MMI>=6"].set_index("kelas_m")
M("CovSevenLow", f(100 * c6.loc["7-7,5", "cakupan_100"], 0)); M("CovSevenHigh", f(100 * c6.loc["7,5-8", "cakupan_100"], 0))
M("CovEight", f(100 * c6.loc[">=8", "cakupan_100"], 0)); M("CovSixHalf", f(100 * c6.loc["6,5-7", "cakupan_100"], 0))
M("McMax", f(KEL[~KEL.periode.str.startswith("2025") & (KEL.periode >= "2000")].mc.max(), 1))
M("MbMin", f(100 * KEL[(KEL.periode >= "2000") & ~KEL.periode.str.startswith("2025")].porsi_mb.min(), 0))
M("MbMax", f(100 * KEL[(KEL.periode >= "2000") & ~KEL.periode.str.startswith("2025")].porsi_mb.max(), 0))
r100 = P29R.loc[100]
M("FreqB", f(r100.b_frekuensi)); M("FreqJointB", f(r100.b_frek_bersama)); M("FreqJointSE", f(r100.se_frek_bersama))
M("IdxJointB", f(r100.b_G_bersama)); M("IdxJointSE", f(r100.se_G_bersama))
M("RadTwentyfiveB", f(P29R.loc[25, "b_N"])); M("RadTwentyfiveP", f(P29R.loc[25, "ri_p_statis"], 2))
M("RadFiftyB", f(P29R.loc[50, "b_N"])); M("RadFiftyP", f(P29R.loc[50, "ri_p_statis"], 2))
M("RadTwohundredB", f(P29R.loc[200, "b_N"])); M("RadTwohundredP", f(P29R.loc[200, "ri_p_statis"], 2))
r = R40.loc["B11_N"]
M("AllB", f(r.b_rekentering)); M("AllRaw", f(r.b_mentah)); M("AllP", f(r.p_ri, 3)); M("AllLo", f(r.lo_ri)); M("AllHi", f(r.hi_ri))
M("AllN", n(r.n_satuan)); M("AllKab", n(r.n_kab)); M("AllYBar", f(r.rerata_y))
M("AllNoCovB", f(R40.loc["B11_N_tanpa2021", "b_rekentering"])); M("AllNoCovP", f(R40.loc["B11_N_tanpa2021", "p_ri"], 2))
M("BeightB", f(R40.loc["B08_N", "b_rekentering"])); M("BeightP", f(R40.loc["B08_N", "p_ri"], 2))
M("BfiveB", f(R40.loc["B05_N", "b_rekentering"])); M("BfiveP", f(R40.loc["B05_N", "p_ri"], 2))
M("AcehB", f(RA.loc["B11_N", "b_rekentering"])); M("AcehP", f(RA.loc["B11_N", "p_ri"], 2)); M("AcehN", n(RA.loc["B11_N", "n_satuan"]))
M("LooMin", f(LOO.b_rekentering.min())); M("LooMax", f(LOO.b_rekentering.max())); M("LooShare", f(100 * LOO.porsi_sumbangan.max(), 0))
M("LooPMin", f(LOO.p_ri.min(), 2)); M("LooPMax", f(LOO.p_ri.max(), 2))
a = D38.loc[(30, "ATT")]
M("PapAtt", f(a.rc_bersyarat)); M("PapLo", f(a.lo_bersyarat)); M("PapHi", f(a.hi_bersyarat)); M("PapP", f(a.p_bersyarat, 2))
M("PapN", n(D38.loc[(30, "l=0"), "N"]))
a = D38.loc[(30, "l=0")]
M("PapZeroB", f(a.rc_bersyarat)); M("PapZeroLo", f(a.lo_bersyarat)); M("PapZeroHi", f(a.hi_bersyarat))
a = D38.loc[(30, "l=1")]
M("PapOneB", f(a.rc_bersyarat)); M("PapOneLo", f(a.lo_bersyarat)); M("PapOneHi", f(a.hi_bersyarat)); M("PapOneP", f(a.p_bersyarat, 2))
a = D38.loc[(30, "k=-2")]
M("PapPlacB", f(a.rc_bersyarat)); M("PapPlacP", f(a.p_bersyarat, 2))
M("PapAllAtt", f(D38.loc[(0, "ATT"), "rc_bersyarat"])); M("PapAllPlacP", f(D38.loc[(0, "k=-2"), "p_bersyarat"], 3))

M("SdIdxRaw", f(KAT["SD of the index, raw units (M per km^2)"], 4))
M("IllusR", f(KAT["hypocentral distance (km) at which one M 6 quake at age 0 contributes one SD"], 0))
M("IllusSeven", f(KAT["contribution of one M 7 quake at 50 km at age 0, in SD"], 2))
M("MultiMin", f(100 * KAT["share of units with more than one member village, minimum over waves"], 0))
M("MultiMax", f(100 * KAT["share of units with more than one member village, maximum over waves"], 0))
p04 = (K.LOG / "p04_data_ide3_krb.log").read_text()
mm = re.search(r"balanced units ([\d,]+); krb_high 1/0/missing: ([\d,]+) /", p04)
M("NBalanced", mm.group(1).replace(",", "{,}")); M("NHigh", mm.group(2).replace(",", "{,}"))
assert int(mm.group(2).replace(",", "")) == int(R40.loc["B11_N", "n_satuan"])
M("AcehShare", f(100 * (1 - RA.loc["B11_N", "n_satuan"] / R40.loc["B11_N", "n_satuan"]), 0))
yb5, yb4 = E41.loc["B11_N_C"], E41.loc["B11_N_C_tanpa2021"]
m5, m4 = 100 * yb5.b / yb5.pct_dasar, 100 * yb4.b / yb4.pct_dasar
M("YOther", f(m4)); M("YTwentyOne", f(5 * m5 - 4 * m4))       # mean of the 2021 wave = 5 x mean(all) - 4 x mean(without 2021)
hb = []
for fn_, var, lab in HIST:
    if "without lower bound" in lab:
        continue
    d = rd(fn_)
    hb.append(d[(d.set == "B11") & (d.varian.astype(str) == var) & (d.spek == "N") & (d.koef == "statis")].b_teramati.iloc[0])
M("HistBMin", f(min(hb))); M("HistBMax", f(max(hb)))
M("PapDraws", n(D38.loc[(30, "ATT"), "tarikan_bersyarat"]))

out = ["% angka_v5.tex: written by p45_tabel_naskah.py; do not edit"]
for k, v in MAC.items():
    out.append(f"\\newcommand{{\\{k}}}{{{v}}}")
(T / "angka_v5.tex").write_text("\n".join(out) + "\n")
log.info(f"macros: {len(MAC)} written to angka_v5.tex")

# ════ Figure: dynamics ════════════════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(4.6, 2.9))
fig.subplots_adjust(left=0.13, right=0.98, top=0.95, bottom=0.2)
ks = ["F1", "L0", "L1", "L2"]
xs = np.arange(4)
for off, sp, col, lab in ((-0.09, "N_C", C1, "village and wave effects"), (0.09, "P_C", C2, "village and province $\\times$ wave effects")):
    b = np.array([D41.loc[(sp, k), "b"] for k in ks])
    s = np.array([D41.loc[(sp, k), "se_kab"] for k in ks])
    ax.errorbar(xs + off, b, yerr=1.96 * s, fmt="o", color=col, markersize=4, linewidth=1, capsize=2, label=lab)
ax.axhline(0, color=INK, linewidth=0.6)
ax.axvline(0.5, color=SOFT, linewidth=0.6, linestyle=":")
ax.set_xticks(xs)
ax.set_xticklabels(["after the\ncensus (placebo)", "since the\nprevious census", "one interval\nearlier", "two intervals\nearlier"], fontsize=7.5)
ax.set_ylabel("percentage points per SD")
ax.legend(frameon=False, fontsize=7, loc="lower right")
fig.savefig(K.FIG / "fig_v5_dl.pdf")
plt.close(fig)

# ════ Figure: estimates across estimators and versions with randomization-inference sets ══════════════════════
rows_ = [("Index, within estimator (headline)", S43.loc[("dasar", "B11_N_C")], C2),
         ("Index, without the 2021 wave", S43.loc[("dasar", "B11_N_C_tanpa2021")], C1),
         ("Index, province $\\times$ wave effects", S43.loc[("dasar", "B11_P_C")], C1),
         ("Index, first differences", FD.loc["FD_C"], C1),
         ("Intensity-based sibling", S43.loc[("allen", "B11_N_C")], C1),
         ("Half-life 3 years", S43.loc[("hl3", "B11_N_C")], C1), ("Half-life 12 years", S43.loc[("hl12", "B11_N_C")], C1),
         ("No decay", S43.loc[("tanpa_peluruhan", "B11_N_C")], C1), ("Window 10 years", S43.loc[("jendela120", "B11_N_C")], C1)]
fig, ax = plt.subplots(figsize=(5.4, 3.2))
fig.subplots_adjust(left=0.42, right=0.97, top=0.97, bottom=0.16)
for i, (lab, r, col) in enumerate(rows_):
    y = len(rows_) - 1 - i
    ax.plot([r.lo_ri, r.hi_ri], [y, y], color=col, linewidth=1.2)
    ax.plot(r.b, y, "o", color=col, markersize=4)
ax.axvline(0, color=INK, linewidth=0.6)
ax.set_yticks(range(len(rows_)))
ax.set_yticklabels([r[0] for r in rows_][::-1], fontsize=7.5)
ax.set_xlabel("percentage points per SD of each measure")
fig.savefig(K.FIG / "fig_v5_kepekaan.pdf")
plt.close(fig)
log.info("figures written: fig_v5_dl.pdf, fig_v5_kepekaan.pdf")
log.info("# done")
