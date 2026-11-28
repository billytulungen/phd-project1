"""
p13_laporan_paparan.py  (v2_fable; report on exposure v4/v4.1, deviations D51, D52, D55)
------------------------------------------------------------------------
Numbers, tables and figures for quality_reports/penjelasan_paparan_gempa/ (LaTeX). No estimation.
Re-executes p12 up to its exposure kernel (same code, same data) to obtain the validation pairs and the
attenuation functions; all other numbers are parsed from the p12/p14 logs and output tables; D55 adds the
median and 90th percentile of PGA over the v4.1 pairs from the p15 kernel.
Output: quality_reports/penjelasan_paparan_gempa/{angka.tex, tab_*.tex, fig_*.pdf}; 2. log/p13_laporan_paparan.log
"""
import logging
import re
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
OUT = V2 / "quality_reports/penjelasan_paparan_gempa"
OUT.mkdir(parents=True, exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p13_laporan_paparan.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p13")
mac: list[str] = []


def ribu(x) -> str:
    return f"{int(round(float(x))):,}".replace(",", ".")


def kom(x, d=2) -> str:
    s = f"{float(x):.{d}f}".replace(".", ",")
    return s.replace("-", "$-$")


def M(name: str, val: str) -> None:
    mac.append(f"\\newcommand{{\\{name}}}{{{val}}}")


# ── re-run p12 up to the kernel block ────────────────────────────────────────────────────────────────────────
src = (V2 / "1. dofiles/p12_paparan_gmpe.py").read_text()
cut = src.index("# ── kernel for all unit x quake pairs")
ns: dict = {"__name__": "p12_part"}
exec(compile(src[:cut].replace('mode="w"', 'mode="a"').replace("p12_paparan_gmpe.log", "p13_laporan_paparan.log"),
             "p12_part", "exec"), ns)
E, U, A, VAL, CA, CS, GM, GM2 = (ns[k] for k in ["E", "U", "A", "VAL", "CA", "CS", "GM", "GM2"])
zhao, mmi_from_pga, site_term, ratio_f, pt = (ns[k] for k in ["zhao_ln_pga_cms2", "mmi_from_pga", "site_term",
                                                               "ratio_f", "pt"])
G_ACC = ns["G_ACC"]

# ── numbers from the p12 log ────────────────────────────────────────────────────────────────────────────────
L = (V2 / "2. log/p12_paparan_gmpe.log").read_text()
M("nGempa", ribu(len(E)))
rc = E.regime.value_counts()
M("nKerak", ribu(rc.get(0, 0))); M("nAntarmuka", ribu(rc.get(1, 0))); M("nIntraslab", ribu(rc.get(2, 0)))
M("nDenganSlab", ribu(np.isfinite(E.slab_depth).sum()))
big = E[E.mag >= 7].regime.value_counts()
M("nBesarKerak", ribu(big.get(0, 0))); M("nBesarAntarmuka", ribu(big.get(1, 0))); M("nBesarIntraslab", ribu(big.get(2, 0)))
M("nSatuan", ribu(len(U)))
q = U.vs30.quantile([.25, .5, .75]).round(0)
M("vsQsatu", ribu(q.iloc[0])); M("vsMedian", ribu(q.iloc[1])); M("vsQtiga", ribu(q.iloc[2]))
cls = pd.cut(U.vs30, [0, 200, 300, 600, 1100, 9e9]).value_counts().sort_index().to_numpy()
for nm, v in zip(["kelasEmpat", "kelasTiga", "kelasDua", "kelasSatu", "kelasKeras"], cls):
    M(nm, ribu(v))
m = re.search(r"pairs with predicted MMI >= 5: ([\d,]+) \(([\d,]+) quakes\); >= 6: ([\d,]+); PGA of those pairs: "
              r"median ([\d.]+) g, p90 ([\d.]+) g", L)
M("nPasanganLima", ribu(m.group(1).replace(",", ""))); M("nGempaLima", ribu(m.group(2).replace(",", "")))
M("nPasanganEnam", ribu(m.group(3).replace(",", ""))); M("pgaMedian", kom(m.group(4), 3)); M("pgaPsembilan", kom(m.group(5), 3))
m = re.search(r"BH: corr\(C, muC\) ([\d.]+); corr\(MA, muMA\) ([\d.]+); units with C = 0 in 2024 ([\d,]+); "
              r"N15 \(>= VI in 15 y\) in 2024: \{0.0: (\d+), 1.0: (\d+), 2.0: (\d+), 3.0: (\d+)\}", L)
M("korBHc", kom(m.group(1), 3)); M("korBHma", kom(m.group(2), 3)); M("nNolDuaEmpat", ribu(m.group(3).replace(",", "")))
for nm, g in zip(["nFrekNol", "nFrekSatu", "nFrekDua", "nFrekTiga"], m.groups()[3:]):
    M(nm, ribu(g))
M("korVtigaVempat", kom(re.search(r"Spearman MA v4 vs v3: ([\d.]+)", L).group(1), 3))
M("nValidasi", ribu(len(A)))
M("nGempaValidasi", ribu(A.event_id.nunique()))

# ── validation table ─────────────────────────────────────────────────────────────────────────────────────────
nama = {"mmi_v4": "v4", "mmi_v3": "v3", "mmi_allen": "Allen 2012"}
rows = []
for samp, lab in (("semua", "Semua gempa"), ("gempa >= 2012", "Gempa sejak 2012")):
    rows.append(r"\multicolumn{7}{l}{\emph{" + lab + r"}} \\")
    for rz in ("semua rezim", "kerak", "antarmuka", "intraslab"):
        for mdl in ("mmi_v4", "mmi_v3", "mmi_allen"):
            r = VAL[(VAL.model == mdl) & (VAL.sampel == samp) & (VAL.rezim == rz)]
            if not len(r):
                continue
            r = r.iloc[0]
            rows.append(f"{rz if mdl == 'mmi_v4' else ''} & {nama[mdl]} & {ribu(r.n)} & {kom(r.spearman, 3)} & "
                        f"{kom(r.mae_relevan, 2)} & {kom(r.bias_relevan, 2)} & {kom(r.f1_vi, 3)} \\\\")
        rows.append(r"\addlinespace[2pt]")
(OUT / "tab_validasi.tex").write_text(
    "\\begin{tabular}{llrrrrr}\n\\toprule\nRezim & Ukuran & Pasangan & Spearman & MAE relevan & Bias relevan & F1 ($\\geq$ VI) \\\\\n"
    "\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
v = VAL.set_index(["model", "sampel", "rezim"])
for mdl, k in (("mmi_v4", "Vempat"), ("mmi_v3", "Vtiga"), ("mmi_allen", "Allen")):
    M(f"rho{k}", kom(v.loc[(mdl, "semua", "semua rezim"), "spearman"], 3))
    M(f"fsatu{k}", kom(v.loc[(mdl, "semua", "semua rezim"), "f1_vi"], 3))
    M(f"fsatuUji{k}", kom(v.loc[(mdl, "gempa >= 2012", "semua rezim"), "f1_vi"], 3))
    M(f"fsatuSlab{k}", kom(v.loc[(mdl, "semua", "intraslab"), "f1_vi"], 3))
M("biasAntarmuka", kom(v.loc[("mmi_v4", "semua", "antarmuka"), "bias_relevan"], 2))
for mdl, k in (("mmi_v4", "Vempat"), ("mmi_v3", "Vtiga"), ("mmi_allen", "Allen")):
    M(f"maeRel{k}", kom(v.loc[(mdl, "semua", "semua rezim"), "mae_relevan"], 2))
    M(f"fsatuUjiAntar{k}", kom(v.loc[(mdl, "gempa >= 2012", "antarmuka"), "f1_vi"], 3))
M("nBenarUjiAntarVempat", ribu(v.loc[("mmi_v4", "gempa >= 2012", "antarmuka"), "vi_benar"]))
M("nPalsuUjiAntarVempat", ribu(v.loc[("mmi_v4", "gempa >= 2012", "antarmuka"), "vi_palsu"]))
M("biasAntarmukaUji", kom(v.loc[("mmi_v4", "gempa >= 2012", "antarmuka"), "bias_relevan"], 2))

# ── coefficient table (from the parsed sources) ─────────────────────────────────────────────────────────────
(OUT / "tab_koefisien.tex").write_text(
    "\\begin{tabular}{lll}\n\\toprule\nKoefisien & Nilai & Peran \\\\\n\\midrule\n"
    + f"$a$ & {kom(CA['a'], 3)} & magnitudo \\\\\n$b$ & {kom(CA['b'], 5)} & atenuasi anelastik per km \\\\\n"
    + f"$c$, $d$ & {kom(CA['c'], 4)}; {kom(CA['d'], 3)} & saturasi dekat sumber \\\\\n"
    + f"$e$ & {kom(CA['e'], 5)} & kedalaman fokus di atas 15 km \\\\\n"
    + f"$S_H$, $S_1$, $S_2$, $S_3$, $S_4$ & {kom(CA['CH'], 3)}; {kom(CA['C1'], 3)}; {kom(CA['C2'], 3)}; {kom(CA['C3'], 3)}; {kom(CA['C4'], 3)} & kelas tanah \\\\\n"
    + f"$S_S$, $S_{{SL}}$ & {kom(CS['SS'], 3)}; {kom(CS['SSL'], 3)} & suku intraslab \\\\\n"
    + f"$P_S$, $Q_S$, $W_S$ & {kom(CS['PS'], 4)}; {kom(CS['QS'], 4)}; {kom(CS['WS'], 4)} & koreksi magnitudo intraslab \\\\\n"
    + "\\bottomrule\n\\end{tabular}\n")
M("gmCsatu", kom(GM["C1"])); M("gmCdua", kom(GM["C2"])); M("gmCtiga", kom(GM["C3"])); M("gmCempat", kom(GM["C4"]))
M("gmTsatu", kom(GM["T1"])); M("gmLowCsatu", kom(GM2["C1"])); M("gmLowCdua", kom(GM2["C2"])); M("gmLowT", kom(GM2["T1"]))

# ── figure 1: attenuation by regime and depth ─────────────────────────────────────────────────────────────────
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
repi = np.geomspace(1, 400, 200)
site = site_term(np.full_like(repi, 370.0))
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
for mg, ls in ((6.5, "-"), (7.5, "--")):
    for rg, h, col, lab in ((0, 10, "#3b4a6b", "kerak, 10 km"), (1, 30, "#2f7f6f", "antarmuka, 30 km"),
                            (2, 100, "#c07a3e", "intraslab, 100 km")):
        rr = repi * ratio_f(np.column_stack([np.log(repi), np.full_like(repi, mg)]))
        r = rr if rg == 0 else (np.sqrt(rr ** 2 + max(0, h - 20) ** 2) if rg == 1 else np.sqrt(repi ** 2 + h ** 2))
        pga = np.exp(zhao(np.full_like(repi, mg), r, np.full_like(repi, h), np.full_like(repi, rg), site)) * 0.01 / G_ACC
        ax[0].plot(repi, pga, ls, color=col, lw=1.1, label=f"M{mg}, {lab}")
        ax[1].plot(repi, mmi_from_pga(pga), ls, color=col, lw=1.1)
ax[0].set_xscale("log"); ax[0].set_yscale("log"); ax[0].set_xlabel("Jarak episentral (km)"); ax[0].set_ylabel("PGA median (g)")
ax[1].set_xscale("log"); ax[1].set_xlabel("Jarak episentral (km)"); ax[1].set_ylabel("MMI (Worden et al. 2012)")
for y in (5, 6):
    ax[1].axhline(y, color="#999", lw=0.6, ls=":")
ax[0].legend(fontsize=6.3, frameon=False)
fig.tight_layout(); fig.savefig(OUT / "fig_atenuasi.pdf"); plt.close(fig)

# ── figure 2: predicted vs ShakeMap MMI (binned) ─────────────────────────────────────────────────────────────
fig, axs = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
bins = np.arange(2, 9.01, 0.5)
for ax, (rg, lab) in zip(axs, ((0, "Kerak"), (1, "Antarmuka"), (2, "Intraslab"))):
    a = A[A.regime == rg]
    cb = pd.cut(a.mmi_mean, bins)
    for col, mdl, nm in (("#2f7f6f", "mmi_v4", "v4"), ("#3b4a6b", "mmi_v3", "v3"), ("#c07a3e", "mmi_allen", "Allen 2012")):
        g = a.groupby(cb, observed=True)[mdl].mean()
        ax.plot([iv.mid for iv in g.index], g.values, "o-", ms=3, lw=1, color=col, label=nm)
    ax.plot([2, 9], [2, 9], color="#999", lw=0.6, ls=":")
    ax.set_title(f"{lab} ({ribu(len(a))} pasangan)")
    ax.set_xlabel("MMI ShakeMap")
axs[0].set_ylabel("Rata-rata MMI prediksi"); axs[0].legend(fontsize=7, frameon=False)
fig.tight_layout(); fig.savefig(OUT / "fig_validasi.pdf"); plt.close(fig)

# ── v4.1 numbers (p14 log and tables) ───────────────────────────────────────────────────────────────────────
L4 = (V2 / "2. log/p14_paparan_v41.log").read_text()
m = re.search(r"v4.1 quake pool 1990-01-01 to [\d-]+: ([\d,]+); regimes \{'intraslab': (\d+), 'antarmuka': (\d+), 'kerak': (\d+)\}", L4)
M("nGempaSatu", ribu(m.group(1).replace(",", ""))); M("nIntraslabSatu", ribu(m.group(2)))
M("nAntarmukaSatu", ribu(m.group(3))); M("nKerakSatu", ribu(m.group(4)))
m = re.search(r"sequences ([\d,]+) for [\d,]+ quakes; quakes in multi-quake sequences ([\d,]+)", L4)
M("nRangkaian", ribu(m.group(1).replace(",", ""))); M("nDalamRangkaian", ribu(m.group(2).replace(",", "")))
m = re.search(r"'M8.6 2005-03': (\d+)", L4); M("nRangkaianNias", m.group(1))
m = re.search(r"pairs with predicted MMI >= 5: ([\d,]+); >= 6: ([\d,]+)", L4)
M("nPasanganLimaSatu", ribu(m.group(1).replace(",", ""))); M("nPasanganEnamSatu", ribu(m.group(2).replace(",", "")))
SK = pd.read_csv(V2 / "5. output/tables/p14_skema_bh.csv")
for sk, nm in (("S1", "Satu"), ("S2", "Dua"), ("S3", "Tiga")):
    M(f"korSkema{nm}", kom(SK.set_index("skema").loc[sk, "korelasi_gempa_mu"], 3))
cr = SK[SK.skema.str.startswith("corr")].korelasi_gempa_mu
M("korAntarSkemaMin", kom(cr.min(), 3)); M("korAntarSkemaMax", kom(cr.max(), 3))
P4 = pd.read_parquet(V2 / "4. cleandata/p14_paparan_v41.parquet")
P2 = pd.read_parquet(V2 / "4. cleandata/p12_paparan_gmpe.parquet", columns=["uid", "wave", "MA"])
mm = P4.merge(P2, on=["uid", "wave"]).groupby("wave")[["Gempa", "MA"]].mean()
for w, nm in ((2005, "DuaRibuLima"), (2008, "DuaRibuDelapan")):
    M(f"naik{nm}", f"{100 * (mm.loc[w, 'Gempa'] / mm.loc[w, 'MA'] - 1):.0f}")
    M(f"rerata{nm}Lama", kom(mm.loc[w, "MA"], 3)); M(f"rerata{nm}Baru", kom(mm.loc[w, "Gempa"], 3))
for w, nm in ((2005, "Lima"), (2024, "DuaEmpat")):
    vc = P4[P4.wave == w].N15.clip(upper=3).value_counts().sort_index()
    for k, kk in zip([0, 1, 2, 3], ["Nol", "Satu", "Dua", "Tiga"]):
        M(f"frek{nm}{kk}", ribu(vc.get(float(k), 0)))
KZ = np.load(V2 / "4. cleandata/p15_kernel_v41.npz")                # D55: PGA of v4.1 pairs with MMI >= V
assert len(KZ["data"]) == int(re.search(r"pairs with predicted MMI >= 5: ([\d,]+)", L4).group(1).replace(",", ""))
M("pgaMedianSatu", kom(np.median(KZ["data"]), 3)); M("pgaPsembilanSatu", kom(np.quantile(KZ["data"], 0.9), 3))
(OUT / "angka.tex").write_text("\n".join(mac) + "\n")
log.info(f"written {len(mac)} macros, 2 tables, 2 figures to {OUT}")
