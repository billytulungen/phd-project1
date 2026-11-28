"""
r05_naskah_v7.py  (v2_fable; deviation D133, logged BEFORE this code)
----------------
Tables, figures and number macros for manuscript v7 (6. paper/v7_stok_paparan/): cumulative earthquake exposure stock,
staged indices, 2011-anchored units in the high seismic hazard zone (KRB Tinggi), Borusyak-Hull recentring, IV and
randomization inference. NO ESTIMATION: every number is read from saved outputs
  q06_* (models, IV, leave-one-wave-out, placebo, validation, counts), q07_1 (strong/weak split),
  q09_* (radius, intensity thresholds, age bins, 2021 tests, drop-one-sequence), q10_* (BH diagnostics),
  q11_1 (R2 of mu), q15_* (PU 2010 populations), p47_statis (registered SNPK test, PAP v5),
  q08_validasi_scordilis/p82_5_* (observed-intensity validation), 4. cleandata/q06_indeks_2011.parquet (figure only).
Stars are not printed (AEA style). Recentred and IV inference: randomization inference over 2,000 counterfactual catalogues.
Output: 5. output/tables/tab_v7_*.tex, angka_v7.tex; 5. output/figures/fig_v7_*.pdf; log 2. log/r05_naskah_v7.log
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c00_konfig as K  # noqa: E402

V2 = HERE.parent
TAB = V2 / "5. output/tables"
FIG = V2 / "5. output/figures"
log = K.get_log("r05_naskah_v7")
M = {}


def hround(x, d=2):
    q = 10 ** d
    return math.copysign(math.floor(abs(x) * q + 0.5 + 1e-9) / q, x)


def f(x, d=2):
    s = f"{hround(x, d):,.{d}f}"
    return s.replace("-", "$-$") if s.startswith("-") else s


def ng(x):
    return f"{int(round(float(x))):,}"


def pv(p):
    return "$<$0.001" if p < 0.0005 else f"{p:.3f}"


R = pd.read_csv(TAB / "q06_1_model.csv")
IV = pd.read_csv(TAB / "q06_2_iv.csv")
LW = pd.read_csv(TAB / "q06_3_lowo.csv")
PL = pd.read_csv(TAB / "q06_4_plasebo.csv")
VA = pd.read_csv(TAB / "q06_5_validasi.csv").set_index("kode")
JG = pd.read_csv(TAB / "q06_6_jumlah_gempa.csv").set_index("kode")
DK = pd.read_csv(TAB / "q07_1_dekomposisi.csv")
Q9 = pd.read_csv(TAB / "q09_1_hasil.csv")
Q9R = pd.read_csv(TAB / "q09_2_rangkaian.csv")
PR = pd.read_csv(TAB / "q10_2_proses.csv")
BA = pd.read_csv(TAB / "q10_4_seimbang.csv")
CI = pd.read_csv(TAB / "q10_5_iv_ci.csv")
SQ = pd.read_csv(TAB / "q10_6_rangkaian.csv")
WT = pd.read_csv(TAB / "q10_7_bobot.csv").set_index("kode")
AL = pd.read_csv(TAB / "q10_8_alternatif.csv")
R2 = pd.read_csv(TAB / "q11_1_r2.csv")
P47 = pd.read_csv(TAB / "p47_statis.csv")
VT = pd.read_csv(TAB / "q08_validasi_scordilis/p82_5_validasi_titik.csv")
VP = pd.read_csv(TAB / "q08_validasi_scordilis/p82_5_pga.csv").set_index("kelompok")

ORDER = ["PROM", "PROM_H", "PGA_R", "MMI_S", "PGA_RT", "PGA_S", "PGA_ZR", "MMI_A", "PGA_SM", "MMI_SM"]
LAB = {"PROM": "1. Magnitude over squared distance", "PROM_H": "2. Index 1 with focal depth",
       "PGA_R": "3. Predicted PGA, reference rock", "MMI_S": "4. Predicted intensity above V",
       "PGA_RT": "5. Index 3, felt shaking only", "PGA_S": "6. Index 3, local site conditions",
       "PGA_ZR": "7. Index 3, one equation only", "MMI_A": "8. Intensity prediction equation",
       "PGA_SM": "9. ShakeMap PGA", "MMI_SM": "10. ShakeMap intensity above V"}
BASE = "PGA_R"


def row(k, sp, form, model="M1", koef="G", df=R):
    x = df[(df.kode == k) & (df.spek == sp) & (df.bentuk == form) & (df.model == model) & (df.koef == koef)]
    assert len(x) == 1, (k, sp, form, model, koef, len(x))
    return x.iloc[0]


def q9(model, koef, sp="spek2", form="recentered"):
    x = Q9[(Q9.model == model) & (Q9.koef == koef) & (Q9.spek == sp) & (Q9.bentuk == form)]
    assert len(x) == 1, (model, koef, sp, form, len(x))
    return x.iloc[0]


def ivrow(k, sp, sampel="2011-2024", df=IV):
    x = df[(df.kode == k) & (df.spek == sp) & (df.sampel == sampel)]
    assert len(x) == 1, (k, sp, sampel)
    return x.iloc[0]


def grp(lines, ncol):
    assert len(lines) == len(ORDER)
    return ([f"\\multicolumn{{{ncol}}}{{l}}{{\\textit{{Panel A. Stages of the index}}}} \\\\"] + lines[:4]
            + ["\\addlinespace", f"\\multicolumn{{{ncol}}}{{l}}{{\\textit{{Panel B. Comparison measures}}}} \\\\"] + lines[4:])


def bp(b, p):
    return f"{f(b)} & [{pv(p)}]"


# ── headline: index 3, spec 2, recentred ───────────────────────────────────────────────────────────────────────
r2 = row(BASE, 2, "recentered")
r1 = row(BASE, 1, "recentered")
t2 = row(BASE, 2, "biasa")
t1 = row(BASE, 1, "biasa")
iv2, iv1 = ivrow(BASE, 2), ivrow(BASE, 1)
ci2 = CI[(CI.kode == BASE) & (CI.spek == 2) & (CI.sampel == "2011-2024")].iloc[0]
ci1 = CI[(CI.kode == BASE) & (CI.spek == 1) & (CI.sampel == "2011-2024")].iloc[0]
ci2n = CI[(CI.kode == BASE) & (CI.spek == 2) & (CI.sampel == "tanpa 2021")].iloc[0]
al0 = AL[(AL.kode == BASE) & (AL.spek == 2) & (AL.proses == "P0")].iloc[0]
al1 = AL[(AL.kode == BASE) & (AL.spek == 1) & (AL.proses == "P0")].iloc[0]
al4 = AL[(AL.kode == BASE) & (AL.spek == 2) & (AL.proses == "P0-P3")].iloc[0]
ybar = r2.rata_y
M.update(MainAbs=f(abs(r2.b)), NUnits=ng(r2.n_satuan), NDist=ng(r2.n_kab), YBar=f(ybar), SdG=f(r2.sd_x, 3),
         MainB=f(r2.b), MainSE=f(r2.se_kab), MainP=pv(r2.p_ri), MainPct=f(abs(100 * r2.b / ybar), 0),
         MainSOne=f(r1.b), MainSOneP=pv(r1.p_ri),
         TwB=f(t2.b), TwSE=f(t2.se_kab), TwP=pv(t2.p_t_kab), TwOneB=f(t1.b),
         IvB=f(iv2.b_iv), IvPi=f(iv2.pi, 3), IvF=ng(iv2.F_kab), IvP=pv(iv2.p_ri_nol), IvLo=f(ci2.ci_iv_bawah), IvHi=f(ci2.ci_iv_atas),
         IvPct=f(abs(100 * iv2.b_iv / ybar), 0), IvLoPct=f(abs(100 * ci2.ci_iv_bawah / ybar), 0), IvHiPct=f(abs(100 * ci2.ci_iv_atas / ybar), 0),
         IvOneB=f(iv1.b_iv), IvOneLo=f(ci1.ci_iv_bawah), IvOneHi=f(ci1.ci_iv_atas),
         CtlB=f(al0.b_kontrol_mu), CtlP=pv(al0.p_ri_kontrol_mu), CtlOneB=f(al1.b_kontrol_mu), CtlFourB=f(al4.b_kontrol_mu), CtlFourP=pv(al4.p_ri_kontrol_mu),
         NoTwentyOneB=f(ci2n.b_rf), NoTwentyOneP=pv(ci2n.p_ri_rf), NoTwentyOneIvLo=f(ci2n.ci_iv_bawah), NoTwentyOneIvHi=f(ci2n.ci_iv_atas))
# a move from the 10th to the 90th percentile of the recentred stock, in SD units, from the cleaned panel (no outcome used)
Q6P = pd.read_parquet(V2 / "4. cleandata/q06_indeks_2011.parquet")
zt = (Q6P[f"G_{BASE}"] - Q6P[f"mu_G_{BASE}"]) / r2.sd_x
pnt = np.quantile(zt, 0.9) - np.quantile(zt, 0.1)
M.update(PNinetyTen=f(pnt), MoveB=f(abs(pnt * r2.b)), MovePct=f(abs(100 * pnt * r2.b / ybar), 0), GMean=f(Q6P[f"G_{BASE}"].mean(), 3),
         GMed=f(Q6P[f"G_{BASE}"].median(), 3), GNinetyNine=f(Q6P[f"G_{BASE}"].quantile(0.99), 3))
ywave = Q6P.groupby("wave").y.mean()
for w, nm in zip([2011, 2014, 2018, 2021, 2024], ["One", "Four", "Eight", "TwentyOne", "TwentyFour"]):
    M[f"YWave{nm}"] = f(ywave[w])

# ── Table: main estimates for index 3 ─────────────────────────────────────────────────────────────────────────
cols = [("Plain TWFE", 1, t1.b, t1.se_kab, None, None), ("Plain TWFE", 2, t2.b, t2.se_kab, None, None),
        ("Recentred", 1, r1.b, r1.se_kab, r1.p_ri, None), ("Recentred", 2, r2.b, r2.se_kab, r2.p_ri, None),
        ("IV", 1, iv1.b_iv, iv1.se_iv_kab, iv1.p_ri_nol, (ci1.ci_iv_bawah, ci1.ci_iv_atas)),
        ("IV", 2, iv2.b_iv, iv2.se_iv_kab, iv2.p_ri_nol, (ci2.ci_iv_bawah, ci2.ci_iv_atas)),
        ("Control for $\\mu$", 1, al1.b_kontrol_mu, np.nan, al1.p_ri_kontrol_mu, None),
        ("Control for $\\mu$", 2, al0.b_kontrol_mu, np.nan, al0.p_ri_kontrol_mu, None)]
L = ["Exposure stock (per SD) & " + " & ".join(f(c[2]) for c in cols) + " \\\\",
     " & " + " & ".join(f"({f(c[3])})" if np.isfinite(c[3]) else "" for c in cols) + " \\\\",
     "Randomization-inference $p$ & " + " & ".join(pv(c[4]) if c[4] is not None else "" for c in cols) + " \\\\",
     "95\\% RI confidence set & " + " & ".join(f"[{f(c[5][0])}, {f(c[5][1])}]" if c[5] else "" for c in cols) + " \\\\",
     "\\addlinespace",
     "First stage & & & & & " + f"{f(iv1.pi, 3)} & {f(iv2.pi, 3)} & & \\\\",
     "Province $\\times$ wave effects & No & Yes & No & Yes & No & Yes & No & Yes \\\\",
     f"Village units & \\multicolumn{{8}}{{c}}{{{ng(r2.n_satuan)}}} \\\\",
     f"Districts (clusters) & \\multicolumn{{8}}{{c}}{{{ng(r2.n_kab)}}} \\\\",
     f"Mean of outcome (\\%) & \\multicolumn{{8}}{{c}}{{{f(ybar)}}} \\\\"]
tab = ("\\begin{tabular}{lcccccccc}\n\\toprule\n & \\multicolumn{2}{c}{Plain TWFE} & \\multicolumn{2}{c}{Recentred} & \\multicolumn{2}{c}{Recentred IV} & \\multicolumn{2}{c}{Control for $\\mu$} \\\\\n"
       "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}\\cmidrule(lr){8-9}\n & (1) & (2) & (3) & (4) & (5) & (6) & (7) & (8) \\\\\n\\midrule\n"
       + "\n".join(L) + "\n\\bottomrule\n\\end{tabular}\n")
(TAB / "tab_v7_utama.tex").write_text(tab)

# ── Table: ladder of indices (M1) ─────────────────────────────────────────────────────────────────────────────
lines = []
for k in ORDER:
    a, b_, c_ = row(k, 2, "biasa"), row(k, 1, "recentered"), row(k, 2, "recentered")
    iv = ivrow(k, 2)
    v = VA.loc[k]
    lines.append(f"{LAB[k]} & {f(v.kor_PGA_SM)} & {f(a.b)} & {f(b_.b)} [{pv(b_.p_ri)}] & {f(c_.b)} [{pv(c_.p_ri)}] & {f(abs(100 * c_.b / c_.rata_y), 0)} & {f(iv.b_iv)} \\\\")
tab = ("\\begin{tabular}{lcccccc}\n\\toprule\n & \\makecell{Correlation\\\\with ShakeMap\\\\PGA stock} & \\makecell{Plain\\\\TWFE\\\\(2)} & \\makecell{Recentred\\\\(1)} & \\makecell{Recentred\\\\(2)} & \\makecell{\\% of\\\\mean\\\\(2)} & \\makecell{IV\\\\(2)} \\\\\n\\midrule\n"
       + "\n".join(grp(lines, 7)) + "\n\\bottomrule\n\\end{tabular}\n")
(TAB / "tab_v7_tangga.tex").write_text(tab)
rec2 = {k: row(k, 2, "recentered") for k in ORDER}
M.update(PromB=f(rec2["PROM"].b), PromP=pv(rec2["PROM"].p_ri), PromHB=f(rec2["PROM_H"].b), PromHP=pv(rec2["PROM_H"].p_ri),
         MmiB=f(rec2["MMI_S"].b), MmiP=pv(rec2["MMI_S"].p_ri), FeltB=f(rec2["PGA_RT"].b), FeltP=pv(rec2["PGA_RT"].p_ri),
         SmPgaB=f(rec2["PGA_SM"].b), SmPgaP=pv(rec2["PGA_SM"].p_ri), SmMmiB=f(rec2["MMI_SM"].b), SmMmiP=pv(rec2["MMI_SM"].p_ri),
         NIdxNeg=str(sum(rec2[k].b < 0 for k in ORDER)), RecMin=f(min(rec2[k].b for k in ORDER)), RecMax=f(max(rec2[k].b for k in ORDER)),
         NSigTen=str(sum(rec2[k].p_ri < 0.10 for k in ORDER)),
         KorBaseSM=f(VA.loc[BASE, "kor_PGA_SM"]), KorBaseSMm=f(VA.loc[BASE, "kor_MMI_SM"]), KorPromSM=f(VA.loc["PROM", "kor_PGA_SM"]),
         KorPromHSM=f(VA.loc["PROM_H", "kor_PGA_SM"]), KorMmiSM=f(VA.loc["MMI_S", "kor_MMI_SM"]),
         NQuakes=ng(JG.loc[BASE, "gempa_menyumbang"]), NSeq=ng(JG.loc[BASE, "rangkaian"]),
         NQuakesProm=ng(JG.loc["PROM", "gempa_menyumbang"]), NPairs=ng(JG.loc[BASE, "pasangan_satuan_gempa"]))

# ── Table: dynamics (new shocks, old stock, interaction, age bins, placebo) ───────────────────────────────────
n2, l2 = row(BASE, 2, "recentered", "M2", "N"), row(BASE, 2, "recentered", "M2", "L")
h3 = row(BASE, 2, "recentered", "M3", "H")
pl2 = PL[(PL.kode == BASE) & (PL.spek == 2)].iloc[0]
pl1 = PL[(PL.kode == BASE) & (PL.spek == 1)].iloc[0]
ages = [("0-1", "0--1 years"), ("1-3", "1--3 years"), ("3-6", "3--6 years"), ("6-99", "More than 6 years")]
L = ["\\multicolumn{3}{l}{\\textit{Panel A. Shocks since the previous census and the older stock}} \\\\",
     f"New shocks $\\tilde N_{{it}}$ & {f(n2.b)} ({f(n2.se_kab)}) & {pv(n2.p_ri)} \\\\",
     f"Older stock $\\tilde L_{{it}}$ & {f(l2.b)} ({f(l2.se_kab)}) & {pv(l2.p_ri)} \\\\",
     f"New shocks $\\times$ older stock $\\tilde H_{{it}}$ & {f(h3.b)} ({f(h3.se_kab)}) & {pv(h3.p_ri)} \\\\",
     "\\addlinespace", "\\multicolumn{3}{l}{\\textit{Panel B. Stock by age of the earthquake, no decay, entered jointly}} \\\\"]
for b_, lab in ages:
    x = q9("R300 umur", f"R300 umur {b_}")
    L.append(f"{lab} & {f(x.b)} ({f(x.se_kab)}) & {pv(x.p_ri)} \\\\")
L += ["\\addlinespace", "\\multicolumn{3}{l}{\\textit{Panel C. Placebo: shocks after the census, added to the main model}} \\\\",
      f"Shocks between census $t$ and $t+1$ & {f(pl2.b_plasebo)} ({f(pl2.se_plasebo)}) & {pv(pl2.p_ri_plasebo)} \\\\",
      f"Exposure stock in the same model & {f(pl2.b_G)} & {pv(pl2.p_ri_G)} \\\\"]
tab = ("\\begin{tabular}{lcc}\n\\toprule\n & Coefficient (SE) & RI $p$ \\\\\n\\midrule\n" + "\n".join(L) + "\n\\bottomrule\n\\end{tabular}\n")
(TAB / "tab_v7_dinamika.tex").write_text(tab)
ag = {b_: q9("R300 umur", f"R300 umur {b_}") for b_, _ in ages}
M.update(NewB=f(n2.b), NewP=pv(n2.p_ri), OldB=f(l2.b), OldP=pv(l2.p_ri), InterB=f(h3.b), InterP=pv(h3.p_ri),
         AgeA=f(ag["0-1"].b), AgeAP=pv(ag["0-1"].p_ri), AgeB=f(ag["1-3"].b), AgeBP=pv(ag["1-3"].p_ri),
         AgeC=f(ag["3-6"].b), AgeCP=pv(ag["3-6"].p_ri), AgeD=f(ag["6-99"].b), AgeDP=pv(ag["6-99"].p_ri),
         PlacB=f(pl2.b_plasebo), PlacP=pv(pl2.p_ri_plasebo), PlacOneB=f(pl1.b_plasebo), PlacOneP=pv(pl1.p_ri_plasebo))
dk = DK[(DK.sampel == "2011-2024") & (DK.spek == 2) & (DK.bentuk == "recentered, per 1 g")].set_index("koef")
M.update(StrongG=f(dk.loc["kuat (MMI >= V)", "b"]), WeakG=f(dk.loc["lemah (MMI < V)", "b"]),
         StrongWeakP=pv(dk.loc["selisih lemah - kuat", "p_ri"]))

# ── Table: threats (waves, 2021, populations, registered test, sequences, processes, radius) ──────────────────
def lw(s):
    x = LW[(LW.kode == BASE) & (LW.spek == 2) & (LW.bentuk == "recentered") & (LW.sampel == s)]
    return x.iloc[0]


L = ["\\multicolumn{4}{l}{\\textit{Panel A. Census waves}} \\\\"]
for s, lab in [("tanpa 2011", "Without 2011"), ("tanpa 2014", "Without 2014"), ("tanpa 2018", "Without 2018"), ("tanpa 2021", "Without 2021 (COVID-19 recall window)"), ("tanpa 2024", "Without 2024")]:
    x = lw(s)
    L.append(f"{lab} & {f(x.b)} & ({f(x.se_kab)}) & {pv(x.p_ri)} \\\\")
x = q9("R300 d5 interaksi 2021", "R300 x 2021")
y_ = q9("R300 d5 interaksi 2021", "R300")
L.append(f"Stock, all waves, with stock $\\times$ 2021 & {f(y_.b)} & ({f(y_.se_kab)}) & {pv(y_.p_ri)} \\\\")
L.append(f"\\quad Stock $\\times$ 2021 & {f(x.b)} & ({f(x.se_kab)}) & {pv(x.p_ri)} \\\\")
for key, lab in [("d3 konflik 2011", "Mass fight in 2011 $\\times$ wave"), ("d1 penduduk", "Population quintile 2011 $\\times$ wave"),
                 ("d4 kabupaten x gelombang", "District $\\times$ wave effects"), ("d6 tanpa antarpelajar", "Outcome excluding fights among students")]:
    x = q9(f"R300 {key}", "R300")
    L.append(f"{lab} & {f(x.b)} & ({f(x.se_kab)}) & {pv(x.p_ri)} \\\\")
L += ["\\addlinespace", "\\multicolumn{4}{l}{\\textit{Panel B. Sequences and assignment process}} \\\\"]
lo3 = Q9[Q9.model.str.startswith("R300 tanpa rangkaian") & (Q9.bentuk == "recentered") & (Q9.spek == "spek2")]
palu = q9("R300 tanpa rangkaian 21659", "R300 tanpa 21659")
L.append(f"Drop one of the ten largest sequences: range & \\multicolumn{{2}}{{c}}{{{f(lo3.b.min())} to {f(lo3.b.max())}}} & {pv(lo3.p_ri.min())}--{pv(lo3.p_ri.max())} \\\\")
L.append(f"\\quad Without the 2018 Palu sequence & {f(palu.b)} & ({f(palu.se_kab)}) & {pv(palu.p_ri)} \\\\")
for pr, lab in [("P1", "Permute only sequences since 2000"), ("P2", "Permute within zone and source type"), ("P3", "Permute across all zones")]:
    x = AL[(AL.kode == BASE) & (AL.spek == 2) & (AL.proses == pr)].iloc[0]
    L.append(f"{lab} & {f(x.b_rf_recentered)} & & {pv(x.p_ri_rf)} \\\\")
L += ["\\addlinespace", "\\multicolumn{4}{l}{\\textit{Panel C. Distance cut-off}} \\\\"]
for d_ in (100, 200):
    x = q9(f"R{d_}", f"R{d_}")
    L.append(f"Earthquakes within {d_} km only & {f(x.b)} & ({f(x.se_kab)}) & {pv(x.p_ri)} \\\\")
L += ["\\addlinespace", "\\multicolumn{4}{l}{\\textit{Panel D. Population defined by the 2010 national hazard map}} \\\\"]
for d_, lab in [("q15_pu2010_ge040", "PGA $\\ge$ 0.40 g (500-year rock)"), ("q15_pu2010_ge025", "PGA $\\ge$ 0.25 g (500-year rock)")]:
    rr = pd.read_csv(TAB / d_ / "q06_1_model.csv")
    x = row(BASE, 2, "recentered", df=rr)
    L.append(f"{lab}; {ng(x.n_satuan)} units, mean {f(x.rata_y)} & {f(x.b)} & ({f(x.se_kab)}) & {pv(x.p_ri)} \\\\")
    M[f"Pu{'Forty' if '040' in d_ else 'TwentyFive'}B"] = f(x.b)
    M[f"Pu{'Forty' if '040' in d_ else 'TwentyFive'}P"] = pv(x.p_ri)
    M[f"Pu{'Forty' if '040' in d_ else 'TwentyFive'}N"] = ng(x.n_satuan)
    x1 = row(BASE, 1, "recentered", df=rr)
    M[f"Pu{'Forty' if '040' in d_ else 'TwentyFive'}OneB"] = f(x1.b)
    M[f"Pu{'Forty' if '040' in d_ else 'TwentyFive'}OneP"] = pv(x1.p_ri)
tab = ("\\begin{tabular}{lccc}\n\\toprule\n & Coefficient & SE & RI $p$ \\\\\n\\midrule\n" + "\n".join(L) + "\n\\bottomrule\n\\end{tabular}\n")
(TAB / "tab_v7_ancaman.tex").write_text(tab)
others = [lw(s) for s in ("tanpa 2011", "tanpa 2014", "tanpa 2018", "tanpa 2024")]
x21, y21 = q9("R300 d5 interaksi 2021", "R300 x 2021"), q9("R300 d5 interaksi 2021", "R300")
M.update(LwMin=f(min(o.b for o in others)), LwMax=f(max(o.b for o in others)), LwPMax=pv(max(o.p_ri for o in others)),
         IntTwentyOne=f(x21.b), IntTwentyOneP=pv(x21.p_ri), IntBase=f(y21.b), IntBaseP=pv(y21.p_ri),
         ConfElevenB=f(q9("R300 d3 konflik 2011", "R300").b), ConfElevenP=pv(q9("R300 d3 konflik 2011", "R300").p_ri),
         DistWaveB=f(q9("R300 d4 kabupaten x gelombang", "R300").b), DistWaveP=pv(q9("R300 d4 kabupaten x gelombang", "R300").p_ri),
         StudB=f(q9("R300 d6 tanpa antarpelajar", "R300").b), PopQB=f(q9("R300 d1 penduduk", "R300").b),
         SeqMin=f(lo3.b.min()), SeqMax=f(lo3.b.max()), SeqPMax=pv(lo3.p_ri.max()), PaluB=f(palu.b), PaluP=pv(palu.p_ri),
         RHundred=f(q9("R100", "R100").b), RHundredP=pv(q9("R100", "R100").p_ri), RTwoHundred=f(q9("R200", "R200").b))
alt = AL[(AL.kode == BASE) & (AL.spek == 2) & AL.proses.isin(["P1", "P2", "P3"])]
M.update(AltMin=f(alt.b_rf_recentered.min()), AltMax=f(alt.b_rf_recentered.max()), AltPMax=pv(alt.p_ri_rf.max()))

# ── Registered test on news-based records (PAP v5, K0) ────────────────────────────────────────────────────────
k0 = P47[(P47.kode == "K0") & (P47.kolom == "utama") & (P47.paparan == "promotor")].iloc[0]
M.update(KzB=f(k0.b), KzP=pv(k0.p_ri), KzLo=f(k0.lo_ri), KzHi=f(k0.hi_ri), KzMean=f(k0.rata_y, 1), KzN=ng(k0.n_unit),
         KzNObs=ng(k0.n_obs), KzMde=f(k0.mde), KzLoPct=f(abs(100 * k0.lo_ri / k0.rata_y), 0), KzHiPct=f(100 * k0.hi_ri / k0.rata_y, 0))

# ── BH diagnostics ────────────────────────────────────────────────────────────────────────────────────────────
pr = PR[PR.kode == BASE].set_index(["uji", "bagian"])
bal = BA[(BA.kode == BASE) & (BA.bentuk == "recentered")].set_index("kovariat")
sq = SQ[SQ.kode == BASE].sort_values("pangsa_variansi", ascending=False)
a_ = np.sort(np.abs(sq.pangsa_variansi.to_numpy()))[::-1]
cum = np.cumsum(a_) / a_.sum()  # same definition as r02 (absolute shares)
w3 = WT.loc[BASE]
r2fe = R2[(R2.kode == BASE)].set_index("bentuk")
M.update(ProcAllP=pv(pr.loc[("r = 1: rata-rata G", "semua gelombang"), "p_ri"]), ProcElevenP=pv(pr.loc[("r = 1: rata-rata G", "2011"), "p_ri"]),
         ProcMuP=pv(pr.loc[("r = mu: kovarians z~ dan mu", "FE spek 2"), "p_ri"]),
         BalP=pv(bal["p_ri_gabungan"].iloc[0]), BalConfP=pv(bal.loc["konflik 2011", "p_ri"]), BalRTwo=f(bal["r2"].iloc[0], 3),
         EffSeq=f(1 / (sq.pangsa_variansi.to_numpy() ** 2).sum(), 1), SeqAll=ng(len(sq)), SeqHalf=str(int(np.searchsorted(cum, 0.5) + 1)),
         PaluVar=f(100 * sq.set_index("kepala").loc[21659, "pangsa_variansi"], 1), PaluRf=f(sq.set_index("kepala").loc[21659, "sumbangan_rf"]),
         RfExact=f(sq.rf_eksak.iloc[0]),
         WNeg=f(100 * w3.pangsa_bobot_negatif, 1), WTwentyOne=f(100 * w3.pangsa_2021, 0), WAceh=f(100 * float(w3.provinsi_teratas.split(";")[0].split(":")[1]), 0),
         RTwoPool=f(r2fe.loc["pooled", "r2"]), ResidVar=f(100 * r2fe.loc["FE satuan + provinsi x gelombang", "sisa_var_G"], 1),
         RTwoFe=f(r2fe.loc["FE satuan + provinsi x gelombang", "r2"]))

# ── validation against observed shaking ───────────────────────────────────────────────────────────────────────
vt = VT[(VT.himpunan == "utama (D104)")]
a = vt[vt.dimensi == "semua"].iloc[0]
L = []
for dim, kel, nm in [("semua", "semua", "All"), ("rezim", "kerak", "Shallow crustal"), ("rezim", "antarmuka", "Interface"),
                     ("rezim", "intraslab", "Intraslab"), ("kelas magnitudo (katalog)", "M7-7,9", "Magnitude 7--7.9")]:
    x = vt[(vt.dimensi == dim) & (vt.kelompok == kel)].iloc[0]
    L.append(f"{nm} & {ng(x.n_pasangan)} & {ng(x.n_gempa)} & {f(x.mae_A)} & {f(x.mae_P)} \\\\")
tab = ("\\begin{tabular}{lcccc}\n\\toprule\n & & & \\multicolumn{2}{c}{Mean absolute error (MMI units)} \\\\\n\\cmidrule(lr){4-5}\n"
       "Earthquakes & Observations & Earthquakes & \\makecell{Intensity prediction\\\\equation (index 8)} & \\makecell{Ground-motion\\\\equations (index 4)} \\\\\n\\midrule\n"
       + "\n".join(L) + "\n\\bottomrule\n\\end{tabular}\n")
(TAB / "tab_v7_validasi.tex").write_text(tab)
pga = VP.loc["semua (R <= 300 km)"]
pgs = VP.loc["pga teramati >= 0,02 g"]
M.update(VObs=ng(a.n_pasangan), VEq=ng(a.n_gempa), VMaeP=f(a.mae_P), VMaeA=f(a.mae_A),
         VPgaN=ng(pga.n_stasiun_gempa), VPgaFactor=f(math.exp(pga.bias_ln_P), 1), VPgaStrongN=ng(pgs.n_stasiun_gempa),
         VPgaStrongBias=f(pgs.bias_ln_P))
JGt = JG.loc[BASE]
lines = []
for k in ORDER:
    j, v = JG.loc[k], VA.loc[k]
    lines.append(f"{LAB[k]} & {ng(j.gempa_menyumbang)} & {ng(j.rangkaian)} & {f(100 * v.pangsa_positif, 0)} & {f(v.kor_PGA_SM)} & {f(v.kor_MMI_SM)} & {f(v.kor_dengan_mu)} \\\\")
tab = ("\\begin{tabular}{lcccccc}\n\\toprule\n & & & & \\multicolumn{2}{c}{Correlation with ShakeMap stock} & \\\\\n\\cmidrule(lr){5-6}\n"
       "Index & Earthquakes & Sequences & \\makecell{\\% unit-waves\\\\positive} & PGA & Intensity & \\makecell{Correlation\\\\with $\\mu_{it}$} \\\\\n\\midrule\n"
       + "\n".join(grp(lines, 7)) + "\n\\bottomrule\n\\end{tabular}\n")
(TAB / "tab_v7_indeks.tex").write_text(tab)


# ── data facts (QA tables written by q01, q02, q06, q11b; no outcome) ────────────────────────────────────────
CAT = pd.read_csv(TAB / "q06_catatan.csv").set_index("butir")
sw = CAT.loc["pangsa PGA dari pasangan MMI < V", "nilai"]
H1 = pd.read_csv(TAB / "q01_hitungan.csv").set_index("ukuran").nilai
C2 = pd.read_csv(TAB / "q02_cocok_ringkas.csv").set_index("butir").nilai
KY = pd.read_csv(TAB / "q11b_krb_tahun_ringkas.csv").set_index("tahun")
yrs = [int(y) for y in KY.index if y.isdigit()]
M.update(ShareWeak=f(100 * float(sw.split(";")[0].split()[-1]), 0), NAllUnits=ng(H1["satuan"]), NBal=ng(H1["satuan_seimbang"]),
         NMulti=ng(H1["satuan_lebih_dari_1_desa_2011"]), NVil=ng(C2["desa PODES 2011"]), PolyShare=f(100 * float(C2["pangsa dengan poligon"]), 1),
         KrbMin=str(min(yrs)), KrbMax=str(max(yrs)), KrbUnk=f(100 * KY.loc["tidak diketahui", "pangsa"], 0),
         KrbFourteen=f(100 * KY.loc["2014", "pangsa"], 0), PosShare=f(100 * VA.loc[BASE, "pangsa_positif"], 0), PosShareProm=f(100 * VA.loc["PROM", "pangsa_positif"], 1))

# ── figures ───────────────────────────────────────────────────────────────────────────────────────────────────
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
plt.rcParams.update({"font.size": 9})
fig, ax = plt.subplots(figsize=(5.2, 4.2))
xg, mg = Q6P[f"G_{BASE}"].to_numpy(), Q6P[f"mu_G_{BASE}"].to_numpy()
hb = ax.hexbin(mg, xg, gridsize=60, bins="log", cmap="Greys", mincnt=1, linewidths=0)
lim = [0, max(np.quantile(xg, 0.999), np.quantile(mg, 0.999))]
ax.plot(lim, lim, "k--", lw=1)
ax.set_xlim(lim), ax.set_ylim(lim)
ax.set_xlabel("Expected exposure $\\mu_{it}$ (g)"), ax.set_ylabel("Realised exposure $G_{it}$ (g)")
fig.colorbar(hb, ax=ax, shrink=0.8, label="Village-census observations (log scale)")
fig.savefig(FIG / "fig_v7_aktual_harapan.pdf", bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.4, 4.0))
ys = np.arange(len(ORDER))[::-1]
for yy, k in zip(ys, ORDER):
    x = rec2[k]
    q = x.ri_q95 if np.isfinite(x.ri_q95) else np.nan
    ax.plot([x.b - q, x.b + q], [yy, yy], color="0.4", lw=1.4)
    ax.plot(x.b, yy, "o", color="black" if k == BASE else "0.4", ms=6 if k == BASE else 4.5)
ax.axvline(0, color="0.2", lw=0.8)
ax.set_yticks(ys), ax.set_yticklabels([LAB[k] for k in ORDER])
ax.set_xlabel("Percentage points per SD of the recentred stock")
fig.savefig(FIG / "fig_v7_tangga.pdf", bbox_inches="tight")
plt.close(fig)

(TAB / "angka_v7.tex").write_text("% generated by 1. dofiles/r05_naskah_v7.py (D133); do not edit\n"
                                  + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
for k, v in M.items():
    log.info(f"  {k} = {v}")
log.info(f"# r05 done: {len(M)} macros")
