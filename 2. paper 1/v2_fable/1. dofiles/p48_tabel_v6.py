"""
p48_tabel_v6.py  (v2_fable; tables, one figure and in-text numbers of the v6 manuscript, confirmatory part)
---------------
Reads the result files of the pre-registered run (p47, PAP v5, gate G4), the power file of gate G2 (p46), the
conflict-panel descriptives (k01), the earlier MMI-based results that PAP v5 section 0 discloses (m02; E27 of the
first design) and the hash files of the plan, and writes every v6 table body, one figure and a macro file with
every number that the text of 6. paper/v6_konfirmatori quotes about the confirmatory analysis. The numbers that the
manuscript keeps from v5 (index, validation, PODES application) stay in angka_v5.tex and tab_v5_*.tex, written by
p45_tabel_naskah.py; this script does not rewrite them.
No estimation of any kind is done here: each cell and each macro is a value read from a file, a rescaling of it
(shares x 100) or a ratio of two such values. No significance stars; standard errors in parentheses.
Input : 5. output/tables/{p47_statis,p47_dl,p47_keseimbangan,p47_wy,p47_aturan_baca,p47_cek_identitas,p46_d87_mde,
        p41_estimasi,k01_snpk_sebaran_tahun_kecamatan,k01_snpk_tautan_tahun,m02_hasil_bulanan}.csv;
        ../5. output/tables/g5_07_acled_indonesia.csv; quality_reports/{PAP_v5.sha256,PAP_v5_kode.sha256,
        k01_konflik_qa.md}; 2. log/{p46_d87_daya,p47_pap5_estimasi}.log
Output: 5. output/tables/tab_v6_*.tex; 5. output/tables/angka_v6.tex; 5. output/figures/fig_v6_konfirmatori.pdf;
        2. log/p48_tabel_v6.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I p48_tabel_v6.py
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

log = K.get_log("p48_tabel_v6")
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
    s = str(Decimal(repr(abs(float(x)))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP))
    return ("$-$" if (x < 0 and float(s) != 0) else "") + s


def n(x: float) -> str:
    return f"{int(round(x)):,}".replace(",", "{,}")


def se(x: float, d: int = 2) -> str:
    return "(" + f(x, d) + ")"


def ci(lo: float, hi: float, d: int = 2) -> str:
    return f"[{f(lo, d)}; {f(hi, d)}]"


def write(name: str, lines: list) -> None:
    (T / f"tab_v6_{name}.tex").write_text("\n".join(lines) + "\n")
    log.info(f"table tab_v6_{name}.tex ({len(lines)} lines)")


MAC = {}


def M(name: str, val: str) -> None:
    assert re.fullmatch(r"[A-Za-z]+", name), name
    assert name not in MAC, name
    MAC[name] = val


# ════ load ══════════════════════════════════════════════════════════════════════════════════════════════════
S = rd("p47_statis")
DL = rd("p47_dl")
BAL = rd("p47_keseimbangan")
WY = rd("p47_wy")
AB = rd("p47_aturan_baca")
CEK = rd("p47_cek_identitas")
MDE = rd("p46_d87_mde")
E41 = rd("p41_estimasi").set_index("spek")
SEB = rd("k01_snpk_sebaran_tahun_kecamatan")
TAUT = rd("k01_snpk_tautan_tahun")
M02 = rd("m02_hasil_bulanan").set_index("spek")
E27 = pd.read_csv(K.P / "5. output/tables/g5_07_acled_indonesia.csv").set_index("estimand")

assert not S.duplicated(["kode", "luaran", "kolom"]).any()
SX = S.set_index(["kode", "luaran", "kolom"])
DX = DL.set_index(["kode", "luaran", "komponen"])
WX = WY.set_index(["kode", "luaran"])
AX = AB.assign(key=AB.kode + "|" + AB.luaran).set_index("key")


def st(kode: str, luaran: str, kolom: str = "utama") -> pd.Series:
    return SX.loc[(kode, luaran, kolom)]


# Susenas outcomes are shares (0-1) or logs in the result files; the manuscript reports them x 100
# (percentage points; log points x 100). Conflict indicators are already x 100.
SUS = ["korban_any", "lexp", "kerja_share", "tani_share", "food_share", "bs_any", "bs_pkh", "bs_kks", "bs_bpnt",
       "migran_kab_share", "lantai_tanah", "atap_rapuh", "rumah_milik", "bencana_alami", "bencana_trauma"]


def sc(luaran: str) -> float:
    return 100.0 if luaran in SUS else 1.0


def scm(luaran: str) -> float:
    """Scale of the outcome mean: log expenditure is shown as a log, shares as percent."""
    return 1.0 if luaran == "lexp" else sc(luaran)


LAB = {
    ("K0", "a_komunal"): "Communal conflict, SNPK (primary)",
    ("K1", "b_konflik"): "Any violent conflict, SNPK",
    ("K2", "a_komunal"): "Mob violence, ACLED",
    ("K3", "a2_kerusuhan"): "Riots, ACLED",
    ("K4", "b_kekerasan"): "Any violent event, ACLED",
    ("K5", "c_protes"): "Protests, ACLED",
    ("K6", "korban_any"): "Household with a victim of crime",
    ("M1", "lexp"): "Log expenditure per capita (estimates $\\times 100$)",
    ("M1", "kerja_share"): "Adults employed",
    ("M1", "tani_share"): "Employed adults in agriculture",
    ("M1", "food_share"): "Food share of expenditure",
    ("M2", "bs_any"): "Any social assistance",
    ("M2", "bs_pkh"): "Conditional cash transfer (PKH)",
    ("M2", "bs_kks"): "Social protection card (KPS/KKS)",
    ("M2", "bs_bpnt"): "Non-cash food assistance (BPNT)",
    ("M3", "migran_kab_share"): "Arrived from another district",
    ("V1", "bencana_alami"): "Experienced a natural disaster",
    ("V2", "bencana_trauma"): "Trauma from a natural disaster",
    ("V3", "lantai_tanah"): "Earth floor",
    ("V3", "atap_rapuh"): "Roof of bamboo, straw or leaves",
    ("V3", "rumah_milik"): "Owns the dwelling",
}
FAM = [("K", "Panel A. Conflict in other sources (family K)",
        [("K1", "b_konflik"), ("K2", "a_komunal"), ("K3", "a2_kerusuhan"), ("K4", "b_kekerasan"), ("K5", "c_protes"),
         ("K6", "korban_any")]),
       ("M1", "Panel B. Opportunity cost and income (family M1)",
        [("M1", "lexp"), ("M1", "kerja_share"), ("M1", "tani_share"), ("M1", "food_share")]),
       ("M2", "Panel C. Contested resources: social assistance (family M2)",
        [("M2", "bs_any"), ("M2", "bs_pkh"), ("M2", "bs_kks"), ("M2", "bs_bpnt")]),
       ("M3", "Panel D. Migration (family M3)", [("M3", "migran_kab_share")]),
       ("V", "Panel E. Household reports and housing (family V)",
        [("V1", "bencana_alami"), ("V2", "bencana_trauma"), ("V3", "lantai_tanah"), ("V3", "atap_rapuh"),
         ("V3", "rumah_milik")])]
SEC = [k for _, _, ks in FAM for k in ks]
assert len(SEC) == len(WY) == 20


def years(s: str) -> str:
    y = sorted(int(v) for v in str(s).split(","))
    runs, a, b = [], y[0], y[0]
    for v in y[1:]:
        if v == b + 1:
            b = v
        else:
            runs.append((a, b)); a = b = v
    runs.append((a, b))
    return ", ".join(str(p) if p == q else f"{p}--{q}" for p, q in runs)


# ════ Table: K0, the pre-registered primary outcome ══════════════════════════════════════════════════════════════
k0 = st("K0", "a_komunal")
COLS = [("utama", "(1)"), ("prov_tahun", "(2)"), ("krb80", "(3)"), ("snpk9800", "(4)"), ("allen", "(5)")]
R = [st("K0", "a_komunal", c) for c, _ in COLS]
L = [r"\begin{tabular}{lccccc}", r"\toprule", " & " + " & ".join(lab for _, lab in COLS) + r" \\", r"\midrule",
     "Exposure (per SD) & " + " & ".join(f(r.b) for r in R) + r" \\",
     " & " + " & ".join(se(r.se_kab) for r in R) + r" \\",
     "Randomization-inference $p$ & " + " & ".join(f(r.p_ri, 3) for r in R) + r" \\",
     "Randomization-inference 95\\% set & " + " & ".join(ci(r.lo_ri, r.hi_ri) for r in R) + r" \\",
     "Set as \\% of the outcome mean & " + " & ".join(ci(100 * r.lo_ri / r.rata_y, 100 * r.hi_ri / r.rata_y, 1) for r in R) + r" \\",
     "Conditional randomization-inference $p$ & " + " & ".join(f(r.p_ri_bersyarat, 3) for r in R) + r" \\",
     r"\midrule",
     "Outcome mean (percent) & " + " & ".join(f(r.rata_y, 1) for r in R) + r" \\",
     r"Exposure measure & Index & Index & Index & Index & Sibling \\",
     r"Subdistrict effects & Yes & Yes & Yes & Yes & Yes \\",
     r"Year effects & Yes & Province $\times$ year & Yes & Yes & Yes \\",
     r"Conflict rate 1998--2000 $\times$ year & No & No & No & Yes & No \\",
     r"Subdistricts included & All & All & $\geq 80\%$ in zone & Covered from 1998 & All \\",
     "Subdistricts & " + " & ".join(n(r.n_unit) for r in R) + r" \\",
     "Subdistrict-years & " + " & ".join(n(r.n_obs) for r in R) + r" \\",
     "Districts (clusters) & " + " & ".join(n(r.n_kab) for r in R) + r" \\",
     r"\bottomrule", r"\end{tabular}"]
write("k0", L)

# ════ Table: timing and placebo, K0 and K1 ═══════════════════════════════════════════════════════════════════════
KOMP = [("F", "Earthquakes in the year after the outcome year (placebo)"),
        ("C0", "Earthquakes during the outcome year"),
        ("L0", "Earthquakes 1 to 12 months before the outcome year"),
        ("L1", "Earthquakes 13 to 24 months before"),
        ("L2", "Earthquakes 25 to 36 months before"),
        ("S", "Older earthquakes in the window")]
L = [r"\begin{tabular}{lcccccc}", r"\toprule",
     r" & \multicolumn{3}{c}{Communal conflict} & \multicolumn{3}{c}{Any violent conflict} \\",
     r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
     r" & Coefficient & SE & RI $p$ & Coefficient & SE & RI $p$ \\", r"\midrule"]
for kk, lab in KOMP:
    a, b = DX.loc[("K0", "a_komunal", kk)], DX.loc[("K1", "b_konflik", kk)]
    L.append(" & ".join([lab, f(a.b), se(a.se_kab), f(a.p_ri, 2), f(b.b), se(b.se_kab), f(b.p_ri, 2)]) + r" \\")
a = DX.loc[("K0", "a_komunal", "F")]
L += [r"\midrule", f"Subdistricts & \\multicolumn{{3}}{{c}}{{{n(a.n_unit)}}} & \\multicolumn{{3}}{{c}}{{{n(a.n_unit)}}} \\\\",
      f"Subdistrict-years ({years(a.tahun)}) & \\multicolumn{{3}}{{c}}{{{n(a.n_obs)}}} & \\multicolumn{{3}}{{c}}{{{n(a.n_obs)}}} \\\\",
      r"\bottomrule", r"\end{tabular}"]
write("k0dl", L)

# ════ Table: the exploratory and the confirmatory estimate side by side ══════════════════════════════════════════
d83 = st("D83", "konflik_massal_B11", "rujukan_D83")
e41 = E41.loc["B11_N_C"]
for a_, b_ in ((d83.b, e41.b), (d83.se_kab, e41.se_kab), (d83.p_ri, e41.p_ri), (d83.lo_ri, e41.lo_ri), (d83.hi_ri, e41.hi_ri)):
    assert abs(a_ - b_) < 1e-9, "the D83 reference row of p47 must equal p41_estimasi B11_N_C"
mde83 = MDE[MDE.sumber == "podes_D83_rujukan"].iloc[0]
mdek0 = MDE[(MDE.sumber == "snpk") & (MDE.tingkat == "kecamatan") & (MDE.luaran == "a_komunal") & (MDE.bentuk == "biner_x100")].iloc[0]
assert abs(mdek0.mde - k0.mde) / k0.mde < 1e-6
b83 = BAL[BAL.desain.str.startswith("D83") & (BAL.variabel == "R2_gabungan")].iloc[0]
abk0 = AX.loc["K0|SNPK kecamatan a_komunal"]
p83plac = rd("p41_dl").set_index(["spek", "koef"]).loc[("N_C", "F1"), "p_ri"]


def pair(lab, x, y):
    return f"{lab} & {x} & {y}" + r" \\"


L = [r"\begin{tabular}{p{5.2cm}p{4.6cm}p{4.6cm}}", r"\toprule",
     r" & Village census (PODES) & Conflict monitoring (SNPK) \\", r"\midrule",
     pair("Status of the estimate", "Exploratory", "Pre-registered, primary"),
     pair("Who records the event", "Village head, in an interview", "Coders, from local newspapers"),
     pair("Event recorded", "Any mass fight in the past twelve months", "Any incident of resource, identity or vigilante conflict in the calendar year"),
     pair("Unit of observation", "Village", "Subdistrict"),
     pair("Population", "Villages in the high seismic hazard class", "Subdistricts with a village in the medium or high class, in monitored provinces"),
     pair("Periods", "Five census waves, 2011--2024", f"Annual, {years(k0.tahun)}"),
     pair("Conditioning set", r"$C$ $\times$ wave", "None"),
     r"\midrule",
     pair("Outcome mean (percent)", f(d83.rata_y), f(k0.rata_y)),
     pair("Estimate per SD of exposure", f"{f(d83.b)} {se(d83.se_kab)}", f"{f(k0.b)} {se(k0.se_kab)}"),
     pair(r"Estimate as \% of the mean", f(100 * d83.b / d83.rata_y, 1), f(100 * k0.b / k0.rata_y, 1)),
     pair("Randomization-inference $p$", f(d83.p_ri, 3), f(k0.p_ri, 3)),
     pair(r"Randomization-inference 95\% set", ci(d83.lo_ri, d83.hi_ri), ci(k0.lo_ri, k0.hi_ri)),
     pair(r"Set as \% of the mean", ci(100 * d83.lo_ri / d83.rata_y, 100 * d83.hi_ri / d83.rata_y, 1),
          ci(100 * k0.lo_ri / k0.rata_y, 100 * k0.hi_ri / k0.rata_y, 1)),
     pair("Minimum detectable effect", f(mde83.mde), f(k0.mde)),
     pair(r"Minimum detectable effect as \% of the mean", f(100 * mde83.mde_per_rata, 0), f(100 * k0.mde / k0.rata_y, 0)),
     pair("Placebo: RI $p$", f(p83plac, 2), f(abk0.p_plasebo_F, 2)),
     pair("Joint balance: RI $p$", f(b83.p_ri, 2), f(k0.p_keseimbangan, 2)),
     r"\midrule",
     pair("Units", n(d83.n_unit), n(k0.n_unit)),
     pair("Observations", n(d83.n_obs), n(k0.n_obs)),
     pair("Districts (clusters)", n(d83.n_kab), n(k0.n_kab)),
     r"\bottomrule", r"\end{tabular}"]
write("banding", L)

# ════ Table: secondary families ══════════════════════════════════════════════════════════════════════════════════
L = [r"\begin{tabular}{lccccccccc}", r"\toprule",
     r" & Mean & Estimate & SE & RI $p$ & W--Y $p$ & RI 95\% set & MDE & Placebo $p$ & Balance $p$ \\", r"\midrule"]
for fam, title, ks in FAM:
    L.append(f"\\multicolumn{{10}}{{l}}{{\\textit{{{title}}}}} \\\\")
    for kode, lu in ks:
        r, w, a = st(kode, lu), WX.loc[(kode, lu)], AX.loc[f"{kode}|{lu}"]
        assert abs(r.p_ri - w.p_ri) < 1e-12 and abs(r.b - w.b) < 1e-12
        k_ = sc(lu)
        dset = "n.i." if bool(r.ri_batas_grid) else ci(k_ * r.lo_ri, k_ * r.hi_ri)
        L.append(" & ".join([LAB[(kode, lu)], f(scm(lu) * r.rata_y), f(k_ * r.b), se(k_ * r.se_kab), f(r.p_ri, 2), f(w.p_wy, 2), dset,
                             f(k_ * r.mde), f(a.p_plasebo_F, 2), f(r.p_keseimbangan, 3 if r.p_keseimbangan < 0.1 else 2)]) + r" \\")
    if fam != "V":
        L.append(r"\addlinespace")
L += [r"\bottomrule", r"\end{tabular}"]
write("keluarga", L)

# ════ Appendix table: samples of the secondary outcomes ══════════════════════════════════════════════════════════
L = [r"\begin{tabular}{lllccc}", r"\toprule", r" & Source and unit & Years & Units & Observations & Districts \\", r"\midrule"]
SRC = {"snpk": "SNPK, subdistrict", "acled": "ACLED, subdistrict", "susenas": "Susenas, village"}
for kode, lu in [("K0", "a_komunal")] + SEC:
    r = st(kode, lu)
    cross = kode in ("V1", "V2")
    L.append(" & ".join([LAB[(kode, lu)], SRC[r.sumber], years(r.tahun), n(r.n_obs) if cross else n(r.n_unit), n(r.n_obs), n(r.n_kab)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_sampel", L)

# ════ Appendix table: balance by characteristic, subdistrict samples ═════════════════════════════════════════════
BV = [("multi_ethnic", "More than one ethnic group"), ("coastal", "Coastal"), ("agri_main", "Agriculture main income source"),
      ("st_kel", "Urban ward (\\textit{kelurahan})"), ("fac_pusk", "Health centre"), ("fac_market", "Market"),
      ("fac_sd_n", "Number of primary schools"), ("n_vil", "Number of villages"), ("crime_theft", "Theft in the past year"),
      ("crime_assault", "Assault in the past year")]
BVI = [("ketimpangan_k05", "Mass-fight reports, 2005"), ("ketimpangan_k08", "Mass-fight reports, 2008"),
       ("ketimpangan_log_pop", "Log population, 2005")]
bs = BAL[BAL.tingkat == "kec_snpk"].set_index("variabel")
ba = BAL[BAL.tingkat == "kec_acled"].set_index("variabel")
L = [r"\begin{tabular}{lcccc}", r"\toprule",
     r" & \multicolumn{2}{c}{SNPK subdistricts, 1998--2014} & \multicolumn{2}{c}{ACLED subdistricts, 2015--2024} \\",
     r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}", r" & Correlation & RI $p$ & Correlation & RI $p$ \\", r"\midrule",
     r"\multicolumn{5}{l}{\textit{Correlation of the exposure slope with each characteristic of 2005 (subdistrict means)}} \\"]
for v, lab in BV:
    L.append(" & ".join([lab, f(bs.loc[v, "statistik"], 3), f(bs.loc[v, "p_ri"], 3), f(ba.loc[v, "statistik"], 3), f(ba.loc[v, "p_ri"], 3)]) + r" \\")
L.append(" & ".join(["Joint $R^2$", f(bs.loc["R2_gabungan", "statistik"], 3), f(bs.loc["R2_gabungan", "p_ri"], 3),
                     f(ba.loc["R2_gabungan", "statistik"], 3), f(ba.loc["R2_gabungan", "p_ri"], 3)]) + r" \\")
L.append(" & ".join(["Subdistricts", n(bs.loc["R2_gabungan", "n_unit_balance"]), "", n(ba.loc["R2_gabungan", "n_unit_balance"]), ""]) + r" \\")
L += [r"\midrule", r"\multicolumn{5}{l}{\textit{Correlation of the exposure slope with the characteristics that define the conditional reference set}} \\"]
for v, lab in BVI:
    L.append(" & ".join([lab, f(bs.loc[v, "statistik"], 3), f(bs.loc[v, "p_ri"], 3), f(ba.loc[v, "statistik"], 3), f(ba.loc[v, "p_ri"], 3)]) + r" \\")
L.append(" & ".join(["Subdistricts", n(bs.loc["ketimpangan_k05", "n_unit_balance"]), "", n(ba.loc["ketimpangan_k05", "n_unit_balance"]), ""]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_keseimbangan", L)

# ════ Appendix table: joint balance for every estimation sample ══════════════════════════════════════════════════
jb = BAL[BAL.variabel == "R2_gabungan"]
DESLAB = {"K0": "SNPK subdistricts (communal conflict; any violent conflict)", "K2": "ACLED subdistricts (four outcomes)",
          "K6": "Crime victim", "M1 lexp": "Log expenditure per capita", "M1 kerja": "Adults employed",
          "M1 tani": "Employed adults in agriculture", "M1 food": "Food share of expenditure",
          "M2 bs_any": "Any assistance; PKH; housing outcomes", "M2 bs_kks": "Social protection card",
          "M2 bs_bpnt": "Non-cash food assistance", "M3": "Arrived from another district",
          "D83": "Village census, mass-fight reports (exploratory reference)"}
L = [r"\begin{tabular}{lccc}", r"\toprule", r"Estimation sample & Units & Joint $R^2$ & RI $p$ \\", r"\midrule"]
seen = set()
for _, r in jb.iterrows():
    key = next(k for k in DESLAB if r.desain.startswith(k))
    assert key not in seen
    seen.add(key)
    L.append(" & ".join([DESLAB[key], n(r.n_unit_balance), f(r.statistik, 4), f(r.p_ri, 3)]) + r" \\")
assert seen == set(DESLAB)
L += [r"\bottomrule", r"\end{tabular}"]
write("A_keseimbangan_gab", L)


# ════ Appendix tables: every pre-specified column ════════════════════════════════════════════════════════════════
def wide(name: str, keys: list, cols: list, with_set: bool = True) -> None:
    L = [r"\begin{tabular}{l" + "c" * len(cols) + "}", r"\toprule", " & " + " & ".join(lab for _, lab in cols) + r" \\", r"\midrule"]
    for kode, lu in keys:
        k_ = sc(lu)
        rows = [SX.loc[(kode, lu, c)] if (kode, lu, c) in SX.index else None for c, _ in cols]
        dd = [3 if c == "log1p" else 2 for c, _ in cols]          # logs of counts need a third decimal
        L.append(" & ".join([LAB[(kode, lu)]] + [f(k_ * r.b, d_) if r is not None else "" for r, d_ in zip(rows, dd)]) + r" \\")
        L.append(" & ".join([""] + [se(k_ * r.se_kab, d_) if r is not None else "" for r, d_ in zip(rows, dd)]) + r" \\")
        L.append(" & ".join([r"\quad RI $p$"] + [f(r.p_ri, 3) if r is not None else "" for r in rows]) + r" \\")
        if with_set:
            L.append(" & ".join([r"\quad RI 95\% set"] + [("n.i." if bool(r.ri_batas_grid) else ci(k_ * r.lo_ri, k_ * r.hi_ri, d_))
                                                         if r is not None else "" for r, d_ in zip(rows, dd)]) + r" \\")
        L.append(" & ".join([r"\quad Mean; units"] + [f"{f(scm(lu) * r.rata_y, d_)}; {n(r.n_obs if kode in ('V1', 'V2') else r.n_unit)}"
                                                      if r is not None else "" for r, d_ in zip(rows, dd)]) + r" \\")
        L.append(r"\addlinespace")
    L[-1] = r"\bottomrule"
    L.append(r"\end{tabular}")
    write(name, L)


CONF = [("K0", "a_komunal"), ("K1", "b_konflik"), ("K2", "a_komunal"), ("K3", "a2_kerusuhan"), ("K4", "b_kekerasan"), ("K5", "c_protes")]
wide("A_konflik", CONF, [("utama", "Main"), ("prov_tahun", "Province $\\times$ year"), ("krb80", "$\\geq 80\\%$ in zone"),
                         ("snpk9800", "Conflict 1998--2000 $\\times$ year"), ("tanpa_2020_2022", "Without 2020--2022")])
wide("A_konflik_lain", CONF, [("log1p", "$\\log(1+\\text{count})$"), ("satuan_deskriptif", "Village level (descriptive)")])
SCOL = [("utama", "Main"), ("tanpa_C", "No $C$, all villages"), ("prov_tahun", "Province $\\times$ year"),
        ("tanpa_2020_2022", "Without 2020--2022"), ("bobot", "Weighted"), ("allen", "Sibling")]
wide("A_susenas_a", [("K6", "korban_any"), ("M1", "lexp"), ("M1", "kerja_share"), ("M1", "tani_share"), ("M1", "food_share"),
                     ("M3", "migran_kab_share")], SCOL)
wide("A_susenas_b", [("M2", "bs_any"), ("M2", "bs_pkh"), ("M2", "bs_kks"), ("M2", "bs_bpnt")], SCOL)
wide("A_susenas_c", [("V1", "bencana_alami"), ("V2", "bencana_trauma"), ("V3", "lantai_tanah"), ("V3", "atap_rapuh"),
                     ("V3", "rumah_milik")], SCOL[:5])
used = {(k, l, c) for k, l, c in SX.index if k != "D83"}
shown = {(k, l, c) for (k, l) in CONF for c in ("utama", "prov_tahun", "krb80", "snpk9800", "tanpa_2020_2022", "log1p", "satuan_deskriptif")}
shown |= {(k, l, c) for (k, l) in SEC + [("K0", "a_komunal")] for c, _ in SCOL}
assert used <= shown, sorted(used - shown)        # every estimate of the run is printed somewhere in the appendix

# ════ Appendix table: timing for every panel outcome ═════════════════════════════════════════════════════════════
kk = ["F", "C0", "L0", "L1", "L2", "S"]
L = [r"\begin{tabular}{lcccccc}", r"\toprule",
     r" & After (placebo) & During & 1--12 months & 13--24 months & 25--36 months & Older \\", r"\midrule"]
for kode, lu in [("K0", "a_komunal")] + SEC:
    if kode in ("V1", "V2"):
        continue
    k_ = sc(lu)
    L.append(" & ".join([LAB[(kode, lu)]] + [f(k_ * DX.loc[(kode, lu, c), "b"]) if (kode, lu, c) in DX.index else "" for c in kk]) + r" \\")
    L.append(" & ".join([r"\quad RI $p$"] + [f(DX.loc[(kode, lu, c), "p_ri"], 2) if (kode, lu, c) in DX.index else "" for c in kk]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_dl", L)
assert len(DL) == sum(1 for (k, l) in [("K0", "a_komunal")] + SEC if k not in ("V1", "V2") for c in kk if (k, l, c) in DX.index)

# ════ Appendix table: identity checks ════════════════════════════════════════════════════════════════════════════
assert CEK.lolos.all() and CEK.mengikat.all()
L = [r"\begin{tabular}{p{10.5cm}cc}", r"\toprule", r"Check & Largest difference & Tolerance \\", r"\midrule"]
CEKLAB = [
    ("(v) L0+L1+L2+Sisa", "Components by age of earthquake sum to the index at each reference date"),
    ("(i) z at PODES dates", "Index at the census dates equals the index of the exploratory analysis"),
    ("(i) mu at PODES dates", "Expected exposure at the census dates equals that of the exploratory analysis"),
    ("(iii) z at new dates", "Village index at the new reference dates equals the file used for the power calculation"),
    ("(iii) mu at new dates", "Village expected exposure at the new reference dates equals that file"),
    ("(iii) z kecamatan snpk", "Subdistrict index, SNPK subdistricts, equals the power-calculation file"),
    ("(iii) mu kecamatan snpk", "Subdistrict expected exposure, SNPK subdistricts, equals that file"),
    ("(iii) z kecamatan acled", "Subdistrict index, ACLED subdistricts, equals the power-calculation file"),
    ("(iii) mu kecamatan acled", "Subdistrict expected exposure, ACLED subdistricts, equals that file"),
    ("(iii) Allen index", "Sibling index at the census dates equals that of the exploratory analysis"),
    ("(iii) Allen mu", "Expected sibling index at the census dates equals that of the exploratory analysis"),
    ("(iv) sample sizes", "Sample sizes of 59 specifications equal those of the power calculation"),
    ("(iv) SD of the observed index", "Standard deviation of the index in each sample equals the power calculation (relative)"),
    ("(v) this FWL", "Coefficients on counterfactual catalogues equal the power calculation, 28 designs, first five catalogues (relative)"),
    ("(iv) SD of the null distribution", "Standard deviation of the null distribution equals the power calculation (relative)"),
    ("(ii) D83 joint balance R2", "Exploratory village-census specification: joint balance $R^2$ reproduced"),
    ("(ii) D83 joint balance RI p", "Exploratory specification: $p$-value of the joint balance test reproduced"),
    ("(ii) D83 imbalance vector", "Exploratory specification: imbalance on prior reports and population reproduced"),
    ("(ii) D83 b ", "Exploratory specification: coefficient reproduced"),
    ("(ii) D83 se_kab", "Exploratory specification: district-clustered standard error reproduced"),
    ("(ii) D83 p_ri ", "Exploratory specification: randomization-inference $p$ reproduced"),
    ("(ii) D83 lo_ri ", "Exploratory specification: lower end of the 95\\% set reproduced"),
    ("(ii) D83 hi_ri ", "Exploratory specification: upper end of the 95\\% set reproduced"),
    ("(ii) D83 p_ri_bersyarat", "Exploratory specification: conditional $p$ reproduced"),
    ("(ii) D83 lo_ri_bersyarat", "Exploratory specification: lower end of the conditional set reproduced"),
    ("(ii) D83 hi_ri_bersyarat", "Exploratory specification: upper end of the conditional set reproduced"),
]
assert len(CEKLAB) == len(CEK)


def sci(x: float) -> str:
    if x == 0:
        return "0"
    m_, e_ = f"{x:.1e}".split("e")
    return f"${m_} \\times 10^{{{int(e_)}}}$"


for (key, lab), (_, r) in zip(CEKLAB, CEK.iterrows()):
    assert r.cek.startswith(key), (key, r.cek)
    L.append(f"{lab} & {sci(r.nilai)} & {sci(r.toleransi)}" + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_cek", L)

# ════ Appendix table: the earlier pairings of the two conflict sources with intensity-based exposure ═════════════
ms, ma, e27 = M02.loc["SNPK: utama"], M02.loc["ACLED: utama"], E27.loc["E27_ACLED_semua"]
L = [r"\begin{tabular}{p{7.4cm}cccc}", r"\toprule", r"Design and outcome & Estimate & 95\% interval & $p$ & Episodes \\", r"\midrule",
     " & ".join(["Monthly event study, SNPK communal conflict, first shaking at intensity VI or above",
                 f(ms.tau_pp), ci(ms.ci_lo, ms.ci_hi), f(ms.p_tau, 2), n(ms.E)]) + r" \\",
     " & ".join(["Monthly event study, ACLED mob violence, first shaking at intensity VI or above",
                 f(ma.tau_pp), ci(ma.ci_lo, ma.ci_hi), f(ma.p_tau, 2), n(ma.E)]) + r" \\",
     " & ".join(["Village-level episodes, any ACLED event, shaking at intensity VI or above",
                 f(100 * e27.estimasi), ci(100 * e27.ci_lo, 100 * e27.ci_hi), f(e27.p_ri, 2), n(e27.n_episode)]) + r" \\",
     r"\bottomrule", r"\end{tabular}"]
write("A_mmi", L)

# ════ Appendix table: SNPK coverage by year ══════════════════════════════════════════════════════════════════════
tt = TAUT.set_index("tahun")
L = [r"\begin{tabular}{lcccc}", r"\toprule",
     r"Year & Subdistricts covered & With communal conflict (\%) & With any violent conflict (\%) & Incidents linked to a subdistrict (\%) \\", r"\midrule"]
for _, r in SEB[SEB.tahun >= 1998].iterrows():
    L.append(" & ".join([str(int(r.tahun)), n(r.n_kunci), f(100 * r["a_komunal_pangsa>=1"], 1), f(100 * r["b_konflik_pangsa>=1"], 1),
                         f(100 * tt.loc[r.tahun, "tertaut_kec2011"], 1)]) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
write("A_snpk", L)

# ════ macros ═════════════════════════════════════════════════════════════════════════════════════════════════════
# K0
M("KzB", f(k0.b)); M("KzSE", f(k0.se_kab)); M("KzPct", f(k0.pct_rata, 1)); M("KzP", f(k0.p_ri, 2))
M("KzLo", f(k0.lo_ri)); M("KzHi", f(k0.hi_ri))
M("KzLoPct", f(abs(100 * k0.lo_ri / k0.rata_y), 1)); M("KzHiPct", f(100 * k0.hi_ri / k0.rata_y, 1))
M("KzPc", f(k0.p_ri_bersyarat, 2)); M("KzLoC", f(k0.lo_ri_bersyarat)); M("KzHiC", f(k0.hi_ri_bersyarat))
M("KzLoK", f(k0.lo_kab)); M("KzHiK", f(k0.hi_kab))
M("KzMean", f(k0.rata_y, 1)); M("KzMeanRound", f(k0.rata_y, 0))
M("KzNKec", n(k0.n_unit)); M("KzNObs", n(k0.n_obs)); M("KzNKab", n(k0.n_kab))
M("KzMde", f(k0.mde)); M("KzMdePct", f(100 * k0.mde / k0.rata_y, 0)); M("KzNullSD", f(k0.sd_nol))
M("KzBalRsq", f(k0.r2_keseimbangan, 3)); M("KzBalP", f(k0.p_keseimbangan, 2))
M("KzBalN", n(bs.loc["R2_gabungan", "n_unit_balance"]))
M("KzImbKlimaP", f(bs.loc["ketimpangan_k05", "p_ri"], 2)); M("KzImbPopP", f(bs.loc["ketimpangan_log_pop", "p_ri"], 2))
M("KzImbKdelapanP", f(bs.loc["ketimpangan_k08", "p_ri"], 2)); M("KzImbN", n(bs.loc["ketimpangan_k05", "n_unit_balance"]))
M("KzBalIndivPMin", f(bs.loc[[v for v, _ in BV], "p_ri"].min(), 2))
assert bool(abk0.aturan_3_lainnya) and not bool(abk0.aturan_1_mendukung_PODES) and not bool(abk0.aturan_2_berlawanan) \
    and not bool(abk0.aturan_4_plasebo_atau_keseimbangan_gagal)
assert bool(abk0.himpunan_ri_menyingkirkan_minus17pct)
M("KzPodesSizePp", f(abk0.efek_minus17pct_pp)); M("KzPodesSizePct", f(abs(100 * abk0.efek_minus17pct_pp / k0.rata_y), 0))
assert abs(100 * abk0.efek_minus17pct_pp / k0.rata_y - 100 * d83.b / d83.rata_y) < 0.5
assert abs(abk0.efek_minus17pct_pp) > k0.mde          # an effect of the PODES size exceeds the minimum detectable effect
M("KzYears", years(k0.tahun)); M("KzNYears", str(len(str(k0.tahun).split(","))))
for kk_, nm in (("F", "Plac"), ("C0", "During"), ("L0", "Lzero"), ("L1", "Lone"), ("L2", "Ltwo"), ("S", "Old")):
    r = DX.loc[("K0", "a_komunal", kk_)]
    M(f"Kz{nm}B", f(r.b)); M(f"Kz{nm}SE", f(r.se_kab)); M(f"Kz{nm}P", f(r.p_ri, 2))
M("KzDlNObs", n(DX.loc[("K0", "a_komunal", "F"), "n_obs"])); M("KzDlYears", years(DX.loc[("K0", "a_komunal", "F"), "tahun"]))
dlp = DL[(DL.kode == "K0") & (DL.komponen != "F")].p_ri
M("KzDlPMin", f(dlp.min(), 2)); M("KzDlPMax", f(dlp.max(), 2))
dlb = DL[(DL.kode == "K0") & (DL.komponen != "F")].b
assert (dlb > 0).all()
M("KzDlBMin", f(dlb.min())); M("KzDlBMax", f(dlb.max()))
for c, nm in (("prov_tahun", "Prov"), ("krb80", "Zone"), ("snpk9800", "Base"), ("allen", "Sib"), ("log1p", "Log")):
    r = st("K0", "a_komunal", c)
    d_ = 3 if c == "log1p" else 2
    M(f"Kz{nm}B", f(r.b, d_)); M(f"Kz{nm}P", f(r.p_ri, 2)); M(f"Kz{nm}Lo", f(r.lo_ri, d_)); M(f"Kz{nm}Hi", f(r.hi_ri, d_))
    M(f"Kz{nm}N", n(r.n_unit)); M(f"Kz{nm}Mean", f(r.rata_y, 1))
sens = [st("K0", "a_komunal", c) for c in ("utama", "prov_tahun", "krb80", "snpk9800", "allen")]
M("KzSensBMin", f(min(r.b for r in sens))); M("KzSensBMax", f(max(r.b for r in sens)))
M("KzSensPMin", f(min(r.p_ri for r in sens), 2)); M("KzSensPMax", f(max(r.p_ri for r in sens), 2))
M("KzSensLoPctMax", f(max(abs(100 * r.lo_ri / r.rata_y) for r in sens), 1))
M("KzSensLoPctMin", f(min(abs(100 * r.lo_ri / r.rata_y) for r in sens), 1))
M("KzSensHiPctMax", f(max(100 * r.hi_ri / r.rata_y for r in sens), 1))
M("KzSensHiPctMin", f(min(100 * r.hi_ri / r.rata_y for r in sens), 1))
assert all(100 * r.lo_ri / r.rata_y > 100 * d83.b / d83.rata_y for r in sens)     # every column excludes the PODES-size decline
# statements made in the text about Table "banding" and Table "k0"
w_k0, w_83 = 100 * (k0.hi_ri - k0.lo_ri) / k0.rata_y, 100 * (d83.hi_ri - d83.lo_ri) / d83.rata_y
ov = min(100 * k0.hi_ri / k0.rata_y, 100 * d83.hi_ri / d83.rata_y) - max(100 * k0.lo_ri / k0.rata_y, 100 * d83.lo_ri / d83.rata_y)
assert w_k0 < 0.5 * w_83 and ov < 0.5 * w_83
assert k0.sd_nol > 2 * k0.se_kab and st("K0", "a_komunal", "snpk9800").n_unit < 0.5 * k0.n_unit
assert (DL[DL.kode == "K1"].b < 0).all()
inter = WY[WY.keluarga.isin(["M1", "M2", "M3"])]
assert len(inter) == 9 and abs(inter.p_wy.min() - WX.loc[("M1", "kerja_share"), "p_wy"]) < 1e-12
us = st("K0", "a_komunal", "satuan_deskriptif")
M("KzUnitB", f(us.b)); M("KzUnitLo", f(us.lo_ri)); M("KzUnitHi", f(us.hi_ri)); M("KzUnitMean", f(us.rata_y)); M("KzUnitN", n(us.n_unit))

# the exploratory PODES estimate, as reproduced by the confirmatory script
M("DpB", f(d83.b)); M("DpPct", f(abs(100 * d83.b / d83.rata_y), 0)); M("DpP", f(d83.p_ri, 2))
M("DpLo", f(d83.lo_ri)); M("DpHi", f(d83.hi_ri)); M("DpMdePct", f(100 * mde83.mde_per_rata, 0)); M("DpMde", f(mde83.mde))
M("DpLoPct", f(abs(100 * d83.lo_ri / d83.rata_y), 0)); M("DpHiPct", f(100 * d83.hi_ri / d83.rata_y, 0))

# secondary families
k1 = st("K1", "b_konflik")
M("KoB", f(k1.b)); M("KoP", f(k1.p_ri, 2)); M("KoLo", f(k1.lo_ri)); M("KoHi", f(k1.hi_ri)); M("KoMean", f(k1.rata_y, 1))
M("KoLoPct", f(abs(100 * k1.lo_ri / k1.rata_y), 1)); M("KoHiPct", f(100 * k1.hi_ri / k1.rata_y, 1)); M("KoPwy", f(WX.loc[("K1", "b_konflik"), "p_wy"], 2))
M("SecN", str(len(SEC))); M("SecPMin", f(WY.p_ri.min(), 2)); M("SecPwyMin", f(WY.p_wy.min(), 2)); M("SecPwyMax", f(WY.p_wy.max(), 2))
assert (WY.p_wy >= 0.10).all() and (WY.p_ri >= 0.10).all()
M("AcBalRsq", f(ba.loc["R2_gabungan", "statistik"], 3)); M("AcBalP", f(ba.loc["R2_gabungan", "p_ri"], 3))
M("AcBalSchoolP", f(ba.loc["fac_sd_n", "p_ri"], 3)); M("AcBalTheftP", f(ba.loc["crime_theft", "p_ri"], 3))
M("AcImbKdelapanP", "$<0.001$" if ba.loc["ketimpangan_k08", "p_ri"] < 0.0005 else f(ba.loc["ketimpangan_k08", "p_ri"], 3))
M("AcImbKlimaP", f(ba.loc["ketimpangan_k05", "p_ri"], 3)); M("AcImbPopP", f(ba.loc["ketimpangan_log_pop", "p_ri"], 3))
ac = [st(k, l) for k, l in CONF[2:]]
M("AcNKec", n(ac[0].n_unit)); M("AcNObs", n(ac[0].n_obs)); M("AcNKab", n(ac[0].n_kab)); M("AcYears", years(ac[0].tahun))
M("AcMobMean", f(ac[0].rata_y)); M("AcMobMdePct", f(100 * ac[0].mde / ac[0].rata_y, 0)); M("AcMobB", f(ac[0].b))
M("AcProtMean", f(ac[3].rata_y, 1)); M("AcMdePctMin", f(min(100 * r.mde / r.rata_y for r in ac), 0))
M("AcBMin", f(min(r.b for r in ac))); M("AcBMax", f(max(r.b for r in ac)))
M("AcPMin", f(min(r.p_ri for r in ac), 2)); M("AcPMax", f(max(r.p_ri for r in ac), 2))
kv = st("K6", "korban_any")
M("CrB", f(100 * kv.b)); M("CrMean", f(100 * kv.rata_y, 1)); M("CrP", f(kv.p_ri, 2)); M("CrLo", f(100 * kv.lo_ri)); M("CrHi", f(100 * kv.hi_ri))
M("CrMde", f(100 * kv.mde)); M("CrMdePct", f(100 * kv.mde / kv.rata_y, 0)); M("CrN", n(kv.n_unit))


def fam_mac(pref: str, kode: str, lu: str) -> None:
    r, w = st(kode, lu), WX.loc[(kode, lu)]
    M(pref + "B", f(100 * r.b)); M(pref + "P", f(r.p_ri, 2)); M(pref + "Pwy", f(w.p_wy, 2))
    M(pref + "Lo", f(100 * r.lo_ri)); M(pref + "Hi", f(100 * r.hi_ri)); M(pref + "Mde", f(100 * r.mde))
    M(pref + "Mean", f(100 * r.rata_y, 1)); M(pref + "MdePct", f(100 * r.mde / r.rata_y, 0)); M(pref + "N", n(r.n_unit))


fam_mac("Emp", "M1", "kerja_share"); fam_mac("Agr", "M1", "tani_share"); fam_mac("Food", "M1", "food_share")
fam_mac("Aid", "M2", "bs_any"); fam_mac("Pkh", "M2", "bs_pkh"); fam_mac("Kks", "M2", "bs_kks"); fam_mac("Bpnt", "M2", "bs_bpnt")
fam_mac("Mig", "M3", "migran_kab_share")
fam_mac("Floor", "V3", "lantai_tanah"); fam_mac("Roof", "V3", "atap_rapuh"); fam_mac("Own", "V3", "rumah_milik")
lx, wlx = st("M1", "lexp"), WX.loc[("M1", "lexp")]
M("ExpB", f(100 * lx.b)); M("ExpP", f(lx.p_ri, 2)); M("ExpPwy", f(wlx.p_wy, 2)); M("ExpLo", f(100 * lx.lo_ri, 1)); M("ExpHi", f(100 * lx.hi_ri, 1))
M("ExpMde", f(100 * lx.mde, 1)); M("ExpLoAbs", f(abs(100 * lx.lo_ri), 1)); M("ExpN", n(lx.n_unit)); M("ExpYears", years(lx.tahun))
M("ExpSibB", f(100 * st("M1", "lexp", "allen").b)); M("ExpSibP", f(st("M1", "lexp", "allen").p_ri, 2))
M("AidSibB", f(100 * st("M2", "bs_any", "allen").b)); M("AidSibP", f(st("M2", "bs_any", "allen").p_ri, 2))
M("AidYears", years(st("M2", "bs_any").tahun)); M("MigYears", years(st("M3", "migran_kab_share").tahun))
M("EmpYears", years(st("M1", "kerja_share").tahun)); M("CrYears", years(kv.tahun)); M("FoodYears", years(st("M1", "food_share").tahun))
susmain = [st(k, l) for k, l in SEC if st(k, l).sumber == "susenas" and k not in ("V1", "V2")]
M("SusBalPMin", f(min(r.p_keseimbangan for r in susmain), 2)); M("SusBalPMax", f(max(r.p_keseimbangan for r in susmain), 2))
plc = AB[AB.kode != "K0"].p_plasebo_F.dropna()
M("SecPlacPMin", f(plc.min(), 2)); M("SecPlacPMax", f(plc.max(), 2))
v1, v2 = st("V1", "bencana_alami"), st("V2", "bencana_trauma")
assert bool(v1.ri_batas_grid) and bool(v2.ri_batas_grid)
M("VhB", f(100 * v1.b, 1)); M("VhSE", f(100 * v1.se_kab, 1)); M("VhMean", f(100 * v1.rata_y, 1)); M("VhP", f(v1.p_ri, 2))
M("VhPwy", f(WX.loc[("V1", "bencana_alami"), "p_wy"], 2)); M("VhN", n(v1.n_obs)); M("VhPct", f(100 * v1.b / v1.rata_y, 0))
M("VhMde", f(100 * v1.mde, 1)); M("VhNullSD", f(100 * v1.sd_nol, 1)); M("VhNoCB", f(100 * st("V1", "bencana_alami", "tanpa_C").b, 1)); M("VhNoCP", f(st("V1", "bencana_alami", "tanpa_C").p_ri, 2))
M("VhNoCN", n(st("V1", "bencana_alami", "tanpa_C").n_obs)); M("VhNKab", n(v1.n_kab)); M("VhNProv", n(v1.n_unit))
M("VtB", f(100 * v2.b, 1)); M("VtMean", f(100 * v2.rata_y, 1)); M("VtP", f(v2.p_ri, 2)); M("VtPwy", f(WX.loc[("V2", "bencana_trauma"), "p_wy"], 2))
# sensitivity columns: how many of the secondary sensitivity estimates have a raw RI p below 0.05, and which
sen = S[(S.kode != "D83") & (S.kode != "K0") & (S.kolom != "utama")]
low = sen[sen.p_ri < 0.05]
assert len(low) == 1 and low.iloc[0].luaran == "rumah_milik" and low.iloc[0].kolom == "tanpa_2020_2022"
M("SensN", n(len(sen))); M("SensLowB", f(100 * low.iloc[0].b)); M("SensLowP", f(low.iloc[0].p_ri, 3))
M("AllEstN", n(len(S) - 1))
covid = AB.set_index("kode").tidak_bergantung_covid
assert not bool(AX.loc["K2|a_komunal", "tidak_bergantung_covid"])
M("AcMobNoCovB", f(st("K2", "a_komunal", "tanpa_2020_2022").b, 3))

# identity checks, hashes, samples
M("CekN", str(len(CEK)))
M("CekNullDiff", sci(CEK[CEK.cek.str.contains('SD of the null distribution')].nilai.iloc[0]))
h5 = (K.QR / "PAP_v5.sha256").read_text().split()[0]
assert len(h5) == 64 and K.sha256(K.QR / "PAP_v5.md") == h5, "PAP_v5.md does not match its recorded hash"
M("PapFiveHashA", h5[:32]); M("PapFiveHashB", h5[32:])
kh = [ln.split()[0] for ln in (K.QR / "PAP_v5_kode.sha256").read_text().splitlines() if ln.strip()]
assert len(kh) == 2 and all(len(x) == 64 for x in kh)
assert K.sha256(K.CODE / "p47_pap5_estimasi.py") == kh[1], "p47 code differs from the hash recorded before run 2"
M("CodeHashOne", kh[0][:16]); M("CodeHashTwo", kh[1][:16])
p46 = (K.LOG / "p46_d87_daya.log").read_text()
mm = re.search(r"kernel units \(KRB\) ([\d,]+);", p46)
M("NZoneUnits", mm.group(1).replace(",", "{,}"))
mm = re.search(r"susenas_satuan_kernel ([\d,]+); susenas_satuan_tahun_kernel ([\d,]+); susenas_satuan_kernel_C ([\d,]+)", p46)
M("SusUnitsZone", mm.group(1).replace(",", "{,}")); M("SusUnitsC", mm.group(3).replace(",", "{,}"))
p47 = (K.LOG / "p47_pap5_estimasi.log").read_text()
mm = re.search(r"kecamatan with >= 1 kernel unit: SNPK ([\d,]+) \(([\d,]+) with >= 80% units in KRB\); ACLED ([\d,]+) \(([\d,]+)\)", p47)
M("SnpkKecZone", mm.group(1).replace(",", "{,}"))
qa = (K.QR / "k01_konflik_qa.md").read_text()
mm = re.search(r"\| a_komunal \| ([\d,]+) \| ([\d.]+) \| ([\d.]+) \|", qa)
M("SnpkCommN", mm.group(1).replace(",", "{,}")); M("SnpkLinkKec", f(100 * float(mm.group(2)), 1)); M("SnpkLinkUnit", f(100 * float(mm.group(3)), 1))
mm = re.search(r"\| b_semua \| ([\d,]+) \| ([\d.]+) \| ([\d.]+) \|", qa)
M("SnpkAllN", mm.group(1).replace(",", "{,}"))
sb = SEB.set_index("tahun")
M("SnpkKecFirst", n(sb.loc[1998, "n_kunci"])); M("SnpkKecMid", n(sb.loc[2005, "n_kunci"])); M("SnpkKecLast", n(sb.loc[2014, "n_kunci"]))
# earlier MMI-based pairings (disclosed in PAP v5 section 0)
M("MmiSnpkB", f(ms.tau_pp)); M("MmiSnpkLo", f(ms.ci_lo)); M("MmiSnpkHi", f(ms.ci_hi))
M("MmiAcledB", f(ma.tau_pp)); M("MmiAcledLo", f(ma.ci_lo)); M("MmiAcledHi", f(ma.ci_hi))
M("MmiEpiB", f(100 * e27.estimasi)); M("MmiEpiLo", f(100 * e27.ci_lo)); M("MmiEpiHi", f(100 * e27.ci_hi))
M("SdIdxKec", f(k0.sd_paparan, 4)); M("SdIdxVil", f(d83.sd_paparan, 4)); M("KzSdRatio", f(k0.sd_paparan / d83.sd_paparan, 1))

out = ["% angka_v6.tex: written by p48_tabel_v6.py; do not edit"]
for k_, v in MAC.items():
    out.append(f"\\newcommand{{\\{k_}}}{{{v}}}")
(T / "angka_v6.tex").write_text("\n".join(out) + "\n")
log.info(f"macros: {len(MAC)} written to angka_v6.tex")
old = set(re.findall(r"\\newcommand\{\\([A-Za-z]+)\}", (T / "angka_v5.tex").read_text()))
assert not (old & set(MAC)), sorted(old & set(MAC))        # v5 and v6 macro files are loaded together

# ════ Figure: estimates in percent of the outcome mean, and the timing of K0 ═════════════════════════════════════
fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.4, 3.1), gridspec_kw={"width_ratios": [1.55, 1]})
fig.subplots_adjust(left=0.25, right=0.985, top=0.93, bottom=0.2, wspace=0.3)
rows_ = [("Village census: mass fights\n(exploratory)", d83, C2), ("SNPK: communal conflict\n(pre-registered, primary)", k0, C1),
         ("SNPK: any violent conflict", k1, C1), ("ACLED: protests", st("K5", "c_protes"), SOFT),
         ("ACLED: any violent event", st("K4", "b_kekerasan"), SOFT), ("ACLED: riots", st("K3", "a2_kerusuhan"), SOFT),
         ("ACLED: mob violence", st("K2", "a_komunal"), SOFT), ("Susenas: victim of crime", kv, C1)]
for i, (lab, r, col) in enumerate(rows_):
    y = len(rows_) - 1 - i
    ax.plot([100 * r.lo_ri / r.rata_y, 100 * r.hi_ri / r.rata_y], [y, y], color=col, linewidth=1.3)
    ax.plot(100 * r.b / r.rata_y, y, "o", color=col, markersize=4)
ax.axvline(0, color=INK, linewidth=0.6)
ax.axvline(100 * d83.b / d83.rata_y, color=C2, linewidth=0.6, linestyle=":")
ax.set_yticks(range(len(rows_)))
ax.set_yticklabels([r[0] for r in rows_][::-1], fontsize=7)
ax.set_xlabel("percent of the outcome mean, per SD of exposure")
ax.set_title("(a) Estimates and randomization-inference sets", fontsize=8, loc="left")
xs = np.arange(len(KOMP))
b = np.array([DX.loc[("K0", "a_komunal", c), "b"] for c, _ in KOMP])
s = np.array([DX.loc[("K0", "a_komunal", c), "se_kab"] for c, _ in KOMP])
bx.errorbar(xs, b, yerr=1.96 * s, fmt="o", color=C1, markersize=4, linewidth=1, capsize=2)
bx.axhline(0, color=INK, linewidth=0.6)
bx.axvline(0.5, color=SOFT, linewidth=0.6, linestyle=":")
bx.set_xticks(xs)
bx.set_xticklabels(["after\n(placebo)", "during", "1\u201312", "13\u201324", "25\u201336", "older"], fontsize=6.5)
bx.set_xlabel("months before the outcome year")
bx.set_ylabel("percentage points per SD")
bx.set_title("(b) Timing, SNPK communal conflict", fontsize=8, loc="left")
fig.savefig(K.FIG / "fig_v6_konfirmatori.pdf")
plt.close(fig)
log.info("figure written: fig_v6_konfirmatori.pdf")
log.info("# done")
