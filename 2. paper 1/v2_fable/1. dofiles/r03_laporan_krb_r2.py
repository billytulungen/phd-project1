"""
r03_laporan_krb_r2.py  (v2_fable; deviation D127; report tables only, no estimation)
---------------------
Tables and macros from q11 (R^2 of G on mu after FE, PVMBG KRB classes, raster-vector agreement, map metadata,
balanced-panel selection) for the promotor report 2026-11-24b.
Input : 5. output/tables/q11_*.csv
Output: quality_reports/laporan_promotor_2026-11-24b/{tab_q11_r2.tex, tab_q11_krb.tex, angka_krb.tex}
"""
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path(__file__).resolve().parent.parent
TAB = V2 / "5. output/tables"
OUT = V2 / "quality_reports/laporan_promotor_2026-11-24b"
MAC = {}


def f(x, d=2):
    if not np.isfinite(x):
        return "--"
    s = f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace("-", "$-$") if s.startswith("-") else s


def fi(n):
    return f"{int(n):,}".replace(",", ".")


R = pd.read_csv(TAB / "q11_1_r2.csv")
rows = []
for _, r in R.iterrows():
    bentuk = r.bentuk.replace(" x ", " $\\times$ ")
    sisa = f(100 * r.sisa_var_G, 1) if np.isfinite(r.sisa_var_G) else "--"
    rows.append(f"{r.indeks} & {bentuk} & {sisa} & {f(r.r2, 3)} & {f(r.kemiringan, 2)}" + r" \\")
    if r.indeks == "indeks 3":
        key = {"pooled": "Pool", "FE satuan + gelombang": "FeSatu", "FE satuan + provinsi x gelombang": "FeDua", "antar-satuan (rata-rata satuan)": "Antar"}[r.bentuk]
        MAC[f"rDua{key}"] = f(r.r2, 3)
        if np.isfinite(r.sisa_var_G):
            MAC[f"sisa{key}"] = f(100 * r.sisa_var_G, 1)
        if np.isfinite(r.kemiringan):
            MAC[f"miring{key}"] = f(r.kemiringan, 2)
(OUT / "tab_q11_r2.tex").write_text("\\small\n\\begin{tabular}{llrrr}\n\\toprule\nIndeks & Variasi yang dipakai & \\makecell{Variansi $G$\\\\tersisa (\\%)} & "
                                    "$R^2$ ($G$ pada $\\mu$) & Kemiringan \\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

Kk = pd.read_csv(TAB / "q11_2_krb_kelas.csv", dtype={"LCODE": str}).sort_values("kode_raster")
Rr = pd.read_csv(TAB / "q11_3_krb_raster.csv", dtype={"LCODE": str}).set_index("LCODE")
rows = []
for _, r in Kk.iterrows():
    mmi = r.definisi.split("intensitas")[1].split("MMI")[0].strip().replace("lebih besar dari", "$>$").replace("antara ", "")
    mmi = ("$\\le$ " + mmi.replace(" atau lebih kecil", "")) if "lebih kecil" in r.definisi else mmi
    rr = Rr.loc[r.LCODE]
    rows.append(f"{int(r.kode_raster)} & {r.kelas.replace('Kawasan Rawan Bencana Gempabumi ', '')} & {mmi} MMI & {r.LCODE} & {fi(r.n_poligon)} & "
                f"{f(100 * rr.setuju_luas, 1)}" + r" \\")
(OUT / "tab_q11_krb.tex").write_text("\\small\n\\begin{tabular}{clllrr}\n\\toprule\nKode raster & Kelas PVMBG & Potensi intensitas & LCODE & Poligon & "
                                     "\\makecell{Raster = vektor\\\\(\\% luas)} \\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
MAC["krbSetuju"] = f(100 * Rr.loc["semua", "setuju_luas"], 1)
MAC["krbSampel"] = fi(Rr.loc["semua", "sampel_poligon"])
M = pd.read_csv(TAB / "q11_4_krb_metadata.csv", dtype=str)
assert M.CreaDate.nunique() == 1 and M.ModDate.nunique() == 1
d = lambda s: f"{int(s[6:])} {['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'][int(s[4:6]) - 1]} {s[:4]}"  # noqa: E731
MAC["krbCrea"], MAC["krbMod"] = d(M.CreaDate.iloc[0]), d(M.ModDate.iloc[0])
MAC["krbLinAwal"], MAC["krbLinAkhir"] = d(M.lineage_awal.min()), d(M.lineage_akhir.max())
MAC["krbNprov"] = str(len(M))
P = pd.read_csv(TAB / "q11_5_panel.csv")
g = lambda k, b: int(P[(P.kelas == k) & (P.seimbang == b)].satuan.iloc[0])  # noqa: E731
MAC["panTinggiTak"], MAC["panTinggi"] = fi(g("KRB Tinggi", False)), fi(g("KRB Tinggi", True) + g("KRB Tinggi", False))
MAC["panTakSemua"] = fi(P[~P.seimbang].satuan.sum())
# D127b: compilation year of the PVMBG sheets, shares of the sample
Y = pd.read_csv(TAB / "q11b_krb_tahun_ringkas.csv", dtype={"tahun": str}).set_index("tahun")
known = [t for t in Y.index if t.isdigit()]
MAC["krbThnMin"], MAC["krbThnMax"] = min(known), max(known)
MAC["krbThnKnown"] = f(100 * Y.loc[known, "pangsa"].sum(), 0)
MAC["krbThnUnk"] = f(100 * Y.loc["tidak diketahui", "pangsa"], 0)
MAC["krbThnFourteen"] = f(100 * Y.loc["2014", "pangsa"], 0)
MAC["krbThnNprovKnown"] = str(int(Y.loc[known, "provinsi"].sum()))
P11 = pd.read_csv(TAB / "q11b_krb_tahun_peta.csv", dtype={"prov": str}).set_index("prov")
MAC["krbAcehThn"], MAC["krbSultengThn"] = str(int(P11.loc["11", "tahun_kompilasi"])), str(int(P11.loc["72", "tahun_kompilasi"]))
nm_ = P11.catatan.str.split(";").str[0]
rows = []
for t in known + ["tidak diketahui"]:
    sel = P11[(P11.tahun_kompilasi.astype("Float64").astype(str).str[:4] == t) if t != "tidak diketahui" else P11.tahun_kompilasi.isna()]
    sel = sel[sel.satuan_sampel > 0] if t != "tidak diketahui" else sel
    prov = ", ".join(nm_[sel.index].tolist())
    rows.append(f"{t} & {prov} & {f(100 * Y.loc[t, 'pangsa'], 1)}" + r" \\")
(OUT / "tab_q11b_tahun.tex").write_text("\\small\n\\begin{tabular}{lp{9.6cm}r}\n\\toprule\nTahun lembar peta & Provinsi & \\makecell{Pangsa satuan\\\\sampel (\\%)} \\\\\n\\midrule\n"
                                        + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
# leave-one-sequence-out without Palu (sequence head of 2018-09-28 Mw 7.5), index 3, spec 2
H9 = pd.read_csv(TAB / "q09_1_hasil.csv")
SQ = pd.read_csv(TAB / "q09_2_rangkaian.csv")
palu = int(SQ[SQ.gempa_terbesar.str.contains("2018-09-28")].rangkaian.iloc[0])
r9 = H9[H9.model == f"R300 tanpa rangkaian {palu}"].iloc[0]
bt = "^{***}" if r9.p_ri < .01 else "^{**}" if r9.p_ri < .05 else "^{*}" if r9.p_ri < .1 else ""
MAC["paluB"], MAC["paluP"] = f"${f(r9.b).replace('$', '').replace(',', '{,}')}{bt}$", f(r9.p_ri, 3)
(OUT / "angka_krb.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in MAC.items()))
print(f"{len(MAC)} macros; tables written to {OUT}")
