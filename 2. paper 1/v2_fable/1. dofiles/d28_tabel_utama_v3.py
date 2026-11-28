"""
d28_tabel_utama_v3.py  (v2_fable; amendment A1 / deviation D9)
---------------------
Writes the LaTeX tables and number macros of the explanatory report on the A1 main specification (KRB class 3-4,
MMI >= VI, province x wave comparison) from the saved outputs of d24, d25b, d26 and d27. No number is typed by hand.
Input : 5. output/tables/d24_*_v3.csv, d25b_honestdid_v3.csv, d26_pretrends_utama_v3.csv, d27_tren_bersyarat_v3.csv
Output: quality_reports/penjelasan_spesifikasi_utama/{tab_*.tex, angka_a1.tex}; log 2. log/d28_tabel_utama_v3.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d28_tabel_utama_v3")
OUT = K.V2 / "quality_reports/penjelasan_spesifikasi_utama"
OUT.mkdir(exist_ok=True)
TAB = K.TAB
PROV = {"ID11": "Aceh", "ID12": "Sumatera Utara", "ID13": "Sumatera Barat", "ID14": "Riau", "ID15": "Jambi",
        "ID16": "Sumatera Selatan", "ID17": "Bengkulu", "ID18": "Lampung", "ID19": "Kep. Bangka Belitung",
        "ID21": "Kepulauan Riau", "ID32": "Jawa Barat", "ID33": "Jawa Tengah", "ID34": "DI Yogyakarta",
        "ID35": "Jawa Timur", "ID36": "Banten", "ID51": "Bali", "ID52": "Nusa Tenggara Barat",
        "ID53": "Nusa Tenggara Timur", "ID61": "Kalimantan Barat", "ID62": "Kalimantan Tengah",
        "ID63": "Kalimantan Selatan", "ID64": "Kalimantan Timur", "ID65": "Kalimantan Utara",
        "ID71": "Sulawesi Utara", "ID72": "Sulawesi Tengah", "ID73": "Sulawesi Selatan", "ID74": "Sulawesi Tenggara",
        "ID75": "Gorontalo", "ID76": "Sulawesi Barat", "ID81": "Maluku", "ID82": "Maluku Utara",
        "ID91": "Papua Barat", "ID94": "Papua", "": "tanpa kode provinsi"}
EPI = pd.read_parquet(K.CLEAN / "d01_episode_v3.parquet").set_index("ep")


def lab(e: int) -> str:
    """Earthquake label: name if the episode has one, else magnitude and date."""
    e = int(e)
    if e in K.EPISODE_LABEL:
        return K.EPISODE_LABEL[e]
    r = EPI.loc[e]
    return f"M{r.mag:.1f}, {pd.Timestamp(r.main_date):%m/%Y}".replace(".", ",")


def f(x, d=2, sign=True) -> str:
    """Indonesian decimal comma, proper minus sign."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "--"
    s = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    s = s.replace("-", "$-$").replace(".", ",")
    return s.replace("+", "$+$") if sign else s


def ci(lo, hi, d=2) -> str:
    return f"[{f(lo, d)};\\,{f(hi, d)}]"


def pv(p) -> str:
    return f(p, 2, sign=False) if p >= 0.005 else "$<$0,01"


def n_(x) -> str:
    return f"{int(x):,}".replace(",", ".")


macros = {}

# ── T1 sample flow ────────────────────────────────────────────────────────────────────────────────────────────
FL = pd.read_csv(TAB / "d24_alur_sampel_v3.csv")
FL = FL[~FL.langkah.str.startswith("[ab]")]
L_ = ["\\begin{tabular}{lr}", "\\toprule", "Langkah & Satuan \\\\", "\\midrule"]
for r in FL.itertuples():
    t = r.langkah.replace("[fe] ", "").replace(">=", "$\\geq$").replace("l=0", "$\\ell=0$")
    ind = "\\quad " if r.langkah.startswith("  ") or "kohort" in r.langkah else ""
    if "kohort" in t:
        ind = "\\qquad "
    L_.append(f"{ind}{t.strip()} & {n_(r.n)} \\\\")
L_ += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_alur.tex").write_text("\n".join(L_) + "\n")

# ── T2 main estimates ─────────────────────────────────────────────────────────────────────────────────────────
M = pd.read_csv(TAB / "d24_utama_v3.csv")
HZ = [("k=-3", "$e=-3$ (plasebo 2)"), ("k=-2", "$e=-2$ (plasebo 1)"), ("l=0", "$\\ell=0$"), ("l=1", "$\\ell=1$")]
L_ = ["\\begin{tabular}{llrrrrrr}", "\\toprule",
      " & & \\multicolumn{3}{c}{Semua sel} & \\multicolumn{3}{c}{Sel dengan $\\geq$30 pembanding} \\\\",
      "\\cmidrule(lr){3-5}\\cmidrule(lr){6-8}",
      "Paparan & Waktu & Estimasi & Selang 95\\% CV3 & $p$ & Estimasi & Selang 95\\% CV3 & $p$ \\\\", "\\midrule"]
for d, dn in (("fe", "Pertama"), ("ab", "Menyerap")):
    for i, (h, hn) in enumerate(HZ):
        a = M[(M.desain == d) & (M.aturan_overlap == 0) & (M.horizon == h)].iloc[0]
        b = M[(M.desain == d) & (M.aturan_overlap == 30) & (M.horizon == h)].iloc[0]
        L_.append(f"{dn if i == 0 else ''} & {hn} & {f(a.b)} & {ci(a.lo, a.hi)} & {pv(a.p)} & {f(b.b)} & "
                  f"{ci(b.lo, b.hi)} & {pv(b.p)} \\\\")
        for o, r in ((0, a), (30, b)):
            macros[f"A{d}{o}{h.replace('=', '').replace('-', 'm')}"] = f(r.b)
            macros[f"A{d}{o}{h.replace('=', '').replace('-', 'm')}ci"] = ci(r.lo, r.hi)
            macros[f"A{d}{o}{h.replace('=', '').replace('-', 'm')}p"] = pv(r.p)
            macros[f"A{d}{o}{h.replace('=', '').replace('-', 'm')}N"] = n_(r.N_berpindah) if np.isfinite(
                r.N_berpindah) else "--"
    ja = M[(M.desain == d) & (M.aturan_overlap == 0) & M.horizon.str.startswith("gabungan")].iloc[0]
    jb = M[(M.desain == d) & (M.aturan_overlap == 30) & M.horizon.str.startswith("gabungan")].iloc[0]
    L_.append(f" & Uji gabungan plasebo & & & {pv(ja.p)} & & & {pv(jb.p)} \\\\")
    macros[f"Aj{d}0"], macros[f"Aj{d}30"] = pv(ja.p), pv(jb.p)
    if d == "fe":
        L_.append("\\midrule")
L_ += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_utama.tex").write_text("\n".join(L_) + "\n")

# ── T3 2005 balance ───────────────────────────────────────────────────────────────────────────────────────────
B = pd.read_csv(TAB / "d24_keseimbangan_2005_v3.csv")
B = B[B.desain == "fe"]
L_ = ["\\begin{tabular}{lrrrrrr}", "\\toprule",
      "Kovariat (PODES 2005) & Terguncang & Tidak pernah & $nd$ mentah & Selisih dlm.\\ provinsi & (SE) & $nd$ dlm.\\ prov. \\\\",
      "\\midrule"]
for r in B[~B.variabel.str.startswith("Uji")].itertuples():
    d_ = 2 if r.variabel in ("Jumlah SD", "Log penduduk", "Jumlah desa anggota") else 3
    L_.append(f"{r.variabel} & {f(r.rata_T, d_, False)} & {f(r.rata_C, d_, False)} & {f(r.nd)} & "
              f"{f(r.selisih_dlm_prov, 3)} & ({f(r.se_kab, 3, False)}) & {f(r.nd_dlm_prov)} \\\\")
j = B[B.variabel.str.startswith("Uji")].iloc[0]
L_ += ["\\midrule", f"Satuan & {n_(B.n_T.max())} & {n_(B.n_C.max())} & & & & \\\\",
       f"\\multicolumn{{7}}{{l}}{{Uji gabungan (status terguncang pada 13 kovariat + EF provinsi): "
       f"$F={f(j.selisih_dlm_prov, 2, False)}$, $p={pv(j.p_kab)}$}} \\\\", "\\bottomrule", "\\end{tabular}"]
(OUT / "tab_seimbang_2005.tex").write_text("\n".join(L_) + "\n")
macros["BjF"], macros["Bjp"] = f(j.selisih_dlm_prov, 2, False), pv(j.p_kab)
bb = B[~B.variabel.str.startswith("Uji")]
macros["Bndmaks"] = f(bb.nd.abs().max(), 2, False)
macros["Bndprovmaks"] = f(bb.nd_dlm_prov.abs().max(), 2, False)

# ── T4 dCdH-style balance ───────────────────────────────────────────────────────────────────────────────────
A2 = pd.read_csv(TAB / "d24_keseimbangan_dcdh_v3.csv")
A2 = A2[A2.desain == "fe"]
L_ = ["\\begin{tabular}{lrrrrrrrr}", "\\toprule",
      " & \\multicolumn{4}{c}{Semua sel} & \\multicolumn{4}{c}{Sel dengan $\\geq$30 pembanding} \\\\",
      "\\cmidrule(lr){2-5}\\cmidrule(lr){6-9}",
      " & \\multicolumn{2}{c}{Level $F-1$} & \\multicolumn{2}{c}{Perubahan} & \\multicolumn{2}{c}{Level $F-1$} & "
      "\\multicolumn{2}{c}{Perubahan} \\\\",
      "Kovariat & $nd$ & $p$ & $nd$ & $p$ & $nd$ & $p$ & $nd$ & $p$ \\\\", "\\midrule"]
for v in A2.variabel.unique():
    c = []
    for o in (0, 30):
        for k in ("level F-1", "perubahan F-2->F-1"):
            r = A2[(A2.variabel == v) & (A2.aturan_overlap == o) & (A2.jenis == k)].iloc[0]
            c += [f(r.nd), pv(r.p) if np.isfinite(r.p) else "--"]
    L_.append(f"{v} & " + " & ".join(c) + " \\\\")
L_ += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_seimbang_dcdh.tex").write_text("\n".join(L_) + "\n")

# ── T5 overlap cells ─────────────────────────────────────────────────────────────────────────────────────────
O = pd.read_csv(TAB / "d24_overlap_v3.csv", keep_default_na=False, na_values=[""])
O["adm1"] = O.adm1.fillna("")
O = O[O.desain == "fe"].copy()
big = O[O.n_berpindah >= 20].sort_values(["kohort", "adm1"])
L_ = ["\\begin{tabular}{lrp{5.2cm}rrrrrrr}", "\\toprule",
      "Provinsi & Kohort & Gempa & Berpindah & Pemb. & $\\Delta Y$ T & $\\Delta Y$ C & "
      "Kontras & Bobot dCdH & Bobot TWFE \\\\", "\\midrule"]
for r in big.itertuples():
    g = "; ".join(lab(e) for e in str(r.gempa).split(","))
    L_.append(f"{PROV.get(r.adm1, r.adm1)} & {r.kohort} & {g} & {n_(r.n_berpindah)} & {n_(r.n_pembanding)} & "
              f"{f(r.dy_T, 1)} & {f(r.dy_C, 1)} & {f(r.kontras_pp, 1)} & {f(100 * r.pangsa_dcdh, 1, False)}\\% & "
              f"{f(100 * r.bobot_twfe, 1, False)}\\% \\\\")
sm = O[O.n_berpindah < 20]
L_ += ["\\midrule", f"{len(sm)} sel lain ($<$20 berpindah) & & & {n_(sm.n_berpindah.sum())} & & & & & "
       f"{f(100 * sm.pangsa_dcdh.sum(), 1, False)}\\% & {f(100 * sm.bobot_twfe.sum(), 1, False)}\\% \\\\",
       "\\bottomrule", "\\end{tabular}"]
(OUT / "tab_overlap.tex").write_text("\n".join(L_) + "\n")
sb = O[(O.adm1 == "ID13") & (O.kohort == 2011)].iloc[0]
macros.update(SBn=n_(sb.n_berpindah), SBc=n_(sb.n_pembanding), SBk=f(sb.kontras_pp, 1),
              SBw=f(100 * sb.pangsa_dcdh, 1, False), SBtw=f(100 * sb.bobot_twfe, 1, False),
              SByC0=f(sb.y_pra_C, 1, False), SByC1=f(sb.y_pra_C + sb.dy_C, 1, False),
              SByT0=f(sb.y_pra_T, 1, False), SByT1=f(sb.y_pra_T + sb.dy_T, 1, False),
              Nsel=str(len(O)))

# ── T6 pre-trend power ────────────────────────────────────────────────────────────────────────────────────────
PT = pd.read_csv(TAB / "d26_pretrends_utama_v3.csv")
L_ = ["\\begin{tabular}{llrrrrr}", "\\toprule",
      "Paparan & Sel & Daya & Kemiringan (pp/gelombang) & Bias di $\\ell=0$ & Bias di $\\ell=1$ & Estimasi $\\ell=0$; $\\ell=1$ \\\\",
      "\\midrule"]
for d, dn in (("fe", "Pertama"), ("ab", "Menyerap")):
    for o, on in ((0, "semua"), (30, "$\\geq$30 pemb.")):
        for pw in (0.5, 0.8):
            x = PT[(PT.desain == d) & (PT.aturan_overlap == o) & (PT.daya == pw)]
            r0, r1 = x[x.t == 0].iloc[0], x[x.t == 1].iloc[0]
            L_.append(f"{dn} & {on} & {int(100 * pw)}\\% & {f(r0.slope_pp_per_gelombang, 2, False)} & "
                      f"{f(r0.bias_pada_t_pp, 2, False)} & {f(r1.bias_pada_t_pp, 2, False)} & "
                      f"{f(r0.betahat_pp)}; {f(r1.betahat_pp)} \\\\")
            macros[f"P{d}{o}d{int(100 * pw)}"] = f(r0.slope_pp_per_gelombang, 2, False)
L_ += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_daya.tex").write_text("\n".join(L_) + "\n")

# ── T7 HonestDiD ─────────────────────────────────────────────────────────────────────────────────────────────
H = pd.read_csv(TAB / "d25b_honestdid_v3.csv")
H = H[H.desain == "fe"]
L_ = ["\\begin{tabular}{llrrrr}", "\\toprule",
      "Sel & Batasan & \\multicolumn{2}{c}{$\\ell=0$} & \\multicolumn{2}{c}{$\\ell=1$} \\\\",
      "\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}", " & & Bawah & Atas & Bawah & Atas \\\\", "\\midrule"]
for o, on in ((0, "Semua"), (30, "$\\geq$30 pemb.")):
    rows = [("asli", None, "Selang asli (normal)"), ("rm", 0.0, "$\\bar M=0$"), ("rm", 0.5, "$\\bar M=0{,}5$"),
            ("rm", 1.0, "$\\bar M=1$"), ("sd", 0.0, "$M=0$ (linear)"), ("sd", 0.01, "$M=0{,}01$")]
    for i, (bt, m, nm) in enumerate(rows):
        c = []
        for h in ("l=0", "l=1"):
            x = H[(H.aturan_overlap == o) & (H.horizon == h)]
            r = x[x.selang_asli == 1].iloc[0] if bt == "asli" else \
                x[(x.batasan == bt) & (x.selang_asli == 0) & (np.isclose(x.m, m))].iloc[0]
            c += [f(r.lb), f(r.ub)]
        L_.append(f"{on if i == 0 else ''} & {nm} & " + " & ".join(c) + " \\\\")
    if o == 0:
        L_.append("\\midrule")
L_ += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_honestdid.tex").write_text("\n".join(L_) + "\n")
for o in (0, 30):
    x = H[(H.aturan_overlap == o) & (H.batasan == "sd") & (H.selang_asli == 0) & np.isclose(H.m, 0)]
    for h in ("l=0", "l=1"):
        r = x[x.horizon == h].iloc[0]
        macros[f"Hsd{o}{h.replace('=', '')}"] = ci(r.lb, r.ub)

XB = pd.read_csv(TAB / "d24_bV_dcdh_P_v3.csv")
xb = XB[(XB.desain == "fe") & (XB.aturan_overlap == 0)].sort_values("t")
Vb = xb[["V1", "V2", "V3", "V4"]].to_numpy()
kor = Vb[1, 2] / np.sqrt(Vb[1, 1] * Vb[2, 2])            # placebo e=-2 vs effect l=0, jackknife, all cells
macros["Hkor"] = f(kor, 2)
log.info(f"jackknife correlation placebo e=-2 vs effect l=0 (fe, all cells): {kor:.3f}")

# ── T8 conditional trends ────────────────────────────────────────────────────────────────────────────────────
C = pd.read_csv(TAB / "d27_tren_bersyarat_v3.csv")
C = C[C.desain == "fe"]
L_ = ["\\begin{tabular}{llrrrr}", "\\toprule",
      "Estimator & Kovariat 2005 $\\times$ gelombang & $e=-2$ & $\\ell=0$ & $\\ell=1$ & $p$ lead gab. \\\\",
      "\\midrule"]
for est in ("TWFE ES", "Sun-Abraham"):
    for i, (sp, sn) in enumerate((("TP", "tanpa"), ("X0", "sosial-ekonomi"), ("X1", "+ konflik dan kriminalitas"))):
        g = C[(C.est == est) & (C.spek == sp)]
        k = {str(kk): r for kk, r in zip(g.k.astype(str), g.itertuples())}
        cell = [f(k[kk].b_pp) for kk in ("-2", "0", "1")]
        cil = [ci(k[kk].lo, k[kk].hi) for kk in ("-2", "0", "1")]
        L_.append(f"{(est.replace('TWFE ES', 'TWFE studi peristiwa') if i == 0 else '')} & {sn} & "
                  + " & ".join(cell) + f" & {pv(k['gabungan -3,-2'].p_cv3)} \\\\")
        L_.append(" & & " + " & ".join(cil) + " & \\\\[2pt]")
    if est == "TWFE ES":
        L_.append("\\midrule")
N8 = int(C[(C.est == "TWFE ES") & (C.spek == "TP")].N.dropna().iloc[0])
L_ += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_bersyarat.tex").write_text("\n".join(L_) + "\n")
macros["CN"] = n_(N8)
for est, ek in (("TWFE ES", "Tw"), ("Sun-Abraham", "Sa")):
    for sp in ("TP", "X1"):
        for kk, kn in (("0", "l0"), ("1", "l1")):
            r = C[(C.est == est) & (C.spek == sp) & (C.k.astype(str) == kk)].iloc[0]
            macros[f"C{ek}{sp}{kn}"] = f(r.b_pp)
            macros[f"C{ek}{sp}{kn}ci"] = ci(r.lo, r.hi)
jl = C[C.k.astype(str) == "gabungan -3,-2"].p_cv3
macros["Cjmin"] = pv(jl.min())

# ── T9 attrition ─────────────────────────────────────────────────────────────────────────────────────────────
AT = pd.read_csv(TAB / "d24_atrisi_v3.csv")
AT = AT[AT.desain == "fe"]
L_ = ["\\begin{tabular}{lrrr}", "\\toprule", "Waktu & Estimasi (pp) & SE CV3 & $p$ \\\\", "\\midrule"]
for h, hn in HZ:
    r = AT[AT.horizon == h].iloc[0]
    L_.append(f"{hn} & {f(r.b_pp)} & {f(r.se_pp, 2, False)} & {pv(r.p)} \\\\")
L_ += ["\\bottomrule", "\\end{tabular}"]
(OUT / "tab_atrisi.tex").write_text("\n".join(L_) + "\n")

with open(OUT / "angka_a1.tex", "w") as fh:
    for k, v in macros.items():
        fh.write(f"\\newcommand{{\\a{k.replace('0', 'Nol').replace('1', 'Satu').replace('2', 'Dua').replace('3', 'Tiga').replace('5', 'Lima').replace('8', 'Delapan')}}}{{{v}}}\n")
log.info(f"wrote {len(list(OUT.glob('tab_*.tex')))} tables and {len(macros)} macros to {OUT}")
log.info("# done")
