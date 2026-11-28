"""
p61_penjelasan_allen.py  (v2_fable; explanation document for Billy and the promotor, 23 Nov 2026; no outcome read)
------------------------
Numbers, tables and figures for quality_reports/penjelasan_indeks_allen_2026-11-23/ (LaTeX, Indonesian).
 - earthquake types since 2000 from p12's regime classification (counts, depth quartiles, named examples by date);
 - Allen, Wald & Worden (2012) IPE (AllenEtAl2012Rhypo): coefficients checked against the stored OpenQuake source,
   formula = ipe() of p04c (executed, not retyped); worked examples for distance and depth;
 - worked stock example for one invented village (three invented quakes) at the PODES enumeration dates;
 - outcome-free validation numbers from p60 (D94): stock correlation with ShakeMap, pair-level agreement,
   monotonicity, coverage;
 - a schematic cross-section of a subduction zone (illustration, not to scale).
Input : 4. cleandata/p12_gempa_rezim.csv; ../00. input/ipe_allen2012; 1. dofiles/p04c_data_ide3v2_krb.py (ipe());
        5. output/tables/p60_{pasangan,stok_korelasi,monoton,cakupan}.csv
Output: quality_reports/penjelasan_indeks_allen_2026-11-23/{angka.tex, tab_*.tex, fig_*.pdf};
        2. log/p61_penjelasan_allen.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p61_penjelasan_allen.py"
"""
import hashlib
import logging
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
TAB = V2 / "5. output/tables"
INP = V2.parent / "00. input"
OUT = V2 / "quality_reports/penjelasan_indeks_allen_2026-11-23"
OUT.mkdir(exist_ok=True)
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p61_penjelasan_allen.log", mode="w"),
                              logging.StreamHandler()])
log = logging.getLogger("p61")
M: dict[str, str] = {}


def f(x: float, d: int = 2) -> str:
    """Indonesian number format with LaTeX minus."""
    s = f"{abs(x):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("$-$" if x < 0 and float(s.replace(".", "").replace(",", ".")) != 0 else "") + s


def n0(x: float) -> str:
    return f"{int(round(x)):,}".replace(",", ".")


# ── Allen et al. (2012) IPE: check coefficients against the stored source, execute p04c's ipe() ───────────────
IPE = INP / "ipe_allen2012"
assert hashlib.sha256((IPE / "allen_2012_ipe_openquake.py").read_bytes()).hexdigest() == \
    (IPE / "SHA256SUMS").read_text().split()[0]
src = (IPE / "allen_2012_ipe_openquake.py").read_text()
assert "mmi  2.085  1.428  -1.402  0.0  0.078  -0.209   2.042" in src
p04c = (V2 / "1. dofiles/p04c_data_ide3v2_krb.py").read_text()
NS = {"np": np}
exec(compile(p04c[p04c.index("C0, C1, C2, C4, M1, M2 ="):p04c.index("\n", p04c.index("C0, C1, C2, C4, M1, M2 ="))],
             "p04c_coef", "exec"), NS)
exec(compile(p04c[p04c.index("def ipe("):p04c.index("man = pd.read_csv(CAT")], "p04c_ipe", "exec"), NS)
ipe = NS["ipe"]
log.info(f"Allen coefficients: c0 {NS['C0']}, c1 {NS['C1']}, c2 {NS['C2']}, c4 {NS['C4']}, m1 {NS['M1']}, m2 {NS['M2']}")
M.update(cNol=f(NS["C0"], 3), cSatu=f(NS["C1"], 3), cDua=f(NS["C2"], 3), cEmpat=f(NS["C4"], 3),
         mSatu=f(NS["M1"], 3), mDua=f(NS["M2"], 3),
         turunLipat=f(-NS["C2"] * np.log(2), 2),
         rmLima=f(NS["M1"] + NS["M2"] * np.exp(0.0), 1), rmTujuh=f(NS["M1"] + NS["M2"] * np.exp(2.0), 1))


def mmi(m: float, epi: float, h: float) -> float:
    return float(ipe(np.array([m]), np.array([np.hypot(epi, h)]))[0])


ROM = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
rom = lambda x: ROM[int(np.floor(x + 1e-9)) - 1]  # noqa: E731

# distance example: M6, depth 10 km
rows = []
for e in (5, 10, 25, 50, 100):
    i = mmi(6.0, e, 10.0)
    rows.append((f"{e}~km", f(np.hypot(e, 10.0), 1), f(i, 1), rom(i), f(max(0.0, i - 5.0), 2)))
tab = ("\\begin{tabular}{lrrcr}\n\\toprule\nJarak episentrum ke desa & \\emph{Hypocentral distance} (km) & "
       "MMI perkiraan & Tingkat & Tambahan ke indeks \\\\\n\\midrule\n"
       + "\n".join(" & ".join(r) + " \\\\" for r in rows) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_contoh_jarak.tex").write_text(tab)
log.info("distance example:\n" + tab)
# depth example: M6.5, epicentral 20 km
rows = []
for h in (10, 30, 60, 100):
    i = mmi(6.5, 20.0, h)
    rows.append((f"{h}~km", f(np.hypot(20.0, h), 1), f(i, 1), rom(i), f(max(0.0, i - 5.0), 2)))
tab = ("\\begin{tabular}{lrrcr}\n\\toprule\nKedalaman gempa & \\emph{Hypocentral distance} (km) & MMI perkiraan & "
       "Tingkat & Tambahan ke indeks \\\\\n\\midrule\n"
       + "\n".join(" & ".join(r) + " \\\\" for r in rows) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_contoh_dalam.tex").write_text(tab)
log.info("depth example:\n" + tab)
M.update(exJarakSepuluh=f(mmi(6.0, 10, 10), 1), exJarakLimaPuluh=f(mmi(6.0, 50, 10), 1),
         exDalamSepuluh=f(mmi(6.5, 20, 10), 1), exDalamSeratus=f(mmi(6.5, 20, 100), 1))
# magnitude step: same distance, M6 vs M7 at 30 km hypocentral
M.update(exMEnam=f(float(ipe(np.array([6.0]), np.array([30.0]))[0]), 1),
         exMTujuh=f(float(ipe(np.array([7.0]), np.array([30.0]))[0]), 1))

# ── earthquake types (p12 classification), quakes M >= 5 since 2000 before the 2024 enumeration ────────────────
R = pd.read_csv(V2 / "4. cleandata/p12_gempa_rezim.csv", parse_dates=["time"])
R = R[R.time >= "2000-01-01"].copy()
R["jenis"] = R.regime.map({0: "Kerak dangkal", 1: "Antarmuka (\\emph{megathrust})", 2: "Di dalam lempeng (\\emph{intraslab})"})
assert R.jenis.notna().all()
log.info(f"quakes since 2000: {len(R):,}; without slab model {int(R.slab_depth.isna().sum()):,}")
g = R.groupby("regime")
rows = []
for k in (0, 1, 2):
    d = R[R.regime == k].depth
    rows.append(f"{R[R.regime == k].jenis.iloc[0]} & {n0((R.regime == k).sum())} & {f(100 * (R.regime == k).mean(), 0)}\\% & "
                f"{f(d.quantile(.25), 0)} & {f(d.median(), 0)} & {f(d.quantile(.75), 0)} & "
                f"{n0((R[R.regime == k].mag >= 7).sum())} \\\\")
tab = ("\\begin{tabular}{lrrrrrr}\n\\toprule\nJenis & Jumlah gempa & Pangsa & \\multicolumn{3}{c}{Kedalaman (km): "
       "kuartil 1, median, kuartil 3} & $M\\ge7$ \\\\\n\\midrule\n" + "\n".join(rows)
       + f"\n\\addlinespace\nSemua & {n0(len(R))} & 100\\% & & & & {n0((R.mag >= 7).sum())} \\\\\n"
       "\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_jenis.tex").write_text(tab)
log.info("types:\n" + tab)
M.update(nGempa=n0(len(R)), nTanpaSlab=n0(R.slab_depth.isna().sum()),
         medKerak=f(R[R.regime == 0].depth.median(), 0), medAntar=f(R[R.regime == 1].depth.median(), 0),
         medIntra=f(R[R.regime == 2].depth.median(), 0))
EX = [("Aceh", "2004-12-26", "2004-12-27"), ("Nias", "2005-03-28", "2005-03-29"),
      ("Yogyakarta", "2006-05-26", "2006-05-28"), ("Pangandaran", "2006-07-17", "2006-07-18"),
      ("Padang", "2009-09-30", "2009-10-01"), ("Mentawai", "2010-10-25", "2010-10-26"),
      ("Lombok", "2018-08-05", "2018-08-06"), ("Palu", "2018-09-28", "2018-09-29"),
      ("Mamuju--Majene", "2021-01-14", "2021-01-16"), ("Cianjur", "2022-11-21", "2022-11-22")]
rows = []
for nm, a, b in EX:
    x = R[(R.time >= a) & (R.time < b)].sort_values("mag", ascending=False).iloc[0]
    star = "$^\\ast$" if np.isnan(x.slab_depth) else ""
    rows.append(f"{nm} & {x.time:%d-%m-%Y} & {f(x.mag, 1)} & {f(x.depth, 0)} & {x.jenis}{star} \\\\")
    log.info(f"example {nm}: {x.time} M{x.mag} depth {x.depth} regime {x.regime} slab {x.slab_depth}")
tab = ("\\begin{tabular}{llrrl}\n\\toprule\nGempa & Tanggal (UTC) & $M$ & Kedalaman (km) & Jenis menurut aturan USGS STREC \\\\\n"
       "\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_contoh_gempa.tex").write_text(tab)
log.info("examples:\n" + tab)

# ── worked stock example (invented village and quakes) ────────────────────────────────────────────────────────
Q = [("A", 2004.95, 7.0, 40.0, 30.0), ("B", 2009.75, 6.0, 15.0, 10.0), ("C", 2018.60, 6.5, 25.0, 20.0)]
ENUM = {2011: "2011-04-01", 2014: "2014-04-01", 2018: "2018-05-02", 2021: "2021-06-02", 2024: "2024-05-02"}
dec = lambda d: (pd.Timestamp(d) - pd.Timestamp("2000-01-01")).days / 365.25 + 2000  # noqa: E731
qrows = []
for n, t, m, e, h in Q:
    i = mmi(m, e, h)
    qrows.append(f"{n} & {t:.2f}".replace(".", ",") + f" & {f(m, 1)} & {f(e, 0)} & {f(h, 0)} & {f(np.hypot(e, h), 1)} & {f(i, 2)} & {f(max(0, i - 5), 2)} \\\\")
tab = ("\\begin{tabular}{lrrrrrrr}\n\\toprule\nGempa & Waktu (tahun) & $M$ & Episentrum (km) & Kedalaman (km) & "
       "\\emph{Hypocentral distance} (km) & MMI & Tambahan \\\\\n\\midrule\n" + "\n".join(qrows)
       + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_stok_gempa.tex").write_text(tab)
cols, vals = [], []
for w, d in ENUM.items():
    tw = dec(d)
    z = sum(max(0, mmi(m, e, h) - 5) * 0.5 ** ((tw - t) / 6) for n, t, m, e, h in Q if t < tw)
    cols.append(str(w)); vals.append(f(z, 2))
tab = ("\\begin{tabular}{l" + "r" * len(cols) + "}\n\\toprule\nSensus PODES & " + " & ".join(cols) + " \\\\\n\\midrule\n"
       "Nilai indeks (poin MMI di atas V) & " + " & ".join(vals) + " \\\\\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_stok_nilai.tex").write_text(tab)
log.info("stock example:\n" + tab)
tt = np.linspace(2000, 2025, 2501)
parts = {n: np.where(tt >= t, max(0, mmi(m, e, h) - 5) * 0.5 ** ((tt - t) / 6), 0.0) for n, t, m, e, h in Q}
z = sum(parts.values())
fig, ax = plt.subplots(figsize=(7.6, 3.2))
ax.plot(tt, z, color="#2b5d7d", lw=1.8)
for w, d in ENUM.items():
    tw = dec(d); i = int(np.searchsorted(tt, tw))
    ax.plot(tw, z[i], "o", color="#b5523b", ms=5, zorder=3)
    ax.annotate(str(w), (tw, z[i]), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=7, color="#b5523b")
for n, t, *_ in Q:
    ax.annotate(f"gempa {n}", (t, 0), xytext=(t, -0.32), ha="center", fontsize=8, color="0.3", annotation_clip=False)
ax.set_xlim(2000, 2025); ax.set_ylim(0, 2.6)
ax.set_ylabel("Indeks (poin MMI di atas V)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(OUT / "fig_stok.pdf"); plt.close(fig)

# ── schematic cross-section (illustration, not to scale) ────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(7.6, 3.6))
x = np.linspace(0, 10, 400)
ax.fill_between(x, 0, 0.35, where=x < 3.5, color="#cfe0ea", lw=0)                        # sea
ax.fill_between(x, -1.1, np.where(x < 3.5, 0, 0.25), where=x >= 0, color="#e7dcc8", lw=0)  # overriding crust
top = np.where(x < 3.5, -0.0 - 0.05 * x, -0.175 - 0.55 * (x - 3.5))
ax.fill_between(x, top - 0.7, top, color="#c9c2b6", lw=0)                                   # subducting plate
ax.plot(x, top, color="0.35", lw=1)
ax.annotate("", xy=(5.2, -1.2), xytext=(1.0, 0.0), arrowprops=dict(arrowstyle="->", color="0.45", lw=1.2))
ax.text(0.2, -0.55, "lempeng samudra\nyang menunjam", fontsize=8, color="0.25")
ax.text(6.6, 0.32, "pulau (mis. Sumatra, Jawa)", fontsize=8, color="0.25")
ax.text(3.6, 0.42, "laut", fontsize=8, color="#2b5d7d")
ax.text(7.2, -0.75, "kerak bumi\nlempeng di atasnya", fontsize=8, color="0.3")
pts = [(7.6, -0.3, "1. Kerak dangkal", "#b5523b"), (3.9, -0.42, "2. Antarmuka", "#2b5d7d"),
       (7.2, -2.55, "3. Di dalam lempeng", "#5b7d3a")]
for px, py, lab, c in pts:
    ax.plot(px, py, "*", ms=14, color=c, zorder=4)
    ax.text(px + 0.18, py - 0.05, lab, fontsize=9, color=c, va="center")
ax.set_xlim(0, 10); ax.set_ylim(-3.4, 0.7); ax.axis("off")
fig.tight_layout(); fig.savefig(OUT / "fig_penampang.pdf"); plt.close(fig)

# ── validation (p60, D94) ───────────────────────────────────────────────────────────────────────────────────
PA = pd.read_csv(TAB / "p60_pasangan.csv")
ST = pd.read_csv(TAB / "p60_stok_korelasi.csv")
MO = pd.read_csv(TAB / "p60_monoton.csv")
CA = pd.read_csv(TAB / "p60_cakupan.csv")
pa = lambda grp, mdl, c: float(PA[(PA.sampel == "semua pasangan") & (PA.kelompok == grp) & (PA.model == mdl)][c].iloc[0])  # noqa: E731
st = lambda idx, c="pearson": float(ST[(ST.sampel.str.startswith("B11")) & (ST.indeks == idx) & (ST.terhadap == "shakemap")][c].iloc[0])  # noqa: E731
ca = lambda idx: float(CA[(CA.sampel.str.startswith("B11")) & (CA.indeks == idx)].pangsa_positif_B11.iloc[0])  # noqa: E731
mo = lambda idx, rz: float(MO[(MO.indeks == idx) & (MO.rezim == rz) & (MO.arah.str.startswith("kedalaman"))].pangsa_naik.iloc[0])  # noqa: E731
LAB = [("usulan", "PGA Zhao, versi sekarang"), ("opsi1", "PGA Zhao, \\emph{hypocentral distance}"),
       ("opsi2", "MMI Allen")]
rows = []
for k, lab in LAB:
    dep = f(100 * mo(k, "kerak"), 0) + "\\%" if k != "opsi2" else f(100 * mo("opsi2", "semua (tanpa rezim)"), 0) + "\\%"
    rows.append(f"{lab} & {dep} & {f(st(k))} & {f(pa('semua', k, 'pearson'))} & {f(pa('semua', k, 'bias'))} & "
                f"{f(100 * ca(k), 0)}\\% \\\\")
rows.append(f"Promotor $M/r^2$ & -- & {f(st('promotor'))} & -- & -- & {f(100 * ca('promotor'), 0)}\\% \\\\")
rows.append(f"MMI ShakeMap (pembanding) & -- & 1 & 1 & 0 & {f(100 * ca('shakemap'), 0)}\\% \\\\")
tab = ("\\begin{tabular}{lrrrrr}\n\\toprule\n & \\makecell{Gempa kerak:\\\\langkah kedalaman\\\\yang menaikkan\\\\guncangan} & "
       "\\makecell{Korelasi stok\\\\dengan stok\\\\ShakeMap} & \\makecell{Korelasi per\\\\pasangan desa--\\\\gempa dengan\\\\MMI ShakeMap} & "
       "\\makecell{Selisih rata-rata\\\\per pasangan\\\\(poin MMI)} & \\makecell{Desa-sensus\\\\dengan indeks\\\\$>0$} \\\\\n"
       "\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_validasi.tex").write_text(tab)
log.info("validation:\n" + tab)
M.update(
    stUsulan=f(st("usulan")), stOpsiSatu=f(st("opsi1")), stAllen=f(st("opsi2")), stProm=f(st("promotor")),
    paUsulan=f(pa("semua", "usulan", "pearson")), paAllen=f(pa("semua", "opsi2", "pearson")),
    biasAllen=f(pa("semua", "opsi2", "bias")), biasAllenKerak=f(pa("kerak", "opsi2", "bias")),
    biasAllenAntar=f(pa("antarmuka", "opsi2", "bias")), biasAllenIntra=f(pa("intraslab", "opsi2", "bias")),
    nSmV=n0(pa("semua", "opsi2", "n_shakemap_V")), nAllenV=n0(pa("semua", "opsi2", "n_prediksi_V")),
    nUsulanV=n0(pa("semua", "usulan", "n_prediksi_V")),
    nPasangan=n0(pa("semua", "usulan", "n_pasangan")), nGempaVal=n0(pa("semua", "usulan", "n_gempa")),
    cakAllen=f(100 * ca("opsi2"), 0), cakShake=f(100 * ca("shakemap"), 0), cakUsulan=f(100 * ca("usulan"), 0),
    moUsulan=f(100 * mo("usulan", "kerak"), 0), moOpsiSatu=f(100 * mo("opsi1", "kerak"), 0),
)

# ── ShakeMap coverage: catalogue quakes (M >= 5, 2000 to the 2024 enumeration) that have a ShakeMap with the SAME
# event id (audit 23 Nov: counting maps by their own magnitude was wrong). Matching by id only, so this is a lower bound
# (p17/p58 also match by time and distance).
SM = pd.read_parquet(V2 / "4. cleandata/c11_mmi_gempa_ringkas_CAS26.parquet")
SM = SM[SM.year >= 2000]
R["peta"] = R.id.astype(str).isin(set(SM.event_id.astype(str)))
rows = []
for lo, hi, lab in ((5, 5.5, "5,0--5,4"), (5.5, 6, "5,5--5,9"), (6, 6.5, "6,0--6,4"), (6.5, 7, "6,5--6,9"), (7, 10, "7,0 ke atas")):
    mk = (R.mag >= lo) & (R.mag < hi)
    nk, ns = int(mk.sum()), int(R.peta[mk].sum())
    rows.append(f"{lab} & {n0(nk)} & {n0(ns)} & {f(100 * ns / nk, 0)}\\% \\\\")
tab = ("\\begin{tabular}{lrrr}\n\\toprule\nMagnitudo & Gempa di katalog & Punya peta ShakeMap & Pangsa \\\\\n\\midrule\n"
       + "\n".join(rows) + f"\n\\addlinespace\nSemua & {n0(len(R))} & {n0(R.peta.sum())} & {f(100 * R.peta.mean(), 0)}\\% \\\\\n"
       "\\bottomrule\n\\end{tabular}\n")
(OUT / "tab_shakemap.tex").write_text(tab)
log.info("ShakeMap coverage (catalogue quakes with a map, id match):\n" + tab)
m6 = R.mag >= 6
M.update(smN=n0(R.peta.sum()), smPct=f(100 * R.peta.mean(), 0),
         smKecil=n0(R.peta[(R.mag >= 5) & (R.mag < 5.5)].sum()), katKecil=n0(((R.mag >= 5) & (R.mag < 5.5)).sum()),
         smKecilPct=f(100 * R.peta[(R.mag >= 5) & (R.mag < 5.5)].mean(), 0),
         smEnamN=n0(R.peta[m6].sum()), katEnamN=n0(m6.sum()), smEnamPct=f(100 * R.peta[m6].mean(), 0),
         smOtomatisPct=f(100 * (SM.map_status == "automatic").mean(), 0))

(OUT / "angka.tex").write_text("% generated by 1. dofiles/p61_penjelasan_allen.py\n"
                               + "".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in M.items()))
for k, v in M.items():
    log.info(f"  {k} = {v}")
log.info("# done")
