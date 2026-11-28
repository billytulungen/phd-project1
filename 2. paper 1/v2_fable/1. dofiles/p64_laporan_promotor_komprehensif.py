"""
p64_laporan_promotor_komprehensif.py  (v2_fable; comprehensive report to the promotor, 23 Nov 2026; reads outputs only)
------------------------------------
Builds the numbers, tables and figures of quality_reports/laporan_promotor_2026-11-23b/ (LaTeX, Indonesian):
 - runs p61 (explanation assets: earthquake types, Allen worked examples, stock example, ShakeMap coverage,
   outcome-free validation) with its output folder redirected here;
 - ranking example of the promotor formula versus the Allen IPE (two invented quakes);
 - Allen index on the data (p62, D95): descriptives, sequence shares, MDE;
 - regression comparison of six exposure measures (p69_banding_enam.csv, schedule v2, D100);
 - copies the map figure of p62.
RI confidence-set bounds lie on a 0.005 grid and are rounded OUTWARD to two decimals (lower bound down, upper up).
Input : 1. dofiles/p61_penjelasan_allen.py (executed); 5. output/tables/{p69_deskripsi, p69_rangkaian, p69_g2,
        p69_banding_enam, p69_korelasi_promotor, p69_deskripsi_promotor, p70_*, p71_*, p72_*, p73_*, p74_*, p75_*, p76_*, p77_*, p78_*, p79_*, p80_*, p81_*, p82_*, p83_*}.csv (schedule v2, D100-D114);
        5. output/figures/p69_peta_allen.pdf
Output: quality_reports/laporan_promotor_2026-11-23b/{angka.tex (p61), angka2.tex, tab_*.tex, fig_*.pdf};
        2. log/p64_laporan_promotor_komprehensif.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p64_laporan_promotor_komprehensif.py"
"""
import logging
import math
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
TAB = V2 / "5. output/tables"
OUT = V2 / "quality_reports/laporan_promotor_2026-11-23b"
OUT.mkdir(exist_ok=True)

# ── 1. p61 assets, written into this folder ─────────────────────────────────────────────────────────────────
src = (V2 / "1. dofiles/p61_penjelasan_allen.py").read_text()
old = 'OUT = V2 / "quality_reports/penjelasan_indeks_allen_2026-11-23"'
assert src.count(old) == 1
src = src.replace(old, 'OUT = V2 / "quality_reports/laporan_promotor_2026-11-23b"')
src = src.replace('"2. log/p61_penjelasan_allen.log"', '"2. log/p64_laporan_promotor_komprehensif.log"')
NS: dict = {"__name__": "p61_in_p64"}
exec(compile(src, "p61", "exec"), NS)
log, f, n0, ipe = NS["log"], NS["f"], NS["n0"], NS["ipe"]
log.info("p61 assets regenerated in " + str(OUT))


def lo2(x: float) -> str:
    """Lower bound of a confidence set rounded outward (down) to 2 decimals."""
    return f(math.floor(round(x * 100, 6)) / 100)


def hi2(x: float) -> str:
    """Upper bound rounded outward (up) to 2 decimals."""
    return f(math.ceil(round(x * 100, 6)) / 100)


M: dict[str, str] = {}


def bt(p: float) -> str:
    """Significance stars from the RI p-value (Billy, 23 Nov 2026, promotor report only): * 10%, ** 5%, *** 1%."""
    return "$^{***}$" if p < 0.01 else "$^{**}$" if p < 0.05 else "$^{*}$" if p < 0.10 else ""

# ── 2. ranking example: promotor M/r^2 versus Allen MMI (two invented crustal quakes, depth 10 km) ─────────────
EX = [("A", 5.0, 20.0, 10.0), ("B", 7.0, 60.0, 10.0)]
rows, vals = [], {}
for n, m, e, h in EX:
    r = math.hypot(e, h)
    prom = m / r ** 2
    i = float(ipe(np.array([m]), np.array([r]))[0])
    vals[n] = (prom, i, max(0.0, i - 5.0), r)
    rows.append(f"{n} & {f(m, 0)} & {f(e, 0)} & {f(h, 0)} & {f(r, 1)} & {f(prom, 4)} & {f(i, 1)} & {f(max(0.0, i - 5.0), 2)} \\\\")
rows.append(f"\\addlinespace\nNisbah A/B & & & & & {f(vals['A'][0] / vals['B'][0], 1)} & & "
            f"{'--' if vals['B'][2] == 0 else f(vals['A'][2] / vals['B'][2], 2)} \\\\")
tab = ("\\begin{tabular}{lrrrrrrr}\n\\toprule\nGempa & $M$ & \\makecell{Jarak\\\\episentrum (km)} & \\makecell{Kedalaman\\\\(km)} & "
       "\\makecell{\\emph{Hypocentral}\\\\\\emph{distance} (km)} & \\makecell{Indeks promotor\\\\$M/r^2$ (km$^{-2}$)} & "
       "\\makecell{MMI Allen} & \\makecell{Tambahan indeks Allen\\\\(poin MMI)} \\\\\n\\midrule\n" + "\n".join(rows)
       + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_peringkat.tex").write_text(tab)
log.info("ranking example:\n" + tab)
M.update(pkPromA=f(vals["A"][0], 4), pkPromB=f(vals["B"][0], 4), pkRasio=f(vals["A"][0] / vals["B"][0], 1),
         pkMmiA=f(vals["A"][1], 1), pkMmiB=f(vals["B"][1], 1), pkTambahB=f(vals["B"][2], 2),
         pkRA=f(vals["A"][3], 1), pkRB=f(vals["B"][3], 1))

# ── 3. Allen index on the data (p62, D95) ──────────────────────────────────────────────────────────────────
DS = pd.read_csv(TAB / "p69_deskripsi.csv")
RG = pd.read_csv(TAB / "p69_rangkaian.csv")
G2 = pd.read_csv(TAB / "p69_g2.csv").set_index(["spek", "koef"])
log.info("p62_deskripsi columns: " + str(DS.columns.tolist()))
log.info("p62_rangkaian columns: " + str(RG.columns.tolist()))
log.info("p62_deskripsi:\n" + DS.to_string())
log.info("p62_rangkaian:\n" + RG.to_string())
mde = lambda sp, k: G2.loc[(sp, k)]  # noqa: E731
dv = DS[DS.sel == "V"].iloc[0]
rg = lambda sp, c: RG[(RG.sel == "V") & (RG.spek == sp) & (RG.komponen == c)].iloc[0]  # noqa: E731
M.update(dPos=f(100 * dv.pangsa_z_pos, 0), dUlangPos=f(100 * dv.pangsa_zulang_pos, 0),
         dPangsaUlang=f(100 * dv.pangsa_indeks_zulang, 0), dGempa=n0(dv.n_gempa_menyumbang),
         dRangkaian=n0(dv.n_rangkaian_menyumbang), dNaikUlang=f(100 * dv.pangsa_satuan_zulang_naik, 0),
         dPraTotal=f(100 * rg("1_FE", "total").pangsa_rangkaian_sebelum_2011, 0),
         dPraUlang=f(100 * rg("1_FE", "ulang").pangsa_rangkaian_sebelum_2011, 0),
         dPraTotalProv=f(100 * rg("2_ProvGel", "total").pangsa_rangkaian_sebelum_2011, 0),
         dPraUlangProv=f(100 * rg("2_ProvGel", "ulang").pangsa_rangkaian_sebelum_2011, 0),
         dEfTotal=f(rg("1_FE", "total").n_efektif_varians, 0), dNinetyTotal=str(int(rg("1_FE", "total").n_untuk_90pct)))
rows = []
for k, lab in (("beta_total", "Indeks total"), ("beta_max", "Rangkaian terbesar ($z^{\\max}$)"),
               ("beta_ulang", "Gempa berulang ($z^{\\text{ulang}}$)")):
    a, b = mde("1_FE", k), mde("2_ProvGel", k)
    rows.append(f"{lab} & {f(a.mde_pp)} & {f(a.mde_pct, 0)}\\% & {f(b.mde_pp)} & {f(b.mde_pct, 0)}\\% \\\\")
tab = ("\\begin{tabular}{lrrrr}\n\\toprule\n & \\multicolumn{2}{c}{(1) FE desa + gelombang} & "
       "\\multicolumn{2}{c}{(2) FE desa + provinsi $\\times$ gelombang} \\\\\n\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\n"
       "Koefisien & MDE (pp) & \\% rata-rata & MDE (pp) & \\% rata-rata \\\\\n\\midrule\n" + "\n".join(rows)
       + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_mde_allen.tex").write_text(tab)
log.info("MDE Allen:\n" + tab)
M.update(mdeAllenTotal=f(mde("1_FE", "beta_total").mde_pct, 0), mdeAllenTotalProv=f(mde("2_ProvGel", "beta_total").mde_pct, 0),
         mdeAllenUlang=f(mde("1_FE", "beta_ulang").mde_pct, 0), mdeAllenUlangProv=f(mde("2_ProvGel", "beta_ulang").mde_pct, 0),
         rataY=f(mde("1_FE", "beta_total").rata_y, 2))

# ── 4. regression comparison (p63_banding_empat.csv) ────────────────────────────────────────────────────────
BD = pd.read_csv(TAB / "p69_banding_enam.csv")
assert len(BD) == 12 and (BD.n_satuan == 17505).all() and (BD.ri_tepi_grid == 0).all()
NM = {"MMI ShakeMap": "MMI ShakeMap", "Promotor dengan kedalaman": "Promotor, dengan kedalaman",
      "Promotor tanpa kedalaman": "Promotor, tanpa kedalaman", "PGA (usulan p59)": "PGA Zhao",
      "Allen V": "\\textbf{Allen, ambang V (utama)}", "Allen VI": "Allen, ambang VI"}
SPL = {"1_FE": "(1) \\emph{Fixed effects} desa + gelombang", "2_ProvGel": "(2) \\emph{Fixed effects} desa + provinsi $\\times$ gelombang"}
lines = []
for sp in ("1_FE", "2_ProvGel"):
    lines.append(f"\\multicolumn{{8}}{{l}}{{\\textit{{{SPL[sp]}}}}} \\\\")
    for _, r in BD[BD.spek == sp].iterrows():
        lines.append(("\\rowcolor{blue!10}" if r.indeks == "Allen V" else "") + f"\\quad {NM[r.indeks]} & {f(r.b)}{bt(r.p_ri)} & {f(r.pct_rata, 0)} & [{f(r.lo_kab)}; {f(r.hi_kab)}] & "
                     f"[{lo2(r.lo_ri)}; {hi2(r.hi_ri)}] & {f(r.p_ri, 3)} & {f(r.plasebo_b)}{bt(r.plasebo_p_ri)} ({f(r.plasebo_p_ri, 2)}) & "
                     f"{f(r.mde_pct, 0)}\\% \\\\")
    lines.append("\\addlinespace")
tab = ("\\begin{tabular}{lrrllrrr}\n\\toprule\nIndeks & $\\hat\\beta$ (pp) & \\makecell{\\% rata-\\\\rata} & "
       "\\makecell{CI 95\\%\\\\\\emph{cluster} kab.} & \\makecell{\\emph{Confidence}\\\\\\emph{set} RI 95\\%} & $p$ RI & "
       "\\makecell{\\emph{Placebo}\\\\$\\hat\\beta$ ($p$ RI)} & MDE \\\\\n\\midrule\n" + "\n".join(lines[:-1])
       + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_banding.tex").write_text(tab)
log.info("comparison:\n" + tab)
g = lambda idx, sp: BD[(BD.indeks == idx) & (BD.spek == sp)].iloc[0]  # noqa: E731
a1, a2, a61, a62 = g("Allen V", "1_FE"), g("Allen V", "2_ProvGel"), g("Allen VI", "1_FE"), g("Allen VI", "2_ProvGel")
M.update(alB=f(a1.b), alPct=f(-a1.pct_rata, 0), alP=f(a1.p_ri, 3), alLo=lo2(a1.lo_ri), alHi=hi2(a1.hi_ri),
         alKabLo=f(a1.lo_kab), alKabHi=f(a1.hi_kab),
         alProvB=f(a2.b), alProvP=f(a2.p_ri, 3), alProvLo=lo2(a2.lo_ri), alProvHi=hi2(a2.hi_ri),
         alViB=f(a61.b), alViP=f(a61.p_ri, 3), alViProvP=f(a62.p_ri, 3),
         alPlB=f(a1.plasebo_b), alPlP=f(a1.plasebo_p_ri, 2),
         alProvPlB=f(g("Allen V", "2_ProvGel").plasebo_b), alProvPlP=f(g("Allen V", "2_ProvGel").plasebo_p_ri, 2),
         plMinP=f(BD.plasebo_p_ri.min(), 2), nNeg=str(int((BD.b < 0).sum())), nPlNeg=str(int((BD.plasebo_b < 0).sum())),
         nKab=str(int(BD.n_kab.iloc[0])), nSatuanBd=n0(BD.n_satuan.iloc[0]),
         promB=f(g("Promotor dengan kedalaman", "1_FE").b), promP=f(g("Promotor dengan kedalaman", "1_FE").p_ri, 3),
         promTkB=f(g("Promotor tanpa kedalaman", "1_FE").b), promTkP=f(g("Promotor tanpa kedalaman", "1_FE").p_ri, 3),
         promTkProvB=f(g("Promotor tanpa kedalaman", "2_ProvGel").b), promTkProvP=f(g("Promotor tanpa kedalaman", "2_ProvGel").p_ri, 3),
         promProvB=f(g("Promotor dengan kedalaman", "2_ProvGel").b), promProvP=f(g("Promotor dengan kedalaman", "2_ProvGel").p_ri, 3),
         nIndeks=str(BD.indeks.nunique()), nSel=str(len(BD)),
         smB=f(g("MMI ShakeMap", "1_FE").b), smP=f(g("MMI ShakeMap", "1_FE").p_ri, 3),
         pgaB=f(g("PGA (usulan p59)", "1_FE").b), pgaP=f(g("PGA (usulan p59)", "1_FE").p_ri, 3))

KR = pd.read_csv(TAB / "p69_korelasi_promotor.csv").set_index("terhadap")
M.update(korTkShake=f(KR.loc["shakemap"].pearson_mentah), korTkAllen=f(KR.loc["allen_V"].pearson_mentah),
         korTkDengan=f(KR.loc["promotor_dengan_kedalaman"].pearson_mentah))
DK = pd.read_csv(TAB / "p69_deskripsi_promotor.csv")
log.info("p65_deskripsi:\n" + DK.to_string())
# ── audit 23 Nov: numbers needed for the revised text ───────────────────────────────────────────────────────
rp = rg("2_ProvGel", "total")
M.update(dEfTotalProv=f(rp.n_efektif_varians, 0), dBesarProvPct=f(100 * rp.pangsa_terbesar, 0))
PA = pd.read_csv(TAB / "p60_pasangan.csv")
pa = lambda mdl, c: float(PA[(PA.sampel == "semua pasangan") & (PA.kelompok == "semua") & (PA.model == mdl)][c].iloc[0])  # noqa: E731
M.update(maeAllen=f(pa("opsi2", "mae")), maePga=f(pa("usulan", "mae")), fAllen=f(pa("opsi2", "f1_V")),
         fPga=f(pa("usulan", "f1_V")), presAllen=f(pa("opsi2", "presisi_V")))
MO = pd.read_csv(TAB / "p60_monoton.csv")
mo = lambda rz: f(100 * float(MO[(MO.indeks == "usulan") & (MO.rezim == rz) & MO.arah.str.startswith("kedalaman")].pangsa_naik.iloc[0]), 0)  # noqa: E731
M.update(moPgaAntar=mo("antarmuka"), moPgaIntra=mo("intraslab"))
M.update(mdePgaSatu=f(g("PGA (usulan p59)", "1_FE").mde_pct, 0), mdePgaDua=f(g("PGA (usulan p59)", "2_ProvGel").mde_pct, 0))
SK = pd.read_csv(TAB / "p70_c3_skema.csv").set_index("baris")
M.update(skSatuA=f(SK.loc["D87 beta_total S1 1_FE"].mde_pct, 0), skSatuB=f(SK.loc["D87 beta_total S1 2_ProvGel"].mde_pct, 0),
         skDuaA=f(SK.loc["D87 beta_total S2 1_FE"].mde_pct, 0), skDuaB=f(SK.loc["D87 beta_total S2 2_ProvGel"].mde_pct, 0))
C1 = pd.read_csv(TAB / "p70_c1_mde.csv")
c1 = lambda sp, k, sat: float(C1[(C1.spek == sp) & (C1.koef == k) & C1.satuan.str.startswith(sat)].mde_pct.iloc[0])  # noqa: E731
M.update(mdeBsatuDua=f(c1("2_ProvGel", "beta1_F", "per SD(F)"), 0), mdeBtigaKecil=f(c1("2_ProvGel", "beta3_FxS", "per SD(F) x"), 0),
         mdeBtigaBesar=f(c1("2_ProvGel", "beta3_FxS", "per SD(F x S)"), 0))
DY = pd.read_csv(TAB / "p70_c1_daya.csv")
log.info("p66_c1_daya:\n" + DY.to_string())
M.update(dayaBsatuDua=f(float(DY[(DY.spek == "2_ProvGel") & (DY.koef == "beta1_F") & (DY.beta_pct_rata == 20)].daya.iloc[0]), 2))
# ── F, S, H: corrected models (D102 p71) and old-form rows kept from p70 (D101) ──────────────────────────────
import re as _re
P70 = pd.read_csv(TAB / "p70_twfe_f_s.csv")
P71 = pd.read_csv(TAB / "p71_s1_model.csv")
Q71 = pd.read_csv(TAB / "p71_s1_kuantil.csv").set_index("butir")
M.update(fsJadwal="jadwal pencacahan baru")


def r70(model, sp, koef, sat=None):
    x = P70[(P70.model == model) & (P70.spek == sp) & (P70.koef == koef)]
    if sat is not None:
        x = x[x.satuan.str.startswith(sat)]
    assert len(x) == 1, (model, sp, koef, sat, len(x))
    r = x.iloc[0]
    return pd.Series(dict(b=r.b, pct=r.pct_rata, p=r.p_ri, lo=r.lo_ri, hi=r.hi_ri, mde=np.nan))


def r71(model, sp, koef, sat=None):
    x = P71[(P71.model == model) & (P71.spek == sp) & (P71.koef == koef)]
    if sat is not None:
        x = x[x.satuan.str.contains(sat, regex=False)]
    assert len(x) == 1, (model, sp, koef, sat, len(x))
    r = x.iloc[0]
    return pd.Series(dict(b=r.b, pct=r.pct_rata, p=r.p_ri_A, lo=r.lo_ri_A, hi=r.hi_ri_A, mde=r.mde_pct,
                          pB=r.p_ri_B, se=r.se_kab))


def cs(r):
    return "tidak terbatas" if r.lo <= -7.99 or r.hi >= 7.99 else f"[{lo2(r.lo)}; {hi2(r.hi)}]"


ME = {"p10": "-0.309", "p50": "+0.537", "p90": "+1.895"}
ROWS = [("Stok total $G$", r71, [("cek_stok_total", "beta_total", None, "Indeks Allen $G$")]),
        ("Pemecahan persis $G=N+L$", r71, [("b1_Fdec_Sdec", "gamma1_Fdec", None, "Guncangan baru berbobot umur $N$"),
                                           ("b1_Fdec_Sdec", "gamma2_Sdec", None, "Stok lama yang meluruh $L$")]),
        ("Pemecahan persis dengan interaksi terpusat", r71,
         [("b2_Fdec_Sdec_Hdec", "gamma1_Fdec", None, "$N$ (pada $L$ harapan)"),
          ("b2_Fdec_Sdec_Hdec", "gamma2_Sdec", None, "$L$"),
          ("b2_Fdec_Sdec_Hdec", "gamma3_Hdec", None, "Interaksi $N\\times L$ terpusat")]),
        ("$F$, $S$, dan interaksi terpusat $H$", r71,
         [("a1_F_S_H", "beta1_F", None, "Guncangan baru $F$ ($\\beta_1$, pada $S$ harapan)"),
          ("a1_F_S_H", "beta2_S", None, "Stok lama $S$ ($\\beta_2$)"),
          ("a1_F_S_H", "beta3_H", None, "Interaksi $H$ ($\\beta_3$)")]),
        ("Efek marginal $F$ menurut riwayat (dari model di atas)", r71,
         [("a1_efek_marginal_F_p10", "efek marginal F", None, "Riwayat di bawah harapan (p10)"),
          ("a1_efek_marginal_F_p50", "efek marginal F", None, "Riwayat median (p50)"),
          ("a1_efek_marginal_F_p90", "efek marginal F", None, "Riwayat jauh di atas harapan (p90)")]),
        ("$F$ dipecah menurut waktu (tanpa interaksi)", r70,
         [("c1_F12_Fold_S", "beta_F12", None, "$F$ dalam 12 bulan terakhir"),
          ("c1_F12_Fold_S", "beta_Fold", None, "$F$ lebih awal")]),
        ("Interaksi bentuk lama$^\\dagger$", r70,
         [("d2_tanpa_satuan_sumatra", "beta_F", None, "$\\beta_1$ tanpa satuan Sumatra"),
          ("e_plasebo_F_depan", "beta_F_depan (plasebo)", None, "\\emph{Placebo}: $F$ sesudah sensus")])]
lines = []
for lab, fn, ks in ROWS:
    lines.append(f"\\multicolumn{{5}}{{l}}{{\\textit{{{lab}}}}} \\\\")
    for mdl, k, sat, kl in ks:
        r1, r2 = fn(mdl, "1_FE", k, sat), fn(mdl, "2_ProvGel", k, sat)
        lines.append(f"\\quad {kl} & {f(r1.b)}{bt(r1.p)} ({f(r1.p, 3)}) & {f(r2.b)}{bt(r2.p)} & {f(r2.pct, 0)} & {f(r2.p, 3)}; {cs(r2)} \\\\")
    lines.append("\\addlinespace")
tab = ("\\begin{tabular}{lrrrl}\n\\toprule\n & \\makecell{Spek (1)\\\\$\\hat\\beta$ ($p$ RI)} & \\makecell{Spek (2)\\\\$\\hat\\beta$ (pp)} & "
       "\\makecell{\\% rata-\\\\rata} & \\makecell{$p$ RI; \\emph{confidence set}\\\\RI 95\\%} \\\\\n\\midrule\n"
       + "\n".join(lines[:-1]) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_fs.tex").write_text(tab)
log.info("F/S table (p71 + p70 dagger rows):\n" + tab)

G1, G2 = r71("cek_stok_total", "1_FE", "beta_total"), r71("cek_stok_total", "2_ProvGel", "beta_total")
N1, N2 = r71("b1_Fdec_Sdec", "1_FE", "gamma1_Fdec"), r71("b1_Fdec_Sdec", "2_ProvGel", "gamma1_Fdec")
L1, L2 = r71("b1_Fdec_Sdec", "1_FE", "gamma2_Sdec"), r71("b1_Fdec_Sdec", "2_ProvGel", "gamma2_Sdec")
B1, B2, B3 = (r71("a1_F_S_H", "2_ProvGel", k) for k in ("beta1_F", "beta2_S", "beta3_H"))
B1s, B3s = r71("a1_F_S_H", "1_FE", "beta1_F"), r71("a1_F_S_H", "1_FE", "beta3_H")
OLD1 = r71("cek_a_lama_F_S_FxS", "2_ProvGel", "beta1_F")
MEr = {q: r71(f"a1_efek_marginal_F_{q}", "2_ProvGel", "efek marginal F") for q in ME}
sdtxt = Q71.loc["SD(F), SD(S), SD(Fdec), SD(Sdec), SD(z)", "keterangan"]
SD = {k: float(v) for k, v in _re.findall(r"SD\((\w+)\) ([0-9.]+)", sdtxt)}
assert set(SD) == {"Fdec", "Sdec", "z"}, SD
M.update(gB=f(G2.b), gPct=f(-G2.pct, 0), gP=f(G2.p, 3), gLo=lo2(G2.lo), gHi=hi2(G2.hi), gMde=f(G2.mde, 0),
         gBs=f(G1.b), gPs=f(G1.p, 3), gMdes=f(G1.mde, 0),
         nB=f(N2.b), nPct=f(-N2.pct, 0), nP=f(N2.p, 3), nLo=lo2(N2.lo), nHi=hi2(N2.hi), nBs=f(N1.b), nPs=f(N1.p, 3),
         lB=f(L2.b), lP=f(L2.p, 3), lLo=lo2(L2.lo), lHi=hi2(L2.hi), lBs=f(L1.b), lPs=f(L1.p, 3),
         nUnit=f(N2.b / SD["Fdec"]), lUnit=f(L2.b / SD["Sdec"]), gUnit=f(G2.b / SD["z"]),
         lUnitLo=f(L2.lo / SD["Sdec"]), lUnitHi=f(L2.hi / SD["Sdec"]),
         nUnitS=f(N1.b / SD["Fdec"]), lUnitS=f(L1.b / SD["Sdec"]), gUnitS=f(G1.b / SD["z"]),
         bSatu=f(B1.b), bSatuPct=f(-B1.pct, 0), bSatuP=f(B1.p, 3), bSatuLo=lo2(B1.lo), bSatuHi=hi2(B1.hi),
         bSatuMde=f(B1.mde, 0), bSatuSe=f(B1.se, 3), bSatuS=f(B1s.b), bSatuPs=f(B1s.p, 3),
         bDuaB=f(B2.b), nlB=f(r71('b2_Fdec_Sdec_Hdec', '2_ProvGel', 'gamma3_Hdec').b), nlP=f(r71('b2_Fdec_Sdec_Hdec', '2_ProvGel', 'gamma3_Hdec').p, 3), nlLo=lo2(r71('b2_Fdec_Sdec_Hdec', '2_ProvGel', 'gamma3_Hdec').lo), nlHi=hi2(r71('b2_Fdec_Sdec_Hdec', '2_ProvGel', 'gamma3_Hdec').hi), bDuaMde=f(B2.mde, 0), nMde=f(N2.mde, 0), lMde=f(L2.mde, 0), nMdes=f(N1.mde, 0), bDuaP=f(B2.p, 3), bTiga=f(B3.b), bTigaP=f(B3.p, 3), bTigaLo=lo2(B3.lo), bTigaHi=hi2(B3.hi),
         bTigaMde=f(B3.mde, 0), bTigaS=f(B3s.b), bTigaPs=f(B3s.p, 3),
         bLama=f(OLD1.b), bLamaP=f(OLD1.p, 3),
         sNolPct=f(100 * float(Q71.loc["di antara F > 0: pangsa S mentah = 0", "mentah"]), 1),
         sBawahPct=f(100 * float(Q71.loc["di antara F > 0: pangsa S < mu_S", "mentah"]), 0),
         fPosPct=f(100 * float(Q71.loc["pangsa satuan-gelombang F > 0", "mentah"]), 0))
for q, r in MEr.items():
    w_ = {"p10": "Bawah", "p50": "Tengah", "p90": "Atas"}[q]
    M.update({f"me{w_}B": f(r.b), f"me{w_}P": f(r.p, 3), f"me{w_}Lo": lo2(r.lo), f"me{w_}Hi": hi2(r.hi)})
pl, sm = r70("e_plasebo_F_depan", "2_ProvGel", "beta_F_depan (plasebo)"), r70("d2_tanpa_satuan_sumatra", "2_ProvGel", "beta_F")
M.update(fsPl=f(pl.b), fsPlP=f(pl.p, 3), fsPlLo=lo2(pl.lo), fsPlHi=hi2(pl.hi), fsSumB=f(sm.b), fsSumP=f(sm.p, 3),
         fDuaBelasB=f(r70("c1_F12_Fold_S", "2_ProvGel", "beta_F12").b), fDuaBelasP=f(r70("c1_F12_Fold_S", "2_ProvGel", "beta_F12").p, 3),
         fOldB=f(r70("c1_F12_Fold_S", "2_ProvGel", "beta_Fold").b), fOldP=f(r70("c1_F12_Fold_S", "2_ProvGel", "beta_Fold").p, 3),
         fsNsum=n0(P70[(P70.model == "d2_tanpa_satuan_sumatra") & (P70.spek == "2_ProvGel")].n_satuan.iloc[0]),
         fsRataSum=f(P70[(P70.model == "d2_tanpa_satuan_sumatra") & (P70.spek == "2_ProvGel")].rata_y.iloc[0], 2))

# ── size of the inference methods (p71 step 2) ───────────────────────────────────────────────────────────────
UK = pd.read_csv(TAB / "p71_s2_ukuran.csv")
MET = ["A plug-in tak terbatas (RI)", "B plug-in terbatas (RI)", "C uji t klaster kabupaten"]
lines = []
for sim, simlab in (("MC-2", "Berbasis desain (paparan dari katalog tandingan)"), ("MC-1", "Paparan tetap, galat diacak per kabupaten")):
    for hyp, hl in (("beta1", "$\\beta_1=0$"), ("beta3", "$\\beta_3=0$")):
        cells = []
        for mt in MET:
            v = [100 * float(UK[(UK.simulasi.str.startswith(sim)) & UK.hipotesis.str.startswith(hyp) & (UK.metode == mt) & (UK.spek == sp)]
                              .tolak_5pct.iloc[0]) for sp in ("1_FE", "2_ProvGel")]
            cells.append(f"{f(v[0] + 1e-9, 1)} / {f(v[1] + 1e-9, 1)}")
        lines.append(f"{simlab if hyp == 'beta1' else ''} & {hl} & " + " & ".join(cells) + " \\\\")
nrep = {s: int(UK[UK.simulasi.str.startswith(s)].n_replikasi.iloc[0]) for s in ("MC-1", "MC-2")}
tab = ("\\begin{tabular}{>{\\raggedright\\arraybackslash}p{4.4cm}lccc}\n\\toprule\nSimulasi & Hipotesis & \\makecell{RI, koefisien lain\\\\pada estimasi} & "
       "\\makecell{RI, koefisien lain\\\\diestimasi ulang} & \\makecell{Uji $t$\\\\klaster kabupaten} \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_ukuran.tex").write_text(tab)
log.info("size table:\n" + tab)
uk = lambda sim, hyp, mt, sp: 1e-9 + 100 * float(UK[(UK.simulasi.str.startswith(sim)) & UK.hipotesis.str.startswith(hyp) & (UK.metode == mt) & (UK.spek == sp)].tolak_5pct.iloc[0])  # noqa: E731
riv = [uk("MC-2", h, m, s) for h in ("beta1", "beta3") for m in MET[:2] for s in ("1_FE", "2_ProvGel")]
tv = [uk("MC-2", h, MET[2], s) for h in ("beta1", "beta3") for s in ("1_FE", "2_ProvGel")]
mc1 = [uk("MC-1", h, m, s_) for h in ("beta1", "beta3") for m in MET[:2] for s_ in ("1_FE", "2_ProvGel")]
M.update(ukSatuRiHi=f(max(mc1), 1))
M.update(ukRiLo=f(min(riv), 1), ukRiHi=f(max(riv), 1), ukTLo=f(min(tv), 1), ukTHi=f(max(tv), 1),
         ukRepDua=n0(nrep["MC-2"]), ukRepSatu=n0(nrep["MC-1"]))

# ── leave one sequence out (p71 step 3) ──────────────────────────────────────────────────────────────────────
LS = pd.read_csv(TAB / "p71_s3_loso.csv")
lsx = LS[LS.n_tarikan == 1000]
eff = _re.search(r"effective number \{'beta1_gempa_baru': ([0-9.]+), 'beta3_gempa_baru': ([0-9.]+), 'beta3_stok_lama': ([0-9.]+)\}",
                 (V2 / "2. log/p71_koreksi.log").read_text())
assert eff is not None


def seqlab(s: str) -> str:
    m_, ym, reg = s.split()
    y, mo = ym.split("-")
    bul = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"][int(mo) - 1]
    return f"$M${m_[1:].replace('.', ',')} {bul} {y}"


i1, j1 = lsx.b_beta1_F.idxmin(), lsx.b_beta1_F.idxmax()
i3, j3 = lsx.b_beta3_H.idxmin(), lsx.b_beta3_H.idxmax()
RS = pd.read_csv(TAB / "p71_s3_rangkaian.csv").set_index("rangkaian")
M.update(lsN=str(len(lsx)), lsEfSatu=f(float(eff.group(1)), 0), lsEfTigaBaru=f(float(eff.group(2)), 1),
         lsEfTigaLama=f(float(eff.group(3)), 1),
         lsBsatuMin=f(lsx.b_beta1_F.min()), lsBsatuMinLab=seqlab(lsx.rangkaian_dibuang[i1]),
         lsBsatuMax=f(lsx.b_beta1_F.max()), lsBsatuMaxLab=seqlab(lsx.rangkaian_dibuang[j1]),
         lsPsatuMin=f(lsx.p_ri_A_beta1_F.min(), 3), lsPsatuMax=f(lsx.p_ri_A_beta1_F.max(), 3),
         lsBtigaMin=f(lsx.b_beta3_H.min()), lsBtigaMinLab=seqlab(lsx.rangkaian_dibuang[i3]),
         lsBtigaMax=f(lsx.b_beta3_H.max()), lsBtigaMaxLab=seqlab(lsx.rangkaian_dibuang[j3]),
         lsPtigaMin=f(lsx.p_ri_A_beta3_H.min(), 3), lsPtigaMax=f(lsx.p_ri_A_beta3_H.max(), 3),
         lsAprTiga=f(100 * RS.loc["M7.8 2010-04 sum", "pangsa_beta3_gempa_baru"], 0),
         lsAcehTiga=f(100 * RS.loc["M9.1 2004-12 sum", "pangsa_beta3_stok_lama"], 0),
         lsNiasTiga=f(100 * RS.loc["M8.6 2005-03 sum", "pangsa_beta3_stok_lama"], 0),
         lsDesSatu=f(100 * RS.loc["M6.5 2016-12 sum", "pangsa_beta1_gempa_baru"], 0),
         lsPaluSatu=f(100 * RS.loc["M7.5 2018-09 luar_slab", "pangsa_beta1_gempa_baru"], 0))

# ── scheme S4 versus S3 (p71 step 4) ─────────────────────────────────────────────────────────────────────────
SS = pd.read_csv(TAB / "p71_s4_skema.csv")


def s4(sk, model, sp, koef):
    x = SS[SS.skema.str.startswith(sk) & (SS.model == model) & (SS.spek == sp) & (SS.koef == koef)]
    assert len(x) == 1
    return x.iloc[0]


lines = []
for model, koef, lab in (("cek_stok_total", "beta_total", "Stok total $G$"), ("a1_F_S_H", "beta1_F", "$\\beta_1$ (guncangan baru)"),
                         ("a1_F_S_H", "beta3_H", "$\\beta_3$ (interaksi)")):
    for sp, spl in (("1_FE", "(1)"), ("2_ProvGel", "(2)")):
        a, b = s4("S3", model, sp, koef), s4("S4", model, sp, koef)
        csb = "tidak terbatas" if b.lo_ri_A <= -7.99 or b.hi_ri_A >= 7.99 else f"[{lo2(b.lo_ri_A)}; {hi2(b.hi_ri_A)}]"
        lines.append(f"{lab if sp == '1_FE' else ''} & {spl} & {f(a.b)}{bt(a.p_ri_A)} ({f(a.p_ri_A, 3)}) & {f(a.mde_pct, 0)} & "
                     f"{f(b.b)}{bt(b.p_ri_A)} ({f(b.p_ri_A, 3)}) & {csb} & {f(b.mde_pct, 0)} \\\\")
tab = ("\\begin{tabular}{llrrrlr}\n\\toprule\n & & \\multicolumn{2}{c}{Skema utama (S3)} & \\multicolumn{3}{c}{Geser melingkar per zona (S4)} \\\\\n"
       "\\cmidrule(lr){3-4}\\cmidrule(lr){5-7}\nKoefisien & Spek & $\\hat\\beta$ ($p$ RI) & MDE \\% & $\\hat\\beta$ ($p$ RI) & \\emph{confidence set} & MDE \\% \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_skema4.tex").write_text(tab)
log.info("S3 vs S4:\n" + tab)
_t = s4("S4", "a1_F_S_H", "1_FE", "beta3_H")
M.update(sfTigaSB=f(_t.b), sfTigaSP=f(_t.p_ri_A, 3), sfTigaSLo=lo2(_t.lo_ri_A), sfTigaSHi=hi2(_t.hi_ri_A))
M.update(sfB=f(s4("S4", "a1_F_S_H", "2_ProvGel", "beta1_F").b), sfP=f(s4("S4", "a1_F_S_H", "2_ProvGel", "beta1_F").p_ri_A, 3),
         sfGB=f(s4("S4", "cek_stok_total", "2_ProvGel", "beta_total").b), sfGP=f(s4("S4", "cek_stok_total", "2_ProvGel", "beta_total").p_ri_A, 3))

# ── Allen domain and catalogue coverage (p72, D103) ──────────────────────────────────────────────────────────
RT, KD = pd.read_csv(TAB / "p72_rentang.csv"), pd.read_csv(TAB / "p72_kedalaman.csv")
VA, SMC, LK = pd.read_csv(TAB / "p72_varian.csv"), pd.read_csv(TAB / "p72_shakemap.csv"), pd.read_csv(TAB / "p72_luar_kotak.csv")
sh = lambda D, g, k: 100 * float(D[(D.gelombang.astype(str) == str(g)) & (D.kelompok == k)].pangsa_stok.iloc[0])  # noqa: E731
lines = []
for D, ttl in ((RT, "Rentang magnitudo dan jarak"), (KD, "Kedalaman gempa")):
    lines.append(f"\\multicolumn{{7}}{{l}}{{\\textit{{{ttl}}}}} \\\\")
    for k in D.kelompok.unique():
        kl = {"dalam rentang (M <= 7,9; R <= 300 km)": "Dalam rentang Allen ($M\\le7{,}9$ dan $R\\le300$~km)",
              "M > 7,9": "$M>7{,}9$ (Aceh 2004, Nias 2005, Bengkulu 2007)", "M <= 7,9; R > 300 km": "$M\\le7{,}9$ tetapi $R>300$~km",
              "<= 20 km": "$\\le20$~km (wilayah asli rumus Allen)", "20-70 km": "20--70~km", "70-300 km": "70--300~km",
              "> 300 km": "$>300$~km"}[k]
        lines.append(f"\\quad {kl} & " + " & ".join(f(sh(D, g, k), 0) for g in (2011, 2014, 2018, 2021, 2024, "semua")) + " \\\\")
tab = ("\\begin{tabular}{lrrrrrr}\n\\toprule\n & 2011 & 2014 & 2018 & 2021 & 2024 & Semua \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_domain.tex").write_text(tab)
lines = []
for kls in ("M 7,5-7,9", "M > 7,9"):
    x = SMC[SMC.kelas_m == kls]
    for i, r in enumerate(x.itertuples()):
        lines.append(f"{kls.replace('M ', '$M$').replace('-', '--').replace('>', '$>$') if i == 0 else ''} & {r.jarak.replace('-', '--').replace('>', '$>$')} & "
                     f"{n0(r.n_pasangan)} & {f(r.mmi_shakemap, 1)} & {f(r.mmi_allen, 1)} & {f(r.selisih_allen_minus_shakemap, 1)} & "
                     f"{f(100 * r.pangsa_shakemap_ge_V, 0)} & {f(100 * r.pangsa_allen_ge_V, 0)} \\\\")
tab = ("\\begin{tabular}{llrrrrrr}\n\\toprule\n & & & \\multicolumn{3}{c}{MMI rata-rata} & \\multicolumn{2}{c}{\\% pasangan $\\ge$ V} \\\\\n"
       "\\cmidrule(lr){4-6}\\cmidrule(lr){7-8}\nGempa & \\makecell{Jarak\\\\episentrum (km)} & Pasangan & ShakeMap & Allen & Selisih & ShakeMap & Allen \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_shakemap_allen.tex").write_text(tab)
tot = LK[LK.event_id == "(total)"].iloc[0]
e86 = LK[LK.mag == 8.6].iloc[0]
va = VA.set_index("varian")
sm2 = SMC[(SMC.jarak.isin(["200-300", "300-500"]))]
M.update(domMbesar=f(sh(RT, "semua", "M > 7,9"), 0), domMbesarSatu=f(sh(RT, 2011, "M > 7,9"), 0),
         domMbesarEmpat=f(sh(RT, 2024, "M > 7,9"), 0), domJauh=f(sh(RT, "semua", "M <= 7,9; R > 300 km"), 0),
         domDalam=f(sh(RT, "semua", "dalam rentang (M <= 7,9; R <= 300 km)"), 0),
         domDangkal=f(sh(KD, "semua", "<= 20 km"), 0), domDangkalSatu=f(sh(KD, 2011, "<= 20 km"), 0),
         domMenengah=f(sh(KD, "semua", "20-70 km"), 0), domMenengahSatu=f(sh(KD, 2011, "20-70 km"), 0),
         domSelLo=f(sm2.selisih_allen_minus_shakemap.min(), 1), domSelHi=f(sm2.selisih_allen_minus_shakemap.max(), 1),
         domTigaSm=f(100 * float(SMC[(SMC.kelas_m == "M 7,5-7,9") & (SMC.jarak == "200-300")].pangsa_shakemap_ge_V.iloc[0]), 0),
         domTigaAl=f(100 * float(SMC[(SMC.kelas_m == "M 7,5-7,9") & (SMC.jarak == "200-300")].pangsa_allen_ge_V.iloc[0]), 0),
         capKor=f(va.loc["terpotong (M 7,9; R <= 300 km)", "korelasi_dalam_satuan"], 2),
         capRasio=f(100 * va.loc["terpotong (M 7,9; R <= 300 km)", "rasio_rata_rata"], 0),
         excKor=f(va.loc["expected exceedance (sigma Allen)", "korelasi_dalam_satuan"], 2),
         excRasio=f(va.loc["expected exceedance (sigma Allen)", "rasio_rata_rata"], 1),
         lkSatuan=n0(tot.n_satuan_ge_V), lkPct=f(100 * tot.n_satuan_ge_V / 17505, 0), lkDosis=f(100 * tot.pangsa_dosis_shakemap, 1),
         lkMaks=f(e86.mmi_maks, 1))
pls = BD.plasebo_b / BD.b
M.update(plRasioLo=f(100 * pls.min(), 0), plRasioHi=f(100 * pls.max(), 0))
shutil.copy(V2 / "5. output/figures/p69_peta_allen.pdf", OUT / "fig_peta_allen.pdf")
# ── wide catalogue: validation (p73), rebuild (p74), design audit (p75), re-estimation (p76); D104-D107 ────────
VT = pd.read_csv(TAB / "p73_validasi_titik.csv")
PM = pd.read_csv(TAB / "p73_pemilihan.csv").iloc[0]
GBR = pd.read_csv(TAB / "p73_gempa_baru.csv")
KO = pd.read_csv(TAB / "p74_korelasi.csv")
IDF = pd.read_csv(TAB / "p74_identifikasi.csv")
UK7 = pd.read_csv(TAB / "p75_ukuran.csv")
KS = pd.read_csv(TAB / "p75_keseimbangan.csv")
PT = pd.read_csv(TAB / "p75_pertukaran.csv")
U7 = pd.read_csv(TAB / "p78_utama.csv")   # D109: province-corrected (p78); p76 differs by <= 0.003
PG = pd.read_csv(TAB / "p78_plasebo_gerbang.csv")
SE7 = pd.read_csv(TAB / "p76_sensitivitas.csv")
LO7 = pd.read_csv(TAB / "p76_loso.csv")
SK7 = pd.read_csv(TAB / "p78_skala.csv").set_index("suku")
MAIN = "utama: makroseismik gabungan tanpa ganda"

# validation table
lines = []
for dim, lab in (("semua", "Semua"), ("kelas magnitudo", None), ("rezim", None), ("jarak", None)):
    for r in VT[(VT.himpunan == MAIN) & (VT.dimensi == dim)].itertuples():
        kl = {"semua": "Semua pasangan", "M5-5,9": "$M$5,0--5,9", "M6-6,9": "$M$6,0--6,9", "M7-7,9": "$M$7,0--7,9", "M>=8": "$M\\ge8$",
              "kerak": "Gempa kerak", "antarmuka": "Gempa antarmuka", "intraslab": "Gempa \\emph{intraslab}", "R<=50": "$R\\le50$~km",
              "R50-100": "$R$ 50--100~km", "R100-200": "$R$ 100--200~km", "R200-300": "$R$ 200--300~km"}[r.kelompok]
        lines.append(f"{kl} & {n0(r.n_pasangan)} & {n0(r.n_gempa)} & {f(r.mae_A, 2)} & {f(r.mae_B, 2)} & {f(r.bias_A, 2)} \\\\")
    lines.append("\\addlinespace")
tab = ("\\begin{tabular}{lrrrrr}\n\\toprule\n & Pasangan & Gempa & \\makecell{Galat absolut\\\\rata-rata, Allen} & \\makecell{Galat absolut\\\\rata-rata, terpotong} & \\makecell{Bias\\\\Allen} \\\\\n\\midrule\n"
       + "\n".join(lines[:-1]) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v7_validasi.tex").write_text(tab)
va8 = VT[(VT.himpunan == MAIN) & (VT.kelompok == "M>=8")].iloc[0]
dyfi3 = VT[(VT.himpunan == "DYFI >= 3 responden") & (VT.dimensi == "semua")].iloc[0]
g86 = GBR[GBR.mag == 8.6].iloc[0]; g82 = GBR[GBR.mag == 8.2].iloc[0]
ko = KO.set_index("pasangan").rename(index={"G katalog lebar ~ G katalog lama (jadwal v2)": "G"})
idf = lambda sp, reg: IDF[(IDF.spek == sp) & IDF.regresor.str.startswith(reg)].iloc[0]  # noqa: E731
M.update(vNpas=n0(PM.n_pasangan), vNgempa=n0(PM.n_gempa), vMaeA=f(PM.mae_A, 2), vMaeB=f(PM.mae_B, 2),
         vNdelapan=n0(va8.n_pasangan), vGdelapan=n0(va8.n_gempa), vDyfiMae=f(dyfi3.mae_A, 2), vDyfiN=n0(dyfi3.n_pasangan),
         kbBaruSatuan=n0(g86.n_satuan_allen_V), kbBaruSatuanDua=n0(g82.n_satuan_allen_V),
         kbKorG=f(ko.loc["G"].tingkat, 3), kbKorGdua=f(ko.loc["G"].dalam_spek2, 3),
         kbPraG=f(100 * idf("2_ProvGel", "G~").pangsa_rangkaian_mulai_sebelum_pencacahan_2011, 0),
         kbEfG=f(idf("2_ProvGel", "G~").n_efektif, 0))

# size (p75)
uk7 = lambda sk, sp, mod, hyp, met: 100 * float(UK7[(UK7.skema == sk) & (UK7.spek == sp) & (UK7.model == mod) & (UK7.hipotesis == hyp)  # noqa: E731
                                                     & UK7.metode.str.startswith(met) & UK7.rancangan_nol.str.startswith("N0")].tolak_5pct.iloc[0]) + 1e-9
lines = []
for mod, hyp, lab, met in (("G", "beta_G = 0", "Stok total", "RI (satu"), ("N, L", "gamma_N = 0", "Guncangan baru", "RI A"),
                           ("N, L", "gamma_L = 0", "Stok lama", "RI A"), ("N, L", "gamma_N/SD(N) = gamma_L/SD(L)", "Kesamaan per satuan", "RI B"),
                           ("N, L, H", "gamma_H = 0", "Interaksi", "RI A")):
    c = [f"{f(uk7(sk, '1_FE', mod, hyp, m), 1)} / {f(uk7(sk, '2_ProvGel', mod, hyp, m), 1)}"
         for sk, m in (("S3", met), ("S4", met), ("S3", "uji t"))]
    lines.append(f"{lab} & " + " & ".join(c) + " \\\\")
tab = ("\\begin{tabular}{lccc}\n\\toprule\nUji & RI, skema utama & RI, geser melingkar & Uji $t$ \\emph{cluster} kabupaten \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v7_ukuran.tex").write_text(tab)
tall = [uk7("S3", sp, mod, hyp, "uji t") for mod, hyp in (("G", "beta_G = 0"), ("N, L", "gamma_N = 0"), ("N, L", "gamma_L = 0"),
                                                         ("N, L", "gamma_N/SD(N) = gamma_L/SD(L)"), ("N, L, H", "gamma_H = 0"))
        for sp in ("1_FE", "2_ProvGel")]
ks = lambda sk, reg: float(KS[(KS.skema == sk) & (KS.regresor == reg)].p_ri.iloc[0])  # noqa: E731
pt = lambda kat, z: PT[(PT.katalog == kat) & (PT.zona == z) & (PT.periode == "2000-2024")].iloc[0]  # noqa: E731
M.update(ukTtujuhLo=f(min(tall), 0), ukTtujuhHi=f(max(tall), 0),
         ksG=f(ks("S3", "UJI GABUNGAN: jumlah R2 parsial semua ciri pada G~"), 2),
         ksNL=f(ks("S3", "UJI GABUNGAN: jumlah R2 parsial semua ciri pada (N~, L~)"), 2),
         dspSumLebar=f(pt("lebar", "sum").indeks_dispersi, 2), dspSumLama=f(pt("lama", "sum").indeks_dispersi, 2))

# main results table (p76, S3)
def u7(model, sp, koef, sk="S3"):
    x = U7[(U7.skema == sk) & (U7.model == model) & (U7.spek == sp) & (U7.koef == koef)]
    assert len(x) == 1, (model, sp, koef, sk)
    return x.iloc[0]


def cs7(r):
    return "tidak terbatas" if r.lo_ri_A <= -7.99 or r.hi_ri_A >= 7.99 else f"[{lo2(r.lo_ri_A)}; {hi2(r.hi_ri_A)}]"


R7 = [("Model 1 (utama)", [("M1 G", "beta_G", "Stok kumulatif $G$")]),
      ("Model 2 (dinamika)", [("M2 N, L", "gamma_N", "Guncangan baru $N$"), ("M2 N, L", "gamma_L", "Stok lama $L$"),
                              ("M2 kesamaan per satuan mentah", "d = gamma_N/SD(N) - gamma_L/SD(L)", "Selisih per satuan $N$ dikurangi $L$")]),
      ("Model 3 (gempa berulang, eksploratif)", [("M3 N, L, H", "gamma_N", "$N$ pada $L$ harapan"), ("M3 N, L, H", "gamma_L", "$L$"),
                                                 ("M3 N, L, H", "gamma_H (N x L terpusat)", "Interaksi $N\\times L$ terpusat")]),
      ("Model 4 (frekuensi rangkaian)", [("M4a K", "beta_K", "Jumlah rangkaian berbeda $K$ (sendiri)"), ("M4b G, K", "beta_G", "$G$, bersama $K$"),
                                         ("M4b G, K", "beta_K", "$K$, bersama $G$")]),
      ("Model 5 (bentuk $F$, $S$)", [("M5a F, S, H(F,S)", "beta_F", "Guncangan baru tanpa peluruhan $F$"), ("M5a F, S, H(F,S)", "beta_S", "Stok sensus lalu $S$"),
                                     ("M5a F, S, H(F,S)", "beta_H (F x S terpusat)", "Interaksi $F\\times S$ terpusat"),
                                     ("M5b F12, Fawal, S", "beta_F12", "$F$ dalam 12 bulan terakhir"), ("M5b F12, Fawal, S", "beta_Fawal", "$F$ lebih awal")])]
lines = []
for lab, ks_ in R7:
    lines.append(f"\\multicolumn{{6}}{{l}}{{\\textit{{{lab}}}}} \\\\")
    for mdl, k, kl in ks_:
        a, b = u7(mdl, "1_FE", k).copy(), u7(mdl, "2_ProvGel", k).copy()
        pct = f(b.pct_rata, 0)
        if k.startswith("d ="):            # equality test: restricted plug-in RI (method B), pp per raw unit
            for r_ in (a, b):
                r_["p_ri_A"], r_["lo_ri_A"], r_["hi_ri_A"] = r_.p_ri_B, r_.lo_ri_B, r_.hi_ri_B
            pct = "--"
        lines.append(f"\\quad {kl} & {f(a.b)}{bt(a.p_ri_A)} ({f(a.p_ri_A, 3)}) & {f(b.b)}{bt(b.p_ri_A)} & {pct} & "
                     f"{f(b.p_ri_A, 3)}; {cs7(b)} & {f(b.mde_pct, 0)} \\\\")
    lines.append("\\addlinespace")
tab = ("\\begin{tabular}{lrrrlr}\n\\toprule\n & \\makecell{Spek (1)\\\\$\\hat\\beta$ ($p$ RI)} & \\makecell{Spek (2)\\\\$\\hat\\beta$ (pp)} & \\makecell{\\% rata-\\\\rata} & "
       "\\makecell{$p$ RI; \\emph{confidence set}\\\\RI 95\\%, spek (2)} & \\makecell{MDE\\\\\\%} \\\\\n\\midrule\n" + "\n".join(lines[:-1]) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v7_utama.tex").write_text(tab)
log.info("v7 main table:\n" + tab)

# placebo gate table
lines = []
for mdl, lab in (("M1 G + plasebo", "Model 1 ($G$)"), ("M2 N, L + plasebo", "Model 2 ($N$, $L$)"), ("M3 N, L, H + plasebo", "Model 3 (interaksi)")):
    for sp, spl in (("1_FE", "(1)"), ("2_ProvGel", "(2)")):
        r = PG[(PG.model == mdl) & (PG.spek == sp) & PG.koef.str.startswith("plasebo")].iloc[0]
        lines.append(f"{lab if sp == '1_FE' else ''} & {spl} & {f(r.b)}{bt(r.p_ri_A)} & {f(r.p_ri_A, 3)} & [{lo2(r.lo_ri_A)}; {hi2(r.hi_ri_A)}] & "
                     f"{'ya' if r.gerbang_p else 'tidak'} & {'ya' if r.gerbang_ekuivalensi else 'tidak'} & {r.gerbang.lower()} \\\\")
tab = ("\\begin{tabular}{llrrlccc}\n\\toprule\nModel & Spek & \\makecell{\\emph{Placebo}\\\\$\\hat\\beta$} & $p$ RI & \\makecell{\\emph{Confidence set}\\\\RI 95\\%} & "
       "\\makecell{$p\\ge0{,}10$} & \\makecell{Menyingkirkan\\\\$\\pm0{,}35$~pp} & Gerbang \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v7_plasebo.tex").write_text(tab)
plp = PG[PG.koef.str.startswith("plasebo")]
M.update(plPlo=f(plp.p_ri_A.min(), 2), plPhi=f(plp.p_ri_A.max(), 2), plNgagal=str(int((plp.gerbang == "GAGAL").sum())), plNsel=str(len(plp)))

# sensitivity table
VAR = [("utama (acuan, 1.000 tarikan)", "Acuan (1.000 katalog)"), ("C: ShakeMap bila ada peta", "Gabungan ShakeMap--Allen"),
       ("D: expected exceedance (potong 0,05)", "\\emph{Expected exceedance}"), ("B: M dipotong 7,9 dan R <= 300 km", "Allen terpotong ($M$ 7,9; $R\\le300$~km)"),
       ("ambang VI", "Ambang MMI~VI"), ("half-life 2 tahun", "\\emph{Half-life} 2 tahun"), ("half-life 3 tahun", "\\emph{Half-life} 3 tahun"),
       ("half-life 9 tahun", "\\emph{Half-life} 9 tahun"), ("half-life 12 tahun", "\\emph{Half-life} 12 tahun"), ("hanya gempa Mw", "Hanya gempa Mw"),
       ("batas waktu akhir pencacahan", "Batas waktu akhir pencacahan"), ("tanpa Aceh", "Tanpa Aceh"), ("tanpa Sumatra", "Tanpa Sumatra"),
       ("tanpa gelombang 2021", "Tanpa sensus 2021"), ("luaran tanpa desa hanya-pelajar", "Tanpa desa yang hanya melaporkan perkelahian pelajar"),
       ("tanpa satuan-gelombang terguncang saat pencacahan", "Tanpa desa terguncang saat pencacahan")]


def s7(v, mdl, sp, k):
    x = SE7[(SE7.varian == v) & (SE7.model == mdl) & (SE7.spek == sp) & (SE7.koef == k)]
    assert len(x) == 1, (v, mdl, sp, k)
    return x.iloc[0]


lines = []
for v, vl in VAR:
    c = []
    for mdl, k in (("M1 G", "beta_G"), ("M2 N, L", "gamma_N")):
        for sp in ("1_FE", "2_ProvGel"):
            r = s7(v, mdl, sp, k)
            c.append(f"{f(r.b)}{bt(r.p_ri_A)} ({f(r.p_ri_A, 3)})")
    lines.append(f"{vl} & " + " & ".join(c) + " \\\\")
    if v.startswith("utama") or v == "batas waktu akhir pencacahan":
        lines.append("\\addlinespace")
for sk_lab in (("S4", "Skema geser melingkar (5.000 katalog)"),):
    c = []
    for mdl, k in (("M1 G", "beta_G"), ("M2 N, L", "gamma_N")):
        for sp in ("1_FE", "2_ProvGel"):
            r = u7(mdl, sp, k, sk="S4")
            c.append(f"{f(r.b)}{bt(r.p_ri_A)} ({f(r.p_ri_A, 3)})")
    lines.insert(1, f"{sk_lab[1]} & " + " & ".join(c) + " \\\\")
tab = ("\\begin{tabular}{>{\\raggedright\\arraybackslash}p{5.2cm}rrrr}\n\\toprule\n & \\multicolumn{2}{c}{Stok kumulatif $G$} & \\multicolumn{2}{c}{Guncangan baru $N$} \\\\\n"
       "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\nVarian & Spek (1) & Spek (2) & Spek (1) & Spek (2) \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v7_sensitivitas.tex").write_text(tab)
log.info("v7 sensitivity table:\n" + tab)
r21g, r21n = s7("tanpa gelombang 2021", "M1 G", "2_ProvGel", "beta_G"), s7("tanpa gelombang 2021", "M2 N, L", "2_ProvGel", "gamma_N")
r21gs, r21ns = s7("tanpa gelombang 2021", "M1 G", "1_FE", "beta_G"), s7("tanpa gelombang 2021", "M2 N, L", "1_FE", "gamma_N")
p21 = SE7[(SE7.varian == "tanpa gelombang 2021") & SE7.koef.isin(["beta_G", "gamma_N"])].p_ri_A.min()
M.update(tdG=f(r21g.b), tdN=f(r21n.b), tdGs=f(r21gs.b), tdNs=f(r21ns.b), tdPmin=f(p21, 3))

# LOSO
lg = LO7[(LO7.model == "M1 G") & (LO7.koef == "beta_G")]
ln = LO7[(LO7.model == "M2 N, L") & (LO7.koef == "gamma_N")]
M.update(loN=str(len(lg)), loGmin=f(lg.b.min()), loGmax=f(lg.b.max()), loGpmin=f(lg.p_ri_A.min(), 3), loGpmax=f(lg.p_ri_A.max(), 3),
         loNmin=f(ln.b.min()), loNmax=f(ln.b.max()), loNpmin=f(ln.p_ri_A.min(), 3), loNpmax=f(ln.p_ri_A.max(), 3),
         loNsig=str(int((ln.p_ri_A < 0.10).sum())))

# macros for main numbers (stars added below in PAIRS)
mm = {"vG": ("M1 G", "beta_G"), "vN": ("M2 N, L", "gamma_N"), "vL": ("M2 N, L", "gamma_L"), "vD": ("M2 kesamaan per satuan mentah", "d = gamma_N/SD(N) - gamma_L/SD(L)"),
      "vH": ("M3 N, L, H", "gamma_H (N x L terpusat)"), "vK": ("M4a K", "beta_K"), "vKg": ("M4b G, K", "beta_K"), "vGk": ("M4b G, K", "beta_G")}
for key, (mdl, k) in mm.items():
    for sp, suf in (("1_FE", "s"), ("2_ProvGel", "")):
        r = u7(mdl, sp, k)
        pr = r.p_ri_B if key == "vD" else r.p_ri_A
        M[f"{key}B{suf}"] = f(r.b)
        M[f"{key}P{suf}"] = f(pr, 3)
        M[f"{key}Pct{suf}"] = f(-r.pct_rata, 0)
        M[f"{key}Lo{suf}"] = lo2(r.lo_ri_A)
        M[f"{key}Hi{suf}"] = hi2(r.hi_ri_A)
        M[f"{key}Mde{suf}"] = f(r.mde_pct, 0)
sdN, sdL, sdG = SK7.loc["N", "sd"], SK7.loc["L", "sd"], SK7.loc["G", "sd"]
_h1, _h2 = u7("M3 N, L, H", "1_FE", "gamma_H (N x L terpusat)", sk="S4"), u7("M3 N, L, H", "2_ProvGel", "gamma_H (N x L terpusat)", sk="S4")
M.update(hsB=f(_h1.b) + bt(_h1.p_ri_A), hsP=f(_h1.p_ri_A, 3), hsBdua=f(_h2.b) + bt(_h2.p_ri_A), hsPdua=f(_h2.p_ri_A, 3),
         kbPraGs=f(100 * idf("1_FE", "G~").pangsa_rangkaian_mulai_sebelum_pencacahan_2011, 0))
M.update(vNunit=f(u7("M2 N, L", "2_ProvGel", "gamma_N").b / sdN), vLunit=f(u7("M2 N, L", "2_ProvGel", "gamma_L").b / sdL),
         vGunit=f(u7("M1 G", "2_ProvGel", "beta_G").b / sdG))

# ── D108/D109: DGP audit, leave-one-wave-out, 2021 anatomy, history FE, placebo redesign, S5, K (p77, p78) ────
EB = pd.concat([pd.read_csv(TAB / "p77_b_estimasi.csv"), pd.read_csv(TAB / "p77_c_estimasi.csv")], ignore_index=True)
P4 = pd.read_csv(TAB / "p77_4_plasebo.csv")
U5 = pd.read_csv(TAB / "p77_5_ukuran.csv")
W0e = pd.read_csv(TAB / "p77_0e_waktu.csv")
A0 = pd.read_csv(TAB / "p77_0a_luaran.csv")
B0 = pd.read_csv(TAB / "p77_0b_varian.csv")
D109 = pd.read_csv(TAB / "p78_banding_d109.csv")
E2a = (V2 / "2. log/p77b_bagian1_4.log").read_text()


def hround(x: float, d: int = 2) -> float:
    """Round half away from zero (so -1.365 -> -1.37), for printing D108 numbers."""
    q = 10 ** d
    return math.copysign(math.floor(abs(x) * q + 0.5 + 1e-9) / q, x)


def e8(bag, var, mdl, sp, k):
    x = EB[EB.bagian.str.startswith(bag) & (EB.varian == var) & (EB.model == mdl) & (EB.spek == sp) & (EB.koef == k)]
    assert len(x) == 1, (bag, var, mdl, sp, k, len(x))
    r = x.iloc[0]
    return pd.Series(dict(b=hround(r.b), p=r.p_ri))


def cel(r):
    return f"{f(r.b)}{bt(r.p)}"


# leave-one-wave-out table: spec 2 with spec 1 in brackets
lines = []
rowsW = [("0 acuan", "semua gelombang", "Tidak ada (acuan)")] + [("1 leave-one-wave-out", f"tanpa gelombang {w}", f"Sensus {w}") for w in (2011, 2014, 2018, 2021, 2024)]
for bag, var, lab in rowsW:
    c = []
    for mdl, k in (("M1 G", "beta_G"), ("M2 N, L", "gamma_N"), ("M4a K", "beta_K")):
        a, b = e8(bag, var, mdl, "2_ProvGel", k), e8(bag, var, mdl, "1_FE", k)
        c.append(f"{cel(a)} ({cel(b)})")
    lab = f"\\textbf{{{lab}}}" if "2021" in lab else lab
    lines.append(f"{lab} & " + " & ".join(c) + " \\\\")
tab = ("\\begin{tabular}{lccc}\n\\toprule\nSensus yang dibuang & Stok $G$ & Guncangan baru $N$ & Frekuensi $K$ \\\\\n\\midrule\n" + "\n".join(lines)
       + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v8_lowo.tex").write_text(tab)
sh = _re.search(r"2_ProvGel\s+G~\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\n\s*2_ProvGel\s+K~[^\n]*\n\s*2_ProvGel\s+N~ \| L~\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)", E2a)
assert sh is not None
M.update(lwSharG=f(100 * float(sh.group(4)), 0), lwSharN=f(100 * float(sh.group(9)), 0))
pl = _re.search(r"Palu \(M7,5 Sep 2018\)\s+\d+\s+[0-9.]+\s+(\d+)\s+([0-9.]+)\s+([0-9.]+)", E2a)
lb = _re.search(r"Lombok \(Jul-Agu 2018\)\s+\d+\s+[0-9.]+\s+(\d+)\s+([0-9.]+)\s+([0-9.]+)", E2a)
assert pl and lb
M.update(anPaluSatuan=n0(int(pl.group(1))), anPaluPct=f(100 * float(pl.group(3)), 0), anLombokPct=f(100 * float(lb.group(3)), 0))

# 2021 anatomy table
KIS = "2b kisi 2021 x Palu/Lombok"
rowsA = [(KIS, "dengan 2021, dengan Palu dan Lombok", "Acuan: dengan 2021, dengan Palu dan Lombok"),
         (KIS, "dengan 2021, tanpa Palu dan Lombok", "Dengan 2021, tanpa Palu dan Lombok"),
         (KIS, "tanpa 2021, dengan Palu dan Lombok", "Tanpa 2021, dengan Palu dan Lombok"),
         (KIS, "tanpa 2021, tanpa Palu dan Lombok", "Tanpa 2021, tanpa Palu dan Lombok"),
         ("2c FE tambahan", "status kota x gelombang", "\\emph{Fixed effects} kota $\\times$ gelombang"),
         ("2c FE tambahan", "desil kepadatan GHS-POP 2005 x gelombang", "\\emph{Fixed effects} desil kepadatan 2005 $\\times$ gelombang"),
         ("2d luaran tanpa hanya-pelajar", "tanpa gelombang 2021", "Tanpa 2021 dan tanpa desa yang hanya melaporkan perkelahian pelajar")]
lines = []
for bag, var, lab in rowsA:
    c = [f"{cel(e8(bag, var, mdl, '2_ProvGel', k))} ({cel(e8(bag, var, mdl, '1_FE', k))})" for mdl, k in (("M1 G", "beta_G"), ("M2 N, L", "gamma_N"))]
    lines.append(f"{lab} & " + " & ".join(c) + " \\\\")
    if lab.startswith("Tanpa 2021, tanpa"):
        lines.append("\\addlinespace")
tab = ("\\begin{tabular}{>{\\raggedright\\arraybackslash}p{7.2cm}cc}\n\\toprule\nVarian & Stok $G$ & Guncangan baru $N$ \\\\\n\\midrule\n" + "\n".join(lines)
       + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v8_2021.tex").write_text(tab)
r_ = e8(KIS, "dengan 2021, tanpa Palu dan Lombok", "M2 N, L", "1_FE", "gamma_N"); r2_ = e8(KIS, "dengan 2021, tanpa Palu dan Lombok", "M2 N, L", "2_ProvGel", "gamma_N")
M.update(anTanpaPaluNs=cel(r_), anTanpaPaluN=f(r2_.b), anTanpaPaluNp=f(r2_.p, 3),
         anKotaN=cel(e8("2c FE tambahan", "status kota x gelombang", "M2 N, L", "2_ProvGel", "gamma_N")),
         anPadatN=cel(e8("2c FE tambahan", "desil kepadatan GHS-POP 2005 x gelombang", "M2 N, L", "2_ProvGel", "gamma_N")))

# history-conditional FE, S5
RF = "3 FE riwayat"
lines = []
for var, lab in (("kelas L x gelombang", "Kelas stok lama $\\times$ gelombang"), ("zona Slab2 dominan x gelombang", "Zona lempeng $\\times$ gelombang")):
    g_ = [cel(e8(RF, var, "M1 G", sp, "beta_G")) for sp in ("2_ProvGel", "1_FE")]
    n_ = [cel(e8(RF, var, "M2 N, L", sp, "gamma_N")) for sp in ("2_ProvGel", "1_FE")]
    p_ = [cel(e8(RF + " + plasebo", var, "M1 G + plasebo", sp, "plasebo (guncangan masa depan)")) for sp in ("2_ProvGel", "1_FE")]
    lines.append(f"{lab} & {g_[0]} ({g_[1]}) & {n_[0]} ({n_[1]}) & {p_[0]} ({p_[1]}) \\\\")
g_ = [cel(e8("5 skema S5", "S5: permutasi dalam zona x periode", "M1 G", sp, "beta_G")) for sp in ("2_ProvGel", "1_FE")]
n_ = [cel(e8("5 skema S5", "S5: permutasi dalam zona x periode", "M2 N, L", sp, "gamma_N")) for sp in ("2_ProvGel", "1_FE")]
lines.append(f"Skema pengacakan zona $\\times$ periode (S5) & {g_[0]} ({g_[1]}) & {n_[0]} ({n_[1]}) & -- \\\\")
tab = ("\\begin{tabular}{>{\\raggedright\\arraybackslash}p{4.6cm}ccc}\n\\toprule\nPembanding & Stok $G$ & Guncangan baru $N$ & \\makecell{\\emph{Placebo} (model $G$)} \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v8_riwayat.tex").write_text(tab)
M.update(rwG=cel(e8(RF, "kelas L x gelombang", "M1 G", "2_ProvGel", "beta_G")), rwN=cel(e8(RF, "kelas L x gelombang", "M2 N, L", "2_ProvGel", "gamma_N")),
         rwPls=cel(e8(RF + " + plasebo", "kelas L x gelombang", "M1 G + plasebo", "1_FE", "plasebo (guncangan masa depan)")),
         rwPlsP=f(e8(RF + " + plasebo", "kelas L x gelombang", "M1 G + plasebo", "1_FE", "plasebo (guncangan masa depan)").p, 3),
         rwPl=cel(e8(RF + " + plasebo", "kelas L x gelombang", "M1 G + plasebo", "2_ProvGel", "plasebo (guncangan masa depan)")),
         rwPlP=f(e8(RF + " + plasebo", "kelas L x gelombang", "M1 G + plasebo", "2_ProvGel", "plasebo (guncangan masa depan)").p, 3))
u5 = U5[U5.metode.str.startswith("RI")].tolak_5pct
M.update(sLimaLo=f(100 * u5.min() + 1e-9, 1), sLimaHi=f(100 * u5.max() + 1e-9, 1))

# placebo redesign table
lines = []
for r in P4.itertuples():
    lab = {"M1 G": "Stok $G$", "M2 N, L": "Guncangan baru $N$"}[r.model]
    lines.append(f"{lab} & {'(1)' if r.spek == '1_FE' else '(2)'} & {f(r.b_utama)}{bt(r.p_ri_utama)} & {f(r.b_plasebo)}{bt(r.p_ri_plasebo)} & "
                 f"{f(hround(r.setengah_lebar_plasebo), 2)} & {f(hround(r.efek_plasebo_terkecil_yang_tersingkir), 2)} & {f(hround(r.rasio_plasebo_thd_utama), 2)} & "
                 f"{f(hround(r.bias_agar_himpunan_utama_memuat_nol), 2)} \\\\")
tab = ("\\begin{tabular}{llrrrrrr}\n\\toprule\n & Spek & \\makecell{Utama} & \\makecell{\\emph{Placebo}} & \\makecell{Setengah lebar\\\\\\emph{placebo}} & "
       "\\makecell{Pra-tren terkecil\\\\yang tersingkir} & \\makecell{$|$\\emph{placebo}$|$/\\\\$|$utama$|$} & \\makecell{Bias yang membuat\\\\utama memuat nol} \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v8_plasebo.tex").write_text(tab)
M.update(prLo=f(P4.efek_plasebo_terkecil_yang_tersingkir.min(), 2), prHi=f(P4.efek_plasebo_terkecil_yang_tersingkir.max(), 2),
         prHwLo=f(P4[P4.spek == "2_ProvGel"].setengah_lebar_plasebo.min(), 2), prHwHi=f(P4[P4.spek == "2_ProvGel"].setengah_lebar_plasebo.max(), 2),
         prBiasG=f(hround(float(P4[(P4.model == "M1 G") & (P4.spek == "1_FE")].bias_agar_himpunan_utama_memuat_nol.iloc[0])), 2),
         prBiasN=f(hround(float(P4[(P4.model == "M2 N, L") & (P4.spek == "1_FE")].bias_agar_himpunan_utama_memuat_nol.iloc[0])), 2))
w21 = {k_: e8("1 leave-one-wave-out", "tanpa gelombang 2021", m_, sp_, c_) for k_, (m_, sp_, c_) in
       {"G": ("M1 G", "2_ProvGel", "beta_G"), "Gs": ("M1 G", "1_FE", "beta_G"), "N": ("M2 N, L", "2_ProvGel", "gamma_N"),
        "Ns": ("M2 N, L", "1_FE", "gamma_N")}.items()}
M.update(lwG=f(w21["G"].b), lwGs=f(w21["Gs"].b), lwN=f(w21["N"].b), lwNs=f(w21["Ns"].b),
         lwPmin=f(min(r_.p for r_ in w21.values()), 3), lwGrasio=f(100 * w21["G"].b / hround(float(U7[(U7.skema == "S3") & (U7.model == "M1 G") & (U7.spek == "2_ProvGel")].b.iloc[0])), 0))
kp_ = EB[(EB.varian == "plasebo K") & EB.koef.str.startswith("plasebo")]
M.update(kPlLo=lo2(float(kp_[kp_.spek == "2_ProvGel"].lo_ri_A.iloc[0])), kPlHi=hi2(float(kp_[kp_.spek == "2_ProvGel"].hi_ri_A.iloc[0])))

# K robustness table
lines = []
for bag, var, mdl, k, lab in (("0 acuan", "semua gelombang", "M4a K", "beta_K", "Acuan"),
                              ("1 leave-one-wave-out", "tanpa gelombang 2021", "M4a K", "beta_K", "Tanpa sensus 2021"),
                              ("6 K", "K ambang VI", "M4a K (ambang VI)", "beta_K", "Ambang MMI~VI"),
                              ("6 K", "K jendela Uhrhammer", "M4a K (jendela Uhrhammer)", "beta_K", "Pengelompokan Uhrhammer (1986)"),
                              ("6 K", "plasebo K", "M4a K + plasebo K", "beta_K", "$K$, dalam model dengan \\emph{placebo}"),
                              ("6 K", "plasebo K", "M4a K + plasebo K", "plasebo K (rangkaian baru masa depan)", "\\emph{Placebo}: rangkaian baru sesudah sensus")):
    a, b = e8(bag, var, mdl, "2_ProvGel", k), e8(bag, var, mdl, "1_FE", k)
    lines.append(f"{lab} & {cel(a)} ({f(a.p, 3)}) & {cel(b)} ({f(b.p, 3)}) \\\\")
tab = ("\\begin{tabular}{lcc}\n\\toprule\nVarian & Spek (2) & Spek (1) \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v8_k.tex").write_text(tab)
k21 = e8("1 leave-one-wave-out", "tanpa gelombang 2021", "M4a K", "2_ProvGel", "beta_K")
kpl = e8("6 K", "plasebo K", "M4a K + plasebo K", "2_ProvGel", "plasebo K (rangkaian baru masa depan)")
kuh = e8("6 K", "K jendela Uhrhammer", "M4a K (jendela Uhrhammer)", "2_ProvGel", "beta_K")
M.update(kTdB=f(k21.b), kTdP=f(k21.p, 3), kPlB=f(kpl.b), kPlP=f(kpl.p, 3), kUhB=cel(kuh),
         kTdRasio=f(100 * k21.b / float(U7[(U7.skema == "S3") & (U7.model == "M4a K") & (U7.spek == "2_ProvGel")].b.iloc[0]), 0))

# DGP audit macros
wsel = W0e.set_index("gelombang")
M.update(dgWinLo=f(100 * W0e[W0e.gelombang > 2011].pangsa_N_dalam_jendela_12_bulan.min(), 0),
         dgWinHi=f(100 * W0e[W0e.gelombang > 2011].pangsa_N_dalam_jendela_12_bulan.max(), 0),
         dgWinSatu=f(100 * float(wsel.loc[2011, "pangsa_N_dalam_jendela_12_bulan"]), 0),
         dgMaxD=f(D109.selisih_b.abs().max(), 3))
ya = A0[A0.tingkat.str.startswith("mentah")].set_index("gelombang")
M.update(dgYaLapan=f(float(ya.loc[2018, "pct_ya"]), 2), dgYaSatu=f(float(ya.loc[2021, "pct_ya"]), 2))
b0 = lambda v, mdl, k: B0[(B0.varian.str.startswith(v)) & (B0.model == mdl) & (B0.spek == "2_ProvGel") & (B0.koef == k)].iloc[0]  # noqa: E731
M.update(dgShareN=f(b0("luaran = 100 x pangsa", "M2 N, L", "gamma_N").b), dgAnggotaN=f(b0("FE tambahan", "M2 N, L", "gamma_N").b))

# ── D110-D113: balance with PODES 2005/2008, baseline control, pre-COVID episodes, PuSGeN measure ─────────────
K79 = pd.read_csv(TAB / "p79_1_keseimbangan.csv")
K80 = pd.read_csv(TAB / "p80_1_keseimbangan_K.csv")
P79 = pd.read_csv(TAB / "p79_2_plasebo.csv")
C80 = pd.concat([pd.read_csv(TAB / "p80_2_konflik_awal.csv"), pd.read_csv(TAB / "p80_3_tanpa_palu_lombok.csv")], ignore_index=True)
A80 = pd.read_csv(TAB / "p80_0_acuan.csv")
E81, T81, J81 = pd.read_csv(TAB / "p81_1_episode.csv"), pd.read_csv(TAB / "p81_2_tumpuk.csv"), pd.read_csv(TAB / "p81_3_uji_bersama.csv")
V82, R82 = pd.read_csv(TAB / "p82_5_validasi_titik.csv"), pd.read_csv(TAB / "p82_4_korelasi.csv")


def kb(D, ciri, reg, lingkup, fe="provinsi"):
    x = D[(D.ciri == ciri) & (D.fe == fe) & (D.regresor == reg) & (D.lingkup == lingkup)]
    assert len(x) == 1, (ciri, reg, lingkup, len(x))
    r = x.iloc[0]
    return pd.Series(dict(b=hround(r.koef_pp_per_sd), p=r.p_ri))


lines = []
for lk in ["gelombang 2011", "gelombang 2014", "gelombang 2018", "gelombang 2021", "gelombang 2024", "gabungan 2011-2024"]:
    c = [cel(kb(K79, "y2008", "N~ (sendiri)", lk)), cel(kb(K79, "y2008", "G~ (sendiri)", lk)), cel(kb(K79, "dy = y2008 - y2005", "N~ (sendiri)", lk)),
         cel(kb(K80, "y2008", "Kbaru~ (sendiri)", lk))]
    lab = lk.replace("gelombang", "Sensus").replace("gabungan 2011-2024", "Kemiringan gabungan")
    lines.append(f"{lab} & " + " & ".join(c) + " \\\\")
jg = lambda D, ciri, reg: f(float(D[(D.ciri == ciri) & (D.fe == "provinsi") & (D.regresor == f"UJI GABUNGAN atas gelombang: jumlah R2 parsial pada {reg}")].p_ri.iloc[0]), 3)  # noqa: E731
dy = "dy = y2008 - y2005"
lines.append(f"Uji gabungan atas sensus ($p$ RI) & {jg(K79, 'y2008', 'N~')} & {jg(K79, 'y2008', 'G~')} & {jg(K79, dy, 'N~')} & {jg(K80, 'y2008', 'Kbaru~')} \\\\")
tab = ("\\begin{tabular}{lcccc}\n\\toprule\n & \\multicolumn{2}{c}{Perkelahian 2008 pada} & \\makecell{Perubahan 2005--2008\\\\pada guncangan baru} & \\makecell{Perkelahian 2008 pada\\\\rangkaian baru} \\\\\n"
       "\\cmidrule(lr){2-3}\nRegresor diukur pada & guncangan baru & stok & & \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v9_seimbang.tex").write_text(tab)
M.update(sbNduasatu=cel(kb(K79, "y2008", "N~ (sendiri)", "gelombang 2021")), sbNduasatuP=f(kb(K79, "y2008", "N~ (sendiri)", "gelombang 2021").p, 3),
         sbJointN=jg(K79, "y2008", "N~"), sbKduasatu=cel(kb(K80, "y2008", "Kbaru~ (sendiri)", "gelombang 2021")), sbJointK=jg(K80, "y2008", "Kbaru~"))

# placebo with pre-panel waves
def pl9(var, sp):
    x = P79[(P79.varian == var) & (P79.spek == sp) & P79.koef.astype(str).str.startswith("plasebo")]
    assert len(x) == 1, (var, sp)
    return x.iloc[0]
lines = []
for var, lab in (("2005-2021", "2005--2021"), ("2011-2021 (pembanding, = plasebo M1 D109)", "2011--2021 (pembanding)"),
                 ("2005-2021, FE kelas stok G x gelombang", "2005--2021, kelas stok $\\times$ gelombang"),
                 ("2011-2021, FE kelas stok G x gelombang", "2011--2021, kelas stok $\\times$ gelombang")):
    c = []
    for sp in ("2_ProvGel", "1_FE"):
        r = pl9(var, sp)
        c.append(f"{f(hround(r.b))}{bt(r.p_ri)} [{lo2(r.lo_ri_A)}; {hi2(r.hi_ri_A)}]")
    lines.append(f"{lab} & " + " & ".join(c) + " \\\\")
tab = ("\\begin{tabular}{lcc}\n\\toprule\nPanel & Spek (2) & Spek (1) \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v9_plasebo.tex").write_text(tab)
r = pl9("2005-2021", "2_ProvGel")
M.update(plPanjangB=f(hround(r.b)), plPanjangLo=lo2(r.lo_ri_A), plPanjangHi=hi2(r.hi_ri_A))

# baseline control and without Palu/Lombok regions
def c8(var, mdl, sp, k, D=C80):
    x = D[(D.varian == var) & (D.model == mdl) & (D.spek == sp) & (D.koef == k)]
    assert len(x) == 1, (var, mdl, sp, k, len(x))
    r = x.iloc[0]
    return pd.Series(dict(b=hround(r.b), p=r.p_ri))
VA = A80.varian.iloc[0]
rowsC = [(VA, A80, "Acuan"), ("FE kategori konflik awal x gelombang, 2011-2024", C80, "Kategori konflik awal $\\times$ gelombang"),
         ("FE kategori konflik awal x gelombang, tanpa gelombang 2021", C80, "Kategori konflik awal $\\times$ gelombang, tanpa 2021"),
         ("tanpa Sulawesi Tengah", C80, "Tanpa Sulawesi Tengah"), ("tanpa NTB", C80, "Tanpa NTB"),
         ("tanpa Sulawesi Tengah dan NTB", C80, "Tanpa Sulawesi Tengah dan NTB")]
lines = []
for var, D, lab in rowsC:
    c = []
    for mdl, k in (("M1 G", "beta_G"), ("M2 N, L", "gamma_N"), ("M4a K", "beta_K")):
        try:
            a_, b_ = c8(var, mdl, "2_ProvGel", k, D), c8(var, mdl, "1_FE", k, D)
            c.append(f"{cel(a_)} ({cel(b_)})")
        except AssertionError:
            c.append("--")
    lines.append(f"{lab} & " + " & ".join(c) + " \\\\")
tab = ("\\begin{tabular}{>{\\raggedright\\arraybackslash}p{5.4cm}ccc}\n\\toprule\nVarian & Stok $G$ & Guncangan baru $N$ & Frekuensi $K$ \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v9_kontrol.tex").write_text(tab)
M.update(kaG=cel(c8("FE kategori konflik awal x gelombang, 2011-2024", "M1 G", "2_ProvGel", "beta_G")),
         kaN=cel(c8("FE kategori konflik awal x gelombang, 2011-2024", "M2 N, L", "2_ProvGel", "gamma_N")),
         kaK=cel(c8("FE kategori konflik awal x gelombang, 2011-2024", "M4a K", "2_ProvGel", "beta_K")),
         kaKtd=f(c8("FE kategori konflik awal x gelombang, tanpa gelombang 2021", "M4a K", "2_ProvGel", "beta_K").b),
         kaKtdP=f(c8("FE kategori konflik awal x gelombang, tanpa gelombang 2021", "M4a K", "2_ProvGel", "beta_K").p, 3),
         slN=cel(c8("tanpa Sulawesi Tengah dan NTB", "M2 N, L", "2_ProvGel", "gamma_N")),
         slNp=f(c8("tanpa Sulawesi Tengah dan NTB", "M2 N, L", "2_ProvGel", "gamma_N").p, 3),
         slK=cel(c8("tanpa Sulawesi Tengah dan NTB", "M4a K", "2_ProvGel", "beta_K")))

# pre-COVID episodes
lines = []
for ep, nm, post in (("E1", "Bengkulu 2007", "2008"), ("E2", "Padang 2009 dan Mentawai 2010", "2011"), ("E3", "Pidie Jaya 2016", "2018")):
    x = E81[(E81.episode == ep) & E81.keterangan.astype(str).str.startswith("KEPALA")]
    r1 = x[x.spek.str.startswith("1")].iloc[0]
    r2 = x[x.spek.str.startswith("2")]
    s2 = f"{f(hround(r2.iloc[0].b))}{bt(r2.iloc[0].p_wcb)} ({f(r2.iloc[0].p_wcb, 3)})" if len(r2) else "--"
    jt = J81[(J81.episode == ep) & J81.spek.str.startswith("1")]
    jp = "--" if jt.p_wcb.isna().all() else f(float(jt.p_wcb.iloc[0]), 3)
    if len(jt) and jt.q.iloc[0] == 1:                               # D118e: with q = 1 the joint WCB test = the single-coefficient test
        ld = E81[(E81.episode == ep) & E81.spek.str.startswith("1") & (E81.jenis == "lead")]
        assert len(ld) == 1
        jp = f(float(ld.p_wcb.iloc[0]), 3)
    lines.append(f"{nm} & {post} & {int(r1.n_kab)} & {f(hround(r1.b))}{bt(r1.p_wcb)} ({f(r1.p_wcb, 3)}) & [{lo2(r1.lo_wcb)}; {hi2(r1.hi_wcb)}] & {s2} & {jp} \\\\")
t1 = T81[T81.waktu_peristiwa == 1].iloc[0]
jt = J81[J81.episode.astype(str).str.startswith("tumpuk")]
lines.append(f"\\addlinespace\nGabungan ketiga episode & sesudah pertama & {int(t1.n_kab)} & {f(hround(t1.b))}{bt(t1.p_wcb)} ({f(t1.p_wcb, 3)}) & [{lo2(t1.lo_wcb)}; {hi2(t1.hi_wcb)}] & -- & {f(float(jt.p_wcb.iloc[0]), 3)} \\\\")
tab = ("\\begin{tabular}{lcrrlcc}\n\\toprule\nEpisode & \\makecell{Sensus sesudah\\\\pertama} & Kab & \\makecell{Spek (1): $\\hat\\beta$\\\\($p$ WCB)} & \\makecell{CI WCB 95\\%} & "
       "\\makecell{Spek (2): $\\hat\\beta$\\\\($p$ WCB)} & \\makecell{Pra-tren\\\\gabungan ($p$)} \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v9_episode.tex").write_text(tab)
M.update(epTumpukB=f(hround(t1.b)), epTumpukP=f(t1.p_wcb, 3))

# PuSGeN measure validation
def v9(dim, kel):
    x = V82[(V82.himpunan == "utama (D104)") & (V82.dimensi == dim) & (V82.kelompok == kel)]
    assert len(x) == 1, (dim, kel, len(x))
    return x.iloc[0]
lines = []
for dim, kel, lab in (("semua", "semua", "Semua pasangan"), ("kelas magnitudo (katalog)", "M7-7,9", "$M$7,0--7,9"), ("kelas magnitudo (katalog)", "M>=8", "$M\\ge8$"),
                      ("rezim", "kerak", "Gempa kerak"), ("rezim", "antarmuka", "Gempa antarmuka"), ("rezim", "intraslab", "Gempa \\emph{intraslab}")):
    try:
        r = v9(dim, kel)
    except AssertionError:
        continue
    lines.append(f"{lab} & {n0(r.n_pasangan)} & {f(r.mae_A, 2)} & {f(r.mae_AMw, 2)} & {f(r.mae_P, 2)} & {f(r.bias_P, 2)} \\\\")
tab = ("\\begin{tabular}{lrrrrr}\n\\toprule\n & Pasangan & Allen & Allen, Mw & GMPE PuSGeN & \\makecell{Bias\\\\PuSGeN} \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v9_ukuran.tex").write_text(tab)
rk = R82.set_index("pasangan")
M.update(puMaeA=f(v9("semua", "semua").mae_A, 2), puMaeP=f(v9("semua", "semua").mae_P, 2), puMaeAm=f(v9("semua", "semua").mae_AMw, 2),
         puKorG=f(float(rk.loc["G P ~ G A (p74)", "dalam_spek2"]), 2), puKorK=f(float(rk.loc["K P ~ K A (p74)", "dalam_spek2"]), 2))

# ── D114: regressions with the PuSGeN measure (P) against Allen (A), with and without 2021 ───────────────────────
U83 = pd.concat([pd.read_csv(TAB / "p83_1_utama.csv"), pd.read_csv(TAB / "p83_2_tanpa_2021.csv")], ignore_index=True)


def u83(kand, sampel, mdl, sp, k):
    x = U83[(U83.kandidat == kand) & (U83.sampel.astype(str).str.startswith(sampel)) & (U83.model == mdl) & (U83.spek == sp) & (U83.koef == k)]
    assert len(x) == 1, (kand, sampel, mdl, sp, k, len(x))
    r = x.iloc[0]
    return pd.Series(dict(b=hround(r.b), p=r.p_ri))


lines = []
for mdl, k, lab in (("M1 G", "beta_G", "Stok kumulatif $G$"), ("M2 N, L", "gamma_N", "Guncangan baru $N$"), ("M2 N, L", "gamma_L", "Stok lama $L$"),
                    ("M4a K", "beta_K", "Frekuensi $K$ (sendiri)"), ("M4b G, K", "beta_G", "$G$, bersama $K$"), ("M4b G, K", "beta_K", "$K$, bersama $G$")):
    c = []
    for kand in ("P", "A"):
        a, b = u83(kand, "2011-2024", mdl, "2_ProvGel", k), u83(kand, "2011-2024", mdl, "1_FE", k)
        c.append(f"{cel(a)} ({cel(b)})")
    for kand in ("P", "A"):
        a = u83(kand, "tanpa", mdl, "2_ProvGel", k)
        c.append(cel(a))
    lines.append(f"{lab} & " + " & ".join(c) + " \\\\")
tab = ("\\begin{tabular}{lcccc}\n\\toprule\n & \\multicolumn{2}{c}{2011--2024} & \\multicolumn{2}{c}{Tanpa sensus 2021, spek (2)} \\\\\n\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\n"
       "Koefisien & PuSGeN & Allen & PuSGeN & Allen \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v10_pusgen.tex").write_text(tab)
M.update(pgG=cel(u83("P", "2011-2024", "M1 G", "2_ProvGel", "beta_G")), pgGp=f(u83("P", "2011-2024", "M1 G", "2_ProvGel", "beta_G").p, 3),
         pgGs=cel(u83("P", "2011-2024", "M1 G", "1_FE", "beta_G")),
         pgN=cel(u83("P", "2011-2024", "M2 N, L", "2_ProvGel", "gamma_N")), pgNp=f(u83("P", "2011-2024", "M2 N, L", "2_ProvGel", "gamma_N").p, 3),
         pgK=cel(u83("P", "2011-2024", "M4a K", "2_ProvGel", "beta_K")), pgKbG=cel(u83("P", "2011-2024", "M4b G, K", "2_ProvGel", "beta_K")),
         pgNtd=f(u83("P", "tanpa", "M2 N, L", "2_ProvGel", "gamma_N").b), pgNtdp=f(u83("P", "tanpa", "M2 N, L", "2_ProvGel", "gamma_N").p, 3),
         pgKtd=f(u83("P", "tanpa", "M4a K", "2_ProvGel", "beta_K").b), pgKtdp=f(u83("P", "tanpa", "M4a K", "2_ProvGel", "beta_K").p, 3),
         pgGmde=f(float(U83[(U83.kandidat == "P") & (U83.sampel == "2011-2024") & (U83.model == "M1 G") & (U83.spek == "2_ProvGel") & (U83.koef == "beta_G")].mde_pct.iloc[0]), 0))

# ── D116: stacked per-quake dose event study (p84); the MAIN ESTIMATE is marked (D118f) ───────────────────────────
R84, B84 = pd.read_csv(TAB / "p84_1_rata.csv"), pd.read_csv(TAB / "p84_4_buang_satu.csv")
E84 = pd.read_csv(TAB / "p84_0_episode.csv")


def r84(var, kel, sp, est):
    x = R84[(R84.varian == var) & (R84.kelompok == kel) & R84.spek.str.startswith(sp) & (R84.estimand == est)]
    assert len(x) == 1, (var, kel, sp, est, len(x))
    return x.iloc[0]


def ci84(r):
    lo = "$-\\infty$" if not np.isfinite(r.lo_wcb) else lo2(r.lo_wcb)
    hi = "$+\\infty$" if not np.isfinite(r.hi_wcb) else hi2(r.hi_wcb)
    return f"[{lo}; {hi}]"


def c84(r):
    return f"{f(hround(r.b))}{bt(r.p_wcb)} ({f(r.p_wcb, 3)})"


EP1, EM1 = "D x waktu peristiwa e = +1", "D x waktu peristiwa e = -1"
ROWS84 = [("utama", "H", EP1, "$\\bigstar$ \\textbf{Estimasi utama}: sensus sesudah pertama, episode bukan 2021 (H)", True),
          ("utama", "H", EM1, "Pra-tren: sensus sebelum $k_0$ (H)", False),
          ("utama", "H", "D x waktu peristiwa e = +2", "Sensus sesudah kedua, memuat 2021 (H)", False),
          ("utama", "C", EP1, "Sensus sesudah pertama = 2021 (C)", False),
          ("utama", "S", EP1, "Sensus sesudah pertama, semua episode (S)", False),
          ("utama", "S", "D x waktu peristiwa e = +2", "Sensus sesudah kedua, semua episode (S)", False),
          ("utama", "H", "heterogenitas: D x L_c x post", "Dosis $\\times$ stok sebelum episode (H)", False),
          ("sens_dosis_A", "H", EP1, "\\emph{Sensitivity}: dosis Allen (H)", False),
          ("sens_wilayah_V", "H", EP1, "\\emph{Sensitivity}: wilayah MMI $\\ge$ V (H)", False)]
lines = []
for var, kel, est, lab, utama in ROWS84:
    r2, r1 = r84(var, kel, "2", est), r84(var, kel, "1", est)
    ln = f"{lab} & {c84(r2)} & {ci84(r2)} & {c84(r1)} & {int(r2.n_episode)}/{int(r2.n_kab)} \\\\"
    lines.append(("\\rowcolor{blue!10} " if utama else "") + ln)
b2 = B84[B84.spek.str.startswith("2")]
lines.append(f"Buang satu episode H (7 varian), rentang $\\hat\\beta$ & \\multicolumn{{2}}{{l}}{{{f(hround(b2.b.min()))} s.d. {f(hround(b2.b.max()))}; $p$ WCB terkecil {f(b2.p_wcb.min(), 3)}}} & & 6/{int(b2.n_kab.min())}--{int(b2.n_kab.max())} \\\\")
tab = ("\\begin{tabular}{p{6.6cm}cccc}\n\\toprule\n & \\multicolumn{2}{c}{Spesifikasi (2)} & Spek (1) & \\\\\n\\cmidrule(lr){2-3}\n"
       "Estimasi & $\\hat\\beta$ ($p$ WCB) & CI WCB 95\\% & $\\hat\\beta$ ($p$ WCB) & Ep/Kab \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v11_d116.tex").write_text(tab)
H = E84[E84.kelompok == "H"]
uh2, uh1 = r84("utama", "H", "2", EP1), r84("utama", "H", "1", EP1)
yk0 = float(np.average([r[f"rata_y_{int(r.k0)}"] for _, r in H.iterrows()], weights=H.n_satuan_iv))
dbar = float(np.average(H.dosis_rata, weights=H.n_satuan_iv))
M.update(utB=f(hround(uh2.b)) + bt(uh2.p_wcb), utP=f(uh2.p_wcb, 3), utLo=lo2(uh2.lo_wcb), utHi=hi2(uh2.hi_wcb),
         utBs=f(hround(uh1.b)) + bt(uh1.p_wcb), utPs=f(uh1.p_wcb, 3), utKab=str(int(uh2.n_kab)), utEp=str(int(uh2.n_episode)),
         utEpAll=str(len(E84)), utEpC=str(len(E84) - len(H)), utY=f(yk0, 2), utD=f(dbar, 2),
         utDampak=f(hround(uh2.b * dbar)), utDampakLo=lo2(uh2.lo_wcb * dbar), utDampakHi=hi2(uh2.hi_wcb * dbar),
         utLead=c84(r84("utama", "H", "2", EM1)), utC=c84(r84("utama", "C", "2", EP1)), utSdua=c84(r84("utama", "S", "2", "D x waktu peristiwa e = +2")),
         utHdua=c84(r84("utama", "H", "2", "D x waktu peristiwa e = +2")), utA=c84(r84("sens_dosis_A", "H", "2", EP1)),
         utBsMin=f(hround(b2.b.min())), utBsMax=f(hround(b2.b.max())), utBsP=f(b2.p_wcb.min(), 3))
log.info(f"D116 main: b {uh2.b:.4f} p {uh2.p_wcb:.4f} CI [{uh2.lo_wcb:.3f}; {uh2.hi_wcb:.3f}]; mean dose H {dbar:.4f}; mean y at k0 {yk0:.4f}")

# ── D118: sensitivity package (p86): M3 with P, reference rock, half-life 3/12, Borusyak-Hull IV ────────────────────
H86, IV86 = pd.read_csv(TAB / "p86_1_hasil.csv"), pd.read_csv(TAB / "p86_2_iv.csv")


def h86(v, sampel, mdl, sp, k):
    x = H86[(H86.varian == v) & (H86.sampel.astype(str).str.startswith(sampel)) & (H86.model == mdl) & (H86.spek == sp) & (H86.koef == k)]
    assert len(x) == 1, (v, sampel, mdl, sp, k, len(x))
    r = x.iloc[0]
    return pd.Series(dict(b=hround(r.b), p=r.p_ri))


KO86 = [("M1 G", "beta_G", "Stok kumulatif $G$ (M1)", True), ("M2 N, L", "gamma_N", "Guncangan baru $N$ (M2)", False),
        ("M2 N, L", "gamma_L", "Stok lama $L$ (M2)", False), ("M3 N, L, H", "gamma_N", "$N$ (M3)", False), ("M3 N, L, H", "gamma_L", "$L$ (M3)", False),
        ("M3 N, L, H", "gamma_H (N x L terpusat)", "Interaksi $\\tilde H$ (M3)", False), ("M4a K", "beta_K", "Frekuensi $K$ (M4a)", False)]
VV86 = ("P", "P760", "Ph3", "Ph12")
blocks = []
for sampel, judul in (("2011-2024", "2011--2024"), ("tanpa", "Tanpa sensus 2021")):
    ls_ = [f"\\multicolumn{{5}}{{l}}{{\\textit{{{judul}}}}} \\\\"]
    for mdl, k, lab, tanda in KO86:
        c = [f"{cel(h86(v, sampel, mdl, '2_ProvGel', k))} ({cel(h86(v, sampel, mdl, '1_FE', k))})" for v in VV86]
        ls_.append(("\\rowcolor{blue!10} " if tanda and sampel == "2011-2024" else "") + f"{lab} & " + " & ".join(c) + " \\\\")
    blocks.append("\n".join(ls_))
ivl = []
for sampel, judul in (("2011-2024", "2011--2024"), ("tanpa", "Tanpa sensus 2021")):
    a = IV86[IV86.sampel.astype(str).str.startswith(sampel)].set_index("spek")
    r2, r1 = a.loc["2_ProvGel"], a.loc["1_FE"]
    ivl.append(f"IV Borusyak--Hull, {judul} & {f(hround(r2.b_iv))}{bt(r2.p_ri_nol)} ({f(hround(r1.b_iv))}{bt(r1.p_ri_nol)}) & "
               f"\\multicolumn{{3}}{{l}}{{tahap pertama $\\pi$ {f(r2.pi_tahap_pertama, 3)}, $F$ {f(r2.F_kab, 0)}; $p$ RI nol {f(r2.p_ri_nol, 3)} ({f(r1.p_ri_nol, 3)})}} \\\\")
tab = ("\\begin{tabular}{lcccc}\n\\toprule\nKoefisien & \\makecell{PuSGeN\\\\(dasar)} & \\makecell{Vs30\\\\760 m/s} & \\makecell{\\emph{Half-life}\\\\3 tahun} & \\makecell{\\emph{Half-life}\\\\12 tahun} \\\\\n\\midrule\n"
       + "\n\\addlinespace\n".join(blocks) + "\n\\addlinespace\n" + "\n".join(ivl) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v12_d118.tex").write_text(tab)
for v, nm in (("P", "Dasar"), ("P760", "Batu"), ("Ph3", "Tiga"), ("Ph12", "Dubel")):
    M[f"dG{nm}"] = cel(h86(v, "2011-2024", "M1 G", "2_ProvGel", "beta_G"))
    M[f"dGtd{nm}"] = cel(h86(v, "tanpa", "M1 G", "2_ProvGel", "beta_G"))
    M[f"dN{nm}"] = cel(h86(v, "2011-2024", "M2 N, L", "2_ProvGel", "gamma_N"))
    M[f"dH{nm}"] = cel(h86(v, "2011-2024", "M3 N, L, H", "2_ProvGel", "gamma_H (N x L terpusat)"))
    M[f"dHp{nm}"] = f(h86(v, "2011-2024", "M3 N, L, H", "2_ProvGel", "gamma_H (N x L terpusat)").p, 3)
a = IV86.set_index(["sampel", "spek"])
M.update(ivB=f(hround(a.loc[("2011-2024", "2_ProvGel")].b_iv)) + bt(a.loc[("2011-2024", "2_ProvGel")].p_ri_nol),
         ivP=f(a.loc[("2011-2024", "2_ProvGel")].p_ri_nol, 3), ivPi=f(a.loc[("2011-2024", "2_ProvGel")].pi_tahap_pertama, 3),
         ivF=f(a.loc[("2011-2024", "2_ProvGel")].F_kab, 0), ivRf=f(hround(a.loc[("2011-2024", "2_ProvGel")].b_bentuk_tereduksi)),
         ivBtd=f(hround(a.loc[("tanpa gelombang 2021", "2_ProvGel")].b_iv)) + bt(a.loc[("tanpa gelombang 2021", "2_ProvGel")].p_ri_nol))
S86 = pd.read_csv(TAB / "p86_skala.csv")
M.update(korBatu=f(float(S86[(S86.varian == "P760") & (S86.suku == "G")].kor_G_dengan_P.iloc[0]), 2),
         korTiga=f(float(S86[(S86.varian == "Ph3") & (S86.suku == "G")].kor_G_dengan_P.iloc[0]), 2),
         korDubel=f(float(S86[(S86.varian == "Ph12") & (S86.suku == "G")].kor_G_dengan_P.iloc[0]), 2))

# ── D119: 2011-anchored units, 2011 map, eight exposure measures, TWFE (q05) ──────────────────────────────────────
Q5, Q5J = pd.read_csv(TAB / "q05_1_twfe.csv"), pd.read_csv(TAB / "q05_2_jumlah_gempa.csv")
Q5K = pd.read_csv(TAB / "q05_kor.csv", index_col=0)
Q1H = pd.read_csv(TAB / "q01_hitungan.csv") if (TAB / "q01_hitungan.csv").exists() else None
URUT = [("MMI_SM", "MMI ShakeMap", "teramati"), ("PGA_SM", "PGA ShakeMap", "teramati"), ("MMI_P", "MMI PuSGeN", "ramalan"),
        ("PGA_P", "PGA PuSGeN", "ramalan"), ("PGA_Z", "PGA Zhao (2006)", "ramalan"), ("MMI_A", "MMI Allen", "ramalan"),
        ("PROM", "Promotor, tanpa kedalaman", "indeks"), ("PROM_H", "Promotor, dengan kedalaman", "indeks"), ("K_P", "Frekuensi rangkaian", "indeks")]


def ng(x):
    return f"{int(x):,}".replace(",", ".")


lines = []
for kd, nm, jenis in URUT:
    kor = f(float(Q5K.loc[f"G_{kd}", "G_MMI_SM"]), 2) + (" (acuan)" if kd == "MMI_SM" else "")
    korp = f(float(Q5K.loc[f"G_{kd}", "G_PROM"]), 2) + (" (acuan)" if kd == "PROM" else "")
    if kd == "K_P":
        r = Q5J[Q5J.kode == "MMI_P"].iloc[0]
        lines.append(f"{nm} & {jenis} & \\multicolumn{{5}}{{c}}{{rangkaian dari MMI PuSGeN: {ng(r.rangkaian)}}} & {kor} & {korp} \\\\")
        continue
    r = Q5J[Q5J.kode == kd].iloc[0]
    vi = "--" if pd.isna(r.gempa_mmi_ge_VI) else ng(r.gempa_mmi_ge_VI)
    lines.append(f"{nm} & {jenis} & {ng(r.gempa_menyumbang)} & {ng(r.rangkaian)} & {vi} & {ng(r.pasangan_satuan_gempa)} & {ng(r.satuan_pernah_terpapar)} & {kor} & {korp} \\\\")
tab = ("\\begin{tabular}{llrrrrrcc}\n\\toprule\n & & \\multicolumn{5}{c}{Gempa sejak 1 Jan 2000 yang menyumbang} & \\multicolumn{2}{c}{Korelasi stok dengan} \\\\\n"
       "\\cmidrule(lr){3-7}\\cmidrule(lr){8-9}\nUkuran & Jenis & Gempa & Rangkaian & \\makecell{MMI\\\\$\\ge$ VI} & \\makecell{Pasangan\\\\satuan--gempa} & \\makecell{Satuan\\\\terpapar} & "
       "\\makecell{MMI\\\\ShakeMap} & \\makecell{Promotor tanpa\\\\kedalaman} \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v13_ukuran.tex").write_text(tab)
WINS = ["2000-2011", "2011-2014", "2014-2018", "2018-2021", "2021-2024"]
lines = []
for kd, nm, jenis in URUT[:-1]:
    r = Q5J[Q5J.kode == kd].iloc[0]
    lines.append(f"{nm} & " + " & ".join(ng(r[f"gempa_{w}"]) for w in WINS) + f" & {ng(r.gempa_menyumbang)} \\\\")
tab = ("\\begin{tabular}{lrrrrrr}\n\\toprule\nUkuran & \\makecell{1 Jan 2000--\\\\awal 2011} & 2011--2014 & 2014--2018 & 2018--2021 & 2021--2024 & Jumlah \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v13_jumlah.tex").write_text(tab)


def q5(sn, kd, koef, sp, form):
    x = Q5[(Q5.sampel == sn) & (Q5.model == ("M1 " if koef == "G" else "M2 ") + kd) & (Q5.koef == koef) & (Q5.spek == sp) & (Q5.bentuk == form)]
    assert len(x) == 1, (sn, kd, koef, sp, form, len(x))
    return x.iloc[0]


def c5(r):
    return f"{f(hround(r.b))}{bt(r.p_bintang)}"


lines = []
for kd, nm, jenis in URUT:
    c = []
    for sn in ("2011-2024", "tanpa gelombang 2021"):
        for form in ("biasa", "recentered"):
            for sp in (1, 2):
                c.append(c5(q5(sn, kd, "G", sp, form)))
    lines.append(f"{nm} & " + " & ".join(c) + " \\\\")
tab = ("\\begin{tabular}{lcccccccc}\n\\toprule\n & \\multicolumn{4}{c}{2011--2024} & \\multicolumn{4}{c}{Tanpa sensus 2021} \\\\\n\\cmidrule(lr){2-5}\\cmidrule(lr){6-9}\n"
       " & \\multicolumn{2}{c}{TWFE biasa} & \\multicolumn{2}{c}{\\emph{Recentered}} & \\multicolumn{2}{c}{TWFE biasa} & \\multicolumn{2}{c}{\\emph{Recentered}} \\\\\n"
       "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}\\cmidrule(lr){8-9}\nUkuran & (1) & (2) & (1) & (2) & (1) & (2) & (1) & (2) \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v13_twfe.tex").write_text(tab)
lines = []
for kd, nm, jenis in URUT[:-1]:
    c = []
    for koef in ("N", "L"):
        for form in ("biasa", "recentered"):
            c.append(c5(q5("2011-2024", kd, koef, 2, form)))
    lines.append(f"{nm} & " + " & ".join(c) + " \\\\")
tab = ("\\begin{tabular}{lcccc}\n\\toprule\n & \\multicolumn{2}{c}{Guncangan baru $N$} & \\multicolumn{2}{c}{Stok lama $L$} \\\\\n\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\n"
       "Ukuran & TWFE biasa & \\emph{Recentered} & TWFE biasa & \\emph{Recentered} \\\\\n\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_v13_nl.tex").write_text(tab)
r0 = Q5[(Q5.sampel == "2011-2024")].iloc[0]
r3 = Q5[(Q5.sampel == "tanpa gelombang 2021")].iloc[0]
pr = Q5[(Q5.sampel == "tanpa gelombang 2021") & (Q5.bentuk == "recentered") & Q5.model.str.startswith("M1")].p_ri
M.update(qPop=ng(r0.n_satuan), qKab=ng(r0.n_kab), qY=f(r0.rata_y, 2), qYtd=f(r3.rata_y, 2), qPrMin=f(pr.min(), 2), qPrMax=f(pr.max(), 2),
         qSmB=c5(q5("2011-2024", "MMI_SM", "G", 2, "recentered")), qSmP=f(q5("2011-2024", "MMI_SM", "G", 2, "recentered").p_ri, 3),
         qSmBs=c5(q5("2011-2024", "MMI_SM", "G", 1, "recentered")),
         qSmTd=c5(q5("tanpa gelombang 2021", "MMI_SM", "G", 2, "biasa")), qSmTdP=f(q5("tanpa gelombang 2021", "MMI_SM", "G", 2, "biasa").p_t_kab, 3),
         qSmTdR=c5(q5("tanpa gelombang 2021", "MMI_SM", "G", 2, "recentered")), qSmTdRP=f(q5("tanpa gelombang 2021", "MMI_SM", "G", 2, "recentered").p_ri, 3),
         qPromB=c5(q5("2011-2024", "PROM", "G", 2, "recentered")), qPromP=f(q5("2011-2024", "PROM", "G", 2, "recentered").p_ri, 3),
         qKorP=f(float(Q5K.loc["G_MMI_P", "G_MMI_SM"]), 2), qKorZ=f(float(Q5K.loc["G_PGA_Z", "G_MMI_SM"]), 2), qKorA=f(float(Q5K.loc["G_MMI_A", "G_MMI_SM"]), 2),
         qKorPr=f(float(Q5K.loc["G_PROM", "G_MMI_SM"]), 2), qKorPrH=f(float(Q5K.loc["G_PROM_H", "G_MMI_SM"]), 2),
         qSmEv=ng(Q5J[Q5J.kode == "MMI_SM"].event_shakemap_tersedia.iloc[0]), qSmCocok=ng(Q5J[Q5J.kode == "MMI_SM"].event_shakemap_tercocok.iloc[0]))

# ── stars on every coefficient macro in the text (Billy, 23 Nov 2026), from its RI p macro ───────────────────
PAIRS = [("alB", "alP"), ("alProvB", "alProvP"), ("alViB", "alViP"), ("alPlB", "alPlP"), ("alProvPlB", "alProvPlP"),
         ("promB", "promP"), ("promTkB", "promTkP"), ("promTkProvB", "promTkProvP"), ("promProvB", "promProvP"),
         ("smB", "smP"), ("pgaB", "pgaP"), ("gB", "gP"), ("gBs", "gPs"), ("nB", "nP"), ("nBs", "nPs"), ("lB", "lP"),
         ("lBs", "lPs"), ("bSatu", "bSatuP"), ("bSatuS", "bSatuPs"), ("bDuaB", "bDuaP"), ("bTiga", "bTigaP"),
         ("bTigaS", "bTigaPs"), ("bLama", "bLamaP"), ("nlB", "nlP"), ("meBawahB", "meBawahP"), ("meTengahB", "meTengahP"),
         ("meAtasB", "meAtasP"), ("fsPl", "fsPlP"), ("fsSumB", "fsSumP"), ("fDuaBelasB", "fDuaBelasP"), ("fOldB", "fOldP"),
         ("sfTigaSB", "sfTigaSP"), ("sfB", "sfP"), ("sfGB", "sfGP")]
PAIRS += [(f"{k}B{s_}", f"{k}P{s_}") for k in ("vG", "vN", "vL", "vD", "vH", "vK", "vKg", "vGk") for s_ in ("", "s")]
for kb, kp in PAIRS:
    assert kb in M and kp in M, (kb, kp)
    M[kb] = M[kb] + bt(float(M[kp].replace(".", "").replace(",", ".")))
(OUT / "angka2.tex").write_text("% generated by 1. dofiles/p64_laporan_promotor_komprehensif.py\n"
                                + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
for k, v in M.items():
    log.info(f"  {k} = {v}")
log.info("# p64 done")
