"""
r04_penjelasan_iv.py  (v2_fable; explanatory note on the IV of Paper 1; report tables only, no estimation)
--------------------
Macros and the population table for quality_reports/penjelasan_iv_2026-11-25/penjelasan_iv.tex: index 3 (GMPE PGA,
reference rock, no threshold), model M1, reduced form (recentred), IV, first stage and RI p in three populations:
KRB high (q06), PU 2010 hazard map PGA >= 0.40 g and >= 0.25 g (q15, D131).
Input : 5. output/tables/q06_{1_model,2_iv}.csv, q15_pu2010_ge0{40,25}/q06_{1_model,2_iv}.csv
Output: quality_reports/penjelasan_iv_2026-11-25/{angka_iv.tex, tab_iv_populasi.tex}
"""
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path(__file__).resolve().parent.parent
TAB = V2 / "5. output/tables"
OUT = V2 / "quality_reports/penjelasan_iv_2026-11-25"
OUT.mkdir(exist_ok=True)
POP = {"krb": ("KRB Tinggi (sampel laporan)", TAB), "pu40": ("Peta PU 2010, PGA $\\ge$ 0,40 $g$", TAB / "q15_pu2010_ge040"),
       "pu25": ("Peta PU 2010, PGA $\\ge$ 0,25 $g$", TAB / "q15_pu2010_ge025")}
KEY = {"krb": "Krb", "pu40": "Puempat", "pu25": "Pudua"}
MAC = {}


def f(x, d=2):
    s = f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace("-", "$-$") if s.startswith("-") else s


def bt(p):
    return "" if not np.isfinite(p) else "^{***}" if p < 0.01 else "^{**}" if p < 0.05 else "^{*}" if p < 0.10 else ""


def fb(b, p):
    return f"${f(b).replace('$', '').replace(',', '{,}')}{bt(p)}$"


def fp(p):
    return "<0,001" if p < 0.001 else f(p, 3)


rows = []
for k, (lab, d) in POP.items():
    M = pd.read_csv(d / "q06_1_model.csv")
    V = pd.read_csv(d / "q06_2_iv.csv")
    for sp in (2, 1):
        m = M[(M.kode == "PGA_R") & (M.model == "M1") & (M.spek == sp) & (M.bentuk == "recentered")].iloc[0]
        b = M[(M.kode == "PGA_R") & (M.model == "M1") & (M.spek == sp) & (M.bentuk == "biasa")].iloc[0]
        v = V[(V.kode == "PGA_R") & (V.spek == sp) & (V.sampel == "2011-2024")].iloc[0]
        assert abs(v.b_rf - m.b) < 1e-9 and abs(v.b_iv - m.b / v.pi) < 1e-9          # IV = RF / first stage
        n = int(m.n_satuan)
        ns = f"{n:,}".replace(",", ".")
        rows.append(f"{lab if sp == 2 else ''} & {sp} & {ns} & {fb(b.b, b.p_t_kab)} & {fb(m.b, m.p_ri)} & {f(v.pi, 3)} & "
                    f"{fb(v.b_iv, m.p_ri)} & {fp(m.p_ri)}" + r" \\")
        if sp == 2:
            MAC[f"rf{KEY[k]}"], MAC[f"iv{KEY[k]}"], MAC[f"p{KEY[k]}"], MAC[f"pi{KEY[k]}"] = fb(m.b, m.p_ri), fb(v.b_iv, m.p_ri), fp(m.p_ri), f(v.pi, 3)
            MAC[f"n{KEY[k]}"] = f"{n:,}".replace(",", ".")
        else:
            MAC[f"rfS{KEY[k]}"], MAC[f"pS{KEY[k]}"] = fb(m.b, m.p_ri), fp(m.p_ri)
    rows.append(r"\addlinespace")
(OUT / "tab_iv_populasi.tex").write_text(
    "\\footnotesize\\setlength{\\tabcolsep}{3.5pt}\n\\begin{tabular}{lcrrrrrr}\n\\toprule\nPopulasi & Spek & Satuan & \\makecell{TWFE\\\\biasa} & \\makecell{Reduced\\\\form} & "
    "\\makecell{Tahap\\\\pertama $\\hat\\pi$} & IV & $p$ RI \\\\\n\\midrule\n" + "\n".join(rows[:-1]) + "\n\\bottomrule\n\\end{tabular}\n")
# first-stage slope below 1: pi = 1 + sum(Mz~ * Mmu) / sum((Mz~)^2), from q10 (spec 2, index 3, full sample)
B10 = pd.read_csv(TAB / "q10_2_proses.csv")
T9 = pd.read_csv(TAB / "q10_9_tambahan.csv")
kov = float(B10[(B10.kode == "PGA_R") & B10.uji.str.startswith("r = mu") & (B10.bagian == "FE spek 2")].teramati.iloc[0])
zz = float(T9[(T9.kode == "PGA_R") & (T9.spek == 2) & (T9.sampel == "2011-2024")].sum_z2_teramati.iloc[0])
pi_chk = 1 + kov / zz
V0 = pd.read_csv(TAB / "q06_2_iv.csv")
pi_q06 = float(V0[(V0.kode == "PGA_R") & (V0.spek == 2) & (V0.sampel == "2011-2024")].pi.iloc[0])
assert abs(pi_chk - pi_q06) < 1e-6, (pi_chk, pi_q06)
MAC["kovZmu"], MAC["sumZz"], MAC["piCek"] = f(kov, 1), f(zz, 1), f(pi_chk, 4)
(OUT / "angka_iv.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in MAC.items()))
print(f"{len(MAC)} macros; table written to {OUT}")
