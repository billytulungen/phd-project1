"""
p57_laporan_promotor_v6.py  (v2_fable; report to the promotor, 23 Nov 2026; reads saved outputs only, no estimation)
--------------------------
Number macros, tables and one illustrative figure for quality_reports/laporan_promotor_2026-11-23/ (LaTeX).
Covers: results seen since the 17 Nov report (p41 D83, p49 C00 D88, p50 Oster D88b, p52 reghdfe D88c, K0 PAP v5),
the literature basis of the index numbers (2026-11-22_rujukan_angka_indeks.md, PAP v6 draft section 13), and the
outcome-free build of the v6 index (p56, D91): descriptives, sequence contributions, balance, G2 power.
The figure is a worked example with invented PGA values (not data): it shows the stock decaying and jumping.
Input : 5. output/tables/{p41_estimasi, p49_estimasi, p50_oster, p52_banding, p56_deskripsi, p56_rangkaian,
        p56_keseimbangan, p56_g2}.csv; 6. paper/v6_konfirmatori/tables/{angka_v6, angka_d88}.tex (generated macros)
Output: quality_reports/laporan_promotor_2026-11-23/{angka.tex, tab_sejak.tex, tab_deskripsi.tex, tab_daya.tex,
        fig_contoh.pdf}; 2. log/p57_laporan_promotor_v6.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p57_laporan_promotor_v6.py"
"""
import logging
import re
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
TAB = V2 / "5. output/tables"
OUT = V2 / "quality_reports/laporan_promotor_2026-11-23"
OUT.mkdir(exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p57_laporan_promotor_v6.log", mode="w"),
                              logging.StreamHandler()])
log = logging.getLogger("p57")


def f(x: float, d: int = 2) -> str:
    """Indonesian number format, minus sign for LaTeX."""
    s = f"{abs(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("$-$" if x < 0 and float(s.replace(".", "").replace(",", ".")) != 0 else "") + s


def macros(path: Path) -> dict:
    """Read \\newcommand{\\Name}{value} lines of a generated macro file."""
    return dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}", path.read_text()))


M: dict[str, str] = {}

# ── 1. results since 17 Nov ─────────────────────────────────────────────────────────────────────────────────
E41 = pd.read_csv(TAB / "p41_estimasi.csv").set_index("spek")
E49 = pd.read_csv(TAB / "p49_estimasi.csv").set_index("spek")
V6 = macros(V2 / "6. paper/v6_konfirmatori/tables/angka_v6.tex")
D88 = macros(V2 / "6. paper/v6_konfirmatori/tables/angka_d88.tex")
OS = pd.read_csv(TAB / "p50_oster.csv").set_index(["set", "rmaxrule"])
RH = pd.read_csv(TAB / "p52_banding.csv")

rows = [("PODES", "desa + gelombang", E41.loc["B11_N"], "17.333"),
        ("", "+ karakteristik 2005 $\\times$ gel.", E41.loc["B11_N_C"], "17.333"),
        ("", "+ C00 $\\times$ gel.", E49.loc["B11_N_C00"], "15.304"),
        ("", "C00, provinsi $\\times$ gel.", E49.loc["B11_P_C00"], "15.304"),
        ("", "C00, tanpa 2021", E49.loc["B11_N_C00_tanpa2021"], "15.304")]
lines = []
for lab, spec, r, n in rows:
    lines.append(f"{lab} & {spec} & {f(r.b)} & {f(r.pct_dasar, 0)} & [{f(r.lo_kab)}; {f(r.hi_kab)}] & "
                 f"[{f(r.lo_ri)}; {f(r.hi_ri)}] & "
                 f"{f(r.p_ri, 3)} & {n} \\\\")
k0 = (f"SNPK (PAP v5) & kecamatan + tahun & {f(float(V6['KzB']))} & "
      f"{f(100 * float(V6['KzB']) / float(V6['KzMean']), 0)} & [{f(float(V6['KzLoK'].replace('$-$', '-')))}; "
      f"{f(float(V6['KzHiK']))}] & [{f(float(V6['KzLo'].replace('$-$', '-')))}; "
      f"{f(float(V6['KzHi']))}] & {f(float(V6['KzP']), 3)} & {V6['KzNKec'].replace('{,}', '.')} kec. \\\\")
tab = ("\\begin{tabular}{llrrllrr}\n\\toprule\n"
       "Luaran & Spesifikasi & $\\hat\\beta$ (pp) & \\% rerata & \\makecell{CI 95\\%\\\\cluster kab.} & \\makecell{Confidence\\\\set RI 95\\%} & $p$ RI & Satuan \\\\\n"
       "\\midrule\n" + "\n".join(lines) + "\n\\addlinespace\n" + k0 + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_sejak.tex").write_text(tab)
log.info("tab_sejak written:\n" + tab)

M.update(
    sejakNol=f(E41.loc["B11_N"].b), sejakCnol=f(E49.loc["B11_N_C00"].b),
    sejakCnolPct=f(-E49.loc["B11_N_C00"].pct_dasar, 0),
    sejakCnolLo=f(E49.loc["B11_N_C00"].lo_ri), sejakCnolHi=f(E49.loc["B11_N_C00"].hi_ri),
    sejakCnolP=f(E49.loc["B11_N_C00"].p_ri, 2), sejakTanpa=f(E49.loc["B11_N_C00_tanpa2021"].b),
    sejakTanpaP=f(E49.loc["B11_N_C00_tanpa2021"].p_ri, 2),
    nolKabLo=f(E41.loc["B11_N"].lo_kab), nolKabHi=f(E41.loc["B11_N"].hi_kab), nolRiP=f(E41.loc["B11_N"].p_ri, 3),
    nolRiLo=f(E41.loc["B11_N"].lo_ri), nolRiHi=f(E41.loc["B11_N"].hi_ri),
    cnolKabLo=f(E49.loc["B11_N_C00"].lo_kab), cnolKabHi=f(E49.loc["B11_N_C00"].hi_kab),
    plaseboP=D88["GcPlacP"].replace(".", ","), kesP=D88["GcBalP"].replace(".", ","),
    kesKdelapanP=D88["GcKdelapanP"].replace(".", ","), kesPopP=D88["GcPopP"].replace(".", ","),
    osDelta=f(OS.loc[("C00", "oster")].delta_b0, 1), osBeta=f(OS.loc[("C00", "oster")].beta_d1),
    osRs=f(OS.loc[("C00", "oster")].r_short, 4), osRl=f(OS.loc[("C00", "oster")].r_long, 4),
    osRmax=f(OS.loc[("C00", "oster")].rmax, 2), osDeltaSatu=f(OS.loc[("C00", "one")].delta_b0, 2),
    rhMaks=f"{RH.selisih_b.abs().max():.0e}".replace("e-", "\\times10^{-") + "}",
    rhN=str(len(RH)), kzMean=f(float(V6["KzMean"]), 1),
    kzLoPct=f(float(V6["KzLoPct"]), 1), kzHiPct=f(float(V6["KzHiPct"]), 1),
)

# ── 2. v6 index (p56): descriptives, sequences, balance, power ─────────────────────────────────────────────
DS = pd.read_csv(TAB / "p56_deskripsi.csv")
DS = DS[DS.utama == 1].set_index("panel")
RG = pd.read_csv(TAB / "p56_rangkaian.csv").set_index(["panel", "indeks", "komponen"])
BL = pd.read_csv(TAB / "p56_keseimbangan.csv")
G2 = pd.read_csv(TAB / "p56_g2.csv").set_index(["panel", "indeks", "koef"])
P = ["B05", "B08", "B11"]
assert list(DS.loc[P, "sel"]) == ["g_h6_V"] * 3

def row(lab: str, vals: list[str]) -> str:
    return lab + " & " + " & ".join(vals) + " \\\\"

pct = lambda s: [f(100 * DS.loc[p, s], 1) + "\\%" for p in P]  # noqa: E731
d_lines = [
    row("Korelasi dengan indeks ShakeMap USGS (Pearson)", [f(DS.loc[p, "kor_z_shakemap"]) for p in P]),
    row("Satuan-gelombang dengan paparan $z>0$", pct("pangsa_z_pos")),
    row("Satuan-gelombang dengan $z^{\\text{ulang}}>0$", pct("pangsa_zulang_pos")),
    row("Pangsa indeks dari $z^{\\text{ulang}}$", pct("pangsa_indeks_zulang")),
    row("Korelasi $\\tilde z^{\\max}$ dan $\\tilde z^{\\text{ulang}}$",
        [f(DS.loc[p, "kor_xmax_xulang"]) for p in P]),
    row("Satuan dengan $z^{\\text{ulang}}$ naik di dalam panel", pct("pangsa_satuan_zulang_naik")),
    row("\\textit{Effective sequences} pada variasi $z^{\\text{ulang}}$",
        [f(RG.loc[(p, "utama", "ulang"), "n_efektif_varians"], 1) for p in P]),
    row("Rangkaian untuk 90\\% variasi itu",
        [str(int(RG.loc[(p, "utama", "ulang"), "n_untuk_90pct"])) for p in P]),
    row("Variasi $z^{\\text{ulang}}$ dari rangkaian sebelum awal panel",
        [f(100 * RG.loc[(p, "utama", "ulang"), "pangsa_rangkaian_sebelum_panel"], 1) + "\\%" for p in P]),
]
tab = ("\\begin{tabular}{lrrr}\n\\toprule\n & 2005--2024 & 2008--2024 & 2011--2024 \\\\\n\\midrule\n"
       + "\n".join(d_lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_deskripsi.tex").write_text(tab)
log.info("tab_deskripsi written:\n" + tab)


def balp(p: str, a: str, c: str) -> float:
    r = BL[(BL.panel == p) & (BL.indeks == a) & (BL.komponen == c) & (BL.variabel == "R2_gabungan")]
    assert len(r) == 1
    return float(r.p_ri.iloc[0])


def mde(p: str, a: str, k: str) -> str:
    r = G2.loc[(p, a, k)]
    return f"{f(r.mde_pct, 1)}\\% ({f(r.mde_pp)})"


t_lines = [
    row("\\multicolumn{4}{l}{\\textit{MDE, \\% rata-rata (pp)}}", []).replace(" &  \\\\", " \\\\"),
    row("\\quad Indeks guncangan, komponen berulang", [mde(p, "utama", "beta_ulang") for p in P]),
    row("\\quad Indeks guncangan, total", [mde(p, "utama", "beta_total") for p in P]),
    row("\\quad Indeks promotor, komponen berulang", [mde(p, "promotor", "beta_ulang") for p in P]),
    row("\\quad Indeks promotor, total", [mde(p, "promotor", "beta_total") for p in P]),
    "\\addlinespace",
    row("\\multicolumn{4}{l}{\\textit{Balance test: $p$ RI untuk \\textit{joint} $R^2$}}", []).replace(" &  \\\\", " \\\\"),
    row("\\quad Komponen berulang", [f(balp(p, "utama", "ulang"), 3) for p in P]),
    row("\\quad Indeks total", [f(balp(p, "utama", "total"), 3) for p in P]),
    row("\\quad Jumlah karakteristik", [str(int(BL[(BL.panel == p) & (BL.variabel == "R2_gabungan")].n_variabel.iloc[0]))
                                       for p in P]),
    "\\addlinespace",
    row("Rata-rata perkelahian massal (\\%)", [f(G2.loc[(p, "utama", "beta_total")].rata_y) for p in P]),
    row("Gelombang", [str(int(G2.loc[(p, "utama", "beta_total")].n_gelombang)) for p in P]),
]
tab = ("\\begin{tabular}{lrrr}\n\\toprule\n & 2005--2024 & 2008--2024 & 2011--2024 \\\\\n\\midrule\n"
       + "\n".join(t_lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_daya.tex").write_text(tab)
log.info("tab_daya written:\n" + tab)

# per-variable balance in B11 with p < 0.05 (main index), for the text
pv = BL[(BL.panel == "B11") & (BL.indeks == "utama") & (BL.variabel != "R2_gabungan") & (BL.p_ri < 0.05)]
log.info("B11 per-variable balance p < 0.05:\n" + pv[["komponen", "variabel", "p_ri"]].to_string(index=False))
lp = pv[(pv.komponen == "ulang") & (pv.variabel == "log_pop")]
assert len(lp) == 1
lt = pv[(pv.komponen == "total") & (pv.variabel == "log_pop")]
assert len(lt) == 1

M.update(
    nSatuan="15.304",
    korShakeLo=f(DS.loc[P, "kor_z_shakemap"].min()), korShakeHi=f(DS.loc[P, "kor_z_shakemap"].max()),
    sebelumSebelas=f(100 * RG.loc[("B11", "utama", "ulang"), "pangsa_rangkaian_sebelum_panel"], 1),
    sebelumLima=f(100 * RG.loc[("B05", "utama", "ulang"), "pangsa_rangkaian_sebelum_panel"], 1),
    naikSebelas=f(100 * DS.loc["B11", "pangsa_satuan_zulang_naik"], 1),
    naikLima=f(100 * DS.loc["B05", "pangsa_satuan_zulang_naik"], 1),
    efSebelas=f(RG.loc[("B11", "utama", "ulang"), "n_efektif_varians"], 1),
    efPromSebelas=f(RG.loc[("B11", "promotor", "total"), "n_efektif_varians"], 0),
    nPromNinety=str(int(RG.loc[("B11", "promotor", "total"), "n_untuk_90pct"])),
    lima=RG.loc[("B11", "utama", "ulang"), "lima_terbesar"],
    mdeUlangSebelas=f(G2.loc[("B11", "utama", "beta_ulang")].mde_pct, 0),
    mdeUlangLima=f(G2.loc[("B05", "utama", "beta_ulang")].mde_pct, 0),
    mdePromSebelas=f(G2.loc[("B11", "promotor", "beta_ulang")].mde_pct, 0),
    popUlangP=f(float(lp.p_ri.iloc[0]), 3), popTotalP=f(float(lt.p_ri.iloc[0]), 3),
)
log.info(f"five largest B11 z_ulang sequences: {M['lima']}")
del M["lima"]

# ── 3. worked example (invented numbers, not data) ─────────────────────────────────────────────────────────
H = 6.0
quakes = [(2004.95, 0.20, "A"), (2005.25, 0.08, "A"), (2009.75, 0.12, "B"), (2018.60, 0.15, "C")]
tt = np.linspace(2000, 2025, 2501)
zs = {s: np.zeros_like(tt) for s in "ABC"}
for tq, pga, s in quakes:
    zs[s] += np.where(tt >= tq, pga * 2 ** (-(tt - tq) / H), 0.0)
z = zs["A"] + zs["B"] + zs["C"]
zmax = np.max(np.vstack([zs[s] for s in "ABC"]), axis=0)
fig, ax = plt.subplots(figsize=(7.6, 3.3))
ax.plot(tt, z, color="#2b5d7d", lw=1.8, label="stok total $z$")
ax.plot(tt, zmax, color="#8aa9a1", lw=1.4, ls="--", label="rangkaian terbesar $z^{\\max}$")
ax.fill_between(tt, zmax, z, color="#c9d8e3", alpha=0.7, label="gempa berulang $z^{\\mathrm{ulang}}=z-z^{\\max}$")
for w in (2005.5, 2008.4, 2011.4, 2014.4, 2018.4, 2021.4, 2024.4):
    ax.axvline(w, color="0.75", lw=0.6, zorder=0)
for tq, pga, s in [q for q in quakes if q[0] != 2005.25]:
    ax.annotate(s, (tq, 0), xytext=(tq, -0.035), ha="center", fontsize=8, color="0.3", annotation_clip=False)
ax.set_xlim(2000, 2025)
ax.set_ylim(0, 0.42)
ax.set_ylabel("PGA berbobot umur (g)")
ax.legend(frameon=False, fontsize=8, loc="upper right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "fig_contoh.pdf")
for w in (2011.4, 2014.4):
    i = int(np.searchsorted(tt, w))
    log.info(f"example at {w}: z {z[i]:.4f}, zmax {zmax[i]:.4f}, zulang {z[i] - zmax[i]:.4f}")
i0, i1 = int(np.searchsorted(tt, 2010.95)), int(np.searchsorted(tt, 2016.95))
M["contohSisa"] = f(100 * zs["B"][i1] / zs["B"][i0], 0)
log.info(f"example: sequence B six years after 2010.95 keeps {zs['B'][i1] / zs['B'][i0]:.4f} of its weight")

# ── 4. ranking example: promotor M/r^2 vs Zhao 2006 PGA for two hypothetical crustal quakes ───────────────────
# The Zhao 2006 coefficients, the Worden 2012 MMI conversion and the ps2ff ratio table are executed from p12's own
# source (not retyped). Both quakes: crustal regime, depth 10 km, same site (Vs30 760 m/s, the p12 default).
from scipy.interpolate import RegularGridInterpolator  # noqa: E402

p12 = (V2 / "1. dofiles/p12_paparan_gmpe.py").read_text()
seg = p12[p12.index("# ── coefficients, read from the stored sources"):p12.index("# ── catalogue and tectonic regime")]
seg2 = p12[p12.index("pt = pd.read_csv(INP / \"ps2ff"):p12.index("# ── units, Vs30")]
ns = dict(np=np, pd=pd, re=re, log=log, Path=Path, INP=V2.parent / "00. input", G_ACC=9.80665,
          RegularGridInterpolator=RegularGridInterpolator)
exec(compile(seg + "\n" + seg2, "p12_segment", "exec"), ns)
EX = pd.DataFrame({"gempa": ["A", "B"], "M": [5.0, 7.0], "repi": [20.0, 60.0], "h": [10.0, 10.0]})
EX["rhipo"] = np.sqrt(EX.repi ** 2 + EX.h ** 2)
EX["prom"] = EX.M / EX.rhipo ** 2
ratio = ns["ratio_f"](np.column_stack([np.log(EX.repi), EX.M]))
EX["rrup"] = EX.repi * ratio
site = ns["site_term"](np.array([760.0, 760.0]))
EX["pga"] = np.exp(ns["zhao_ln_pga_cms2"](EX.M.to_numpy(), EX.rrup.to_numpy(), EX.h.to_numpy(),
                                          np.zeros(2), site)) * 0.01 / 9.80665
EX["mmi"] = ns["mmi_from_pga"](EX.pga.to_numpy())
EX["baru"] = np.where(EX.mmi >= 5.0, EX.pga, 0.0)
log.info("ranking example:\n" + EX.round(5).to_string(index=False))
a, b = EX.iloc[0], EX.iloc[1]
roman = lambda x: ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"][int(np.floor(x + 1e-9)) - 1]  # noqa: E731
M.update(rasioPeringkat=f(a.prom / b.prom, 1), promA=f(a.prom, 4), promB=f(b.prom, 4),
         rhA=f(a.rhipo, 1), rhB=f(b.rhipo, 1), rrA=f(a.rrup, 1), rrB=f(b.rrup, 1),
         pgaA=f(a.pga, 3), pgaB=f(b.pga, 3), mmiA=f(a.mmi, 1), mmiB=f(b.mmi, 1),
         baruA=f(a.baru, 3), baruB=f(b.baru, 3), rasioPga=f(b.pga / a.pga, 1))
# consistent forms (B relative to A): energy E ~ 10^(1.5 M) (Kanamori & Brodsky 2004, eq. 3.7, via moment) spread
# over a sphere (1/r^2); empirical PGV^2 ~ 10^(0.82 M) R^-1.86 (Allen et al. 2012 IPE with Wald et al. 1999,
# derivation in 2026-11-22_rujukan_angka_indeks.md, parameter 3); break-even distance factor for M7 vs M5
eng = 10 ** (1.5 * (b.M - a.M)) * (a.rhipo / b.rhipo) ** 2
pgv2 = 10 ** (0.82 * (b.M - a.M)) * (a.rhipo / b.rhipo) ** 1.86
M.update(energiAB=f(10 ** (1.5 * (b.M - a.M)), 0), jarakAB=f((b.rhipo / a.rhipo) ** 2, 1),
         rasioEnergi=f(eng, 0), rasioPgv=f(pgv2, 1), rasioProm=f(b.prom / a.prom, 2),
         impasProm=f(np.sqrt(b.M / a.M), 2), impasPromPct=f(100 * (np.sqrt(b.M / a.M) - 1), 0),
         impasEnergi=f(np.sqrt(10 ** (1.5 * (b.M - a.M))), 1))
log.info(f"B/A: promotor {b.prom / a.prom:.3f}; energy/r^2 {eng:.1f}; PGV^2 empirical {pgv2:.2f}; Zhao PGA "
         f"{b.pga / a.pga:.2f}; break-even distance factor M/r^2 {np.sqrt(b.M / a.M):.3f}, energy "
         f"{np.sqrt(10 ** (1.5 * (b.M - a.M))):.2f}; distance^2 ratio {(b.rhipo / a.rhipo) ** 2:.2f}")
tab = ("\\begin{tabular}{lrrrrrrrr}\n\\toprule\n"
       "Gempa & $M$ & \\makecell{Epicentral\\\\distance} & Kedalaman & \\makecell{Hypocentral\\\\distance} & "
       "\\makecell{Promotor\\\\$M/r^2$} & \\makecell{PGA\\\\($g$)} & MMI & \\makecell{Indeks\\\\diusulkan} \\\\\n"
       "\\midrule\n"
       + "\n".join(f"{r.gempa} & {f(r.M, 0)} & {f(r.repi, 0)} km & {f(r.h, 0)} km & {f(r.rhipo, 1)} km & "
                    f"{f(r.prom, 4)} & {f(r.pga, 3)} & {f(r.mmi, 1)} ({roman(r.mmi)}) & {f(r.baru, 3)} \\\\"
                    for r in EX.itertuples())
       + "\n\\addlinespace\nRasio A/B & & & & & " + f(a.prom / b.prom, 1) + " & " + f(a.pga / b.pga, 2)
       + " & & " + (f(a.baru / b.baru, 2) if b.baru > 0 else "--") + " \\\\\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_contoh_peringkat.tex").write_text(tab)
log.info("tab_contoh_peringkat written:\n" + tab)

# ── 5. TWFE comparison of three indices (p58, D92; exploratory) ────────────────────────────────────────────
TW = pd.read_csv(TAB / "p58_twfe.csv")
TWm = TW[TW.jenis == "utama"].set_index(["panel", "indeks", "spek"])
TWp = TW[TW.jenis == "plasebo_F"].set_index(["panel", "indeks"])
assert len(TWm) == 27 and len(TWp) == 9 and (TW.n_satuan == 15304).all()
assert (TWm.ri_tepi_grid == 0).all()
IX = [("mmi", "MMI ShakeMap"), ("prom", "Promotor $M/r^2$"), ("usulan", "Usulan (PGA)")]
SP = [("1_FE", "(1)"), ("2_FE_C00", "(2)"), ("3_ProvGel_C00", "(3)")]
lines = []
for k, lab in IX:
    for j, (sp, sl) in enumerate(SP):
        r = TWm.loc[("B11", k, sp)]
        lines.append(f"{lab if j == 0 else ''} & {sl} & {f(r.b)} & {f(r.pct_rata, 0)} & [{f(r.lo_kab)}; {f(r.hi_kab)}] & "
                     f"[{f(r.lo_ri)}; {f(r.hi_ri)}] & {f(r.p_ri, 3)} \\\\")
    lines.append("\\addlinespace")
tab = ("\\begin{tabular}{llrrllr}\n\\toprule\n"
       "Indeks & Spesifikasi & $\\hat\\beta$ (pp) & \\% rerata & \\makecell{CI 95\\%\\\\cluster kab.} & "
       "\\makecell{Confidence\\\\set RI 95\\%} & $p$ RI \\\\\n\\midrule\n"
       + "\n".join(lines[:-1]) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_twfe_b11.tex").write_text(tab)
log.info("tab_twfe_b11 written:\n" + tab)
P3 = ["B05", "B08", "B11"]
cell = lambda r: f"{f(r.b)} ({f(r.p_ri, 3)})"  # noqa: E731
lines = []
for sp, sl in SP[1:]:
    lines.append(f"\\multicolumn{{4}}{{l}}{{\\textit{{Spesifikasi {sl}}}}} \\\\")
    for k, lab in IX:
        lines.append(f"\\quad {lab} & " + " & ".join(cell(TWm.loc[(pn, k, sp)]) for pn in P3) + " \\\\")
    lines.append("\\addlinespace")
lines.append("\\multicolumn{4}{l}{\\textit{Placebo test: gempa sesudah sensus, spesifikasi (2)}} \\\\")
for k, lab in IX:
    lines.append(f"\\quad {lab} & " + " & ".join(cell(TWp.loc[(pn, k)]) for pn in P3) + " \\\\")
tab = ("\\begin{tabular}{lrrr}\n\\toprule\n & 2005--2024 & 2008--2024 & 2011--2024 \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_twfe_panel.tex").write_text(tab)
log.info("tab_twfe_panel written:\n" + tab)
g = lambda pn, k, sp, c: TWm.loc[(pn, k, sp)][c]  # noqa: E731
M.update(
    twMmiB=f(g("B11", "mmi", "2_FE_C00", "b")), twMmiP=f(g("B11", "mmi", "2_FE_C00", "p_ri"), 3),
    twPromB=f(g("B11", "prom", "2_FE_C00", "b")), twPromP=f(g("B11", "prom", "2_FE_C00", "p_ri"), 3),
    twUsB=f(g("B11", "usulan", "2_FE_C00", "b")), twUsP=f(g("B11", "usulan", "2_FE_C00", "p_ri"), 3),
    twUsPct=f(-g("B11", "usulan", "2_FE_C00", "pct_rata"), 0),
    twUsLo=f(g("B11", "usulan", "2_FE_C00", "lo_ri")), twUsHi=f(g("B11", "usulan", "2_FE_C00", "hi_ri")),
    twProvPLo=f(min(g("B11", k, "3_ProvGel_C00", "p_ri") for k, _ in IX), 2),
    twProvPHi=f(max(g("B11", k, "3_ProvGel_C00", "p_ri") for k, _ in IX), 2),
    twLimaPLo=f(min(g("B05", k, sp, "p_ri") for k, _ in IX for sp, _ in SP), 2),
    twLimaPHi=f(max(g("B05", k, sp, "p_ri") for k, _ in IX for sp, _ in SP), 2),
    twNeg=str(int((TWm.b < 0).sum())),
    plUsB=f(TWp.loc[("B11", "usulan")].b), plUsP=f(TWp.loc[("B11", "usulan")].p_ri, 3),
    plPromB=f(TWp.loc[("B11", "prom")].b), plPromP=f(TWp.loc[("B11", "prom")].p_ri, 3),
    plNeg=str(int((TWp.b < 0).sum())),
    twNKab=str(int(TWm.n_kab.iloc[0])),
)

(OUT / "angka.tex").write_text("% generated by 1. dofiles/p57_laporan_promotor_v6.py\n"
                               + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
log.info(f"angka.tex: {len(M)} macros")
for k, v in M.items():
    log.info(f"  {k} = {v}")
log.info("# done")
