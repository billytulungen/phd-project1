"""
p24_laporan_promotor.py  (v2_fable; report to the promotor, 17 Nov 2026; reads CSV/log outputs only, no estimation)
-----------------------
Tables, figure and number macros for quality_reports/laporan_promotor_2026-11-17/ (LaTeX). Version 2 (17 Nov
afternoon, D67): the report's index is the promotor's formula with yearly accumulation (p29): D73 version = monthly blocks, hypocentral distance, all quakes, m = 180 months, half-life 6 years. Earlier version (continuous age, 10 km floor; p18/p19/p26/p28) kept
in p24_laporan_promotor_v1.py.bak.
Input : 5. output/tables/{p29_*_bulan_hipo.csv (twfe, ri, radius, deskripsi), p27_promotor_harfiah.csv,
        p25_keterbandingan_promotor.csv}, 2. log/p29_bobot.log, 4. cleandata/{p14_gempa_rangkaian.csv,
        c11_units_titik_CAS26.parquet, d10_panel_paparan_v3_vi.dta, p29_promotor_tahunan_B11.dta}
Output: quality_reports/laporan_promotor_2026-11-17/{angka.tex, tab_statis.tex, tab_dl.tex, tab_ri.tex,
        tab_radius.tex, tab_frek.tex, tab_jarak.tex, fig_dl.pdf}
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p24_laporan_promotor.py"
"""
import re
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p24_laporan_promotor")
OUT = K.V2 / "quality_reports/laporan_promotor_2026-11-17"
# D76: report index = promotor formula, monthly, hypocentral distance, felt radius (Allen et al. 2012, MMI >= V)
SUF = "_bulan_hipo_r100_2000"     # D80: fixed 100 km radius, hypocentral distance, no MMI, quakes since 2000
TW = pd.read_csv(K.TAB / f"p29_twfe{SUF}.csv")
RI = pd.read_csv(K.TAB / f"p29_ri{SUF}.csv")
RDV = pd.read_csv(K.TAB / f"p29_radius{SUF}.csv")
DS = pd.read_csv(K.TAB / f"p29_deskripsi{SUF}.csv")
# fixed radii without the felt restriction (D73) and the unfloored epicentral index (D72) for comparison
RD = pd.read_csv(K.TAB / f"p29_radius{SUF}.csv")   # D80: fixed radii from the same run (quakes since 2000)
TW73, RI73 = pd.read_csv(K.TAB / "p29_twfe_bulan_hipo.csv"), pd.read_csv(K.TAB / "p29_ri_bulan_hipo.csv")
TW72, RI72 = pd.read_csv(K.TAB / "p29_twfe_bulan.csv"), pd.read_csv(K.TAB / "p29_ri_bulan.csv")
DS72 = pd.read_csv(K.TAB / "p29_deskripsi_bulan.csv")
mac = []


def kom(x, d=2):
    s = f"{abs(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("$-$" if x < 0 and round(abs(x), d) > 0 else "") + s


def M(n, v):
    mac.append(f"\\newcommand{{\\{n}}}{{{v}}}")


def tw(s, v, sp, k):
    return TW[(TW.set == s) & (TW.varian == v) & (TW.spek == sp) & (TW.koef == k)].iloc[0]


def ri(s, v, sp, k):
    return RI[(RI.set == s) & (RI.varian == v) & (RI.spek == sp) & (RI.koef == k)].iloc[0]


def ci(r):
    return f"{kom(r.b)} [{kom(r.lo)}; {kom(r.hi)}]"


PANEL = (("B11", "2011"), ("B08", "2008"), ("B05", "2005"))

# static table
L = [r"\begin{tabular}{llccc}", r"\toprule",
     r"Baseline & Efek tetap & \makecell{Per 1 SD indeks\\{[}interval 95\%{]}} & \makecell{\% rata-rata\\dasar} & "
     r"\makecell{+ karakteristik awal\\$\times$ gelombang} \\", r"\midrule"]
for s, lab in PANEL:
    for sp, fl in (("N", "desa + gelombang"), ("P", "desa + provinsi$\\times$gelombang")):
        a, x = tw(s, "utama", sp, "statis"), tw(s, "utama", sp, "statis_X")
        L.append(f"{lab} & {fl} & {ci(a)} & {kom(a.pct_dasar, 0)}\\% & {ci(x)} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
(OUT / "tab_statis.tex").write_text("\n".join(L) + "\n")

# distributed lag table
L = [r"\begin{tabular}{llcccc}", r"\toprule",
     r"Baseline & Efek tetap & \makecell{Plasebo: gempa\\sesudah sensus} & \makecell{Gempa sejak\\sensus lalu} & "
     r"\makecell{Satu gelombang\\lalu} & \makecell{Dua gelombang\\lalu} \\", r"\midrule"]
for s, lab in PANEL:
    for sp, fl in (("N", "desa + gel."), ("P", "desa + prov.$\\times$gel.")):
        L.append(f"{lab} & {fl} & " + " & ".join(ci(tw(s, "utama", sp, k)) for k in ("F1", "L0", "L1", "L2")) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
(OUT / "tab_dl.tex").write_text("\n".join(L) + "\n")

# randomization inference table
L = [r"\begin{tabular}{llcccc}", r"\toprule",
     r"Baseline & Koefisien & Estimasi & \makecell{Rata-rata sejarah\\tandingan} & Terekentering [interval] & "
     r"\makecell{$p$\\pengacakan} \\", r"\midrule"]
for s, lab in PANEL:
    for sp, fl in (("N", "statis, desa + gel."), ("P", "statis, desa + prov.$\\times$gel.")):
        r = ri(s, "utama", sp, "statis")
        L.append(f"{lab} & {fl} & {kom(r.b_teramati)} & {kom(r.rata_tarikan)} & {kom(r.b_rekentering)} "
                 f"[{kom(r.lo)}; {kom(r.hi)}] & {kom(r.p_ri, 3)} \\\\")
    if s == "B11":
        for sp, fl in (("N", "plasebo, desa + gel."), ("P", "plasebo, desa + prov.$\\times$gel.")):
            r = ri(s, "utama", sp, "F1")
            L.append(f" & {fl} & {kom(r.b_teramati)} & {kom(r.rata_tarikan)} & {kom(r.b_rekentering)} "
                     f"[{kom(r.lo)}; {kom(r.hi)}] & {kom(r.p_ri, 3)} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
(OUT / "tab_ri.tex").write_text("\n".join(L) + "\n")

# figure: distributed lag B11
fig, ax = plt.subplots(figsize=(7.0, 3.6))
lab = {"F1": "Gempa sesudah\nsensus (plasebo)", "L0": "Sejak sensus\nsebelumnya", "L1": "Satu gelombang\nlalu",
       "L2": "Dua gelombang\nlalu"}
for o, (sp, c, m, nm) in zip((-0.1, 0.1), (("N", "#1B3A5C", "o", "Efek tetap desa + gelombang"),
                                           ("P", "#8c6d31", "s", "Efek tetap desa + provinsi × gelombang"))):
    rr = [tw("B11", "utama", sp, k) for k in ("F1", "L0", "L1", "L2")]
    bs, lo, hi = (np.array([getattr(r, a) for r in rr]) for a in ("b", "lo", "hi"))
    ax.errorbar(np.arange(4) + o, bs, yerr=[bs - lo, hi - bs], fmt=m, color=c, capsize=3, ms=5, label=nm)
ax.axhline(0, color="0.4", lw=0.8)
ax.axvline(0.5, color="0.7", lw=0.8, ls="--")
ax.set_xticks(range(4))
ax.set_xticklabels([lab[k] for k in ("F1", "L0", "L1", "L2")], fontsize=8)
ax.set_ylabel("Poin persen per 1 SD\nkomponen gempa baru", fontsize=8)
ax.legend(frameon=False, fontsize=7.5, loc="lower left")
for sp_ in ("top", "right"):
    ax.spines[sp_].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "fig_dl.pdf")

# radius table and frequency table
L = [r"\begin{tabular}{lccccc}", r"\toprule",
     r"Radius & \makecell{Satuan-gelombang\\tanpa gempa} & \makecell{TWFE desa + gelombang\\{[}interval 95\%{]}} & "
     r"\makecell{$p$ pengacakan\\gempa} & \makecell{Plasebo: $p$\\pengacakan} & "
     r"\makecell{+ karakteristik awal\\$\times$ gelombang} \\", r"\midrule"]
for _, r in RD.iterrows():
    lbl = "100 km (indeks laporan)" if int(r.radius) == 100 else f"{int(r.radius)} km"
    L.append(f"{lbl} & {kom(r.pct_tanpa_gempa, 0)}\\% & {kom(r.b_N)} [{kom(r.lo_N)}; {kom(r.hi_N)}] & "
             f"{kom(r.ri_p_statis, 3)} & {kom(r.ri_p_F1, 2)} & {kom(r.bX_N)} [{kom(r.loX_N)}; {kom(r.hiX_N)}] \\\\")
q73 = lambda T_, k_, sp="N": T_[(T_.set == "B11") & (T_.varian == "utama") & (T_.spek == sp) & (T_.koef == k_)].iloc[0]
hv = lambda T_, k_, sp="N": T_[(T_.set == "B11") & (T_.varian == "hiposentral") & (T_.spek == sp) & (T_.koef == k_)].iloc[0]
a, p, pf = hv(TW, "statis"), hv(RI, "statis"), hv(RI, "F1")
x = type("x", (), dict(b=np.nan, lo=np.nan, hi=np.nan))()
L.append(f"tanpa batas & 0\\% & {ci(a)} & {kom(p.p_ri, 3)} & {kom(pf.p_ri, 2)} & -- \\\\")
v = RDV[RDV.radius.astype(str) == "100"].iloc[0]
L += [r"\bottomrule", r"\end{tabular}"]
(OUT / "tab_radius.tex").write_text("\n".join(L) + "\n")

L = [r"\begin{tabular}{lccc}", r"\toprule",
     r" & Frekuensi saja & \multicolumn{2}{c}{Dimasukkan bersama} \\ \cmidrule(lr){3-4}",
     r"Radius & Frekuensi & Frekuensi & $\text{Richter}/d^2$ \\", r"\midrule"]
for _, r in RD.iterrows():
    L.append(f"{int(r.radius)} km & {kom(r.b_frekuensi)} ({kom(r.se_frekuensi)}) & {kom(r.b_frek_bersama)} "
             f"({kom(r.se_frek_bersama)}) & {kom(r.b_G_bersama)} ({kom(r.se_G_bersama)}) \\\\")
for nm_, col in (("frekSeratus", "b_frekuensi"), ("frekBersama", "b_frek_bersama"), ("promBersama", "b_G_bersama")):
    M(nm_, kom(v[col]))
M("seFrekBersama", kom(v.se_frek_bersama)); M("sePromBersama", kom(v.se_G_bersama))
M("pctTanpaSeratus", kom(v.pct_tanpa_gempa, 0))
L += [r"\bottomrule", r"\end{tabular}"]
(OUT / "tab_frek.tex").write_text("\n".join(L) + "\n")
M("pTanpaGempaLimapuluh", kom(RD[RD.radius == 50].pct_tanpa_gempa.iloc[0], 0))

# distance variants
VL = {"utama": r"Hiposentral, radius 100 km (indeks laporan)", "hiposentral": r"Hiposentral, tanpa batas jarak",
      "lantai10": r"Episentral, minimal 10 km"}
L = [r"\begin{tabular}{lccccc}", r"\toprule",
     r"Jarak & \makecell{Desa + gelombang\\{[}interval 95\%{]}} & \makecell{Desa + provinsi\\$\times$ gelombang} & "
     r"\makecell{$p$ pengacakan\\gempa} & \makecell{Plasebo\\{[}interval 95\%{]}} & \makecell{Plasebo: $p$\\pengacakan} \\",
     r"\midrule"]
for v, lb in VL.items():
    L.append(f"{lb} & {ci(tw('B11', v, 'N', 'statis'))} & {ci(tw('B11', v, 'P', 'statis'))} & "
             f"{kom(ri('B11', v, 'N', 'statis').p_ri, 3)} & {ci(tw('B11', v, 'N', 'F1'))} & "
             f"{kom(ri('B11', v, 'N', 'F1').p_ri, 2)} \\\\")
e72 = lambda T_, k_, sp="N": T_[(T_.set == "B11") & (T_.varian == "utama") & (T_.spek == sp) & (T_.koef == k_)].iloc[0]
L.append(f"Episentral, tanpa batas bawah & {ci(e72(TW72, 'statis'))} & {ci(e72(TW72, 'statis', 'P'))} & "
         f"{kom(e72(RI72, 'statis').p_ri, 3)} & {ci(e72(TW72, 'F1'))} & {kom(e72(RI72, 'F1').p_ri, 2)} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
(OUT / "tab_jarak.tex").write_text("\n".join(L) + "\n")
M("jarakHipo", ci(tw("B11", "hiposentral", "N", "statis"))); M("pJarakHipo", kom(ri("B11", "hiposentral", "N", "statis").p_ri, 3))

# numbers for the text
d = DS[(DS.set == "B11")].set_index("varian")
M("sdIndeks", kom(d.loc["utama", "sd"], 3))
M("minIndeks", kom(d.loc["utama", "minimum"], 4))
M("medIndeks", kom(d.loc["utama", "median"], 3))
M("maksMedian", kom(d.loc["utama", "maks_per_median"], 0))
M("porsiSatuPersen", kom(100 * d.loc["utama", "porsi_1pct"], 0))
M("maksMedianLantai", kom(d.loc["lantai10", "maks_per_median"], 0))
d72 = DS72[DS72.set == "B11"].set_index("varian")
M("maksMedianEpi", kom(d72.loc["utama", "maks_per_median"], 0))
M("porsiSatuPersenEpi", kom(100 * d72.loc["utama", "porsi_1pct"], 0))
M("maksMedianHipo", kom(d.loc["hiposentral", "maks_per_median"], 0))
M("pctNolUtama", kom(d.loc["utama", "pct_nol"], 0))
M("porsiSatuPersenLantai", kom(100 * d.loc["lantai10", "porsi_1pct"], 0))
M("porsiTurun", kom(d.loc["utama", "pct_turun"], 0))
M("rataBaru", kom(d.loc["utama", "rata_baru"], 3))
M("rataPeluruhan", kom(d.loc["utama", "rata_peluruhan"], 3))
NMP = {"B11": "Sebelas", "B08": "Delapan", "B05": "Lima"}      # LaTeX macro names cannot contain digits
for s, _ in PANEL:
    a, n_ = tw(s, "utama", "N", "statis"), NMP[s]
    M(f"b{n_}", kom(a.b)); M(f"ci{n_}", ci(a)); M(f"pct{n_}", kom(-a.pct_dasar, 0))
    M(f"bP{n_}", kom(tw(s, "utama", "P", "statis").b)); M(f"ciP{n_}", ci(tw(s, "utama", "P", "statis")))
    M(f"x{n_}", ci(tw(s, "utama", "N", "statis_X"))); M(f"xP{n_}", ci(tw(s, "utama", "P", "statis_X")))
    M(f"p{n_}", kom(ri(s, "utama", "N", "statis").p_ri, 3)); M(f"pP{n_}", kom(ri(s, "utama", "P", "statis").p_ri, 3))
    M(f"rc{n_}", kom(ri(s, "utama", "N", "statis").b_rekentering))
for k, nm in (("F1", "Plasebo"), ("L0", "Nol"), ("L1", "Satu"), ("L2", "Dua")):
    M(f"dl{nm}", ci(tw("B11", "utama", "N", k)))
M("jarakLantai", ci(tw("B11", "lantai10", "N", "statis"))); M("pJarakLantai", kom(ri("B11", "lantai10", "N", "statis").p_ri, 3))
M("jarakEpi", ci(e72(TW72, "statis"))); M("pJarakEpi", kom(e72(RI72, "statis").p_ri, 3))
M("pPlasebo", kom(ri("B11", "utama", "N", "F1").p_ri, 2)); M("pPlaseboP", kom(ri("B11", "utama", "P", "F1").p_ri, 2))
M("rerataY", kom(tw("B11", "utama", "N", "statis").rerata_y))

T27 = pd.read_csv(K.TAB / "p27_promotor_harfiah.csv")
for f, nm in (("tanpa_lantai", "TanpaLantai"), ("lantai10", "Lantai")):
    q = T27[(T27.jarak == f) & (T27.fe == "N") & (T27.spek == "dengan_plasebo")]
    M(f"harfiah{nm}", ci(q[q.koef == "tahun_t"].iloc[0]))
    M(f"harfiahPlasebo{nm}", ci(q[q.koef == "plasebo_sesudah"].iloc[0]))
T25 = pd.read_csv(K.TAB / "p25_keterbandingan_promotor.csv")
M("pTingkatLama", kom(T25[(T25.uji == "BH_rekentering") & (T25.karakteristik == "GABUNGAN")].p_ri.iloc[0], 2))

C = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
C = C[pd.to_datetime(C.time) >= "2000-01-01"]          # D80: quakes since 2000
M("nGempa", f"{len(C):,}".replace(",", "."))
M("kedalamanMedian", kom(float(C.depth.median()), 0))
M("porsiDalam", kom(100 * float((C.depth > 70).mean()), 0))
F = pd.read_stata(K.CLEAN / f"p29_promotor_tahunan_B11{SUF}.dta", columns=["uid"])
Tt = pd.read_parquet(K.CLEAN / "c11_units_titik_CAS26.parquet", columns=["unit_id", "geo_src", "area_km2"])
IDm = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid")
Ub = IDm[IDm.uid.isin(F.uid.unique())].merge(Tt, on="unit_id", how="left", validate="1:1")
assert len(Ub) == F.uid.nunique()
M("nTitikKec", str(int((Ub.geo_src == "kec_centroid").sum())))
M("nTitikBps", str(int((Ub.geo_src == "bps2014").sum())))
M("luasMedian", kom(float(Ub.area_km2.median()), 1))

W = (K.V2 / "2. log/p29_bobot.log").read_text()
m = re.search(r"weighted sum of (\d+)\s.*?(\d+) ATTs receive a positive weight, and (\d+) receive a negative weight", W, re.S)
M("nSel", f"{int(m.group(1)):,}".replace(",", ".")); M("nNegatif", f"{int(m.group(3)):,}".replace(",", "."))
m2 = re.search(r"Negative weights\s+\d+\s+(-?[\d.]+)", W); M("sumNegatif", kom(float(m2.group(1)), 2))
m3 = re.findall(r"min σ\(Δ\) compatible with β_fe and Δ_TR = 0:\s+([\d.]+)", W); M("sigmaNol", kom(float(m3[0]), 2))
m4 = re.findall(r"in all \(g,\s*>?\s*t\) cells:\s+([\d.]+)", W); M("sigmaBalik", kom(float(m4[0]), 2))

# ── D74: depth-aware exposures (p35) beside the report index ─────────────────────────────────────────────────
T35 = pd.read_csv(K.TAB / "p35_paparan_kedalaman.csv")
R35 = pd.read_csv(K.TAB / "p35_ri.csv")


def t35(s, v, sp, k):
    return T35[(T35.set == s) & (T35.varian == v) & (T35.spek == sp) & (T35.koef == k)].iloc[0]


def nol35(s, v):
    return T35[(T35.set == s) & (T35.varian == v) & (T35.koef == "deskripsi")].pct_nol.iloc[0]


ROWS = [("promotor", r"Promotor, hiposentral, 100 km"), ("v41", r"PGA prediksi (Zhao)"), ("mmi", r"MMI ShakeMap")]
L = [r"\begin{tabular}{lcccccc}", r"\toprule",
     r"Paparan & \makecell{Satuan-gelombang\\bernilai nol} & \makecell{Desa + gelombang\\{[}interval 95\%{]}} & "
     r"\makecell{Desa + provinsi\\$\times$ gelombang} & \makecell{+ karakteristik\\awal $\times$ gel.} & "
     r"\makecell{Plasebo\\{[}interval 95\%{]}} & \makecell{$p$ pengacakan\\(desa + gel.)} \\", r"\midrule"]
for v, lb in ROWS:
    if v == "promotor":
        a, pp, x, f = (tw("B11", "utama", sp, k) for sp, k in (("N", "statis"), ("P", "statis"), ("N", "statis_X"), ("N", "F1")))
        nol, prr = "0\\%", kom(ri("B11", "utama", "N", "statis").p_ri, 3)
    else:
        a, pp, x, f = (t35("B11", v, sp, k) for sp, k in (("N", "statis"), ("P", "statis"), ("N", "statis_X"), ("N", "F1")))
        nol = f"{kom(nol35('B11', v), 0)}\\%"
        prr = kom(R35[(R35.set == "B11") & (R35.spek == "N") & (R35.koef == "statis")].p_ri.iloc[0], 3) if v == "v41" else "--"
    L.append(f"{lb} & {nol} & {ci(a)} & {ci(pp)} & {ci(x)} & {ci(f)} & {prr} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
(OUT / "tab_kedalaman.tex").write_text("\n".join(L) + "\n")
L = [r"\begin{tabular}{lccc}", r"\toprule", r"Paparan & Baseline 2011 & Baseline 2008 & Baseline 2005 \\", r"\midrule"]
for v, lb in ROWS:
    cells = []
    for s_ in ("B11", "B08", "B05"):
        a = tw(s_, "utama", "N", "statis") if v == "promotor" else t35(s_, v, "N", "statis")
        cells.append(ci(a))
    L.append(f"{lb} & " + " & ".join(cells) + r" \\")
L += [r"\bottomrule", r"\end{tabular}"]
(OUT / "tab_kedalaman_baseline.tex").write_text("\n".join(L) + "\n")
for v, nm in (("v41", "Pga"), ("mmi", "Mmi")):
    M(f"b{nm}", ci(t35("B11", v, "N", "statis"))); M(f"bP{nm}", ci(t35("B11", v, "P", "statis")))
    M(f"x{nm}", ci(t35("B11", v, "N", "statis_X"))); M(f"plasebo{nm}", ci(t35("B11", v, "N", "F1")))
    M(f"nol{nm}", kom(nol35("B11", v), 0)); M(f"pct{nm}", kom(-t35("B11", v, "N", "statis").pct_dasar, 0))
    M(f"lnol{nm}", ci(t35("B11", v, "N", "L0")))
    M(f"bDelapan{nm}", ci(t35("B08", v, "N", "statis"))); M(f"bLima{nm}", ci(t35("B05", v, "N", "statis")))
q = R35.set_index(["set", "spek", "koef"]).p_ri
M("pPga", kom(q[("B11", "N", "statis")], 3)); M("pPPga", kom(q[("B11", "P", "statis")], 2))
M("pPlaseboPga", kom(q[("B11", "N", "F1")], 2)); M("pDelapanPga", kom(q[("B08", "N", "statis")], 2))
M("pLimaPga", kom(q[("B05", "N", "statis")], 2))
M("mmiBh", kom(t35("B11", "mmi", "N", "rekentering_bh").b))

# map macros (p38 input): mean index by wave, B11 panel
Fm = pd.read_stata(K.CLEAN / f"p29_promotor_tahunan_B11{SUF}.dta", columns=["t", "g_sd"])
M("petaRerataAwal", kom(Fm[Fm.t == 1].g_sd.mean())); M("petaRerataAkhir", kom(Fm[Fm.t == Fm.t.max()].g_sd.mean()))
# ── D81: with and without focal depth (same radius 100 km, quakes since 2000, monthly) ─────────────────────────
TWe, RIe = pd.read_csv(K.TAB / "p29_twfe_bulan_r100_2000.csv"), pd.read_csv(K.TAB / "p29_ri_bulan_r100_2000.csv")
DSe = pd.read_csv(K.TAB / "p29_deskripsi_bulan_r100_2000.csv")
ROWS_D = [(r"Dengan kedalaman: jarak hiposentral (Tabel~\ref{tab:statis})", TW, RI, DS, "utama"),
          ("Tanpa kedalaman: jarak episentral, minimal 10 km", TWe, RIe, DSe, "lantai10"),
          ("Tanpa kedalaman: jarak episentral, tanpa batas bawah", TWe, RIe, DSe, "utama")]
L = [r"\begin{tabular}{lcccccc}", r"\toprule",
     r"Jarak & \makecell{Nilai tertinggi\\/ median} & \makecell{Desa + gelombang\\{[}interval 95\%{]}} & "
     r"\makecell{Desa + provinsi\\$\times$ gelombang} & \makecell{$p$ pengacakan\\gempa} & "
     r"\makecell{Gelombang pertama\\sesudah gempa} & \makecell{Plasebo\\{[}interval 95\%{]}} \\", r"\midrule"]
for lb, T_, R_, D_, v in ROWS_D:
    g = lambda sp, k: T_[(T_.set == "B11") & (T_.varian == v) & (T_.spek == sp) & (T_.koef == k)].iloc[0]
    rr = R_[(R_.set == "B11") & (R_.varian == v) & (R_.spek == "N") & (R_.koef == "statis")].iloc[0]
    mx = D_[(D_.set == "B11") & (D_.varian == v)].maks_per_median.iloc[0]
    L.append(f"{lb} & {kom(mx, 0)} & {ci(g('N', 'statis'))} & {ci(g('P', 'statis'))} & {kom(rr.p_ri, 3)} & "
             f"{ci(g('N', 'L0'))} & {ci(g('N', 'F1'))} \\\\")
L += [r"\bottomrule", r"\end{tabular}"]
(OUT / "tab_kedalaman_banding.tex").write_text("\n".join(L) + "\n")
g2 = lambda T_, v, sp, k: T_[(T_.set == "B11") & (T_.varian == v) & (T_.spek == sp) & (T_.koef == k)].iloc[0]
M("epiLantai", ci(g2(TWe, "lantai10", "N", "statis"))); M("epiTanpa", ci(g2(TWe, "utama", "N", "statis")))
M("pEpiLantai", kom(RIe[(RIe.set == "B11") & (RIe.varian == "lantai10") & (RIe.spek == "N") & (RIe.koef == "statis")].p_ri.iloc[0], 3))
M("pEpiTanpa", kom(RIe[(RIe.set == "B11") & (RIe.varian == "utama") & (RIe.spek == "N") & (RIe.koef == "statis")].p_ri.iloc[0], 3))
M("maksEpiTanpa", kom(DSe[(DSe.set == "B11") & (DSe.varian == "utama")].maks_per_median.iloc[0], 0))
M("porsiEpiTanpa", kom(100 * DSe[(DSe.set == "B11") & (DSe.varian == "utama")].porsi_1pct.iloc[0], 0))
M("maksHipo", kom(DS[(DS.set == "B11") & (DS.varian == "utama")].maks_per_median.iloc[0], 0))
(OUT / "angka.tex").write_text("\n".join(mac) + "\n")
log.info("macros:\n" + "\n".join(mac))
log.info("# done")
