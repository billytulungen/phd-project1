"""80_mech_report_a3.py  (2026-10-06)
Collects every mechanism candidate estimated on the a3 panel, with its parallel-trend tests, into one LaTeX report.
Nothing is re-estimated: all numbers are parsed from the RESULT lines of the logs and from the battery CSV.

Sources (5-6 Oct 2026 runs, cohorts by enumeration month):
  53_poly_a3_mech_cov.log        core PODES mechanisms: TWFE, TWFE + baseline x wave, Callaway-Sant'Anna
  61_poly_a3_mech_cs.log         Callaway-Sant'Anna for the screened extra items and damage validation
  mech_extra_battery_a3.csv      battery of 181 extra PODES items (60): TWFE plain / province x wave / baseline x wave
  55_poly_a3_viirs.log, 64_poly_a3_bm_exposure.log, 57_poly_a3_openbuildings.log, 58_poly_a3_mech_satellite.log
  70_district_reconstruction.log district labour, output and budget outcomes
Output: 5. output/drafts/mech_report_a3/mech_report_a3.tex (+ .pdf, compiled with latexmk -pdf)
"""
import re
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
LOG = ROOT / "2. log"
OUT = ROOT / "5. output" / "drafts" / "mech_report_a3"
PASS = 0.10   # a pre-trend test "passes" when p > PASS
NUM = r"(-?\d+\.\d+)"
NPAT = r"N (\d+)"


def lines(name):
    txt = (LOG / name).read_text(errors="ignore").splitlines()
    return [l for l in txt if l.startswith("  RESULT")]


def f(x, d=3):
    """Number with a true minus sign; blank if missing."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return ""
    s = f"{x:.{d}f}"
    return s.replace("-", "$-$") if s.startswith("-") else s


def b(est, se, d=3):
    return "" if est is None or (isinstance(est, float) and np.isnan(est)) else f"{f(est, d)} ({f(se, d)})"


def p(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return ""
    s = "$<$0.01" if x < 0.005 else f"{x:.2f}"
    return r"\cellcolor{passc}" + s if x > PASS else r"\cellcolor{failc}\textbf{" + s + "}"


def grab(pat, s, n=2):
    m = re.search(pat, s)
    return tuple(float(v) for v in m.groups()) if m else (np.nan,) * n


def ev(s, k):
    return grab(rf"\| e{k} {NUM} \({NUM}\)", s)



# ── what each candidate measures and which channel it stands for ─────────────
# key -> (channel, what the variable proxies). Keys are variable names; NAME2KEY maps display names to keys.
PROXY = {
    "signal_strong": ("Connectivity", "telecom coverage: damage to towers, or ease of coordination and mobilisation"),
    "rd_asph": ("Connectivity / damage", "road quality: physical damage, repair, access to markets and neighbours"),
    "market_perm": ("Markets, income", "local commerce and economic interaction"),
    "ln_shops": ("Markets, income", "retail activity, a rough proxy for local purchasing power"),
    "agri_income": ("Livelihood, opportunity cost", "dependence on farming; a shift away signals livelihood loss"),
    "ihs_tki": ("Livelihood, opportunity cost", "labour migration abroad as a response to lost local income"),
    "ln_transfer": ("Aid, reconstruction resources", "fiscal transfers reaching the village"),
    "mit_equip": ("Disaster preparedness", "rescue equipment held by the village (state and community response)"),
    "mit_evac": ("Disaster preparedness", "evacuation signs and routes (state and community response)"),
    "rd_agri_allyear": ("Physical disruption, contact", "damage to rural roads; fewer chances for contact between villages"),
    "police": ("State presence, social control", "a police post in the village"),
    "siskam_build": ("Community self-policing", "night-watch posts built or maintained"),
    "sec_patrol": ("Community self-policing", "residents organising a security squad"),
    "sec_linmas_add": ("State-community security", "residents adding civil-defence (linmas) members"),
    "ihs_linmas": ("State-community security", "size of the civil-defence force"),
    "crime_theft": ("General disorder (comparison)", "property crime; separates collective violence from disorder in general"),
    "crime_theft_broad": ("General disorder (comparison)", "theft including looting"),
    "crime_robbery": ("General disorder (comparison)", "violent property crime"),
    "crime_assault": ("General disorder (comparison)", "interpersonal violence"),
    "dis_quake_rep": ("Damage validation (first stage)", "village reports an earthquake: checks that exposure is felt"),
    "disab_physical_n": ("Damage validation (first stage)", "physically disabled residents: injuries from the quake"),
    "v_lrad": ("Economic activity, income", "night-time light: total activity, including relief and rebuilding"),
    "v_lit_share": ("Economic activity, income", "share of the area that is lit: extent of activity"),
    "a_lntl": ("Economic activity, income", "night-time light over 2000-24: long-run activity"),
    "a_ndvi_max": ("Agricultural output, income", "peak vegetation: crop and land damage"),
    "a_ndvi_agri": ("Agricultural output, income", "peak vegetation in farming villages"),
    "a_lpop": ("Displacement", "modelled population: out-migration or deaths"),
    "ob_lb": ("Damage, reconstruction", "number of buildings: destruction and rebuilding"),
    "ob_presence": ("Damage, reconstruction", "built-up presence: extent of the building stock"),
    "ob_height": ("Damage, reconstruction", "building height: type and quality of rebuilding"),
    "bm_lrad": ("Economic activity, relief", "monthly night-time light: short-run relief and recovery"),
    "s_sh_urban": ("Settlement growth", "share of urban settlement: urbanisation after the shock"),
    "s_sh_settled": ("Settlement growth", "share of any settlement cluster"),
    "s_smod_mean": ("Settlement growth", "average degree of urbanisation"),
    "ln_emp_con": ("Reconstruction labour demand", "construction employment in the district"),
    "con_share": ("Reconstruction labour demand", "construction share of employment"),
    "unemp_rate": ("Opportunity cost (labour market)", "district unemployment"),
    "under_rate": ("Opportunity cost (labour market)", "district underemployment"),
    "ln_grdp_con_old": ("Reconstruction output", "construction value added, 2000 base"),
    "ln_grdp_con": ("Reconstruction output", "construction value added, 2010 base"),
    "ln_grdp_old": ("Income, output", "district GDP, 2000 base"),
    "ln_grdp": ("Income, output", "district GDP, 2010 base"),
    "ln_sikd_cap": ("Fiscal response", "district capital spending"),
    "ln_sikd_hous": ("Fiscal response", "district housing and settlement spending"),
    "ln_sikd_publ": ("Fiscal response, state presence", "district public-order spending"),
    "ln_sikd_grant": ("Aid, transfers", "grant revenue of the district"),
    "ln_djpk_btt": ("Emergency spending", "unforeseen (disaster) expenditure"),
    "ln_djpk_bansos": ("Aid, transfers", "social assistance paid by the district"),
    "ln_djpk_hibah_out": ("Aid, transfers", "grants paid by the district"),
    "ln_djpk_rev_grant": ("Aid, transfers", "grant revenue of the district"),
    "ln_djpk_dana_darurat": ("Emergency spending", "emergency funds"),
    "ln_djpk_exp_cap": ("Fiscal response", "district capital spending"),
}
NAME2KEY = {}

# pass/fail overview: OV[(group, name)] = list of (test label, p)
OV = {}


def ov(group, name, test, pv, key=None):
    if key:
        NAME2KEY[name] = key
    if pv is None or (isinstance(pv, float) and np.isnan(pv)):
        return
    OV.setdefault((group, name), []).append((test, float(pv)))


# ── 1. core PODES mechanisms (53) ────────────────────────────────────────────
CORE = {
    "signal_strong": ("Strong mobile-phone signal", "2005--24", "connectivity"),
    "rd_asph": ("Main road asphalted", "2005--24", "connectivity"),
    "market_perm": ("Permanent or semi-permanent market", "2005--24", "markets"),
    "ln_shops": ("Shops and stalls, ln(1+n)", "2005--24", "markets"),
    "agri_income": ("Agriculture is the main income source", "2005--24", "livelihood"),
    "ihs_tki": ("Migrant workers abroad, asinh", "2005--24", "livelihood"),
    "ln_transfer": ("Transfers from government, ln(1+Rp m)", "2008--14", "aid"),
    "mit_equip": ("Disaster safety equipment", "2008--24", "preparedness"),
    "police": ("Police post in the village", "2005--24", "state presence"),
    "siskam_build": ("Security post built or maintained", "2005--24", "self-policing"),
    "sec_patrol": ("Residents formed a security squad", "2005--24", "self-policing"),
    "sec_linmas_add": ("Residents added linmas members", "2005--24", "self-policing"),
    "ihs_linmas": ("Linmas members, asinh", "2005--24", "self-policing"),
}
CRIME = {
    "crime_theft": ("Theft", "2005--24", "crime"),
    "crime_theft_broad": ("Theft or looting", "2005--24", "crime"),
    "crime_robbery": ("Robbery", "2005--24", "crime"),
    "crime_assault": ("Assault", "2005--24", "crime"),
}
L53 = lines("53_poly_a3_mech_cov.log")
rows = {}
for l in L53:
    m = re.match(r"  RESULT MECH (\S+) (TWFE \+ baseline x wave|TWFE|CS)", l)
    if not m:
        continue
    y, spec = m.groups()
    r = rows.setdefault(y, {})
    if spec == "TWFE":
        r["mu"] = grab(rf"mean +{NUM}", l, 1)[0]
        r["t0"], r["t1"] = ev(l, 0), ev(l, 1)
        r["tp"] = grab(rf"lead p +{NUM}", l, 1)[0]
        r["tN"] = grab(r"\| N (\d+)", l.replace(",", ""), 1)[0]
    elif spec.startswith("TWFE +"):
        r["b0"], r["b1"] = ev(l, 0), ev(l, 1)
        r["bp"] = grab(rf"lead p +{NUM}", l, 1)[0]
    else:
        r["c0"], r["c1"] = ev(l, 0), ev(l, 1)
        r["cp"] = grab(rf"chi2\(\d+\) = +{NUM} p = {NUM}", l)[1]
        r["cdf"] = grab(r"chi2\((\d+)\)", l, 1)[0]


def verdict(r):
    out = []
    for k, lab in (("tp", "T"), ("bp", "B"), ("cp", "C")):
        v = r.get(k, np.nan)
        if not np.isnan(v) and v > PASS:
            out.append(lab)
    return r"\cellcolor{passc}" + ", ".join(out) if out else r"\cellcolor{failc}none"


def core_table(spec, caption, label):
    body = []
    grp = "Other crime" if label == "tab:crime" else "PODES core"
    for y, (lab, waves, ch) in spec.items():
        r = rows[y]
        nan2 = (np.nan, np.nan)
        ov(grp, lab, "TWFE leads", r.get("tp", np.nan), key=y)
        ov(grp, lab, "TWFE + baseline leads", r.get("bp", np.nan))
        ov(grp, lab, "CS cells", r.get("cp", np.nan))
        body.append(" & ".join([
            lab, waves, f(r["mu"]),
            b(*r["t0"]), b(*r["t1"]), p(r["tp"]),
            b(*r.get("b0", nan2)), b(*r.get("b1", nan2)), p(r.get("bp", np.nan)),
            b(*r.get("c0", nan2)), b(*r.get("c1", nan2)), p(r.get("cp", np.nan)),
            verdict(r)]) + r" \\")
    return rf"""
\begin{{table}}[p]
\centering\scriptsize
\caption{{{caption}}}\label{{{label}}}
\setlength{{\tabcolsep}}{{3pt}}
\begin{{tabular}}{{@{{}}llr ccr ccr ccr l@{{}}}}
\toprule
 & & & \multicolumn{{3}}{{c}}{{TWFE event study}} & \multicolumn{{3}}{{c}}{{TWFE + baseline $\times$ wave}} & \multicolumn{{3}}{{c}}{{Callaway--Sant'Anna}} & \\
\cmidrule(lr){{4-6}}\cmidrule(lr){{7-9}}\cmidrule(lr){{10-12}}
Outcome & Waves & Mean & $e_0$ & $e_1$ & Leads $p$ & $e_0$ & $e_1$ & Leads $p$ & $e_0$ & $e_1$ & Pre $p$ & Passes \\
\midrule
{chr(10).join(body)}
\bottomrule
\end{{tabular}}
\begin{{minipage}}{{\linewidth}}\vspace{{4pt}}\scriptsize
\emph{{Notes:}} Source \texttt{{53\_poly\_a3\_mech\_cov.log}}. Mean: exposed units in the wave before first exposure.
$e_0$, $e_1$: effect in the first and second census wave after first strong shaking (standard error in parentheses,
clustered by district). Leads $p$: joint test of the event-time leads ($e_{{-6}}$ to $e_{{-2}}$; with baseline
$\times$ wave the baseline wave is dropped and the test covers $e_{{-5}}$ to $e_{{-2}}$). Pre $p$: \texttt{{csdid\_estat
pretrend}}, all pre-period ATT$(g,t)$ cells jointly. Green: parallel trends not rejected ($p > {PASS:.2f}$); red and bold: rejected.
Passes: specifications whose pre-trend test has $p > {PASS:.2f}$ (T = TWFE, B = baseline $\times$ wave, C = CS).
\end{{minipage}}
\end{{table}}
"""


# ── 2. screened extra items with CS (61) and their battery rows ──────────────
BAT = pd.read_csv(ROOT / "5. output" / "tables" / "mech_extra_battery_a3.csv")
CS61 = {}
for l in lines("61_poly_a3_mech_cs.log"):
    m = re.match(r"  RESULT (\S+) CS \(first wave (\d+), exposed units (\d+), pre mean +" + NUM + r"\)", l)
    if not m:
        continue
    y = m.group(1)
    CS61[y] = dict(w0=int(m.group(2)), nexp=int(m.group(3)), mu=float(m.group(4)),
                   post=grab(rf"post avg {NUM} \({NUM}\)", l), e0=ev(l, 0), e1=ev(l, 1),
                   pp=grab(rf"pre-trend p {NUM}", l, 1)[0])
LAB61 = {"mit_equip": "Disaster safety equipment", "mit_evac": "Evacuation signs or routes",
         "rd_agri_allyear": "All-year road to farming area", "disab_physical_n": "Physically disabled residents (n)",
         "dis_quake_rep": "Village reports an earthquake"}
WAVE = {2: "2005", 3: "2008", 4: "2011", 5: "2014", 6: "2018", 7: "2021", 8: "2024"}


def bat(y, spec):
    r = BAT[(BAT.y == y) & (BAT.spec == spec)]
    return (np.nan,) * 3 if r.empty else (r.e0.iloc[0], r.se0.iloc[0], r.lp.iloc[0])


body61 = []
for y, r in CS61.items():
    pl, pv, bs = bat(y, "plain"), bat(y, "prov"), bat(y, "base")
    if y == "mit_equip":   # battery does not carry the core item; take it from 53
        pl = (*rows[y]["t0"], rows[y]["tp"])
        bs = (*rows[y]["b0"], rows[y]["bp"])
    grp = "Damage validation" if y in ("disab_physical_n", "dis_quake_rep") else "Screened PODES"
    for t_, v_ in (("TWFE leads", pl[2]), ("TWFE prov. leads", pv[2]), ("TWFE + baseline leads", bs[2]), ("CS cells", r["pp"])):
        ov(grp, LAB61.get(y, y), t_, v_, key=y)
    body61.append(" & ".join([
        LAB61.get(y, y), WAVE[r["w0"]] + "--24", f"{r['nexp']:,}", f(r["mu"]),
        b(*pl[:2]), p(pl[2]), b(*pv[:2]), p(pv[2]), b(*bs[:2]), p(bs[2]),
        b(*r["e0"]), b(*r["post"]), p(r["pp"])]) + r" \\")
T61 = rf"""
\begin{{table}}[p]
\centering\scriptsize
\caption{{Screened PODES items and damage validation: TWFE screens and Callaway--Sant'Anna}}\label{{tab:cs61}}
\setlength{{\tabcolsep}}{{3pt}}
\begin{{tabular}}{{@{{}}llrr cr cr cr ccr@{{}}}}
\toprule
 & & & & \multicolumn{{2}}{{c}}{{TWFE, island $\times$ wave}} & \multicolumn{{2}}{{c}}{{TWFE, province $\times$ wave}} & \multicolumn{{2}}{{c}}{{TWFE + baseline $\times$ wave}} & \multicolumn{{3}}{{c}}{{Callaway--Sant'Anna}} \\
\cmidrule(lr){{5-6}}\cmidrule(lr){{7-8}}\cmidrule(lr){{9-10}}\cmidrule(lr){{11-13}}
Outcome & Waves & Exposed & Mean & $e_0$ & Leads $p$ & $e_0$ & Leads $p$ & $e_0$ & Leads $p$ & $e_0$ & Post avg. & Pre $p$ \\
\midrule
{chr(10).join(body61)}
\bottomrule
\end{{tabular}}
\begin{{minipage}}{{\linewidth}}\vspace{{4pt}}\scriptsize
\emph{{Notes:}} Sources \texttt{{61\_poly\_a3\_mech\_cs.log}} (CS) and \texttt{{mech\_extra\_battery\_a3.csv}} (TWFE
screens of \texttt{{60\_poly\_a3\_mech\_extra.do}}); for disaster safety equipment the TWFE columns come from
\texttt{{53}} and no province $\times$ wave run exists. Each item is estimated on cohorts first exposed after the
item's first observed wave. The last two rows are validation outcomes (damage), not mechanisms. Green: parallel trends not rejected ($p > {PASS:.2f}$); red and bold: rejected.
\end{{minipage}}
\end{{table}}
"""

# ── 3. satellite measures ───────────────────────────────────────────────────
sat = []


CUR = [""]


def satrow(meas, data, spec, e0, e1, pp, pl=np.nan, test=None):
    if meas:
        CUR[0] = meas
    sat.append(" & ".join([meas, data, spec, b(*e0), b(*e1), p(pp), p(pl)]) + r" \\")
    ov("Satellite", CUR[0], test or spec.replace("$\\times$", "x"), pp)
    if not np.isnan(pl):
        ov("Satellite", CUR[0], "CS leads", pl)


C72 = {}
for _lg in ("72_poly_a3_sat_cs.log", "72b_poly_a3_smod.log"):
    if not (LOG / _lg).exists():
        continue
    for l in lines(_lg):
        m = re.match(r"  RESULT CS (\S) (\S+): ", l)
        if m:
            C72[(m.group(1), m.group(2))] = dict(
                e0=grab(rf"e0 = +{NUM} \( *{NUM}\)", l), e1=grab(rf"e1 = +{NUM} \( *{NUM}\)", l),
                pc=grab(rf"pre-trend cells chi2\(\d+\) p = +{NUM}", l, 1)[0],
                pl=grab(rf"leads joint \(\d+\) p = +{NUM}", l, 1)[0])
        m = re.match(r"  RESULT TWFE D (\S+): ", l)
        if m:
            C72[("TD", m.group(1))] = dict(e0=grab(rf"e0 +{NUM} \( *{NUM}\)", l), e1=grab(rf"e1 +{NUM} \( *{NUM}\)", l),
                                          pl=grab(rf"leads p +{NUM}", l, 1)[0], mu=grab(rf"mean +{NUM}", l, 1)[0])


D73 = {}
if (LOG / "73_poly_a3_ntl_dcdh.log").exists():
    for l in lines("73_poly_a3_ntl_dcdh.log"):
        m = re.match(r"  RESULT dCdH (\S) (\S+): ", l)
        if m:
            D73[(m.group(1), m.group(2))] = dict(
                e2=grab(rf"Effect_2 +{NUM} \( *{NUM}\)", l), e3=grab(rf"Effect_3 +{NUM} \( *{NUM}\)", l),
                pj=grab(rf"joint placebo p +{NUM}", l, 1)[0])


def dcrow(part):
    for spec, lab in (("default", "dCdH"), ("trends_lin", "dCdH, unit trends")):
        r = D73.get((part, spec))
        if r:   # Effect_2 = first full year after the quake (Effect_1 = quake year)
            satrow("", "", lab, r["e2"], r["e3"], r["pj"], test=lab)


def csrow(part, y):
    r = C72.get((part, y))
    if r:   # annual parts: Tp1 = first full year after the quake (= e0 of the other rows)
        satrow("", "", "Callaway--Sant'Anna", r["e1"], (np.nan, np.nan), r["pc"], r["pl"], test="CS cells")


L55 = lines("55_poly_a3_viirs.log")
for var, lab in (("lrad", "ln(1 + radiance)"), ("lit_share", "Lit share of area")):
    for tag, spec in ((f"{var} TWFE provyear", "TWFE, province $\\times$ year"),
                      (f"{var} TREND-BREAK TWFE", "TWFE, unit trends"),
                      (f"{var} BJS e0", "BJS imputation"),
                      (f"{var} TREND-BREAK BJS", "BJS, unit trends")):
        l = next(x for x in L55 if f"RESULT {tag}" in x)
        e0 = grab(rf"e0 = +{NUM} \( *{NUM}\)", l)
        e1 = grab(rf"e1 = +{NUM} \( *{NUM}\)", l)
        pp = grab(rf"(?:leads F p|pre-trend F p) = {NUM}", l, 1)[0]
        satrow(lab if "TWFE provyear" in tag else "", "VIIRS annual, 2013--25" if "TWFE provyear" in tag else "",
               spec, e0, e1, pp)
    csrow("A", var)
    if var == "lrad":
        dcrow("A")
    sat.append(r"\addlinespace[1pt]")
L58 = lines("58_poly_a3_mech_satellite.log")
for var, lab, data in (("lntl", "ln(1 + night lights)", "NPP-VIIRS-like, 2000--24"),
                       ("ndvi_max", "Maximum NDVI", "MODIS MOD13Q1, 2000--25"),
                       ("ndvi_agri", "Maximum NDVI, agricultural units", ""),
                       ("lpop", "ln(1 + population)", "WorldPop, 2000--20")):
    for est, spec in (("TWFE provyear", "TWFE, province $\\times$ year"), ("BJS provyear", "BJS imputation")):
        l = next(x for x in L58 if f"[full] {var} {est}:" in x)
        e0 = grab(rf"e0 +{NUM} \({NUM}\)", l)
        e1 = grab(rf"e1 +{NUM} \({NUM}\)", l)
        pp = grab(rf"(?:leads F p|pre-trend F p) {NUM}", l, 1)[0]
        satrow(lab if est.startswith("TWFE") else "", data if est.startswith("TWFE") else "", spec, e0, e1, pp)
    csrow("C", var)
    if var == "lntl":
        dcrow("C")
    sat.append(r"\addlinespace[1pt]")
    if var == "ndvi_max" and ("C", "ndvi_mean") in C72:
        satrow("Mean NDVI", "MODIS MOD13Q1, 2000--25", "Callaway--Sant'Anna", C72[("C", "ndvi_mean")]["e1"], (np.nan, np.nan),
               C72[("C", "ndvi_mean")]["pc"], C72[("C", "ndvi_mean")]["pl"], test="CS cells")
        sat.append(r"\addlinespace[1pt]")
L57 = lines("57_poly_a3_openbuildings.log")
for var, lab in (("lb", "ln(1 + building count)"), ("presence", "Building presence"), ("height", "Mean building height")):
    for est, spec in (("TWFE box x year", "TWFE, box $\\times$ year"), ("BJS box x year", "BJS imputation")):
        l = next(x for x in L57 if f"RESULT {var} {est}:" in x)
        e0 = grab(rf"e0 +{NUM} \( *{NUM}\)", l)
        e1 = grab(rf"e1 +{NUM} \( *{NUM}\)", l)
        pp = grab(rf"(?:leads F p|pre-trend F p) {NUM}", l, 1)[0]
        satrow(lab if est.startswith("TWFE") else "", "Open Buildings, 2016--23" if (est.startswith("TWFE") and var == "lb") else "",
               spec, e0, e1, pp)
    csrow("B", var)
    sat.append(r"\addlinespace[1pt]")
L64 = lines("64_poly_a3_bm_exposure.log")
w = next(x for x in L64 if "RESULT windows" in x)
q = next(x for x in L64 if "quarterly leads joint p" in x)
tb = next(x for x in L64 if "RESULT trend break" in x)
satrow("ln(1 + radiance), months 0--2 / 3--11", "Black Marble monthly, 2014--23", "TWFE, province $\\times$ month",
       grab(rf"0-2 +{NUM} \({NUM}\)", w), grab(rf"3-11 +{NUM} \({NUM}\)", w), grab(rf"joint p = {NUM}", q, 1)[0])
satrow("", "", "TWFE, unit trends", grab(rf"0-2 +{NUM} \({NUM}\)", tb), grab(rf"3-11 +{NUM} \({NUM}\)", tb), np.nan)
for y, lab in (("sh_urban", "Urban share of unit (SMOD $\\ge$ 21)"), ("sh_settled", "Settled share (SMOD $\\ge$ 13)"),
               ("smod_mean", "Mean SMOD class")):
    if ("TD", y) not in C72:
        continue
    sat.append(r"\addlinespace[1pt]")
    t = C72[("TD", y)]
    satrow(lab, "GHS-SMOD, 1990--2020" if y == "sh_urban" else "", "TWFE, island $\\times$ epoch", t["e0"], t["e1"], t["pl"])
    c = C72.get(("D", y))
    if c:
        satrow("", "", "Callaway--Sant'Anna", c["e0"], c["e1"], c["pc"], c["pl"], test="CS cells")
TSAT = rf"""
\begin{{table}}[p]
\centering\scriptsize
\caption{{Satellite measures of activity, damage and reconstruction}}\label{{tab:sat}}
\renewcommand{{\arraystretch}}{{0.88}}
\begin{{tabular}}{{@{{}}lllccrr@{{}}}}
\toprule
Outcome & Data & Estimator & $e_0$ & $e_1$ & Pre-trend $p$ & CS leads $p$ \\
\midrule
{chr(10).join(sat)}
\bottomrule
\end{{tabular}}
\begin{{minipage}}{{\linewidth}}\vspace{{4pt}}\scriptsize
\emph{{Notes:}} Sources \texttt{{55}}, \texttt{{58}} (timing ``full''), \texttt{{57}}, \texttt{{64}} and
\texttt{{72}} logs. TWFE and BJS rows on annual data: the quake year is dropped and $e_0$ is the first full calendar
year after the quake. Callaway--Sant'Anna rows (\texttt{{72\_poly\_a3\_sat\_cs.do}}; \texttt{{csdid}}, not-yet-treated
controls, \texttt{{long2}}): the quake year is kept as the first treated period so that the base period is the last
full year before the quake, and the $e_0$ column reports the effect in the first full year after the quake.
Pre-trend $p$ for CS is \texttt{{csdid\_estat pretrend}} (all pre-period cells); CS leads $p$ is the joint test of the
event-study leads. The 2000--25 CS rows use all treated units and a 20\% random sample of never-exposed units.
GHS-SMOD rows: epochs 1990, 2000, 2010, 2020; cohort = first epoch after the quake; $e_0$ and $e_1$ are the first
and second epoch after the quake. Black Marble rows: the two columns are the windows 0--2 and 3--11 months after the
quake, relative to months $-12$ to $-1$; pre-trend $p$ is the joint test of the quarterly leads. Unit-trend rows
remove a linear trend per unit. dCdH rows (\texttt{{73\_poly\_a3\_ntl\_dcdh.do}}; \texttt{{did\_multiplegt\_dyn}},
absorbing first exposure, quake year treated): $e_0$ and $e_1$ are Effect\_2 and Effect\_3, the first and second
full year after the quake; pre-trend $p$ is the joint test of five placebos. The CS run on the 2000--25 panel was
stopped after two hours without a result, so that panel has BJS and dCdH only. Standard errors clustered by
district. Green: parallel trends not rejected ($p > {PASS:.2f}$); red and bold: rejected.
\end{{minipage}}
\end{{table}}
"""

# ── 4. district outcomes (70) ───────────────────────────────────────────────
DLAB = {"ln_emp_con": "ln construction employment", "con_share": "Construction share of employment",
        "unemp_rate": "Unemployment rate", "under_rate": "Underemployment rate",
        "ln_grdp_con_old": "ln construction GRDP, 2000 base", "ln_grdp_con": "ln construction GRDP, 2010 base",
        "ln_grdp_old": "ln GRDP, 2000 base", "ln_grdp": "ln GRDP, 2010 base",
        "ln_sikd_cap": "ln capital expenditure (SIKD)", "ln_sikd_hous": "ln housing expenditure (SIKD)",
        "ln_sikd_publ": "ln public-order expenditure (SIKD)", "ln_sikd_grant": "ln(1 + grant revenue) (SIKD)",
        "ln_djpk_btt": "ln(1 + unforeseen expenditure) (DJPK)", "ln_djpk_bansos": "ln(1 + social assistance) (DJPK)",
        "ln_djpk_hibah_out": "ln(1 + grants paid) (DJPK)", "ln_djpk_rev_grant": "ln(1 + grant revenue) (DJPK)",
        "ln_djpk_dana_darurat": "ln(1 + emergency funds) (DJPK)", "ln_djpk_exp_cap": "ln capital expenditure (DJPK)"}
dist = []
for l in lines("70_district_reconstruction.log"):
    m = re.match(r"  RESULT sh_any (\S+) \(mean +" + NUM + r"\)", l)
    if not m:
        continue
    y = m.group(1)
    ov("District", DLAB.get(y, y), "Leads", grab(rf"leads p {NUM}", l, 1)[0], key=y)
    dist.append(" & ".join([DLAB.get(y, y.replace("_", r"\_")), f(float(m.group(2))),
                            b(*grab(rf"\| t +{NUM} \( *{NUM}\)", l)), b(*grab(rf"t-1 +{NUM} \( *{NUM}\)", l)),
                            b(*grab(rf"t-2 +{NUM} \( *{NUM}\)", l)), p(grab(rf"leads p {NUM}", l, 1)[0]),
                            "{:,}".format(int(grab(NPAT, l, 1)[0]))]) + r" \\")
TDIST = rf"""
\begin{{table}}[p]
\centering\scriptsize
\caption{{District labour market, output and budget (district-year, 2005 districts)}}\label{{tab:dist}}
\begin{{tabular}}{{@{{}}lrcccrr@{{}}}}
\toprule
Outcome & Mean & Year $t$ & $t+1$ & $t+2$ & Leads $p$ & $N$ \\
\midrule
{chr(10).join(dist)}
\bottomrule
\end{{tabular}}
\begin{{minipage}}{{\linewidth}}\vspace{{4pt}}\scriptsize
\emph{{Notes:}} Source \texttt{{70\_district\_reconstruction.log}}. Treatment: population share of the district in
units shaken at MMI $\ge$ VI in the year (coefficients read as the whole district being shaken). Columns $t$, $t+1$,
$t+2$ are the contemporaneous effect and the first and second lag (in the log: $t$, $t-1$, $t-2$ of the treatment);
leads $p$ tests the two leads jointly. District FE and island $\times$ year FE; standard errors clustered by
district. Green: parallel trends not rejected ($p > {PASS:.2f}$); red and bold: rejected.
\end{{minipage}}
\end{{table}}
"""

# ── 5. battery summary and appendix ─────────────────────────────────────────
W = BAT.pivot_table(index="y", columns="spec", values=["e0", "se0", "lp"], aggfunc="first")
W.columns = [f"{a}_{c}" for a, c in W.columns]
meta = BAT.drop_duplicates("y").set_index("y")[["channel", "waves", "wording", "nexp", "mu", "q0", "w0"]]
A = meta.join(W)
A["pass_plain"] = A["lp_plain"] > PASS
A["pass_all"] = A["pass_plain"] & (A["lp_prov"] > PASS) & ((A["lp_base"] > PASS) | A["lp_base"].isna())
# the effect must also hold: same sign as island x wave and |t| >= 1.645 in the province and baseline specifications
for sp in ("prov", "base"):
    t = A[f"e0_{sp}"] / A[f"se0_{sp}"]
    A["pass_all"] &= (np.sign(A[f"e0_{sp}"]) == np.sign(A["e0_plain"])) & (t.abs() >= 1.645)
A["sig"] = A.q0 < PASS
summ = A.groupby("channel").agg(n=("q0", "size"), pass_plain=("pass_plain", "sum"), sig=("sig", "sum"),
                                both=("pass_all", lambda s: int((s & A.loc[s.index, "sig"]).sum())))
summ = summ.sort_values("n", ascending=False)
srows = [" & ".join([c.replace("_", " ").replace("&", r"\&"), str(int(r.n)), str(int(r.pass_plain)), str(int(r.sig)),
                     str(int(r.both))]) + r" \\" for c, r in summ.iterrows()]
tot = summ.sum()
srows.append(r"\midrule " + " & ".join(["All", str(int(tot.n)), str(int(tot.pass_plain)), str(int(tot.sig)),
                                        str(int(tot.both))]) + r" \\")
survivors = A[A.pass_all & A.sig].sort_values("q0")
def esc(t):
    return str(t).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")


surv_txt = "; ".join(r"\texttt{" + esc(y) + "} (" + esc(r.wording) + ")" for y, r in survivors.iterrows()) or "none"
TSUM = rf"""
\begin{{table}}[p]
\centering\scriptsize
\caption{{Battery of additional PODES items: screening summary by channel}}\label{{tab:batsum}}
\begin{{tabular}}{{@{{}}lrrrr@{{}}}}
\toprule
Channel & Candidates & Leads $p > {PASS:.2f}$ & BH $q < {PASS:.2f}$ & Survives all TWFE specs \\
\midrule
{chr(10).join(srows)}
\bottomrule
\end{{tabular}}
\begin{{minipage}}{{0.8\linewidth}}\vspace{{4pt}}\scriptsize
\emph{{Notes:}} Source \texttt{{mech\_extra\_battery\_a3.csv}} (\texttt{{60\_poly\_a3\_mech\_extra.do}}, run of
5 October). Leads $p$: island $\times$ wave TWFE. BH $q$: Benjamini--Hochberg adjusted $p$ of $e_0$ across the 181
candidates. Last column: $q < {PASS:.2f}$; the lead test passes in the island $\times$ wave and province $\times$
wave specifications and, where it can be computed, in the baseline $\times$ wave specification; and $e_0$ keeps its
sign with $|t| \ge 1.645$ in the province $\times$ wave and baseline $\times$ wave specifications. This rule is
stricter on effect stability and looser on BJS than the screen recorded in \texttt{{00\_BACA\_DULU.md}}, which also
required the BJS pre-trend test. Items in the last column: {surv_txt}.
\end{{minipage}}
\end{{table}}
"""
app = []
for ch, g in A.sort_values(["channel", "q0"]).groupby("channel", sort=True):
    app.append(r"\multicolumn{10}{@{}l}{\textit{" + ch.replace("_", " ").replace("&", r"\&") + r"}} \\")
    for y, r in g.iterrows():
        wtxt = str(r.wording).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")
        app.append(" & ".join([
            r"\texttt{" + y.replace("_", r"\_") + "}", r"\parbox[t]{5.2cm}{\raggedright " + wtxt + "}",
            WAVE.get(int(r.w0), ""), f"{int(r.nexp):,}", f(r.mu),
            b(r["e0_plain"], r["se0_plain"]), p(r["lp_plain"]),
            p(r["lp_prov"]), p(r["lp_base"]), ("$<$0.01" if r.q0 < 0.005 else f(r.q0, 2))]) + r" \\")
TAPP = rf"""
\begingroup\scriptsize\setlength{{\tabcolsep}}{{3pt}}
\begin{{longtable}}{{@{{}}llrrrcrrrr@{{}}}}
\caption{{All additional PODES items in the battery}}\label{{tab:app}}\\
\toprule
Item & Wording & From & Exposed & Mean & $e_0$, island $\times$ wave & Leads $p$ & Leads $p$ prov. & Leads $p$ base & BH $q$ \\
\midrule\endfirsthead
\toprule
Item & Wording & From & Exposed & Mean & $e_0$, island $\times$ wave & Leads $p$ & Leads $p$ prov. & Leads $p$ base & BH $q$ \\
\midrule\endhead
\bottomrule\endfoot
{chr(10).join(app)}
\end{{longtable}}
\endgroup
"""

T1 = core_table(CORE, "Core PODES mechanism candidates", "tab:core")
T2 = core_table(CRIME, "Other crime outcomes", "tab:crime")

NAME2KEY.update({"ln(1 + radiance)": "v_lrad", "Lit share of area": "v_lit_share", "ln(1 + night lights)": "a_lntl",
                 "Maximum NDVI": "a_ndvi_max", "Maximum NDVI, agricultural units": "a_ndvi_agri",
                 "ln(1 + population)": "a_lpop", "ln(1 + building count)": "ob_lb", "Building presence": "ob_presence",
                 "Mean building height": "ob_height", "ln(1 + radiance), months 0--2 / 3--11": "bm_lrad",
                 "Urban share of unit (SMOD $\\ge$ 21)": "s_sh_urban", "Settled share (SMOD $\\ge$ 13)": "s_sh_settled",
                 "Mean SMOD class": "s_smod_mean", "Mean NDVI": "a_ndvi_max"})


def proxy_txt(name):
    k = NAME2KEY.get(name)
    if k not in PROXY:
        return ""
    ch, what = PROXY[k]
    return r"\textit{" + ch + r"}: " + what


# ── 5b. pass/fail overview ───────────────────────────────────────────────────
GORDER = ["PODES core", "Screened PODES", "Satellite", "District", "Other crime", "Damage validation"]
ovrows, counts = [], {}
for g in GORDER:
    items = [(k[1], v) for k, v in OV.items() if k[0] == g]
    if not items:
        continue
    ovrows.append(r"\multicolumn{5}{@{}l}{\textbf{" + g + r"}} \\")
    for name, tests in items:
        npass = sum(pv > PASS for _, pv in tests)
        if npass == len(tests):
            v, col = "passes all", "passc"
        elif npass == 0:
            v, col = "fails all", "failc"
        else:
            v, col = "mixed", "mixc"
        counts[(g, v)] = counts.get((g, v), 0) + 1
        ok = ", ".join(t for t, pv in tests if pv > PASS) or "--"
        bad = ", ".join(t for t, pv in tests if pv <= PASS) or "--"
        ovrows.append(" & ".join([name, proxy_txt(name), r"\cellcolor{" + col + "}" + v, ok, bad]) + r" \\")
TOV = rf"""
\begin{{longtable}}{{@{{}}>{{\raggedright\arraybackslash}}p{{3.2cm}}>{{\raggedright\arraybackslash}}p{{4.3cm}}l>{{\raggedright\arraybackslash}}p{{3.0cm}}>{{\raggedright\arraybackslash}}p{{3.0cm}}@{{}}}}
\caption{{What each candidate measures, and which pass the parallel-trend tests}}\label{{tab:ov}}\\
\toprule
Candidate & Proxy for (channel: what it measures) & Verdict & Tests passed ($p > {PASS:.2f}$) & Tests rejected \\
\midrule\endfirsthead
\toprule
Candidate & Proxy for (channel: what it measures) & Verdict & Tests passed ($p > {PASS:.2f}$) & Tests rejected \\
\midrule\endhead
\bottomrule\endfoot
{chr(10).join(ovrows)}
\end{{longtable}}
{{\scriptsize \emph{{Notes:}} One row per candidate outside the 181-item battery (the battery is colour-coded in
Table~\ref{{tab:batsum}} and the Appendix). Verdict: green, every pre-trend test reported for the candidate has
$p > {PASS:.2f}$; yellow, some do; red, none does. Tests: TWFE leads (island $\times$ wave or the
satellite-specific fixed effects), TWFE + baseline leads, TWFE prov.\ leads, BJS pre-trend, CS cells
(\texttt{{csdid\_estat pretrend}}), CS leads (joint test of the CS event-study leads), district leads. The verdict
is about parallel trends only; whether the effect is significant is shown in the detailed tables.\par}}
"""
print("overview:", {k: v for k, v in sorted(counts.items())})


FIGS = [("signal_strong", "Strong mobile-phone signal"), ("rd_asph", "Main road asphalted"),
        ("market_perm", "Permanent or semi-permanent market"), ("ln_shops", "Shops and stalls"),
        ("agri_income", "Agriculture as main income source"), ("ihs_tki", "Migrant workers abroad"),
        ("ln_transfer", "Transfers from government"), ("mit_equip", "Disaster safety equipment"),
        ("mit_evac", "Evacuation signs or routes"), ("rd_agri_allyear", "All-year road to farming area"),
        ("police", "Police post"), ("siskam_build", "Security post built or maintained"),
        ("sec_patrol", "Residents formed a security squad"), ("sec_linmas_add", "Residents added linmas members"),
        ("ihs_linmas", "Linmas members"), ("crime_theft", "Theft"), ("crime_theft_broad", "Theft or looting"),
        ("crime_robbery", "Robbery"), ("crime_assault", "Assault"), ("v_lrad", "VIIRS radiance, 2013--2025"),
        ("v_lit_share", "VIIRS lit share"), ("a_lntl", "Night lights, 2000--2024"), ("a_ndvi_max", "Maximum NDVI"),
        ("a_ndvi_agri", "Maximum NDVI, agricultural units"), ("a_lpop", "WorldPop population"),
        ("ob_lb", "Open Buildings, building count"), ("ob_presence", "Open Buildings, presence"),
        ("ob_height", "Open Buildings, height"), ("bm_lrad", "Black Marble monthly radiance"),
        ("s_sh_urban", "GHS-SMOD urban share"), ("s_sh_settled", "GHS-SMOD settled share"),
        ("s_smod_mean", "GHS-SMOD mean class")]
FIGDIR = ROOT / "5. output" / "figures" / "mech_es"
figs = []
for k, cap in FIGS:
    fp = FIGDIR / f"fig_es_{k}.pdf"
    if fp.exists():
        figs.append(r"\begin{figure}[p]\centering\includegraphics[width=0.92\linewidth]{../../figures/mech_es/fig_es_"
                    + k + r".pdf}\caption{Event study: " + cap + (". Proxy for \\textit{" + PROXY[k][0] + "}: " + PROXY[k][1] + "." if k in PROXY else "") + r"}\end{figure}")
TFIG = "\n".join(figs)


# ── 6. document ─────────────────────────────────────────────────────────────
n_core_pass = {k: sum(1 for y in CORE if rows[y].get(k, np.nan) > PASS) for k in ("tp", "bp", "cp")}
n_core_cs = sum(1 for y in CORE if not np.isnan(rows[y].get("cp", np.nan)))
DOC = rf"""\documentclass[11pt,a4paper]{{article}}
\usepackage[margin=2.2cm]{{geometry}}
\usepackage{{lmodern}}\usepackage[T1]{{fontenc}}
\usepackage{{booktabs,longtable,pdflscape,array,graphicx}}
\usepackage[table]{{xcolor}}
\definecolor{{passc}}{{RGB}}{{205,235,205}}\definecolor{{failc}}{{RGB}}{{246,205,205}}\definecolor{{mixc}}{{RGB}}{{252,236,190}}
\usepackage[hidelinks]{{hyperref}}
\setlength{{\parindent}}{{0pt}}\setlength{{\parskip}}{{0.5\baselineskip}}
\title{{Paper 1: Mechanism candidates, estimates and parallel-trend tests}}
\author{{Billy Thandy Tulungen}}
\date{{6 October 2026}}
\begin{{document}}
\maketitle

\section*{{Purpose and sources}}
This note collects every mechanism candidate that has been estimated on the a3 village panel, together with its
parallel-trend test. Nothing is re-estimated: all numbers are read from the logs of the runs of 5 and 6 October
2026, in which cohorts are assigned by the enumeration month of each census wave, and from the battery file of
\texttt{{60\_poly\_a3\_mech\_extra.do}}. The script that builds this note is
\texttt{{1. dofiles/a3\_4\_analisis/80\_mech\_report\_a3.py}}.

\section*{{Design and tests}}
The panel contains 222,901 village-wave observations on 31,843 units (2005 boundaries) in 325 districts of the
official earthquake-hazard zones; 2,701 units in 78 districts are shaken at MMI $\ge$ VI for the first time
between the 2005 and 2024 censuses. Each unit is assigned to the first census wave enumerated after its
earthquake. Three estimators are reported for the PODES items:
\begin{{itemize}}
\item \emph{{TWFE event study}}: village fixed effects and island $\times$ wave fixed effects, leads $e_{{-6}}$ to
$e_{{-2}}$ and lags $e_0$ to $e_5$; the parallel-trend test is the joint test of the leads.
\item \emph{{TWFE + baseline $\times$ wave}}: the same model plus the item's own level in its first observed wave
interacted with wave dummies, which allows villages that start at different levels to converge at different rates.
The baseline wave is dropped from the estimation sample.
\item \emph{{Callaway--Sant'Anna}} (\texttt{{csdid}}, regression adjustment, not-yet-treated controls,
\texttt{{long2}} differences, island dummies as time-invariant covariates). The parallel-trend test is
\texttt{{csdid\_estat pretrend}}, a joint test of all pre-period ATT$(g,t)$ cells. This is a demanding test:
it pools every cohort and every pre-period, and it rejects for the main conflict outcome as well
($\chi^2(15) = 78.2$, $p < 0.001$).
\end{{itemize}}
Standard errors are clustered by district throughout. A test is read as passing when $p > {PASS:.2f}$; in the tables
a green cell marks a test that does not reject parallel trends and a red, bold cell a rejection.

\section*{{Summary}}
Of the {len(CORE)} core PODES mechanism items (Table~\ref{{tab:core}}), {n_core_pass['tp']} pass the TWFE lead test,
{n_core_pass['bp']} pass it once baseline levels are allowed to shape later trends, and {n_core_pass['cp']} of the
{n_core_cs} items estimated with Callaway--Sant'Anna pass its pre-period test. Only items that pass at least one
test should be read as evidence on a channel; the rest are reported so that the full set of candidates is visible.
Table~\ref{{tab:crime}} reports the other crime outcomes, Table~\ref{{tab:cs61}} the items that survived the
battery screen together with two damage-validation outcomes, Table~\ref{{tab:sat}} the satellite measures,
Table~\ref{{tab:dist}} the district-level labour, output and budget outcomes, and Table~\ref{{tab:batsum}} and the
Appendix the full battery of {int(tot.n)} additional PODES items. Table~\ref{{tab:ov}} first lists, for every
candidate outside the battery, which pre-trend tests it passes.

{{\scriptsize {TOV}}}

\section*{{Recommendation}}
The rule used here is the one in the project guidelines: the aim is internal validity, not significance. A
candidate is read as evidence on a channel only if its pre-trend tests pass in more than one specification,
including at least one heterogeneity-robust estimator or the baseline $\times$ wave model, and its sign is stable
across specifications. The Callaway--Sant'Anna test of all pre-period cells rejects for the headline conflict
outcome as well, so a rejection on that test alone does not remove a candidate, but it must be reported. Where it
rejects, the leads were inspected: for building counts, for example, the average lead is zero ($+0.0003$, s.e.\
$0.0074$) and the rejection comes from leads that alternate in sign, not from a trend.

\textbf{{1. Main mechanism evidence: disaster preparedness.}} Evacuation signs or routes rise by about 7 to 9
points on a pre-shock mean of 16 percent; the CS pre-period test passes ($p = 0.44$), as do the island $\times$ wave
and baseline $\times$ wave lead tests, while the province $\times$ wave lead test rejects ($p = 0.01$). Disaster
safety equipment rises by about 5.5 to 5.8 points on a mean of 4.3 percent and passes both TWFE lead tests
($p = 0.48$ and $0.44$), but CS rejects ($p = 0.006$). Both point the same way and should be reported together, with
the rejected tests stated.

\textbf{{2. Physical disruption: the all-year road to farming areas, with a caveat.}} This is the only item of the
181-item battery that passes every lead test and keeps its sign and significance in all three TWFE specifications;
CS agrees ($-0.094$, pre-period $p = 0.26$). The event-study figure shows why the lead tests pass: the single lead
($e_{{-2}}$) is $-0.087$ (s.e.\ 0.058) in the island $\times$ wave model and $-0.089$ (0.078) with CS, almost as large
as the effect itself, and it is insignificant only because it is imprecise. The decline may therefore have started
before the earthquake; this item should not be presented as clean evidence. The share of villages whose road to farming areas is passable by four-wheel vehicles all year falls by about 6 to 9 points on a mean of 79 percent.
It measures damage and can be read as fewer opportunities for contact between villages, but it covers only the
2018--2024 items and the 2021 and 2024 cohorts.

\textbf{{3. Tests against the income-collapse channel.}} Vegetation (maximum NDVI, all units and agricultural units)
and modelled population (WorldPop) pass their pre-trend tests and do not move. District unemployment, output and
budget outcomes pass the lead test (except unemployment) and are mostly imprecise. Together with night lights that
do not fall, these support the statement that there is no sign of an income or output collapse; they do not show a
reconstruction boom.

\textbf{{4. Appendix only, as suggestive evidence.}} Night lights: two specifications pass the placebo test. dCdH on annual
VIIRS gives $+0.032$ (0.021) in the first full year (placebo $p = 0.19$); dCdH with unit-specific linear trends on the
2000--24 series gives $+0.028$ (0.014) and $+0.038$ (0.021) in the first two full years, but passes only narrowly
($p = 0.105$, third placebo $+0.043$ (0.022)). Every other night-light specification rejects, and the BJS unit-trend
version on VIIRS turns negative. Lights do not fall and may rise slightly; that is as far as the evidence goes. Building counts: $+4$ percent with BJS (pre-trend $p = 0.22$), but TWFE
and CS reject. Urban share from GHS-SMOD: passes TWFE and CS and falls by about one point, but the data are modelled
and decadal. Police posts: fall by 1.8 points one wave after the shock only in the baseline $\times$ wave model.

\textbf{{5. Do not use as mechanisms.}} Shops, migrant workers, agriculture as the main income source and security
posts fail every test. Mobile signal and asphalt roads pass the TWFE lead test but their effects disappear once
baseline levels are allowed to shape later trends (convergence, not damage). The remaining battery items either
fail a lead test or lose significance across specifications.

\textbf{{Next steps.}} Re-run BJS for evacuation routes and the farm road on the 5 October cohort definition (the
existing BJS figures date from 4 October); add Sun--Abraham for the three preparedness and damage items; and write the
mechanism section around preparedness and disruption, with the opportunity-cost channel reported as a tested null.

\begin{{landscape}}
{T1}
{T2}
{T61}
{TSAT}
\end{{landscape}}
{TDIST}
{TSUM}
\clearpage
\section*{{Event-study figures}}
One figure per candidate, with every estimator used for it (coefficients from the logs listed in
\texttt{{75\_mech\_eventstudy\_figs.do}}). Annual satellite series: every estimator is aligned so that $e_0$ is the
first full year after the quake. dCdH placebos are plotted at $e = -1 - \ell$. BJS leads are not plotted because
they are measured against all untreated periods rather than $e = -1$. 95 percent confidence intervals; standard
errors clustered by district.
{TFIG}
\clearpage
\begin{{landscape}}
\section*{{Appendix}}
{TAPP}
\end{{landscape}}
\end{{document}}
"""
OUT.mkdir(parents=True, exist_ok=True)
tex = OUT / "mech_report_a3.tex"
tex.write_text(DOC)
print("core items:", len(CORE), "| CS61 rows:", len(CS61), "| satellite rows:", len(sat), "| district rows:", len(dist),
      "| battery items:", len(A), "| survivors:", list(survivors.index))
subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd=OUT, check=True,
               stdout=subprocess.DEVNULL)
print("compiled", OUT / "mech_report_a3.pdf")
