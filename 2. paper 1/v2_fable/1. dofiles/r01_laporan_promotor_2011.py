"""
r01_laporan_promotor_2011.py  (v2_fable; D120 report)
----------------------------
Tables and number macros for the rebuilt promotor report (quality_reports/laporan_promotor_2026-11-24/), read only
from the q06 outputs (2011-anchored units, nine staged indices), the D113 observed-intensity validation (p82_5_*) and
the q01-q04a QA tables. No estimation here. Stars: plain TWFE from the clustered t, recentred and IV from RI.
Output: quality_reports/laporan_promotor_2026-11-24/{tab_*.tex, angka.tex}; log 2. log/r01_laporan_promotor_2011.log
"""
import math
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
TAB = V2 / "5. output/tables"
OUT = V2 / "quality_reports/laporan_promotor_2026-11-24"
OLD = V2 / "quality_reports/laporan_promotor_2026-11-23b"
log = K.get_log("r01_laporan_promotor_2011")
M = {}


def f(x, d=2):
    s = f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace("-", "$-$") if s.startswith("-") else s


def hround(x, d=2):
    q = 10 ** d
    return math.copysign(math.floor(abs(x) * q + 0.5 + 1e-9) / q, x)


def ng(x):
    return f"{int(x):,}".replace(",", ".")


def bt(p):
    return "" if not np.isfinite(p) else "$^{***}$" if p < 0.01 else "$^{**}$" if p < 0.05 else "$^{*}$" if p < 0.10 else ""


def c(b, p):
    return f"{f(hround(b))}{bt(p)}"


R = pd.read_csv(TAB / "q06_1_model.csv")
LW = pd.read_csv(TAB / "q06_3_lowo.csv")
IV = pd.read_csv(TAB / "q06_2_iv.csv")
PL = pd.read_csv(TAB / "q06_4_plasebo.csv")
VA = pd.read_csv(TAB / "q06_5_validasi.csv").set_index("kode")
JG = pd.read_csv(TAB / "q06_6_jumlah_gempa.csv").set_index("kode")
KOR = pd.read_csv(TAB / "q06_kor.csv", index_col=0)
CAT = pd.read_csv(TAB / "q06_catatan.csv")
ORDER = ["PROM", "PROM_H", "PGA_R", "MMI_S", "PGA_RT", "PGA_S", "PGA_ZR", "MMI_A", "PGA_SM", "MMI_SM"]
LAB = {"PROM": "1. Indeks promotor (asli)", "PROM_H": "2. Indeks promotor + kedalaman", "PGA_R": "3. PGA GMPE, batuan",
       "MMI_S": "4. MMI GMPE", "PGA_RT": "5. PGA GMPE, batuan, ambang V", "PGA_S": "6. PGA GMPE, tanah setempat",
       "PGA_ZR": "7. PGA Zhao, batuan", "MMI_A": "8. MMI Allen", "PGA_SM": "9. PGA ShakeMap", "MMI_SM": "10. MMI ShakeMap"}


def grup(lines, ncol):
    """Group headers: indices 1-4 are the construction stages, 5-10 the comparisons (rows follow ORDER)."""
    assert len(lines) == len(ORDER)
    return ([f"\\multicolumn{{{ncol}}}{{l}}{{\\textit{{Tahap pembangunan indeks}}}} \\\\"] + lines[:4]
            + ["\\addlinespace", f"\\multicolumn{{{ncol}}}{{l}}{{\\textit{{Pembanding}}}} \\\\"] + lines[4:])


BASE = "PGA_R"


def row(df, k, sp, form, model="M1", koef="G"):
    x = df[(df.kode == k) & (df.spek == sp) & (df.bentuk == form) & (df.model == model) & (df.koef == koef)]
    assert len(x) == 1, (k, sp, form, model, koef, len(x))
    return x.iloc[0]


def cel(r):
    return c(r.b, r.p_bintang)


# ── T1 measurement validation and quake counts ───────────────────────────────────────────────────────────────
lines = []
for k in ORDER:
    v, j = VA.loc[k], JG.loc[k]
    lines.append(f"{LAB[k]} & {ng(j.gempa_menyumbang)} & {ng(j.satuan_pernah_terpapar)} & {f(100 * v.pangsa_positif, 0)} & "
                 f"{f(v.kor_PGA_SM)} & {f(v.kor_MMI_SM)} & {f(v.kor_PROM)} \\\\")
tab = ("\\begin{tabular}{lrrrccc}\n\\toprule\n & \\multicolumn{3}{c}{Cakupan} & \\multicolumn{3}{c}{Korelasi stok dengan} \\\\\n\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\n"
       "Indeks & Gempa & \\makecell{Satuan\\\\terpapar} & \\makecell{\\% satuan-\\\\sensus $>0$} & \\makecell{ShakeMap\\\\PGA} & \\makecell{ShakeMap\\\\MMI} & \\makecell{Indeks\\\\promotor} \\\\\n\\midrule\n"
       + "\n".join(grup([("\\rowcolor{blue!10} " if k == BASE else "") + l for k, l in zip(ORDER, lines)], 7)) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_validasi_stok.tex").write_text(tab)
WINS = ["2000-2011", "2011-2014", "2014-2018", "2018-2021", "2021-2024"]
lines = grup([f"{LAB[k]} & " + " & ".join(ng(JG.loc[k, f'gempa_{w}']) for w in WINS) + f" & {ng(JG.loc[k, 'rangkaian'])} \\\\" for k in ORDER], 7)
tab = ("\\begin{tabular}{lrrrrrr}\n\\toprule\nIndeks & \\makecell{2000--\\\\2011} & \\makecell{2011--\\\\2014} & \\makecell{2014--\\\\2018} & \\makecell{2018--\\\\2021} & "
       "\\makecell{2021--\\\\2024} & Rangkaian \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_jumlah_gempa.tex").write_text(tab)

# ── T2 observed-intensity validation (D113, p82) ─────────────────────────────────────────────────────────────
VT = pd.read_csv(TAB / "q08_validasi_scordilis/p82_5_validasi_titik.csv")
VT = VT[VT.himpunan == "utama (D104)"]
VP = pd.read_csv(TAB / "q08_validasi_scordilis/p82_5_pga.csv").set_index("kelompok")
sel = [("semua", "semua", "Semua"), ("rezim", "kerak", "Kerak dangkal"), ("rezim", "antarmuka", "Antarmuka"), ("rezim", "intraslab", "Intraslab"),
       ("kelas magnitudo (katalog)", "M>=7 gabungan", "$M\\ge7$")]
lines = []
for dim, kel, nm in sel:
    x = VT[(VT.dimensi == dim) & (VT.kelompok == kel)].iloc[0]
    lines.append(f"{nm} & {ng(x.n_pasangan)} & {ng(x.n_gempa)} & {f(x.mae_A)} & {f(x.mae_P)} & {f(x.bias_A)} & {f(x.bias_P)} \\\\")
tab = ("\\begin{tabular}{lrrcccc}\n\\toprule\n & & & \\multicolumn{2}{c}{Galat absolut rata-rata} & \\multicolumn{2}{c}{Bias (ramalan $-$ teramati)} \\\\\n"
       "\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}\nKelompok & Pasangan & Gempa & Allen & GMPE & Allen & GMPE \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_validasi_mmi.tex").write_text(tab)
a = VP.loc["semua (R <= 300 km)"]
b2 = VP.loc["pga teramati >= 0,02 g"]
M.update(vpN=ng(a.n_stasiun_gempa), vpG=ng(a.n_gempa), vpMed=f(a.median_pga_obs_g, 3), vpMaeP=f(a.mae_ln_P), vpBiasP=f(a.bias_ln_P),
         vpMaeSM=f(a.mae_ln_SM), vpBiasSM=f(a.bias_ln_SM), vpFak=f(math.exp(a.bias_ln_P), 1), vpKuatN=ng(b2.n_stasiun_gempa),
         vpKuatMaeP=f(b2.mae_ln_P), vpKuatBiasP=f(b2.bias_ln_P), vpKuatMaeSM=f(b2.mae_ln_SM))
x = VT[(VT.dimensi == "semua")].iloc[0]
M.update(vmN=ng(x.n_pasangan), vmG=ng(x.n_gempa), vmA=f(x.mae_A), vmP=f(x.mae_P))

# ── T3 M1 for every index ─────────────────────────────────────────────────────────────────────────────────────
lines = []
for k in ORDER:
    b1, b2_ = row(R, k, 1, "biasa"), row(R, k, 2, "biasa")
    r1, r2 = row(R, k, 1, "recentered"), row(R, k, 2, "recentered")
    iv = IV[(IV.sampel == "2011-2024") & (IV.spek == 2) & (IV.kode == k)].iloc[0]
    star = "$\\bigstar$\\," if k == BASE else ""
    lines.append(("\\rowcolor{blue!10} " if k == BASE else "") + f"{LAB[k]} & {cel(b1)} & {cel(b2_)} & {cel(r1)} & {star}{cel(r2)} & {f(r2.p_ri, 3)} & {c(iv.b_iv, iv.p_ri_nol)} \\\\")
tab = ("\\begin{tabular}{lcccccc}\n\\toprule\n & \\multicolumn{2}{c}{TWFE biasa} & \\multicolumn{3}{c}{\\emph{Recentered}} & IV \\\\\n\\cmidrule(lr){2-3}\\cmidrule(lr){4-6}\\cmidrule(lr){7-7}\n"
       "Indeks & (1) & (2) & (1) & (2) & $p$ RI (2) & (2) \\\\\n\\midrule\n" + "\n".join(grup(lines, 7)) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_m1.tex").write_text(tab)

# ── T4 M2 and M3, spec 2, recentred ───────────────────────────────────────────────────────────────────────────
lines = []
for k in ORDER:
    n2, l2 = row(R, k, 2, "recentered", "M2", "N"), row(R, k, 2, "recentered", "M2", "L")
    n3, l3, h3 = (row(R, k, 2, "recentered", "M3", z) for z in ("N", "L", "H"))
    lines.append(("\\rowcolor{blue!10} " if k == BASE else "") + f"{LAB[k]} & {cel(n2)} & {cel(l2)} & {cel(n3)} & {cel(l3)} & {cel(h3)} ({f(h3.p_ri, 2)}) \\\\")
tab = ("\\begin{tabular}{lccccc}\n\\toprule\n & \\multicolumn{2}{c}{Model 2} & \\multicolumn{3}{c}{Model 3} \\\\\n\\cmidrule(lr){2-3}\\cmidrule(lr){4-6}\n"
       "Indeks & Baru $N$ & Lama $L$ & Baru $N$ & Lama $L$ & $N\\times L$ ($p$ RI) \\\\\n\\midrule\n" + "\n".join(grup(lines, 6)) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_m23.tex").write_text(tab)

# ── T5 leave-one-wave-out and placebo, spec 2, recentred ─────────────────────────────────────────────────────
lines = []
SAMPS = ["2011-2024"] + [f"tanpa {w}" for w in (2011, 2014, 2018, 2021, 2024)]
for k in ORDER:
    cc = []
    for sn in SAMPS:
        r = LW[(LW.kode == k) & (LW.spek == 2) & (LW.bentuk == "recentered") & (LW.sampel == sn)].iloc[0]
        cc.append(cel(r))
    p = PL[(PL.kode == k) & (PL.spek == 2)].iloc[0]
    lines.append(("\\rowcolor{blue!10} " if k == BASE else "") + f"{LAB[k]} & " + " & ".join(cc) + f" & {c(p.b_plasebo, p.p_ri_plasebo)} \\\\")
tab = ("\\begin{tabular}{lccccccc}\n\\toprule\n & & \\multicolumn{5}{c}{Tanpa sensus} & \\\\\n\\cmidrule(lr){3-7}\n"
       "Indeks & Semua & 2011 & 2014 & 2018 & 2021 & 2024 & \\makecell{\\emph{Placebo}\\\\gempa depan} \\\\\n\\midrule\n" + "\n".join(grup(lines, 8)) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_lowo.tex").write_text(tab)

# ── macros: main estimate and key numbers ────────────────────────────────────────────────────────────────────
u2 = row(R, BASE, 2, "recentered")
u1 = row(R, BASE, 1, "recentered")
ub2 = row(R, BASE, 2, "biasa")
iv = IV[(IV.sampel == "2011-2024") & (IV.spek == 2) & (IV.kode == BASE)].iloc[0]
td = LW[(LW.kode == BASE) & (LW.spek == 2) & (LW.bentuk == "recentered") & (LW.sampel == "tanpa 2021")].iloc[0]
pb = PL[(PL.kode == BASE) & (PL.spek == 2)].iloc[0]
h3 = row(R, BASE, 2, "recentered", "M3", "H")
n2, l2 = row(R, BASE, 2, "recentered", "M2", "N"), row(R, BASE, 2, "recentered", "M2", "L")
lw = LW[(LW.spek == 2) & (LW.bentuk == "recentered") & (LW.sampel == "tanpa 2021")]
lwother = LW[(LW.spek == 2) & (LW.bentuk == "recentered") & LW.sampel.isin(["tanpa 2011", "tanpa 2014", "tanpa 2018", "tanpa 2024"]) & (LW.kode == BASE)]
M.update(utB=c(u2.b, u2.p_ri), utP=f(u2.p_ri, 3), utLo=f(hround(u2.b - u2.ri_q95)), utHi=f(hround(u2.b + u2.ri_q95)),
         utPct=f(100 * u2.b / u2.rata_y, 0), utY=f(u2.rata_y, 2), utSd=f(u2.sd_x, 3), utBs=c(u1.b, u1.p_ri), utPs=f(u1.p_ri, 3),
         utBiasa=c(ub2.b, ub2.p_t_kab), utBiasaP=f(ub2.p_t_kab, 3), utIv=c(iv.b_iv, iv.p_ri_nol), utPi=f(iv.pi, 3), utF=ng(round(iv.F_kab)),
         utTd=c(td.b, td.p_ri), utTdP=f(td.p_ri, 3), utPl=c(pb.b_plasebo, pb.p_ri_plasebo), utPlP=f(pb.p_ri_plasebo, 3),
         utH=c(h3.b, h3.p_ri), utHp=f(h3.p_ri, 3), utN=c(n2.b, n2.p_ri), utNp=f(n2.p_ri, 3), utL=c(l2.b, l2.p_ri), utLp=f(l2.p_ri, 3),
         utKab=ng(u2.n_kab), utPop=ng(u2.n_satuan), lwMin=f(lw.p_ri.min(), 2), lwMax=f(lw.p_ri.max(), 2),
         lwOthMin=f(hround(lwother.b.min())), lwOthMax=f(hround(lwother.b.max())),
         korBaseSM=f(VA.loc[BASE, "kor_PGA_SM"]), korBaseSMm=f(VA.loc[BASE, "kor_MMI_SM"]), korPromSM=f(VA.loc["PROM", "kor_PGA_SM"]),
         korMmiSM=f(VA.loc["MMI_S", "kor_MMI_SM"]), korBaseProm=f(VA.loc[BASE, "kor_PROM"]),
         nPlasSig=str(int((PL[PL.spek == 2].p_ri_plasebo < 0.10).sum())), nIdx=str(len(ORDER)),
         nSigRec=str(int((R[(R.model == "M1") & (R.spek == 2) & (R.bentuk == "recentered")].p_ri < 0.10).sum())),
         nSigBiasa=str(int((R[(R.model == "M1") & (R.spek == 2) & (R.bentuk == "biasa")].p_t_kab < 0.10).sum())),
         nSigTd=str(int((lw.p_ri < 0.10).sum())))
sh = CAT[CAT.butir == "pangsa PGA dari pasangan MMI < V"].nilai.iloc[0]          # "batuan 0.8564; tanah setempat 0.8325"
pb_, ps_ = (float(z.split()[-1]) for z in sh.split(";"))
M.update(pangsaBatu=f(100 * pb_, 0), pangsaTanah=f(100 * ps_, 0))
t4 = row(R, "PGA_RT", 2, "recentered")
M.update(thrB=c(t4.b, t4.p_ri), thrP=f(t4.p_ri, 3))
lwo_b = LW[(LW.kode == BASE) & (LW.spek == 2) & (LW.bentuk == "recentered")]
M.update(lwOthPmax=f(lwo_b[lwo_b.sampel.isin(["tanpa 2011", "tanpa 2014", "tanpa 2018", "tanpa 2024"])].p_ri.max(), 3),
         plMin=f(hround(PL[PL.spek == 2].b_plasebo.min())), plMax=f(hround(PL[PL.spek == 2].b_plasebo.max())),
         plPmin=f(PL[PL.spek == 2].p_ri_plasebo.min(), 2), plNeg=str(int((PL[PL.spek == 2].b_plasebo < 0).sum())))
for k in ("PGA_R", "PGA_S", "PGA_ZR"):
    M[f"nPas{k.replace('_', '')}"] = ng(JG.loc[k, "pasangan_satuan_gempa"])


# ── D121: strong/weak decomposition of index 3, MDE, identifying-variation shares ─────────────────────────────
DK = pd.read_csv(TAB / "q07_1_dekomposisi.csv")


def dk(sn, sp, form, koef):
    x = DK[(DK.sampel == sn) & (DK.spek == sp) & (DK.bentuk == form) & DK.koef.str.startswith(koef)]
    assert len(x) == 1, (sn, sp, form, koef)
    return x.iloc[0]


for nm, k in (("Kuat", "kuat"), ("Lemah", "lemah")):
    r = dk("2011-2024", 2, "recentered", k)
    M[f"dk{nm}"], M[f"dk{nm}P"] = c(r.b, r.p_ri), f(r.p_ri, 3)
    r = dk("tanpa 2021", 2, "recentered", k)
    M[f"dk{nm}Td"], M[f"dk{nm}TdP"] = c(r.b, r.p_ri), f(r.p_ri, 3)
M["dkKor"] = f(dk("2011-2024", 2, "recentered", "kuat").kor_xs)
x = R[(R.model == "M1") & (R.bentuk == "recentered") & (R.spek == 2)].set_index("kode")
mde = (100 * 2.8 * x.ri_sd_nol / x.rata_y)
lines = []
for k in ORDER:
    v = VA.loc[k]
    lines.append(("\\rowcolor{blue!10} " if k in (BASE, "PGA_RT") else "") + f"{LAB[k]} & {f(v.kor_PGA_SM)} & {f(v.kor_MMI_SM)} & {f(mde[k], 0)} & {c(x.loc[k, 'b'], x.loc[k, 'p_ri'])} \\\\")
tab = ("\\begin{tabular}{lcccc}\n\\toprule\n & \\multicolumn{2}{c}{Korelasi stok dengan ShakeMap} & & \\\\\n\\cmidrule(lr){2-3}\n"
       "Indeks & PGA & MMI & MDE (\\% rata-rata) & Model 1, (2), \\emph{recentered} \\\\\n\\midrule\n" + "\n".join(grup(lines, 5)) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_pilih.tex").write_text(tab)
M.update(mdeBase=f(mde[BASE], 0), mdeThr=f(mde["PGA_RT"], 0), mdeMmi=f(mde["MMI_S"], 0), korThrSMm=f(VA.loc["PGA_RT", "kor_MMI_SM"]),
         korThrSM=f(VA.loc["PGA_RT", "kor_PGA_SM"]), korMmiSMp=f(VA.loc["MMI_S", "kor_PGA_SM"]), mmiB=c(x.loc["MMI_S", "b"], x.loc["MMI_S", "p_ri"]),
         mmiP=f(x.loc["MMI_S", "p_ri"], 3))
# identifying-variation shares of index 3 (no outcome): spec-2 FE on recentred strong and weak parts
Q6P = pd.read_parquet(V2 / "4. cleandata/q06_indeks_2011.parquet")
SA = pd.read_parquet(V2 / "4. cleandata/q01_satuan_2011.parquet")[["unit11_id", "prov"]]
Q6P = Q6P.merge(SA, on="unit11_id").sort_values(["unit11_id", "wave"])
un = Q6P.unit11_id.unique()
pidx = np.unique(Q6P.groupby("unit11_id").prov.first().reindex(un).astype(str).to_numpy(), return_inverse=True)[1]


def arr(cn):
    return Q6P.pivot(index="unit11_id", columns="wave", values=cn).reindex(un).to_numpy()


def fe2(A):
    r_ = A - A.mean(1, keepdims=True)
    pm = np.vstack([np.bincount(pidx, r_[:, j]) / np.bincount(pidx) for j in range(A.shape[1])]).T
    return r_ - pm[pidx]


st_ = fe2(arr("G_PGA_RT") - arr("mu_G_PGA_RT")).ravel()
tot_ = fe2(arr("G_PGA_R") - arr("mu_G_PGA_R")).ravel()
wk_ = tot_ - st_
M.update(vsKuat=f(100 * st_.var() / tot_.var(), 0), vsLemah=f(100 * wk_.var() / tot_.var(), 0),
         vsKov=f(100 * 2 * np.cov(st_, wk_)[0, 1] / tot_.var(), 0), vsLevel=f(100 * (1 - arr("G_PGA_RT").mean() / arr("G_PGA_R").mean()), 0))

# ── figure: actual versus expected exposure (index 3 and index 5), no outcome ───────────────────────────────
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.2))
for ax, (kd, judul) in zip(axs, (("PGA_R", "Indeks 3: PGA GMPE, batuan"), ("PGA_RT", "Indeks 5: PGA GMPE, batuan, ambang V"))):
    xg, mg = Q6P[f"G_{kd}"].to_numpy(), Q6P[f"mu_G_{kd}"].to_numpy()
    r2 = np.corrcoef(xg, mg)[0, 1] ** 2
    hb = ax.hexbin(mg, xg, gridsize=60, bins="log", cmap="Blues", mincnt=1, linewidths=0)
    lim = [0, max(np.quantile(xg, 0.999), np.quantile(mg, 0.999))]
    ax.plot(lim, lim, "k--", lw=1)
    ax.set_xlim(lim), ax.set_ylim(lim)
    ax.set_xlabel("Paparan harapan $\\mu_{it}$ (g)"), ax.set_ylabel("Paparan aktual $G_{it}$ (g)")
    ax.set_title(f"{judul}\n$R^2$ = {r2:.2f}".replace(".", ","), fontsize=10)
    M[f"rDua{'Tiga' if kd == 'PGA_R' else 'Lima'}"] = f(r2)
fig.colorbar(hb, ax=axs, shrink=0.8, label="jumlah satuan-sensus (log)")
fig.savefig(OUT / "fig_aktual_harapan.pdf", bbox_inches="tight")
plt.close(fig)
# ── D121a equality test and D123 package (q07 per-g rows, q09) ───────────────────────────────────────────────
r = DK[(DK.sampel == "2011-2024") & (DK.spek == 2) & (DK.bentuk == "recentered, per 1 g")].set_index("koef")
M.update(dkKuatG=f(hround(r.loc["kuat (MMI >= V)", "b"])), dkLemahG=f(hround(r.loc["lemah (MMI < V)", "b"])),
         dkSelG=c(r.loc["selisih lemah - kuat", "b"], r.loc["selisih lemah - kuat", "p_ri"]), dkSelP=f(r.loc["selisih lemah - kuat", "p_ri"], 3))
Q9 = pd.read_csv(TAB / "q09_1_hasil.csv")
Q9R = pd.read_csv(TAB / "q09_2_rangkaian.csv")


def q9(model, koef, sp="spek2", form="recentered"):
    x = Q9[(Q9.model == model) & (Q9.koef == koef) & (Q9.spek == sp) & (Q9.bentuk == form)]
    assert len(x) == 1, (model, koef, sp, form, len(x))
    return x.iloc[0]


def c9(r_):
    return c(r_.b, r_.p_bintang)


i3 = row(R, "PGA_R", 2, "recentered")
i4 = row(R, "MMI_S", 2, "recentered")
lines = [f"PGA GMPE, batuan, tanpa ambang, jarak $\\le$ {d_} km & {c9(q9(f'R{d_}', f'R{d_}', 'spek1'))} & {c9(q9(f'R{d_}', f'R{d_}'))} \\\\" for d_ in (100, 200, 300)]
lines += ["\\addlinespace",
          f"MMI GMPE, batuan referensi, ambang V & {c9(q9('MMI_R5', 'MMI_R5', 'spek1'))} & {c9(q9('MMI_R5', 'MMI_R5'))} \\\\",
          f"MMI GMPE, tanah setempat, ambang IV & {c9(q9('MMI_S4', 'MMI_S4', 'spek1'))} & {c9(q9('MMI_S4', 'MMI_S4'))} \\\\",
          f"MMI GMPE, tanah setempat, ambang V (indeks 4) & {cel(row(R, 'MMI_S', 1, 'recentered'))} & {cel(i4)} \\\\",
          f"MMI GMPE, tanah setempat, ambang VI & {c9(q9('MMI_S6', 'MMI_S6', 'spek1'))} & {c9(q9('MMI_S6', 'MMI_S6'))} \\\\"]
tab = ("\\begin{tabular}{lcc}\n\\toprule\nVarian & (1) & (2) \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_d123_ukuran.tex").write_text(tab)
BINS = [("0-1", "0--1 tahun"), ("1-3", "1--3 tahun"), ("3-6", "3--6 tahun"), ("6-99", "lebih dari 6 tahun")]
lines = [f"{lab} & {c9(q9('R300 umur', f'R300 umur {b}'))} & {c9(q9('RT umur', f'RT umur {b}'))} \\\\" for b, lab in BINS]
tab = ("\\begin{tabular}{lcc}\n\\toprule\nUmur gempa pada awal pencacahan & Indeks 3 & Indeks 5 \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_d123_umur.tex").write_text(tab)
T21 = [("Model 1 (spesifikasi utama)", None), ("+ kuintil penduduk 2011 $\\times$ gelombang", "d1 penduduk"), ("+ kuintil kepadatan 2011 $\\times$ gelombang", "d2 kepadatan"),
       ("+ perkelahian massal 2011 $\\times$ gelombang", "d3 konflik 2011"), ("FE kabupaten $\\times$ gelombang", "d4 kabupaten x gelombang"),
       ("Luaran tanpa perkelahian yang hanya antarpelajar", "d6 tanpa antarpelajar")]
lines = []
for lab, key in T21:
    if key is None:
        a_, b_ = cel(i3), cel(row(R, "PGA_RT", 2, "recentered"))
    else:
        a_, b_ = c9(q9(f"R300 {key}", "R300")), c9(q9(f"RT {key}", "RT"))
    lines.append(f"{lab} & {a_} & {b_} \\\\")
lines += ["\\addlinespace", f"Dengan interaksi: stok & {c9(q9('R300 d5 interaksi 2021', 'R300'))} & {c9(q9('RT d5 interaksi 2021', 'RT'))} \\\\",
          f"\\quad stok $\\times$ sensus 2021 & {c9(q9('R300 d5 interaksi 2021', 'R300 x 2021'))} & {c9(q9('RT d5 interaksi 2021', 'RT x 2021'))} \\\\"]
tab = ("\\begin{tabular}{lcc}\n\\toprule\nVarian & Indeks 3 & Indeks 5 \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_d123_2021.tex").write_text(tab)
lines = []
for _, rr in Q9R.iterrows():
    s_ = int(rr.rangkaian)
    nm_ = rr.gempa_terbesar.split(" (")[0].replace("Mw", "$M_w$~").replace(".", ",")
    lines.append(f"{nm_} & {f(100 * rr.pangsa_guncangan_baru_indeks5, 1)} & {c9(q9(f'R300 tanpa rangkaian {s_}', f'R300 tanpa {s_}'))} & {c9(q9(f'RT tanpa rangkaian {s_}', f'RT tanpa {s_}'))} \\\\")
tab = ("\\begin{tabular}{lccc}\n\\toprule\nRangkaian yang dibuang (gempa terbesar) & \\makecell{Pangsa guncangan\\\\baru indeks 5 (\\%)} & Indeks 3 & Indeks 5 \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_d123_rangkaian.tex").write_text(tab)
lo3 = Q9[Q9.model.str.startswith("R300 tanpa rangkaian")]
lo5 = Q9[Q9.model.str.startswith("RT tanpa rangkaian")]
M.update(rSeratus=c9(q9("R100", "R100")), rDuaratus=c9(q9("R200", "R200")), mmiBatu=c9(q9("MMI_R5", "MMI_R5")), mmiEmpat=c9(q9("MMI_S4", "MMI_S4")),
         mmiEnam=c9(q9("MMI_S6", "MMI_S6")), umNolSatu=c9(q9("R300 umur", "R300 umur 0-1")), umSatuTiga=c9(q9("R300 umur", "R300 umur 1-3")),
         umTigaEnam=c9(q9("R300 umur", "R300 umur 3-6")), umEnamPlus=c9(q9("R300 umur", "R300 umur 6-99")),
         tdKab=c9(q9("R300 d4 kabupaten x gelombang", "R300")), tdKabP=f(q9("R300 d4 kabupaten x gelombang", "R300").p_ri, 3),
         tdIntUt=c9(q9("R300 d5 interaksi 2021", "R300")), tdInt=c9(q9("R300 d5 interaksi 2021", "R300 x 2021")), tdIntP=f(q9("R300 d5 interaksi 2021", "R300 x 2021").p_ri, 3),
         tdIntLima=c9(q9("RT d5 interaksi 2021", "RT x 2021")), tdKonf=c9(q9("R300 d3 konflik 2011", "R300")), tdStu=c9(q9("R300 d6 tanpa antarpelajar", "R300")),
         tdPend=c9(q9("R300 d1 penduduk", "R300")), tdKep=c9(q9("R300 d2 kepadatan", "R300")),
         loTigaMin=f(hround(lo3.b.min())), loTigaMax=f(hround(lo3.b.max())), loTigaP=f(lo3.p_ri.max(), 3),
         loLimaMin=f(hround(lo5.b.min())), loLimaMax=f(hround(lo5.b.max())), loTopNama=Q9R.gempa_terbesar.iloc[0].split(" (")[0].replace("Mw", "$M_w$~").replace(".", ","),
         loTopPangsa=f(100 * Q9R.pangsa_guncangan_baru_indeks5.iloc[0], 0))
# IV: approximate RI band of the IV coefficient = (reduced form +/- q95) / first stage
ivr = IV[(IV.sampel == "2011-2024") & (IV.spek == 2) & (IV.kode == BASE)].iloc[0]
M.update(ivLo=f(hround((i3.b - i3.ri_q95) / ivr.pi)), ivHi=f(hround((i3.b + i3.ri_q95) / ivr.pi)))

# village illustration: the D117 table with neutral labels
t = (OLD / "tab_contoh_desa_jenis.tex").read_text().replace("& PuSGeN &", "& GMPE &")
(OUT / "tab_contoh_desa_jenis.tex").write_text(t)
shutil.copy(OLD / "fig_penampang.pdf", OUT / "fig_penampang.pdf")
(OUT / "angka.tex").write_text("% generated by 1. dofiles/r01_laporan_promotor_2011.py\n" + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
for k, v in M.items():
    log.info(f"  {k} = {v}")
log.info("# r01 done")
