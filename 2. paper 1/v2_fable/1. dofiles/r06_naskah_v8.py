"""
r06_naskah_v8.py  (v2_fable; deviations D162, D171, D172, D175, D178, D180, logged BEFORE this code; no estimation)
----------------
Writes the tables and in-text numbers of draft v8 (plain TWFE, ShakeMap indices 9 and 10, SP2010 village frame,
PU 2010 populations, subdistrict- and district-clustered SE) from gated outputs only:
  q31/q31_twfe.csv (basis 2011 = q30, basis 2005), q40/q40_twfe.csv, q47/q47_{tahap1,waktu,bantuan,periode,hetero,gabungan}.csv (D172), q48/q48_{buang,lead,deskriptif,seimbang}.csv and
  q48/q48b_{pangsa,gelombang}.csv (D174/D175), q44/q44_hasil.csv, q45/q45_hasil.csv, q43/q43_hasil.csv (D175),
  q46/q46_hasil.csv (Table 5 and its text numbers, D171), q27_v2/q27_hasil.csv (unused since D172),
  4. cleandata/q30_pop_pu040_v2.parquet (wave means of y only), 2. log/q31_banding_basis2005.log (ShakeMap event counts).
Stars from district-clustered p-values (D178). Output: 5. output/tables/tab_v8_*.tex, angka_v8.tex; 2. log/r06_naskah_v8.log
R2 and RMSE rows of Table 1 from q52/q52_fit.csv (D191); leave-one-province-out macros from q53/q53_buang.csv (D192); Oster table from q54/q54c_oster.csv (D194); Susenas table from q50/q50_hasil.csv (D195).
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/r06_naskah_v8.py"
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
TAB, CLEAN, LOG = V2 / "5. output/tables", V2 / "4. cleandata", V2 / "2. log"
log = K.get_log("r06_naskah_v8")
log.info("# r06 started (D162)")
MAC = {}
POPLAB = {"PU040": "Hazard $\\geq$ 0.40 $g$", "PU025": "Hazard $\\geq$ 0.25 $g$", "SEMUA": "All located units"}
IDXLAB = {"MMI_SM": "Intensity above V", "PGA_SM": "Peak ground acceleration"}


def f(x, d=2):
    s = f"{x:,.{d}f}"
    return s.replace("-", "$-$")


# D178: significance stars in tables (Billy, 1 Dec 2026), from district-clustered p-values (the text's inference)
def stk(p):
    return "$^{***}$" if p < 0.01 else "$^{**}$" if p < 0.05 else "$^{*}$" if p < 0.10 else ""


def fs(b, p, d=2):
    return f(b, d) + stk(p)


def pkab(r):
    if isinstance(r, pd.Series):
        return r["p_t_kab"] if "p_t_kab" in r.index else r["p_kab"]
    return r.p_kab


def fi(x):
    return f"{int(round(x)):,}"


def fp(p):
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def fpm(p):
    """p-value with its relation, for text inside math: $p\\VX$ gives p = 0.002 or p < 0.001."""
    return "<0.001" if p < 0.001 else f"={p:.3f}"


def mac(name, val):
    assert re.fullmatch(r"V[A-Za-z]+", name), name
    assert name not in MAC, name
    MAC[name] = val


def write(name, lines):
    (TAB / f"tab_v8_{name}.tex").write_text("\n".join(lines) + "\n")
    log.info(f"tab_v8_{name}.tex written ({len(lines)} lines)")


# ── data ──────────────────────────────────────────────────────────────────────────────────────────────────────
Q31 = pd.read_csv(TAB / "q31/q31_twfe.csv")
Q30 = pd.read_csv(TAB / "q30/q30_twfe.csv")
M = Q31[Q31.basis == 2011]
mm = M.merge(Q30, on=["populasi", "indeks", "spek"], suffixes=("", "_q30"))
assert len(mm) == 18 and np.abs(mm.b - mm.b_q30).max() < 1e-9          # gate: main table = q30
Q40 = pd.read_csv(TAB / "q40/q40_twfe.csv")
# D165: main specification = SP2010-matched units with ln(population 2010) x wave; subdistrict CI from t(G_kec - 1)
MC = Q40[(Q40.sampel == "sp2010") & Q40.kontrol_pend2010 & Q40.spek.isin([1, 2, 3])].copy()
assert len(MC) == 18
_tk = stats.t.ppf(0.975, MC.n_kec - 1)
MC["ci_bawah_kec"], MC["ci_atas_kec"] = MC.b - _tk * MC.se_kec, MC.b + _tk * MC.se_kec
# D172: Tables 3, 4, 6, 7 and A1 from q47 (v8: SP2010-matched units, ln pop 2010 x wave); F/P interactions equal q42 (gated in q47)
_SPN = {"F1": 1, "F2": 2, "F3": 3}
T1 = pd.read_csv(TAB / "q47/q47_tahap1.csv").assign(spek=lambda x: x.spek.map(_SPN))
TW = pd.read_csv(TAB / "q47/q47_waktu.csv").assign(spek=lambda x: x.spek.map(_SPN))
TB = pd.read_csv(TAB / "q47/q47_bantuan.csv")
TP = pd.read_csv(TAB / "q47/q47_periode.csv").assign(spek=lambda x: x.spek.map(_SPN))
TH = pd.read_csv(TAB / "q47/q47_hetero.csv").assign(spek=lambda x: x.spek.map(_SPN))
TG = pd.read_csv(TAB / "q47/q47_gabungan.csv").assign(spek=lambda x: x.spek.map(_SPN))
# Q25 (q25_v2) no longer read: Table 5 comes from q46 (D171)
Q27 = pd.read_csv(TAB / "q27_v2/q27_hasil.csv")


def cell(D, **kw):
    s = D
    for k, v in kw.items():
        s = s[s[k] == v]
    assert len(s) == 1, (kw, len(s))
    return s.iloc[0]


assert abs(cell(TW, populasi="PU040", luaran="y", indeks="MMI_SM", spek=2).b_G - cell(MC, populasi="PU040", indeks="MMI_SM", spek=2).b) < 1e-9   # gate: q47 = Table 1

FIT = pd.read_csv(TAB / "q52/q52_fit.csv")                                        # D191
_fm = MC.merge(FIT, on=["populasi", "indeks", "spek"], suffixes=("", "_fit"))
assert len(_fm) == 18 and np.abs(_fm.b - _fm.b_fit).max() < 1e-9                   # gate: q52 = Table 1
# ── Table 1: main ─────────────────────────────────────────────────────────────────────────────────────────────
SP = [1, 3, 2]
FEL = {1: "Wave", 3: "Island $\\times$ wave", 2: "Province $\\times$ wave"}


def main_table(POPS_T, NAME_T):
    """D201: Table 3 (hazard populations) and the appendix table for all located units share one layout."""
    cols = [(p, s) for p in POPS_T for s in SP]
    L = ["\\begin{tabular}{l" + "c" * len(cols) + "}", "\\toprule",
         " & " + " & ".join(f"\\multicolumn{{3}}{{c}}{{{POPLAB[p]}}}" for p in POPS_T) + " \\\\",
         "".join(f"\\cmidrule(lr){{{2 + 3 * j}-{4 + 3 * j}}}" for j in range(len(POPS_T))),
         " & " + " & ".join(f"({i})" for i in range(1, len(cols) + 1)) + " \\\\", "\\midrule"]
    for k, pan in (("MMI_SM", "A"), ("PGA_SM", "B")):
        L.append(f"\\multicolumn{{{len(cols) + 1}}}{{l}}{{\\textit{{Panel {pan}. {IDXLAB[k]}}}}} \\\\")
        R = [cell(MC, populasi=p, indeks=k, spek=s) for p, s in cols]
        L.append("Stock (per SD) & " + " & ".join(fs(r.b, r.p_t_kab) for r in R) + " \\\\")
        L.append(" & " + " & ".join(f"({f(r.se_kec)})" for r in R) + " \\\\")
        L.append(" & " + " & ".join(f"[{f(r.se_kab)}]" for r in R) + " \\\\")
        L.append("95\\% CI (district) & " + " & ".join(f"{f(r.ci_bawah, 2)}, {f(r.ci_atas, 2)}" for r in R) + " \\\\")
        L.append("SD of stock & " + " & ".join(f(r.sd_g, 3) for r in R) + " \\\\")
        FR = [cell(FIT, populasi=p, indeks=k, spek=s) for p, s in cols]                   # D191: fit statistics (q52)
        L.append("R$^2$ & " + " & ".join(f(r.r2, 3) for r in FR) + " \\\\")
        L.append("Root MSE & " + " & ".join(f(r.rmse, 2) for r in FR) + " \\\\[3pt]")
    R = [cell(MC, populasi=p, indeks="MMI_SM", spek=s) for p, s in cols]
    L += ["\\midrule"] + [lab + " effects & " + " & ".join("Yes" if s == sp else "No" for _, s in cols) + " \\\\" for sp, lab in FEL.items()] + [
          "Village units & " + " & ".join(fi(r.n_satuan) for r in R) + " \\\\",
          "Unit-waves & " + " & ".join(fi(r.n_satuan * 5) for r in R) + " \\\\",
          "Districts & " + " & ".join(fi(r.n_kab) for r in R) + " \\\\",
          "Subdistricts & " + " & ".join(fi(r.n_kec) for r in R) + " \\\\",
          "Mean of outcome & " + " & ".join(f(r.rata_y) for r in R) + " \\\\", "\\bottomrule", "\\end{tabular}"]
    write(NAME_T, L)


main_table(("PU040", "PU025"), "utama")
main_table(("SEMUA",), "utama_semua")
h = cell(MC, populasi="PU040", indeks="MMI_SM", spek=2)
mac("VMainB", f(h.b)); mac("VMainSeK", f(h.se_kec)); mac("VMainSeD", f(h.se_kab)); mac("VMainPK", fpm(h.p_t_kec))
mac("VMainPD", fpm(h.p_t_kab)); mac("VMainLoK", f(h.ci_bawah_kec)); mac("VMainHiK", f(h.ci_atas_kec)); mac("VMainLoD", f(h.ci_bawah))
mac("VMainHiD", f(h.ci_atas)); mac("VMainPct", f(abs(h.pct_rata), 0)); mac("VYBar", f(h.rata_y)); mac("VNUnits", fi(h.n_satuan))
mac("VNDist", fi(h.n_kab)); mac("VNKec", fi(h.n_kec)); mac("VSdMmi", f(h.sd_g))
mac("VSdMmiTf", f(cell(MC, populasi="PU025", indeks="MMI_SM", spek=2).sd_g))   # D206b
for p, nm in (("PU040", "Forty"), ("PU025", "TwentyFive"), ("SEMUA", "All")):
    for k, kn in (("MMI_SM", "Mmi"), ("PGA_SM", "Pga")):
        for s, sn in ((1, "Wave"), (3, "Island"), (2, "Prov")):
            r = cell(MC, populasi=p, indeks=k, spek=s)
            mac(f"V{nm}{kn}{sn}B", f(r.b)); mac(f"V{nm}{kn}{sn}PK", fpm(r.p_t_kec)); mac(f"V{nm}{kn}{sn}PD", fpm(r.p_t_kab))
            mac(f"V{nm}{kn}{sn}Pct", f(abs(r.pct_rata), 0))
    r = cell(MC, populasi=p, indeks="MMI_SM", spek=2)
    mac(f"V{nm}N", fi(r.n_satuan)); mac(f"V{nm}Mean", f(r.rata_y))
    r = cell(M, populasi=p, indeks="MMI_SM", spek=2)                  # full population, no population control (q30)
    mac(f"V{nm}PopN", fi(r.n_satuan)); mac(f"V{nm}FullB", f(r.b)); mac(f"V{nm}FullPD", fpm(r.p_t_kab))
    mac(f"V{nm}FullPct", f(abs(r.pct_rata), 0))
rk = (MC.se_kec / MC.se_kab)
mac("VSeRatioMin", f(rk.min())); mac("VSeRatioMax", f(rk.max()))
mac("VNegCells", fi((MC.b < 0).sum())); mac("VAllCells", fi(len(MC)))
Y = pd.read_parquet(CLEAN / "q30_pop_pu040_v2.parquet", columns=["wave", "y"]).groupby("wave").y.mean()
for w, nm in zip([2011, 2014, 2018, 2021, 2024], ["One", "Four", "Eight", "TwentyOne", "TwentyFour"]):
    mac(f"VYWave{nm}", f(Y[w]))
txt = (LOG / "q31_banding_basis2005.log").read_text()
m_ = re.findall(r"event berbaris desa ([\d,]+); tercocok ([\d,]+)", txt)
assert m_, "ShakeMap counts not in q31 log"
mac("VSmEvents", m_[-1][0]); mac("VSmMatched", m_[-1][1])

# ── Table 2: robustness ───────────────────────────────────────────────────────────────────────────────────────
B05 = Q31[Q31.basis == 2005]
rob_cols = [("PU040", "MMI_SM"), ("PU040", "PGA_SM"), ("PU025", "MMI_SM"), ("PU025", "PGA_SM")]
# D175: panels by threat. A specification; B influential places and periods (q48); C placebo with later shaking (q48);
# D functional form (q44). Every coefficient is per SD of the stock; SE by subdistrict (parentheses) and district [brackets].
Q48B = pd.read_csv(TAB / "q48/q48_buang.csv")
Q48L = pd.read_csv(TAB / "q48/q48_lead.csv")
Q44 = pd.read_csv(TAB / "q44/q44_hasil.csv")
Q58 = pd.read_csv(TAB / "q58/q58_hasil.csv")        # D217: hazard-class x wave fixed effects
Q61 = pd.read_csv(TAB / "q61/q61_hasil.csv")        # D221: urban x wave fixed effects
Q62 = pd.read_csv(TAB / "q62/q62_hasil.csv")        # D222: half-life of the stock
assert all(abs(cell(Q61, populasi=p, indeks=k, spek="F2").b - cell(MC, populasi=p, indeks=k, spek=2).b) < 1e-9 for p, k in rob_cols)
assert all(abs(cell(Q62, populasi=p, indeks=k, waktu_paruh_bln=72).b - cell(MC, populasi=p, indeks=k, spek=2).b) < 1e-9 for p, k in rob_cols)
assert all(abs(cell(Q58, populasi=p, indeks=k, spek="F2").b - cell(MC, populasi=p, indeks=k, spek=2).b) < 1e-9 for p, k in rob_cols)
assert all(abs(cell(Q48B, populasi=p, indeks=k, uji="utama").b - cell(MC, populasi=p, indeks=k, spek=2).b) < 1e-9 for p, k in rob_cols)


class _R:
    """Row adapter: b, se_kec, se_kab, n_satuan."""
    def __init__(self, b, se_kec, se_kab, n):
        self.b, self.se_kec, self.se_kab, self.n_satuan = b, se_kec, se_kab, n


def q44r(model, p, k):
    pu = {"PU040": 1, "PU025": 2}[p]
    rk = cell(Q44, model=model, pu=pu, indeks=k, klaster="kec")
    rd = cell(Q44, model=model, pu=pu, indeks=k, klaster="kab")
    o = _R(rk.b, rk.se, rd.se, rk.n)
    o.p_kab = rd.p
    return o


PANELS = [
    ("Panel A. Specification", [
        ("Main specification (Table~\\ref{tab:main})", lambda p, k: cell(MC, populasi=p, indeks=k, spek=2)),
        ("Without population controls", lambda p, k: cell(Q40, sampel="sp2010", populasi=p, indeks=k, spek=2, kontrol_pend2010=False)),
        ("Full population, without population controls", lambda p, k: cell(M, populasi=p, indeks=k, spek=2)),
        ("District $\\times$ wave instead of province $\\times$ wave", lambda p, k: cell(Q40, sampel="sp2010", populasi=p, indeks=k, spek=4, kontrol_pend2010=True)),
        ("Hazard class $\\times$ wave added", lambda p, k: cell(Q58, populasi=p, indeks=k, spek="Hb")),
        ("Province $\\times$ hazard class $\\times$ wave", lambda p, k: cell(Q58, populasi=p, indeks=k, spek="Hc")),
        ("Urban $\\times$ wave added", lambda p, k: cell(Q61, populasi=p, indeks=k, spek="Ka")),
        ("Province $\\times$ urban $\\times$ wave", lambda p, k: cell(Q61, populasi=p, indeks=k, spek="Kb")),
        ("Units anchored in 2005 villages", lambda p, k: cell(B05, populasi=p, indeks=k, spek=2))]),
    ("Panel B. Census period", [                      # D192: province exclusions moved to the leave-one-province-out figure (q53)
        ("Without the 2021 census", lambda p, k: cell(Q48B, populasi=p, indeks=k, uji="tanpa_2021"))]),
    ("Panel C. Shaking after the census (censuses 2011--2021)", [
        ("Shaking before the next census (placebo)", lambda p, k: cell(Q48L, populasi=p, indeks=k, koef="lead_N_t+1")),
        ("Stock, same regression", lambda p, k: cell(Q48L, populasi=p, indeks=k, koef="G_t"))]),
    ("Panel D. Functional form", [
        ("Poisson (log points)", lambda p, k: q44r("PPML", p, k)),
        ("Conditional logit (log odds)", lambda p, k: q44r("CLOGIT", p, k))]),
    ("Panel E. Half-life of the stock", [
        ("36 months", lambda p, k: cell(Q62, populasi=p, indeks=k, waktu_paruh_bln=36)),
        ("144 months", lambda p, k: cell(Q62, populasi=p, indeks=k, waktu_paruh_bln=144))]),
]
L = ["\\begin{tabular}{lcccc}", "\\toprule",
     " & \\multicolumn{2}{c}{" + POPLAB["PU040"] + "} & \\multicolumn{2}{c}{" + POPLAB["PU025"] + "} \\\\",
     "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}", " & Intensity & PGA & Intensity & PGA \\\\", "\\midrule"]
for pan, rows in PANELS:
    L.append(f"\\multicolumn{{5}}{{l}}{{\\textit{{{pan}}}}} \\\\")
    for lab, fn in rows:
        R = [fn(p, k) for p, k in rob_cols]
        L.append(lab + " & " + " & ".join(fs(r.b, pkab(r)) for r in R) + " \\\\")
        L.append(" & " + " & ".join(f"({f(r.se_kec)}) [{f(r.se_kab)}]" for r in R) + " \\\\")
        if lab.startswith("Main specification"):
            L.append("\\quad Share of exposure variance left & " + " & ".join(f(cell(Q40, sampel="sp2010", populasi=p, indeks=k, spek=2, kontrol_pend2010=True).pangsa_var_sisa, 2) for p, k in rob_cols) + " \\\\")
        if lab.startswith("District") or "azard class" in lab or "rban" in lab:
            L.append("\\quad Share of exposure variance left & " + " & ".join(f(fn(p, k).pangsa_var_sisa, 2) for p, k in rob_cols) + " \\\\")
        if lab.startswith("Stock, same") or lab.startswith("Shaking before"):
            if lab.startswith("Stock, same"):
                L.append("\\quad Units & " + " & ".join(fi(r.n_satuan) for r in R) + " \\\\[3pt]")
            continue
        unit_lab = "\\quad Unit-waves used" if pan.startswith("Panel D") else "\\quad Units"
        L.append(unit_lab + " & " + " & ".join(fi(r.n_satuan) for r in R) + " \\\\[3pt]")
L += ["\\bottomrule", "\\end{tabular}"]
write("ketahanan", L)
for p, nm in (("PU040", "Forty"), ("PU025", "TwentyFive")):
    r = cell(Q40, sampel="sp2010", populasi=p, indeks="MMI_SM", spek=2, kontrol_pend2010=True)
    mac(f"V{nm}PopB", f(r.b)); mac(f"V{nm}PopPD", fpm(r.p_t_kab))
    r = cell(Q40, sampel="sp2010", populasi=p, indeks="MMI_SM", spek=4, kontrol_pend2010=True)
    mac(f"V{nm}DistB", f(r.b)); mac(f"V{nm}DistSe", f(r.se_kab)); mac(f"V{nm}DistLo", f(r.ci_bawah)); mac(f"V{nm}DistHi", f(r.ci_atas))
    mac(f"V{nm}DistVar", f(100 * r.pangsa_var_sisa, 0))
    r = cell(B05, populasi=p, indeks="MMI_SM", spek=2)
    mac(f"V{nm}BasisB", f(r.b)); mac(f"V{nm}BasisPD", fpm(r.p_t_kab)); mac(f"V{nm}BasisPct", f(abs(r.pct_rata), 0)); mac(f"V{nm}BasisN", fi(r.n_satuan))
s4 = Q40[(Q40.sampel == "sp2010") & (Q40.spek == 4)].pangsa_var_sisa
mac("VDistVarMin", f(100 * s4.min(), 0)); mac("VDistVarMax", f(100 * s4.max(), 0))
s1 = Q40[(Q40.sampel == "sp2010") & (Q40.spek == 1) & Q40.kontrol_pend2010].pangsa_var_sisa
mac("VPopVarMin", f(100 * s1.min(), 0))
mm_ = Q40[Q40.sampel == "sp2010"].pivot_table(index=["populasi", "indeks", "spek"], columns="kontrol_pend2010", values="b")
mac("VPopShiftMax", f((mm_[True] - mm_[False]).abs().max()))
c40 = pd.read_csv(TAB / "q40/q40_cocok.csv")
mac("VSpMatchMin", f(100 * c40.pangsa_lengkap.min(), 0)); mac("VSpMatchMax", f(100 * c40.pangsa_lengkap.max(), 0))

# ── Table 3: census records of the earthquake (first stage) ──────────────────────────────────────────────────
EQL = {"eq_rep_any": "\\makecell{Earthquake\\\\with losses}", "eq_death_any": "\\makecell{Earthquake\\\\death}",
       "eq_rep_asinh": "\\makecell{Number of\\\\earthquakes}"}
fs_cols = [(p, o) for p in ("PU040", "PU025") for o in EQL]
L = ["\\begin{tabular}{l" + "c" * len(fs_cols) + "}", "\\toprule",
     " & \\multicolumn{3}{c}{" + POPLAB["PU040"] + "} & \\multicolumn{3}{c}{" + POPLAB["PU025"] + "} \\\\",
     "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}", " & " + " & ".join(EQL[o] for _, o in fs_cols) + " \\\\",
     " & " + " & ".join(f"({i})" for i in range(1, len(fs_cols) + 1)) + " \\\\", "\\midrule"]
R = [cell(T1, populasi=p, luaran=o, indeks="MMI_SM", spek=2) for p, o in fs_cols]
L.append("\\multicolumn{" + str(len(fs_cols) + 1) + "}{l}{\\textit{Panel A. Stock}} \\\\")
L.append("Stock $G$ & " + " & ".join(fs(r.b_G, r.p_G_kab, 2) for r in R) + " \\\\")
L.append(" & " + " & ".join(f"({f(r.se_G_kec)})" for r in R) + " \\\\")
L.append(" & " + " & ".join(f"[{f(r.se_G_kab)}]" for r in R) + " \\\\")
L.append("\\multicolumn{" + str(len(fs_cols) + 1) + "}{l}{\\textit{Panel B. New shaking and older stock, jointly}} \\\\")
for c, lab in (("N", "New shaking $N$"), ("L", "Older stock $L$")):
    L.append(lab + " & " + " & ".join(fs(r[f"b_{c}"], r[f"p_{c}_kab"]) for r in R) + " \\\\")
    L.append(" & " + " & ".join(f"({f(r[f'se_{c}_kec'])})" for r in R) + " \\\\")
    L.append(" & " + " & ".join(f"[{f(r[f'se_{c}_kab'])}]" for r in R) + " \\\\")
L.append("$p$-value, $N=L$ (district) & " + " & ".join(fp(r.p_N_eq_L_kab) for r in R) + " \\\\")
L += ["\\midrule", "Mean of outcome & " + " & ".join(f(r.rata, 2) for r in R) + " \\\\",
      "Village units & " + " & ".join(fi(r.n_satuan) for r in R) + " \\\\", "\\bottomrule", "\\end{tabular}"]
write("tahap1", L)
r = cell(T1, populasi="PU040", luaran="eq_rep_any", indeks="MMI_SM", spek=2)
mac("VFsGB", f(r.b_G)); mac("VFsGPD", fpm(r.p_G_kab)); mac("VFsNB", f(r.b_N)); mac("VFsNPD", fpm(r.p_N_kab)); mac("VFsLB", f(r.b_L))
mac("VFsLPD", fpm(r.p_L_kab)); mac("VFsMean", f(r.rata, 1))
r9 = cell(T1, populasi="PU040", luaran="eq_rep_any", indeks="PGA_SM", spek=2)
mac("VFsGNineB", f(r9.b_G)); mac("VFsGNinePD", fpm(r9.p_G_kab))
r = cell(T1, populasi="PU025", luaran="eq_rep_any", indeks="MMI_SM", spek=2)
mac("VFsTfGB", f(r.b_G)); mac("VFsTfGPD", fpm(r.p_G_kab))
r = cell(T1, populasi="PU040", luaran="eq_death_any", indeks="MMI_SM", spek=2)
mac("VDeathGB", f(r.b_G)); mac("VDeathGPD", fpm(r.p_G_kab)); mac("VDeathNB", f(r.b_N)); mac("VDeathLB", f(r.b_L)); mac("VDeathMean", f(r.rata))

# ── Table 4: aid in 2011 ──────────────────────────────────────────────────────────────────────────────────────
AIDL = {"dis_any": "\\makecell{Any\\\\disaster}", "aid_comm": "Community", "aid_vgov": "\\makecell{Village\\\\gov.}",
        "aid_kab": "\\makecell{District\\\\gov.}", "aid_prov": "\\makecell{Province\\\\gov.}", "aid_center": "\\makecell{Central\\\\gov.}",
        "aid_nongov": "\\makecell{Non-\\\\gov.}", "aid_worst_eq": "\\makecell{Worst =\\\\quake}"}
L = ["\\begin{tabular}{l" + "c" * len(AIDL) + "}", "\\toprule",
     " & & \\multicolumn{6}{c}{Aid received from} & \\\\", "\\cmidrule(lr){3-8}",
     " & " + " & ".join(AIDL.values()) + " \\\\", " & " + " & ".join(f"({i})" for i in range(1, len(AIDL) + 1)) + " \\\\", "\\midrule"]
for p, pan in (("PU040", "A"), ("PU025", "B")):
    L.append(f"\\multicolumn{{{len(AIDL) + 1}}}{{l}}{{\\textit{{Panel {pan}. {POPLAB[p]}}}}} \\\\")
    R = [cell(TB, populasi=p, luaran=o, indeks="MMI_SM", efek_tetap="provinsi") for o in AIDL]
    for c, lab in (("N", "New shaking 2008--2011"), ("L", "Older stock")):
        L.append(lab + " & " + " & ".join(fs(r[f"b_{c}"], r[f"p_{c}_kab"], 1) for r in R) + " \\\\")
        L.append(" & " + " & ".join(f"({f(r[f'se_{c}_kec'], 1)})" for r in R) + " \\\\")
        L.append(" & " + " & ".join(f"[{f(r[f'se_{c}_kab'], 1)}]" for r in R) + " \\\\")
    L.append("Mean & " + " & ".join(f(r.rata, 1) for r in R) + " \\\\")
    L.append("Village units & " + " & ".join(fi(r.n_satuan) for r in R) + " \\\\[3pt]")
L += ["\\bottomrule", "\\end{tabular}"]
write("bantuan", L)
for o, nm in (("aid_kab", "Kab"), ("aid_prov", "Prov"), ("aid_center", "Center"), ("aid_nongov", "Ngo"), ("aid_comm", "Comm"),
              ("dis_any", "Dis"), ("aid_worst_eq", "Worst")):
    r = cell(TB, populasi="PU040", luaran=o, indeks="MMI_SM", efek_tetap="provinsi")
    mac(f"VAid{nm}B", f(r.b_N, 1)); mac(f"VAid{nm}PD", fpm(r.p_N_kab)); mac(f"VAid{nm}Mean", f(r.rata, 1))
    mac(f"VAid{nm}LB", f(r.b_L, 1))

# ── Table 5: timing ───────────────────────────────────────────────────────────────────────────────────────────
WL = {"y": "\\makecell{Mass\\\\fight}", "konflik_vil": "\\makecell{Fight between\\\\villages}", "kej_theft": "Theft",
      "kam_regu": "\\makecell{Security\\\\patrol}"}
tw_cols = [(p, o) for p in ("PU040", "PU025") for o in WL]
L = ["\\begin{tabular}{l" + "c" * len(tw_cols) + "}", "\\toprule",
     " & \\multicolumn{4}{c}{" + POPLAB["PU040"] + "} & \\multicolumn{4}{c}{" + POPLAB["PU025"] + "} \\\\",
     "\\cmidrule(lr){2-5}\\cmidrule(lr){6-9}", " & " + " & ".join(WL[o] for _, o in tw_cols) + " \\\\",
     " & " + " & ".join(f"({i})" for i in range(1, len(tw_cols) + 1)) + " \\\\", "\\midrule"]
R = [cell(TW, populasi=p, luaran=o, indeks="MMI_SM", spek=2) for p, o in tw_cols]
for c, lab in (("N", "New shaking $N$"), ("L", "Older stock $L$")):
    L.append(lab + " & " + " & ".join(fs(r[f"b_{c}"], r[f"p_{c}_kab"]) for r in R) + " \\\\")
    L.append(" & " + " & ".join(f"({f(r[f'se_{c}_kec'])})" for r in R) + " \\\\")
    L.append(" & " + " & ".join(f"[{f(r[f'se_{c}_kab'])}]" for r in R) + " \\\\")
L.append("$p$-value, $N=L$ (district) & " + " & ".join(fp(r.p_N_eq_L_kab) for r in R) + " \\\\")
L += ["\\midrule", "Mean of outcome & " + " & ".join(f(r.rata) for r in R) + " \\\\", "\\bottomrule", "\\end{tabular}"]
write("waktu", L)
for o, nm in (("y", "Y"), ("konflik_vil", "Vil")):
    r = cell(TW, populasi="PU040", luaran=o, indeks="MMI_SM", spek=2)
    mac(f"VTim{nm}NB", f(r.b_N)); mac(f"VTim{nm}LB", f(r.b_L)); mac(f"VTim{nm}EqP", fpm(r.p_N_eq_L_kab))
    r = cell(TW, populasi="PU040", luaran=o, indeks="PGA_SM", spek=2)
    mac(f"VTim{nm}NineEqP", fpm(r.p_N_eq_L_kab))

# ── Table 5 (code name "mekanisme"): other census items, v8 specification from q46 (D171) ──────────────────────
# Same sample and controls as Table 1 (SP2010-matched units, ln pop 2010 x wave), unit + province x wave effects;
# subdistrict SE in parentheses, district SE in brackets; every fight type and crime estimated in q46 is shown.
Q46 = pd.read_csv(TAB / "q46/q46_hasil.csv")
assert len(Q46) == 312
_g = cell(Q46, populasi="PU040", luaran="y", indeks="MMI_SM", spek="F2")
assert abs(_g.b - cell(MC, populasi="PU040", indeks="MMI_SM", spek=2).b) < 1e-9          # gate: q46 y = Table 1
ML = [("Panel A. Collective violence: type of mass fight", None),
      ("Between groups of residents", "konflik_grp"), ("Between villages", "konflik_vil"),
      ("Residents against security forces", "konflik_sec"), ("Residents against government officials", "konflik_gov"),
      ("Between students", "konflik_stu"), ("Between ethnic groups", "konflik_eth"),
      ("Panel B. Individual crime", None),
      ("Theft", "kej_theft"), ("Robbery", "kej_robbery"), ("Fraud", "kej_fraud"), ("Assault", "kej_assault"),
      ("Arson", "kej_arson"), ("Rape", "kej_rape"), ("Drug abuse or trade", "kej_drugs"), ("Gambling", "kej_gambling"),
      ("Murder", "kej_murder"),
      ("Panel C. Security", None),
      ("Security patrol (\\textit{ronda})", "kam_regu"), ("Security post", "kam_pos"), ("Police post", "polisi_pos"),
      ("Panel D. Collective work and deliberation", None),
      ("Community activities, most residents", "gotong_umum_mayoritas"),
      ("Help in misfortune, any residents", "gotong_musibah_ada"),
      ("Help in misfortune, most residents", "gotong_musibah_mayoritas"),
      ("Village deliberations (number)", "musy_n")]
L = ["\\begin{tabular}{lccccccc}", "\\toprule",
     " & \\multicolumn{3}{c}{" + POPLAB["PU040"] + "} & \\multicolumn{3}{c}{" + POPLAB["PU025"] + "} & \\\\",
     "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}", "Outcome & Coef. & SE & Mean & Coef. & SE & Mean & Waves \\\\", "\\midrule"]
for lab, o in ML:
    if o is None:
        L.append(f"\\multicolumn{{8}}{{l}}{{\\textit{{{lab}}}}} \\\\")
        continue
    R = [cell(Q46, populasi=p, luaran=o, indeks="MMI_SM", spek="F2") for p in ("PU040", "PU025")]
    L.append(lab + " & " + " & ".join(f"{fs(r.b, r.p_kab)} & ({f(r.se_kec)}) [{f(r.se_kab)}] & {f(r.rata, 2)}" for r in R)
             + f" & {R[0].gelombang.split('-')[0]}--{R[0].gelombang.split('-')[-1]} \\\\")
L += ["\\midrule", "Village units & " + " & ".join(f"\\multicolumn{{3}}{{c}}{{{fi(cell(Q46, populasi=p, luaran='y', indeks='MMI_SM', spek='F2').n_satuan)}}}"
                                                      for p in ("PU040", "PU025")) + " & \\\\",
      "\\bottomrule", "\\end{tabular}"]
write("mekanisme", L)
SRC = {"q27": Q27}


def mq(src, o, p="PU040", k="MMI_SM"):
    return cell(SRC[src], populasi=p, luaran=o, indeks=k, spek=2)


def m46(o, p="PU040", k="MMI_SM", sp="F2"):
    """q46 row; text p values and intervals use district clustering, as in the rest of the text."""
    return cell(Q46, populasi=p, luaran=o, indeks=k, spek=sp)


r = m46("konflik_vil"); mac("VVilB", f(r.b)); mac("VVilMean", f(r.rata)); mac("VVilPD", fpm(r.p_kab)); mac("VVilPct", f(abs(r.pct_rata), 0))
r = m46("konflik_vil", "PU025"); mac("VVilTfB", f(r.b)); mac("VVilTfPD", fpm(r.p_kab))
r = m46("kej_theft"); mac("VTheftB", f(r.b)); mac("VTheftSe", f(r.se_kab)); mac("VTheftMean", f(r.rata, 1))
mac("VTheftLo", f(r.ci_lo_kab)); mac("VTheftHi", f(r.ci_hi_kab))
r = m46("kej_assault"); mac("VAssaultB", f(r.b)); mac("VAssaultSe", f(r.se_kab))
mac("VAssaultLo", f(r.ci_lo_kab)); mac("VAssaultHi", f(r.ci_hi_kab)); mac("VAssaultMean", f(r.rata, 1))
r = m46("kej_assault", sp="F4"); mac("VAssaultDistB", f(r.b)); mac("VAssaultDistPD", fpm(r.p_kab))
r = m46("kej_drugs"); mac("VDrugB", f(r.b)); mac("VDrugMean", f(r.rata, 1)); mac("VDrugPD", fpm(r.p_kab))
r = m46("kej_drugs", sp="F4"); mac("VDrugDistB", f(r.b)); mac("VDrugDistPD", fpm(r.p_kab))
r = m46("kej_murder"); mac("VMurB", f(r.b)); mac("VMurAbs", f(abs(r.b))); mac("VMurPD", fpm(r.p_kab)); mac("VMurMean", f(r.rata, 1))
r = m46("kej_robbery", "PU025"); mac("VRobTfB", f(r.b)); mac("VRobTfPD", fpm(r.p_kab))
r = m46("kam_regu", "PU025"); mac("VRonTfB", f(r.b)); mac("VRonTfPD", fpm(r.p_kab)); mac("VRonTfMean", f(r.rata, 1))
r = m46("kam_regu"); mac("VRonB", f(r.b)); mac("VRonSe", f(r.se_kab)); mac("VRonLo", f(r.ci_lo_kab)); mac("VRonHi", f(r.ci_hi_kab))
r = m46("gotong_umum_mayoritas"); mac("VGotB", f(r.b)); mac("VGotPD", fpm(r.p_kab)); mac("VGotMean", f(r.rata, 1))
r = m46("gotong_umum_mayoritas", "PU025"); mac("VGotTfB", f(r.b)); mac("VGotTfPD", fpm(r.p_kab))
r = m46("gotong_musibah_ada"); mac("VHelpB", f(r.b)); mac("VHelpPD", fpm(r.p_kab))
r = m46("gotong_musibah_mayoritas"); mac("VHelpMostB", f(r.b)); mac("VHelpMostPD", fpm(r.p_kab)); mac("VHelpMostMean", f(r.rata, 1))
r = m46("musy_n"); mac("VMusB", f(r.b)); mac("VMusSe", f(r.se_kab)); mac("VMusMean", f(r.rata, 1))
r = m46("d_y_theft"); mac("VDiffTheftB", f(r.b)); mac("VDiffTheftPK", fpm(r.p_kec)); mac("VDiffTheftPD", fpm(r.p_kab))
r = m46("d_vil_grp")
mac("VDiffVilGrpAbs", f(abs(r.b)))
mac("VDiffVilGrpPD", fpm(r.p_kab))
for o, nm in (("y_2018_2024", "Late"), ("y_2011_2014", "Early")):
    for p, tf in (("PU040", ""), ("PU025", "Tf")):
        r = cell(TP, populasi=p, luaran=o, indeks="MMI_SM", spek=2); mac(f"V{nm}{tf}B", f(r.b)); mac(f"V{nm}{tf}PD", fpm(r.p_kab))

# ── Table 7: heterogeneity (q47, v8; F and P equal q42) ──────────────────────────────────────────────────────
HL = [("Ethnic fractionalization, district", "F_bazzi"), ("Ethnic polarization, district", "P_bazzi"),
      ("Strong mobile signal, 2011", "sinyal_kuat_2011")]
L = ["\\begin{tabular}{lcccccc}", "\\toprule",
     " & \\multicolumn{3}{c}{" + POPLAB["PU040"] + "} & \\multicolumn{3}{c}{" + POPLAB["PU025"] + "} \\\\",
     "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}",
     "Moderator & Interaction & At P25 & At P75 & Interaction & At P25 & At P75 \\\\", "\\midrule"]
for lab, z in HL:
    R = [cell(TH, populasi=p, moderator=z, indeks="MMI_SM", spek=2) for p in ("PU040", "PU025")]
    L.append(lab + " & " + " & ".join(f"{fs(r.g, r.p_g_kab)} & {fs(r.b_p25, r.p_b_p25_kab)} & {fs(r.b_p75, r.p_b_p75_kab)}" for r in R) + " \\\\")
    L.append(" & " + " & ".join(f"({f(r.se_g_kec)}) & ({f(r.se_b_p25_kec)}) & ({f(r.se_b_p75_kec)})" for r in R) + " \\\\")
    L.append(" & " + " & ".join(f"[{f(r.se_g_kab)}] & [{f(r.se_b_p25_kab)}] & [{f(r.se_b_p75_kab)}]" for r in R) + " \\\\")
    L.append("\\quad Units; P25, P75 of moderator & " + " & ".join(
        f"\\multicolumn{{3}}{{c}}{{{fi(r.n_satuan)}; {f(r.z25_mentah)}, {f(r.z75_mentah)}}}" for r in R) + " \\\\[3pt]")
L += ["\\bottomrule", "\\end{tabular}"]
write("heterogen", L)
r = cell(TH, populasi="PU040", moderator="F_bazzi", indeks="MMI_SM", spek=2)
mac("VFracG", f(r.g)); mac("VFracPD", fpm(r.p_g_kab)); mac("VFracLo", f(r.b_p25)); mac("VFracHi", f(r.b_p75))
mac("VFracZLo", f(r.z25_mentah)); mac("VFracZHi", f(r.z75_mentah)); mac("VFracN", fi(r.n_satuan))
r = cell(TH, populasi="PU025", moderator="F_bazzi", indeks="MMI_SM", spek=2)
mac("VFracTfG", f(r.g)); mac("VFracTfPD", fpm(r.p_g_kab))
r = cell(TH, populasi="PU040", moderator="P_bazzi", indeks="MMI_SM", spek=2)
mac("VPolG", f(r.g)); mac("VPolPD", fpm(r.p_g_kab)); mac("VPolLo", f(r.b_p25)); mac("VPolHi", f(r.b_p75))
r = cell(TH, populasi="PU040", moderator="sinyal_kuat_2011", indeks="MMI_SM", spek=2)
mac("VSigG", f(r.g)); mac("VSigPD", fpm(r.p_g_kab))
for koef, nm in (("Z_F", "F"), ("Z_sinyal", "Sig"), ("Z_logpend", "Pop")):
    r = cell(TG, populasi="PU040", indeks="MMI_SM", spek=2, koef=koef)
    mac(f"VJoint{nm}B", f(r.b)); mac(f"VJoint{nm}PD", fpm(r.p_kab))
r = cell(TG, populasi="PU040", indeks="MMI_SM", spek=2, koef="G"); mac("VJointN", fi(r.n_satuan))

# D198: digitisation of the 2010 hazard map (q12b, D141): agreement with the second July 2010 rendering, village level
_ag = pd.read_csv(TAB / "q12b/q12b_3_kesepakatan.csv").set_index("banding")
MAC["VDigAgreeForty"] = f(100 * _ag.loc["desa ambang 0.40 g: v2 vs B", "sama"], 1)
MAC["VDigAgreeTwentyFive"] = f(100 * _ag.loc["desa ambang 0.25 g: v2 vs B", "sama"], 1)
_gr = pd.read_csv(TAB / "q12b/q12b_1_georef.csv")
MAC["VDigCoastKm"] = f(float(_gr[(_gr.sumber == "A") & _gr.dipakai].chamfer_km.iloc[0]), 1)

# D214: ShakeMap coverage and provenance for the appendix (q56)
SP56 = pd.read_csv(TAB / "q56/q56_periode.csv").set_index("periode")
MG56 = pd.read_csv(TAB / "q56/q56_magnitudo.csv")
PER = ["2000-2012", "2013-2024"]
def _mg(per, k):
    r = MG56[(MG56.periode == per) & (MG56.kelas == k)]
    return float(r.share_shakemap.iloc[0])
L = ["\\begin{tabular}{lcc}", "\\toprule", " & 2000--2012 & 2013--2024 \\\\", "\\midrule",
     "Catalog earthquakes, M $\\geq$ 5 & " + " & ".join(fi(SP56.loc[p_, "n_catalogue"]) for p_ in PER) + " \\\\",
     "\\quad with a ShakeMap reaching villages & " + " & ".join(fi(SP56.loc[p_, "n_shakemap"]) for p_ in PER) + " \\\\",
     "Share with a ShakeMap, M 5.0--5.9 (\\%) & " + " & ".join(f(100 * _mg(p_, "5.0-5.9"), 1) for p_ in PER) + " \\\\",
     "Share with a ShakeMap, M 6.0--6.9 (\\%) & " + " & ".join(f(100 * _mg(p_, "6.0-6.9"), 1) for p_ in PER) + " \\\\",
     "Share with a ShakeMap, M $\\geq$ 7.0 (\\%) & " + " & ".join(f(100 * _mg(p_, ">= 7.0"), 1) for p_ in PER) + " \\\\",
     "\\midrule",
     "\\multicolumn{3}{l}{\\textit{ShakeMaps used}} \\\\",
     "From the ShakeMap Atlas (\\%) & " + " & ".join(f(100 * SP56.loc[p_, "share_atlas"], 1) for p_ in PER) + " \\\\",
     "Median years from earthquake to map & " + " & ".join(f(SP56.loc[p_, "median_lag_years"], 2) for p_ in PER) + " \\\\",
     "With station records (\\%) & " + " & ".join(f(100 * SP56.loc[p_, "share_with_stations"], 1) for p_ in PER) + " \\\\",
     "Village values from polygon averages (\\%) & " + " & ".join(f(100 * SP56.loc[p_, "share_village_rows_polygon"], 1) for p_ in PER) + " \\\\",
     "Median grid spacing (km) & " + " & ".join(f(SP56.loc[p_, "median_res_km"], 2) for p_ in PER) + " \\\\",
     "\\bottomrule", "\\end{tabular}"]
write("shakemap", L)
MAC["VSmAtlasPre"] = f(100 * SP56.loc["2000-2012", "share_atlas"], 0); MAC["VSmAtlasPost"] = f(100 * SP56.loc["2013-2024", "share_atlas"], 0)
MAC["VSmLagPre"] = f(SP56.loc["2000-2012", "median_lag_years"], 1); MAC["VSmLagPostWk"] = f(52.18 * SP56.loc["2013-2024", "median_lag_years"], 0)
MAC["VSmStaPre"] = f(100 * SP56.loc["2000-2012", "share_with_stations"], 1); MAC["VSmStaPost"] = f(100 * SP56.loc["2013-2024", "share_with_stations"], 0)
MAC["VSmPoly"] = f(100 * SP56.loc["all", "share_village_rows_polygon"], 1); MAC["VSmResKm"] = f(SP56.loc["all", "median_res_km"], 1)
MAC["VSmSixPre"] = f(100 * _mg("2000-2012", "6.0-6.9"), 0); MAC["VSmSixPost"] = f(100 * _mg("2013-2024", "6.0-6.9"), 0)
MAC["VSmFivePre"] = f(100 * _mg("2000-2012", "5.0-5.9"), 1); MAC["VSmFivePost"] = f(100 * _mg("2013-2024", "5.0-5.9"), 1)
MAC["VSmUsedPre"] = fi(SP56.loc["2000-2012", "n_shakemap"]); MAC["VSmUsedPost"] = fi(SP56.loc["2013-2024", "n_shakemap"])
MAC["VSmStaNPre"] = fi(SP56.loc["2000-2012", "n_station_check"]); MAC["VSmStaNPost"] = fi(SP56.loc["2013-2024", "n_station_check"])
# D215: decay weights and the physical meaning of one standard deviation of the stock (main cell)
for _m, _nm in ((12, "Twelve"), (36, "ThirtySix"), (72, "SeventyTwo"), (144, "OneFortyFour")):
    MAC[f"VW{_nm}"] = f(2 ** (-_m / 72), 2)
MAC["VDecayYr"] = f(100 * (1 - 2 ** (-12 / 72)), 1)
_sd = float(cell(MC, populasi="PU040", indeks="MMI_SM", spek=2).sd_g)
MAC["VSdEqNow"] = f(5 + _sd, 1); MAC["VSdEqSix"] = f(5 + _sd / 0.5, 1); MAC["VSdThree"] = f(_sd, 2)

# ── thresholds of the 2010 hazard map in intensity (D163) ─────────────────────────────────────────────────────
# Worden et al. (2012, BSSA 102(1), Table 1), PGA in cm/s2: MMI = 1.78 + 1.55 log10(Y) if log10(Y) <= 1.57,
# else MMI = -1.60 + 3.70 log10(Y). Wald et al. (1999, Earthquake Spectra 15(3), Figure 6): VII = 18-34 %g, VIII = 34-65 %g.
G_CMS2 = 980.665


def worden_mmi(pga_g):
    ly = np.log10(pga_g * G_CMS2)
    return 1.78 + 1.55 * ly if ly <= 1.57 else -1.60 + 3.70 * ly


for g_, nm in ((0.40, "Forty"), (0.25, "TwentyFive"), (0.20, "Twenty"), (0.30, "Thirty")):   # D197: neighbouring legend bounds
    v = worden_mmi(g_)
    log.info(f"Worden 2012: {g_} g -> MMI {v:.3f}")
    mac(f"VWorden{nm}", f(v, 1))
assert abs(worden_mmi(0.40) - 8.0) < 0.05 and abs(worden_mmi(0.25) - 7.2) < 0.05     # D131 values
assert 34 <= 40 <= 65 and 18 <= 25 <= 34                                               # Wald 1999 bands (VIII, VII)

# ── absolute values for "lower by" phrasing (proofreading 30 Nov) ────────────────────────────────────────────
for nm in ("VMainB", "VVilB", "VVilTfB", "VGotB", "VGotTfB", "VRobTfB", "VTwentyFiveMmiProvB"):
    MAC[nm[:-1] + "Abs"] = MAC[nm].replace("$-$", "")

# ── Appendix Table A1: numbers cited in the text that no main table shows ──────────────────────────────────────
# D201: only the joint moderator model remains (Panels A-D were not cited in the text)
B05m = {p: cell(B05, populasi=p, indeks="MMI_SM", spek=2) for p in ("PU040", "PU025")}
L = ["\\begin{tabular}{lc}", "\\toprule", " & " + POPLAB["PU040"] + ", " + fi(cell(TG, populasi="PU040", indeks="MMI_SM", spek=2, koef="G").n_satuan)
     + " units \\\\", "\\midrule"]
ZL = {"G": "Stock", "Z_sinyal": "$\\times$ strong signal", "Z_bts": "$\\times$ mobile tower", "Z_kelurahan": "$\\times$ urban ward",
      "Z_aspal": "$\\times$ asphalt road", "Z_logpend": "$\\times$ ln population", "Z_multietnis": "$\\times$ multi-ethnic",
      "Z_F": "$\\times$ fractionalization", "Z_P": "$\\times$ polarization"}
for kf, lab in ZL.items():
    r = cell(TG, populasi="PU040", indeks="MMI_SM", spek=2, koef=kf)
    L.append(f"{lab} & {fs(r.b, r.p_kab)} ({f(r.se_kec)}) [{f(r.se_kab)}] \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
write("lampiran", L)

# ── D175: robustness macros, descriptive statistics, balance, Central Sulawesi, first steps, proportional heterogeneity ──
def _ci(r):
    return f(r.ci_lo_kab), f(r.ci_hi_kab)


r = cell(Q48B, populasi="PU040", indeks="MMI_SM", uji="tanpa_sulteng")
mac("VNoCstB", f(r.b)); mac("VNoCstPD", fpm(r.p_kab)); mac("VNoCstLo", _ci(r)[0]); mac("VNoCstHi", _ci(r)[1]); mac("VNoCstN", fi(r.n_satuan))
r = cell(Q48B, populasi="PU040", indeks="PGA_SM", uji="tanpa_sulteng"); mac("VNoCstNineB", f(r.b))
r = cell(Q48B, populasi="PU025", indeks="MMI_SM", uji="tanpa_sulteng"); mac("VNoCstTfB", f(r.b)); mac("VNoCstTfPD", fpm(r.p_kab))
r = cell(Q48B, populasi="PU040", indeks="MMI_SM", uji="tanpa_ntb"); mac("VNoNtbB", f(r.b))
r = cell(Q48B, populasi="PU040", indeks="MMI_SM", uji="tanpa_2021"); mac("VNoTwentyOneB", f(r.b)); mac("VNoTwentyOnePD", fpm(r.p_kab))
r = cell(Q48B, populasi="PU040", indeks="MMI_SM", uji="tanpa_sulteng_2021"); mac("VNoBothB", f(r.b)); mac("VNoBothPD", fpm(r.p_kab))
r = cell(Q48L, populasi="PU040", indeks="MMI_SM", koef="lead_N_t+1")
mac("VLeadB", f(r.b)); mac("VLeadPD", fpm(r.p_kab)); mac("VLeadLo", _ci(r)[0]); mac("VLeadHi", _ci(r)[1])
r = cell(Q48L, populasi="PU040", indeks="MMI_SM", koef="G_t"); mac("VLeadGB", f(r.b))
r = cell(Q48L, populasi="PU040", indeks="PGA_SM", koef="lead_N_t+1"); mac("VLeadNineB", f(r.b)); mac("VLeadNinePD", fpm(r.p_kab))
r = cell(Q48L, populasi="PU025", indeks="MMI_SM", koef="lead_N_t+1"); mac("VLeadTfB", f(r.b)); mac("VLeadTfPD", fpm(r.p_kab))
r = cell(Q48L, populasi="PU025", indeks="PGA_SM", koef="lead_N_t+1"); mac("VLeadTfNineB", f(r.b)); mac("VLeadTfNinePD", fpm(r.p_kab))
rk = cell(Q44, model="PPML", pu=1, indeks="MMI_SM", klaster="kec"); rd = cell(Q44, model="PPML", pu=1, indeks="MMI_SM", klaster="kab")
mac("VPoisB", f(rk.b)); mac("VPoisPct", f(100 * abs(np.exp(rk.b) - 1), 0)); mac("VPoisPK", fpm(rk.p)); mac("VPoisPD", fpm(rd.p))
rk = cell(Q44, model="CLOGIT", pu=1, indeks="MMI_SM", klaster="kec"); rd = cell(Q44, model="CLOGIT", pu=1, indeks="MMI_SM", klaster="kab")
mac("VClogitOR", f(np.exp(rk.b))); mac("VClogitPK", fpm(rk.p)); mac("VClogitPD", fpm(rd.p)); mac("VClogitN", fi(rk.n_unit))

# D217: hazard-class x wave fixed effects (q58)
r = cell(Q58, populasi="PU040", indeks="MMI_SM", spek="Hb")
mac("VHzB", f(r.b)); mac("VHzPD", fpm(r.p_kab)); mac("VHzShare", f(100 * r.pangsa_var_sisa, 0))
r = cell(Q58, populasi="PU040", indeks="MMI_SM", spek="Hc")
mac("VHzCellB", f(r.b)); mac("VHzCellPD", fpm(r.p_kab)); mac("VHzCellShare", f(100 * r.pangsa_var_sisa, 0))
r = cell(Q58, populasi="PU040", indeks="PGA_SM", spek="Hb"); mac("VHzNineB", f(r.b))
r = cell(Q58, populasi="PU025", indeks="MMI_SM", spek="Hb"); mac("VHzTfB", f(r.b)); mac("VHzTfPD", fpm(r.p_kab))
# D219: inference with few effective shocks (q59, q59b)
Q59 = pd.read_csv(TAB / "q59/q59_hasil.csv"); Q59B = pd.read_csv(TAB / "q59/q59b_boottest.csv"); Q59L = pd.read_csv(TAB / "q59/q59_leverage.csv")
assert all(abs(cell(Q59, populasi=p, indeks=k).b - cell(MC, populasi=p, indeks=k, spek=2).b) < 1e-7 for p, k in rob_cols)
assert all(abs(cell(Q59B, populasi=p, indeks=k).b - cell(MC, populasi=p, indeks=k, spek=2).b) < 1e-6 for p, k in rob_cols)
r = cell(Q59, populasi="PU040", indeks="MMI_SM"); rb = cell(Q59B, populasi="PU040", indeks="MMI_SM")
mac("VCvThreeSe", f(r.se_cv3)); mac("VCvThreePD", fpm(r.p_cv3)); mac("VWcrCPD", fpm(rb.p_wcr_c)); mac("VWcrSPD", fpm(rb.p_wcr_s))
mac("VGStar", f(r.G_star, 0)); mac("VNKab", fi(r.G_kab))
mac("VLevHalf", {6: "six", 7: "seven", 8: "eight", 9: "nine"}.get(int(r.n_kab_lev50), str(int(r.n_kab_lev50))))
mac("VLevTop", f(100 * Q59L.query("populasi == 'PU040' and indeks == 'MMI_SM'").pangsa.max(), 0))
mac("VJkMin", f(r.b_jk_min)); mac("VJkMax", f(r.b_jk_max))
L = ["\\begin{tabular}{lcccc}", "\\toprule",
     " & \\multicolumn{2}{c}{" + POPLAB["PU040"] + "} & \\multicolumn{2}{c}{" + POPLAB["PU025"] + "} \\\\",
     "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}", " & Intensity & PGA & Intensity & PGA \\\\", "\\midrule"]
RR = [(cell(Q59, populasi=p, indeks=k), cell(Q59B, populasi=p, indeks=k),
       Q59L[(Q59L.populasi == p) & (Q59L.indeks == k)].pangsa.max()) for p, k in rob_cols]
L.append("Coefficient (Table~\\ref{tab:main}) & " + " & ".join(f(a.b) for a, _, _ in RR) + " \\\\[3pt]")
L.append("\\multicolumn{5}{l}{\\textit{Panel A. Standard error [$p$-value], district clusters}} \\\\")
L.append("Cluster-robust (CR1), $t(G-1)$ & " + " & ".join(f"{f(a.se_cr1)} [{f(a.p_cr1, 3)}]" for a, _, _ in RR) + " \\\\")
L.append("Jackknife (CV3), $t(G-1)$ & " + " & ".join(f"{f(a.se_cv3)} [{f(a.p_cv3, 3)}]" for a, _, _ in RR) + " \\\\")
L.append("Wild cluster bootstrap, WCR-C: $p$ & " + " & ".join(f(b.p_wcr_c, 3) for _, b, _ in RR) + " \\\\")
L.append("Wild cluster bootstrap, WCR-S: $p$ & " + " & ".join(f(b.p_wcr_s, 3) for _, b, _ in RR) + " \\\\[3pt]")
L.append("\\multicolumn{5}{l}{\\textit{Panel B. Where the identifying variation lies}} \\\\")
L.append("Districts & " + " & ".join(fi(a.G_kab) for a, _, _ in RR) + " \\\\")
L.append("Districts with a positive stock & " + " & ".join(fi(a.n_kab_stok_pos) for a, _, _ in RR) + " \\\\")
L.append("Effective number of districts & " + " & ".join(f(a.G_star, 0) for a, _, _ in RR) + " \\\\")
L.append("Districts holding half of the exposure variation & " + " & ".join(fi(a.n_kab_lev50) for a, _, _ in RR) + " \\\\")
L.append("Share of exposure variation, largest province & " + " & ".join(f(c_, 2) for _, _, c_ in RR) + " \\\\")
L.append("Coefficient range, one district excluded & " + " & ".join(f"{f(a.b_jk_min)} to {f(a.b_jk_max)}" for a, _, _ in RR) + " \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
write("inferensi", L)

# D220: mechanism outcomes without the province that supplies most of the variation (q60)
Q60 = pd.read_csv(TAB / "q60/q60_hasil.csv")
MT = [("Mass fight between groups of residents", "konflik_grp", 1, 2), ("Mass fight between villages", "konflik_vil", 1, 2),
      ("Theft", "kej_theft", 1, 2), ("Community activities, most residents", "gotong_umum_mayoritas", 1, 2),
      ("Help in misfortune, any residents", "gotong_musibah_ada", 1, 2), ("Help in misfortune, most residents", "gotong_musibah_mayoritas", 1, 2),
      ("Log per-capita expenditure (Susenas)", "lexp", 1, 3), ("Adults employed, \\% (Susenas)", "kerja_share", 100, 2),
      ("Household with a crime victim, \\% (Susenas)", "korban_any", 100, 2)]
L = ["\\begin{tabular}{lcccccc}", "\\toprule", " & \\multicolumn{2}{c}{All units} & \\multicolumn{4}{c}{Excluding one province} \\\\",
     "\\cmidrule(lr){2-3}\\cmidrule(lr){4-7}", "Outcome & Coef. & SE & Coef. & SE & Mean & Units \\\\", "\\midrule"]
for lab, o, sc, d in MT:
    a = cell(Q60, populasi="PU040", luaran=o, uji="penuh")
    b = cell(Q60, populasi="PU040", luaran=o, uji="tanpa_prov72")
    L.append(f"{lab} & {fs(a.b * sc, a.p_kab, d)} & [{f(a.se_kab * sc, d)}] & {fs(b.b * sc, b.p_kab, d)} & [{f(b.se_kab * sc, d)}] & "
             f"{f(b.rata * sc, d)} & {fi(b.n_satuan)} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
write("mek_tanpa", L)


def _q60(o, uji="tanpa_prov72"):
    return cell(Q60, populasi="PU040", luaran=o, uji=uji)


r = _q60("konflik_vil"); mac("VNpVilB", f(r.b)); mac("VNpVilPD", fpm(r.p_kab))
r = _q60("gotong_umum_mayoritas"); mac("VNpGotB", f(r.b)); mac("VNpGotPD", fpm(r.p_kab))
r = _q60("gotong_musibah_ada"); mac("VNpHelpB", f(r.b)); mac("VNpHelpPD", fpm(r.p_kab))
r = _q60("lexp"); mac("VNpLexpPct", f(100 * r.b, 1)); mac("VNpLexpPD", fpm(r.p_kab))
r = _q60("korban_any"); mac("VNpKorbanB", f(100 * r.b)); mac("VNpKorbanPD", fpm(r.p_kab))

# D221 / D222 macros
r = cell(Q61, populasi="PU040", indeks="MMI_SM", spek="Ka"); mac("VUrbB", f(r.b)); mac("VUrbPD", fpm(r.p_kab))
r = cell(Q61, populasi="PU040", indeks="MMI_SM", spek="Kb"); mac("VUrbCellB", f(r.b)); mac("VUrbCellPD", fpm(r.p_kab))
_k = pd.read_csv(TAB / "q61/q61_kelas.csv")
mac("VNUrban", fi(_k[(_k.populasi == "PU040") & (_k.kota == 1)].n_satuan.iloc[0]))
r = cell(Q62, populasi="PU040", indeks="MMI_SM", waktu_paruh_bln=36); mac("VHlShortB", f(r.b)); mac("VHlShortPD", fpm(r.p_kab))
r = cell(Q62, populasi="PU040", indeks="MMI_SM", waktu_paruh_bln=144); mac("VHlLongB", f(r.b)); mac("VHlLongPD", fpm(r.p_kab))

# D226 / D227: satellite outcomes, village x year panel (q64c stock model, q64d distributed lags)
Q64 = pd.read_csv(TAB / "q64/q64c_twfe.csv")
Q64D = pd.read_csv(TAB / "q64/q64d_lag.csv")
SATL = [("Buildings, asinh count", "ob_lcnt", 3), ("Mean building height, m", "ob_hgt", 3),
        ("Night lights, asinh radiance", "vnl_lrad", 3), ("Impervious surface, \\%", "glc_imp", 3),
        ("Cropland, \\%", "glc_crop", 2), ("Forest, \\%", "glc_for", 2), ("Tree-cover loss, \\% of land", "gfc_loss", 2)]


def _s64(y, idx="MMI_SM", samp="all", lead=False):
    return cell(Q64, y=y, idx=idx, sampel=samp, lead=lead)


def _d64(y, term, idx="MMI_SM", samp="all"):
    return cell(Q64D, y=y, idx=idx, sampel=samp, term=term)


L = ["\\begin{tabular}{lcccccccc}", "\\toprule",
     " & & & \\multicolumn{2}{c}{Intensity} & \\multicolumn{2}{c}{PGA} & \\multicolumn{2}{c}{Leads, $p$} \\\\",
     "\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}\\cmidrule(lr){8-9}",
     "Outcome & Years & Mean & All & Excl. & All & Excl. & Sum & Separate \\\\", "\\midrule"]
for lab, y, d in SATL:
    cs_ = [_s64(y, i, s) for i in ("MMI_SM", "PGA_SM") for s in ("all", "no72")]
    a0 = cs_[0]
    L.append(f"{lab} & {a0.tahun.replace('-', '--')} & {f(a0.mean_y, d)} & " + " & ".join(fs(c.b, c.p_kab, d) for c in cs_)
             + f" & {fp(_s64(y, lead=True).p_theta_kab)} & {fp(_d64(y, 'S0').p_lead)} \\\\")
    L.append(" & & & " + " & ".join(f"[{f(c.se_kab, d)}]" for c in cs_) + " & & \\\\")
n0 = _s64("vnl_lrad")
L += ["\\midrule", f"Villages (all / excl.) & \\multicolumn{{8}}{{l}}{{{fi(n0.n_desa)} / {fi(_s64('vnl_lrad', samp='no72').n_desa)}; "
      f"districts {fi(n0.G_kab)} / {fi(_s64('vnl_lrad', samp='no72').G_kab)}}} \\\\", "\\bottomrule", "\\end{tabular}"]
write("satelit", L)
r = _s64("vnl_lrad"); mac("VSatNtlB", f(r.b, 3)); mac("VSatNtlPD", fpm(r.p_kab)); mac("VSatNtlMean", f(r.mean_y, 2))
r = _s64("vnl_lrad", samp="no72"); mac("VSatNtlNoB", f(r.b, 3)); mac("VSatNtlNoPD", fpm(r.p_kab))
mac("VSatNtlLeadPD", fpm(_d64("vnl_lrad", "S0").p_lead))
_nt = {t: _d64("vnl_lrad", t).b for t in ("S0", "S1", "S2", "S3", "S4", "S5", "L")}
mac("VSatNtlPeak", f(max(_nt.values()), 3)); mac("VSatNtlFive", f(_nt["S5"], 3)); mac("VSatNtlZero", f(_nt["S0"], 3))
assert max(_nt, key=_nt.get) == "S1", "peak lag of night lights moved: rewrite the text"
r = _s64("ob_lcnt"); mac("VSatCntB", f(r.b, 3)); mac("VSatCntPD", fpm(r.p_kab))
mac("VSatCntLeadPD", fpm(_d64("ob_lcnt", "S0").p_lead))
mac("VSatCntMax", f(max(_d64("ob_lcnt", t).b for t in ("S0", "S1", "S2", "S3", "S4")), 3))
r = _s64("ob_hgt"); mac("VSatHgtB", f(r.b, 3)); mac("VSatHgtPD", fpm(r.p_kab)); mac("VSatHgtMean", f(r.mean_y, 2))
mac("VSatHgtLeadSumPD", fpm(_s64("ob_hgt", lead=True).p_theta_kab)); mac("VSatHgtLeadPD", fpm(_d64("ob_hgt", "S0").p_lead))
mac("VSatHgtNoB", f(_s64("ob_hgt", samp="no72").b, 3)); mac("VSatHgtNoPD", fpm(_s64("ob_hgt", samp="no72").p_kab))
mac("VSatImpLeadPD", fpm(_s64("glc_imp", lead=True).p_theta_kab))
r = _s64("gfc_loss"); mac("VSatLossB", f(r.b, 2)); mac("VSatLossPD", fpm(r.p_kab))
mac("VSatNVil", fi(n0.n_desa)); mac("VSatNKab", fi(n0.G_kab))
mac("VSatObVil", fi(_s64("ob_lcnt").n_desa)); mac("VSatObNever", fi(n0.n_desa - _s64("ob_lcnt").n_desa))

# D218 macros for the revised text
mac("VMainVar", f(100 * cell(Q40, sampel="sp2010", populasi="PU040", indeks="MMI_SM", spek=2, kontrol_pend2010=True).pangsa_var_sisa, 0))
r = cell(Q48L, populasi="PU025", indeks="PGA_SM", koef="G_t"); mac("VLeadTfNineGB", f(r.b))
r = cell(pd.read_csv(TAB / "q50/q50_hasil.csv"), populasi="PU025", luaran="konstruksi_share", indeks="MMI_SM", uji="utama")
mac("VSusKonsTfB", f(100 * r.b)); mac("VSusKonsTfMean", f(100 * r.rata, 2)); mac("VSusKonsTfPD", fpm(r.p_kab))
r = cell(Q46, populasi="PU040", luaran="gotong_musibah_ada", indeks="MMI_SM", spek="F2"); mac("VHelpMean", f(r.rata, 1))
mac("VNClustPois", fi(cell(Q44, model="PPML", pu=1, indeks="MMI_SM", klaster="kab").n_klaster))
_w = pd.read_csv(TAB / "q51/q51_ringkas.csv")
mac("VWinShare", f(100 * _w[(_w.populasi == "PU040") & (_w.indeks == "MMI_SM") & (_w.wave.astype(str) == "all")].cov_share_W_in_resid.iloc[0], 0))
mac("VHzNClass", {2: "two", 3: "three", 4: "four", 5: "five"}[int(pd.read_csv(TAB / "q58/q58_kelas.csv").query("populasi == 'PU040'").shape[0])])

# descriptive statistics (Data section)
DS = pd.read_csv(TAB / "q48/q48_deskriptif.csv")
DL = [("y", "Mass fight (0/100)"), ("konflik_vil", "Fight between villages (0/100)"), ("kej_theft", "Theft (0/100)"),
      ("G_MMI_SM", "Stock of intensity above V"), ("G_PGA_SM", "Stock of peak ground acceleration ($g$)"),
      ("N_MMI_SM", "\\quad New shaking since previous census"), ("L_MMI_SM", "\\quad Older stock"), ("pop2010", "Population, 2010 census")]
L = ["\\begin{tabular}{lccccccc}", "\\toprule",
     " & \\multicolumn{5}{c}{" + POPLAB["PU040"] + "} & \\multicolumn{2}{c}{" + POPLAB["PU025"] + "} \\\\",
     "\\cmidrule(lr){2-6}\\cmidrule(lr){7-8}", " & Mean & SD & Min & Max & Share zero & Mean & SD \\\\", "\\midrule"]
for v, lab in DL:
    a_, b_ = cell(DS, populasi="PU040", variabel=v), cell(DS, populasi="PU025", variabel=v)
    dd = 0 if v == "pop2010" else 2
    L.append(f"{lab} & {f(a_.rata, dd)} & {f(a_.sd, dd)} & {f(a_['min'], dd)} & {f(a_['maks'], dd)} & {f(a_.pangsa_nol, 2)} & {f(b_.rata, dd)} & {f(b_.sd, dd)} \\\\")
L += ["\\midrule", "Unit-waves (units) & \\multicolumn{5}{c}{" + fi(cell(DS, populasi="PU040", variabel="y").n) + " (" + fi(cell(DS, populasi="PU040", variabel="pop2010").n)
      + ")} & \\multicolumn{2}{c}{" + fi(cell(DS, populasi="PU025", variabel="y").n) + " (" + fi(cell(DS, populasi="PU025", variabel="pop2010").n) + ")} \\\\",
      "\\bottomrule", "\\end{tabular}"]
write("deskriptif", L)
r = cell(DS, populasi="PU040", variabel="G_MMI_SM"); mac("VGZeroPct", f(100 * r.pangsa_nol, 0)); mac("VGMean", f(r.rata)); mac("VGSd", f(r.sd)); mac("VGMax", f(r["maks"], 1))
r = cell(DS, populasi="PU040", variabel="N_MMI_SM"); mac("VNZeroPct", f(100 * r.pangsa_nol, 0))
r = cell(DS, populasi="PU040", variabel="kej_theft"); mac("VTheftDesc", f(r.rata, 1))
r = cell(DS, populasi="PU040", variabel="pop2010"); mac("VPopMean", fi(r.rata))

# balance (appendix)
BS = pd.read_csv(TAB / "q48/q48_seimbang.csv")
BL = [("F_bazzi", "Ethnic fractionalization, district (2000)"), ("P_bazzi", "Ethnic polarization, district (2000)"),
      ("lnpop2010", "Log population (2010)"), ("konflik03", "Conflict in past year (2003)"), ("kejahatan03", "Theft, robbery or assault (2003)"),
      ("gempa03", "Earthquake reported, past three years (2003)"), ("adat03", "Customary institution (2003)"),
      ("multietnis03", "Multi-ethnic village (2003)"), ("bpd03", "Village council (2003)"), ("kota03", "Urban (2003)"),
      ("tani03", "Agriculture main source of income (2003)"), ("pasar03", "Market building (2003)"), ("pusk03", "Health center (2003)"),
      ("sd03", "Primary schools, asinh (2003)")]
L = ["\\begin{tabular}{lcccccc}", "\\toprule",
     " & \\multicolumn{3}{c}{" + POPLAB["PU040"] + "} & \\multicolumn{3}{c}{" + POPLAB["PU025"] + "} \\\\",
     "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}", "Characteristic & Mean & Coef. & Units & Mean & Coef. & Units \\\\", "\\midrule"]
for z, lab in BL:
    a_, b_ = cell(BS, populasi="PU040", ciri=z), cell(BS, populasi="PU025", ciri=z)
    L.append(f"{lab} & {f(a_.rata)} & {fs(a_.b, a_.p_kab, 3)} [{f(a_.se_kab, 3)}] & {fi(a_.n_satuan)} & {f(b_.rata)} & {fs(b_.b, b_.p_kab, 3)} [{f(b_.se_kab, 3)}] & {fi(b_.n_satuan)} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
write("seimbang", L)
r = cell(BS, populasi="PU040", ciri="F_bazzi"); mac("VBalFB", f(r.b, 3)); mac("VBalFPD", fpm(r.p_kab)); mac("VBalFSd", f(r.b_per_sd_ciri))
r = cell(BS, populasi="PU040", ciri="konflik03"); mac("VBalConfB", f(r.b, 3)); mac("VBalConfPD", fpm(r.p_kab))
r = cell(BS, populasi="PU040", ciri="bpd03"); mac("VBalBpdB", f(r.b, 3)); mac("VBalBpdPP", f(100 * abs(r.b), 1)); mac("VBalBpdPD", fpm(r.p_kab))
r = cell(BS, populasi="PU040", ciri="lnpop2010"); mac("VBalPopB", f(r.b, 3)); mac("VBalPopPD", fpm(r.p_kab))
nb = BS[(BS.populasi == "PU040") & (BS.p_kab < 0.05)]
mac("VBalNSig", str(len(nb))); mac("VBalNAll", str(len(BS[BS.populasi == "PU040"])))

# Central Sulawesi (appendix)
SG = pd.read_csv(TAB / "q48/q48b_gelombang.csv")
SH = pd.read_csv(TAB / "q48/q48b_pangsa.csv")
L = ["\\begin{tabular}{lccccc}", "\\toprule", " & 2011 & 2014 & 2018 & 2021 & 2024 \\\\", "\\midrule",
     "\\multicolumn{6}{l}{\\textit{Panel A. Wave means, " + POPLAB["PU040"] + "}} \\\\"]
for grp, gl in (("Sulawesi Tengah", "Central Sulawesi"), ("lain", "Other provinces")):
    w = SG[(SG.populasi == "PU040") & (SG.kelompok == grp)].set_index("wave")
    L.append(f"{gl}: mass fight (\\%) & " + " & ".join(f(w.loc[wv, 'y'], 1) for wv in [2011, 2014, 2018, 2021, 2024]) + " \\\\")
    L.append(f"{gl}: stock of intensity above V & " + " & ".join(f(w.loc[wv, 'G_MMI']) for wv in [2011, 2014, 2018, 2021, 2024]) + " \\\\")
L += ["\\midrule", " & \\multicolumn{2}{c}{" + POPLAB["PU040"] + "} & \\multicolumn{2}{c}{" + POPLAB["PU025"] + "} & \\\\",
      "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}", "\\multicolumn{6}{l}{\\textit{Panel B. Share of Central Sulawesi}} \\\\",
      " & Intensity & PGA & Intensity & PGA & \\\\"]
for col, lab, dd in (("pangsa_satuan_72", "Units", 3), ("pangsa_var_72", "Residual variation in exposure", 3),
                     ("pangsa_kov_72", "Residual covariance of exposure and outcome", 3), ("b_kontribusi_72", "Contribution to the coefficient", 2),
                     ("b_kontribusi_lain", "Contribution of other provinces", 2), ("b", "Coefficient (Table~\\ref{tab:main})", 2)):
    R = [cell(SH, populasi=p, indeks=k) for p, k in rob_cols]
    L.append(lab + " & " + " & ".join(f(r[col], dd) for r in R) + " & \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
write("sulteng", L)
r = cell(SH, populasi="PU040", indeks="MMI_SM")
mac("VNProv", str(int(pd.read_parquet(V2 / "4. cleandata/q01_satuan_2011.parquet", columns=["unit11_id", "prov"]).set_index("unit11_id").reindex(pd.read_parquet(V2 / "4. cleandata/q30_pop_pu040_v2.parquet", columns=["unit11_id"]).unit11_id.unique()).prov.nunique())))  # provinces in the 0.40 g population
mac("VCstUnitPct", f(100 * r.pangsa_satuan_72, 0)); mac("VCstVarPct", f(100 * r.pangsa_var_72, 0)); mac("VCstCovPct", f(100 * r.pangsa_kov_72, 0))
mac("VCstContribB", f(r.b_kontribusi_72)); mac("VOtherContribB", f(r.b_kontribusi_lain)); mac("VCstUnits", fi(r.n_satuan_72))
w = SG[(SG.populasi == "PU040") & (SG.kelompok == "Sulawesi Tengah")].set_index("wave")
mac("VCstYEleven", f(w.loc[2011, "y"], 1)); mac("VCstYFourteen", f(w.loc[2014, "y"], 1)); mac("VCstYEighteen", f(w.loc[2018, "y"], 1))
mac("VCstYTwentyFour", f(w.loc[2024, "y"], 1)); mac("VCstGEighteen", f(w.loc[2018, "G_MMI"])); mac("VCstGTwentyOne", f(w.loc[2021, "G_MMI"]))

# first steps of candidate mechanisms (appendix), q45
Q45 = pd.read_csv(TAB / "q45/q45_hasil.csv")
Q45 = Q45[(Q45.populasi == "PU040") & (Q45.indeks == "MMI_SM")].set_index("butir")
Q45["geser"] = 100 * (Q45.cb - Q45.c_given_M) / Q45.cb
FL = [("gotong_umum_mayoritas", "Community activities, most residents"), ("gotong_musibah_mayoritas", "Help in misfortune, most residents"),
      ("gotong_musibah_ada", "Help in misfortune, any residents"), ("musy_n", "Village deliberations (number)"), ("internet_4g", "4G mobile signal"),
      ("kam_regu", "Security patrol"), ("kam_pos", "Security post"), ("jalur_evakuasi", "Evacuation route"),
      ("rpjmdes_ada", "Village development plan"), ("jalan_r4_tahun", "All-year road for cars")]
L = ["\\begin{tabular}{lcccccc}", "\\toprule",
     " & & \\multicolumn{2}{c}{Shaking $\\rightarrow$ item} & Item $\\rightarrow$ fight & \\multicolumn{2}{c}{} \\\\",
     "\\cmidrule(lr){3-4}\\cmidrule(lr){5-5}",
     "Item & Waves & Province $\\times$ wave & District $\\times$ wave & (descriptive) & Mean & Shift in $\\beta$ (\\%) \\\\", "\\midrule"]
for it, lab in FL:
    r = Q45.loc[it]
    g_ = r.gelombang.split("-")
    L.append(f"{lab} & {g_[0]}--{g_[-1]} & {fs(r.a_F2, r.p_a_F2_kab)} & {fs(r.a_F4, r.p_a_F4_kab)} & {fs(r.b0, r.p_b0_kab)} & {f(r.rata, 1)} & {f(r.geser, 1)} \\\\")
    L.append(f" & & ({f(r.se_a_F2_kec)}) [{f(r.se_a_F2_kab)}] & ({f(r.se_a_F4_kec)}) [{f(r.se_a_F4_kab)}] & ({f(r.se_b0_kec)}) [{f(r.se_b0_kab)}] & & \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
write("langkah1", L)
for it, nm in (("jalur_evakuasi", "Evac"), ("rpjmdes_ada", "Plan"), ("internet_4g", "Fourg"), ("jalan_r4_tahun", "Road"),
               ("gotong_umum_mayoritas", "GotStep"), ("musy_n", "MusStep")):
    r = Q45.loc[it]
    mac(f"V{nm}B", f(r.a_F2)); mac(f"V{nm}FB", f(r.a_F4)); mac(f"V{nm}FPD", fpm(r.p_a_F4_kab)); mac(f"V{nm}Mean", f(r.rata, 1))
r = Q45.loc["gotong_umum_mayoritas"]; mac("VGotLinkB", f(r.b0)); mac("VGotLinkPD", fpm(r.p_b0_kab))
mac("VShiftMax", f(Q45.geser.max(), 1))

# proportional heterogeneity (appendix), q43
Q43 = pd.read_csv(TAB / "q43/q43_hasil.csv")
Q43 = Q43[(Q43.populasi == "PU040") & (Q43.indeks == "MMI_SM") & (Q43.spek == 2) & (Q43.luaran == "y")].set_index("moderator")
PL = [("F_bazzi", "Ethnic fractionalization, district"), ("P_bazzi", "Ethnic polarization, district"),
      ("multietnis03", "Multi-ethnic village (2003)"), ("bpd03", "Village council (2003)"), ("gempa03", "Earthquake reported (2003)")]
L = ["\\begin{tabular}{lcccccc}", "\\toprule", " & \\multicolumn{2}{c}{Mean of outcome} & \\multicolumn{2}{c}{Coefficient / mean} & \\multicolumn{2}{c}{Difference} \\\\",
     "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}", "Moderator & Low & High & Low & High & High $-$ low & $p$ (subdistrict; district) \\\\", "\\midrule"]
for z, lab in PL:
    r = Q43.loc[z]
    L.append(f"{lab} & {f(r.rata_rendah)} & {f(r.rata_tinggi)} & {f(r.r_rendah)} & {f(r.r_tinggi)} & {fs(r.dr, r.p_dr_kab)} & {f(r.p_dr_kec, 3)}; {f(r.p_dr_kab, 3)} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
write("proporsional", L)
r = Q43.loc["F_bazzi"]
mac("VFracRelLo", f(100 * abs(r.r_rendah), 0)); mac("VFracRelHi", f(100 * abs(r.r_tinggi), 0)); mac("VFracRelPK", fpm(r.p_dr_kec)); mac("VFracRelPD", fpm(r.p_dr_kab))
r = Q43.loc["P_bazzi"]
mac("VPolRelLo", f(100 * abs(r.r_rendah), 0)); mac("VPolRelHi", f(100 * abs(r.r_tinggi), 0)); mac("VPolRelPK", fpm(r.p_dr_kec)); mac("VPolRelPD", fpm(r.p_dr_kab))

# ── D194: Oster (2019) coefficient stability, unit FE in both regressions (q54c, D193c) ─────────────────────────
OS = pd.read_csv(TAB / "q54/q54c_oster.csv")
_g = OS[(OS.idx == "gs10") & (OS.set == "A") & (OS.rmaxrule == "oster")].iloc[0]
assert abs(_g.b_long - cell(MC, populasi="PU040", indeks="MMI_SM", spek=2).b) < 1e-6          # gate: q54c = Table 1
SETLAB = {"A": "(1) Province $\\times$ wave, population", "B": "(2) Row 1 + 2003 village traits", "C": "(3) Row 2 + ethnic diversity"}
L = ["\\begin{tabular}{lcccccccc}", "\\toprule",
     " & & \\multicolumn{2}{c}{Without controls} & \\multicolumn{2}{c}{With controls} & \\multicolumn{2}{c}{$R_{\\max}=1.3\\tilde R^2$} & $R_{\\max}=1$ \\\\",
     "\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}\\cmidrule(lr){7-8}\\cmidrule(lr){9-9}",
     "Controls added & Obs. & $\\beta$ & $R^2$ & $\\beta$ & $R^2$ & $\\delta$ for $\\beta=0$ & $\\beta^{*}$ at $\\delta=1$ & $\\delta$ for $\\beta=0$ \\\\", "\\midrule"]
for x, pan in (("gs10", "Panel A. Intensity above V"), ("gs9", "Panel B. Peak ground acceleration")):
    L.append(f"\\multicolumn{{9}}{{l}}{{\\textit{{{pan}}}}} \\\\")
    for st in ("A", "B", "C"):
        a = OS[(OS.idx == x) & (OS.set == st) & (OS.rmaxrule == "oster")].iloc[0]
        o1 = OS[(OS.idx == x) & (OS.set == st) & (OS.rmaxrule == "one")].iloc[0]
        L.append(f"{SETLAB[st]} & {fi(a.n_obs)} & {f(a.b_short)} & {f(a.r_short, 4)} & {f(a.b_long)} & {f(a.r_long, 4)} & "
                 f"{f(a.delta_b0)} & {f(a.beta_d1)} & {f(o1.delta_b0, 3)} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
write("oster", L)
_o1 = OS[(OS.idx == "gs10") & (OS.set == "A") & (OS.rmaxrule == "one")].iloc[0]
MAC["VOsterDelta"] = f(_g.delta_b0); MAC["VOsterBeta"] = f(_g.beta_d1); MAC["VOsterDeltaOne"] = f(_o1.delta_b0, 2)
MAC["VOsterDeltaMin"] = f(OS[OS.rmaxrule == "oster"].delta_b0.min()); MAC["VOsterDeltaMax"] = f(OS[OS.rmaxrule == "oster"].delta_b0.max())
# D224: Oster details for the appendix (q54c set A index 10; fine delta grid q54d)
MAC["VOsterBShort"] = f(_g.b_short); MAC["VOsterRShort"] = f(_g.r_short, 4); MAC["VOsterRLong"] = f(_g.r_long, 4)
MAC["VOsterRmax"] = f(_g.rmax, 4); MAC["VOsterRmaxRatio"] = f(1 / _g.r_long, 0)
_k = pd.read_csv(TAB / "q54/q54d_kisi.csv").sort_values("delta").reset_index(drop=True)
assert abs(_k.loc[(_k.delta - 1).abs() < 1e-9, "beta"].iloc[0] - _g.beta_d1) < 1e-6
_j = int(_k.beta.diff().abs().idxmax()) - 1                    # last grid point before the discontinuity
MAC["VOsterJumpLo"] = f(_k.delta[_j]); MAC["VOsterJumpHi"] = f(_k.delta[_j + 1]); MAC["VOsterBJump"] = f(_k.beta[_j])
assert (_k.beta[: _j + 1] <= _g.b_long + 1e-9).all()           # before the discontinuity the adjusted coefficient only moves away from zero
# D224: back-of-envelope for units not matched to the 2010 census (Nian 2023 style)
_npop, _nm = cell(Q40, sampel="sp2010", populasi="PU040", indeks="MMI_SM", spek=2, kontrol_pend2010=True).n_satuan, None
MAC["VMatchShare"] = f(100 * _npop / float(MAC["VFortyPopN"].replace(",", "")), 0)
MAC["VMatchB"] = f(_g.b_long * _npop / float(MAC["VFortyPopN"].replace(",", "")))

# ── D195: Susenas household outcomes (q50, D186 stages A and B) ────────────────────────────────────────────────
SU = pd.read_csv(TAB / "q50/q50_hasil.csv")
SU = SU[(SU.populasi == "PU040") & (SU.indeks == "MMI_SM") & (SU.uji == "utama")].set_index("luaran")
SUY = {"lexp": "2012--2025 (9)", "food_share": "2013--2025 (5)", "kerja_share": "2012--2025 (14)", "tani_share": "2012--2025 (14)",
       "konstruksi_share": "2017--2025 (9)", "bs_any": "2014--2025 (7)", "bs_pkh": "2014--2025 (7)", "bs_bpnt": "2018--2025 (5)",
       "bs_pemda": "2018--2020 (3)", "atap_rapuh": "2014--2025 (7)", "lantai_tanah": "2014--2025 (7)", "rumah_milik": "2014--2025 (7)",
       "migran_kab_share": "2012--2025 (14)", "korban_any": "2012--2025 (13)"}
SUP = [("Panel A. Spending and work", [("lexp", "Log monthly per-capita expenditure", 1), ("food_share", "Food share of expenditure", 100),
                                       ("kerja_share", "Share of adults employed", 100), ("tani_share", "Share of workers in agriculture", 100),
                                       ("konstruksi_share", "Share of workers in construction", 100)]),
       ("Panel B. Social assistance", [("bs_any", "Any assistance item", 100), ("bs_pkh", "Family Hope Program (PKH)", 100),
                                       ("bs_bpnt", "Food assistance (BPNT)", 100), ("bs_pemda", "Regional government assistance", 100)]),
       ("Panel C. Housing and migration", [("atap_rapuh", "Roof of bamboo, straw, or leaves", 100), ("lantai_tanah", "Earth floor", 100),
                                           ("rumah_milik", "Dwelling owned", 100), ("migran_kab_share", "Members from another district", 100)]),
       ("Panel D. Crime", [("korban_any", "Any member a victim of crime", 100)])]
assert set(v for _, rows in SUP for v, _, _ in rows) == set(SU.index), "every q50 outcome in the table"
L = ["\\begin{tabular}{lcccccc}", "\\toprule",
     "Outcome & Mean & Coefficient & SE & Unit-years & Units & Years \\\\", "\\midrule"]
for pan, rows in SUP:
    L.append(f"\\multicolumn{{7}}{{l}}{{\\textit{{{pan}}}}} \\\\")
    for v, lab, sc in rows:
        r = SU.loc[v]
        d = 3 if sc == 1 else 2
        L.append(f"{lab} & {f(r.rata * sc, d)} & {fs(r.b * sc, r.p_kab, d)} & ({f(r.se_kec * sc, d)}) [{f(r.se_kab * sc, d)}] & "
                 f"{fi(r.n_obs)} & {fi(r.n_satuan)} & {SUY[v]} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
write("susenas", L)

# ── D205: focused mechanism table for the main text (outcomes tied to the framework's predictions, any sign) ──────
SU2 = pd.read_csv(TAB / "q50/q50_hasil.csv")
SU2 = SU2[(SU2.indeks == "MMI_SM") & (SU2.uji == "utama")]
FA = [("Fight between groups of residents", "konflik_grp"), ("Fight between villages", "konflik_vil"), ("Theft", "kej_theft"),
      ("Community activities, most residents", "gotong_umum_mayoritas"), ("Help in misfortune, any residents", "gotong_musibah_ada"),
      ("Help in misfortune, most residents", "gotong_musibah_mayoritas")]
FB = [("Log per-capita expenditure", "lexp", 1, 3), ("Adults employed (\\%)", "kerja_share", 100, 2),
      ("Household with a crime victim (\\%)", "korban_any", 100, 2)]
L = ["\\begin{tabular}{lccccccc}", "\\toprule",
     " & \\multicolumn{3}{c}{" + POPLAB["PU040"] + "} & \\multicolumn{3}{c}{" + POPLAB["PU025"] + "} & \\\\",
     "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}", "Outcome & Coef. & Mean & $N$ & Coef. & Mean & $N$ & Years \\\\", "\\midrule",
     "\\multicolumn{8}{l}{\\textit{Panel A. Village census (PODES), reported by village officials}} \\\\"]
for lab, o in FA:
    R = [cell(Q46, populasi=p, luaran=o, indeks="MMI_SM", spek="F2") for p in ("PU040", "PU025")]
    L.append(lab + " & " + " & ".join(f"{fs(r.b, r.p_kab)} & {f(r.rata, 2)} & {fi(r.n_obs)}" for r in R)
             + f" & {R[0].gelombang.split('-')[0]}--{R[0].gelombang.split('-')[-1]} \\\\")
    L.append(" & " + " & ".join(f"({f(r.se_kec)}) [{f(r.se_kab)}] & & " for r in R) + " \\\\[2pt]")
L.append("\\multicolumn{8}{l}{\\textit{Panel B. Household survey (Susenas), reported by households}} \\\\")
for lab, o, sc, d in FB:
    R = [cell(SU2, populasi=p, luaran=o) for p in ("PU040", "PU025")]
    L.append(lab + " & " + " & ".join(f"{fs(r.b * sc, r.p_kab, d)} & {f(r.rata * sc, d)} & {fi(r.n_obs)}" for r in R)
             + f" & {SUY[o].split(' ')[0]} \\\\")
    L.append(" & " + " & ".join(f"({f(r.se_kec * sc, d)}) [{f(r.se_kab * sc, d)}] & & " for r in R) + " \\\\[2pt]")
L += ["\\bottomrule", "\\end{tabular}"]
write("mekanisme_fokus", L)
# ── macros ────────────────────────────────────────────────────────────────────────────────────────────────────
# D184: economic magnitudes for the text
_rm = cell(MC, populasi="PU040", indeks="MMI_SM", spek=2)
MAC["VFightUnits"] = fi(abs(_rm.b) / 100 * _rm.n_satuan)            # units no longer reporting a fight per SD, per census
_y11, _y24 = float(MAC["VYWaveOne"]), float(MAC["VYWaveTwentyFour"])
MAC["VYDecline"] = f(_y11 - _y24)                                     # fall in the share reporting a fight, 2011-2024
MAC["VMainOfDecline"] = f(100 * abs(_rm.b) / (_y11 - _y24), 0)        # main estimate as percent of that fall
# D192: leave-one-province-out (q53), reported without naming the influential province in the text
_lo = pd.read_csv(TAB / "q53/q53_buang.csv")
_lo_far = _lo.loc[(_lo.b - _rm.b).abs().idxmax()]
_lo_rest = _lo.drop(index=(_lo.b - _rm.b).abs().idxmax())
MAC["VLooNProv"] = str(len(_lo)); MAC["VLooNRest"] = str(len(_lo_rest))
MAC["VLooRestMin"] = f(_lo_rest.b.min()); MAC["VLooRestMax"] = f(_lo_rest.b.max()); MAC["VLooFarB"] = f(_lo_far.b)
MAC["VLooFarLo"] = f(_lo_far.ci_lo); MAC["VLooFarHi"] = f(_lo_far.ci_hi)
_fr = cell(FIT, populasi="PU040", indeks="MMI_SM", spek=2)              # D191
MAC["VMainRTwo"] = f(_fr.r2, 3); MAC["VMainRTwoW"] = f(_fr.r2_within, 4); MAC["VMainNObs"] = fi(_fr.n_obs); MAC["VMainRmse"] = f(_fr.rmse, 1)

# D180: significance in words for prose (journal convention), from the same p-values as the PD/PK/EqP macros
def _pval(v):
    return 0.0005 if v.startswith("<") else float(v.lstrip("="))


def _sigw(pv):
    for cut, lev in ((0.01, 1), (0.05, 5), (0.10, 10)):
        if pv < cut:
            return f"statistically significant at the {lev} percent level"
    return "not statistically significant at conventional levels"


for k in [k for k in list(MAC) if k.endswith(("PD", "PK", "EqP"))]:
    stem = k[:-3] if k.endswith("EqP") else k[:-2]
    sw = stem + ("EqSW" if k.endswith("EqP") else ("SWK" if k.endswith("PK") else "SW"))
    if re.fullmatch(r"V[A-Za-z]+", sw) and sw not in MAC:
        MAC[sw] = _sigw(_pval(MAC[k]))

# D195: Susenas macros (significance words from district-clustered p, as the SW macros above)
for _v, _nm, _sc in (("lexp", "Lexp", 100), ("kerja_share", "Kerja", 100), ("konstruksi_share", "Kons", 100), ("korban_any", "Korban", 100),
                     ("bs_pkh", "Pkh", 100), ("tani_share", "Tani", 100)):
    _r = SU.loc[_v]
    MAC[f"VSus{_nm}B"] = f(abs(_r.b) * _sc, 2); MAC[f"VSus{_nm}Mean"] = f(_r.rata * _sc, 1 if _v != "konstruksi_share" else 2)
    MAC[f"VSus{_nm}SW"] = _sigw(_r.p_kab); MAC[f"VSus{_nm}Rel"] = f(100 * abs(_r.b) / _r.rata, 0)
MAC["VSusLexpPct"] = f(100 * SU.loc["lexp"].b, 1)
MAC["VSusNUnits"] = fi(SU.n_satuan.max())

out = ["% angka_v8.tex: generated by 1. dofiles/r06_naskah_v8.py (D162); do not edit"]
out += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in MAC.items()]
(TAB / "angka_v8.tex").write_text("\n".join(out) + "\n")
log.info(f"angka_v8.tex: {len(MAC)} macros")
for p_ in sorted(TAB.glob("tab_v8_*.tex")) + [TAB / "angka_v8.tex"]:
    log.info(f"{p_.name} sha256 {K.sha256(p_)}")
log.info("# done (D162)")
