"""
p02_laporan_panel_seimbang.py  (v2_fable; permintaan Billy 16 Nov 2026)
-----------------------------------------------------------------------
Numbers and LaTeX tables for the report on the balanced 2005-2024 panel (Cassidy crosswalk, without Nias):
attrition by wave, villages traceable in every wave, Nias, the any-member conflict rule, and treated/control
counts per wave under the A1 treatment definition (first shaking >= VI, d10 first-exposure design, KRB 3-4).
Descriptive only: no outcome is compared between treated and control.

Input (read only): 4. cleandata/crosswalk_cassidy_v3.parquet, p01_panel_seimbang_2005_2024.parquet,
                   d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta
Output: quality_reports/laporan_panel_seimbang/{angka.tex, tab_*.tex}; 2. log/p02_laporan_panel_seimbang.log
No village codes are written to any output.
"""
import logging
import sys
from pathlib import Path

import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
CLEAN = V2 / "4. cleandata"
OUT = V2 / "quality_reports/laporan_panel_seimbang"
OUT.mkdir(exist_ok=True)
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
N_BASE = 69_957
NIAS_KAB = {"1201", "1214", "1224", "1225", "1278"}
PROV = {"11": "Aceh", "12": "Sumatera Utara", "13": "Sumatera Barat", "14": "Riau", "15": "Jambi",
        "16": "Sumatera Selatan", "17": "Bengkulu", "18": "Lampung", "19": "Kep. Bangka Belitung",
        "21": "Kepulauan Riau", "31": "DKI Jakarta", "32": "Jawa Barat", "33": "Jawa Tengah",
        "34": "DI Yogyakarta", "35": "Jawa Timur", "36": "Banten", "51": "Bali", "52": "Nusa Tenggara Barat",
        "53": "Nusa Tenggara Timur", "61": "Kalimantan Barat", "62": "Kalimantan Tengah",
        "63": "Kalimantan Selatan", "64": "Kalimantan Timur", "65": "Kalimantan Utara", "71": "Sulawesi Utara",
        "72": "Sulawesi Tengah", "73": "Sulawesi Selatan", "74": "Sulawesi Tenggara", "75": "Gorontalo",
        "76": "Sulawesi Barat", "81": "Maluku", "82": "Maluku Utara", "91": "Papua Barat", "94": "Papua"}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p02_laporan_panel_seimbang.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("p02")
macros: list[str] = []


def ribu(x: float) -> str:
    """Indonesian thousands separator."""
    return f"{int(round(x)):,}".replace(",", ".")


def pct(x: float, d: int = 2) -> str:
    """Percentage with decimal comma."""
    return f"{100 * x:.{d}f}".replace(".", ",") + "\\%"


def mac(name: str, val: str) -> None:
    """Store a LaTeX macro and log it."""
    macros.append(f"\\newcommand{{\\{name}}}{{{val}}}")
    log.info(f"{name} = {val}")


def tabel(path: str, cols: str, head: str, rows: list[str]) -> None:
    """Write a booktabs tabular."""
    body = "\n".join(r + r" \\" for r in rows)
    (OUT / path).write_text(f"\\begin{{tabular}}{{{cols}}}\n\\toprule\n{head} \\\\\n\\midrule\n{body}\n"
                            f"\\bottomrule\n\\end{{tabular}}\n")


# ── crosswalk: attrition and traceability ──────────────────────────────────────────────────────────────────
X = pd.read_parquet(CLEAN / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "unit_id", "has_podes"])
X = X[X.has_podes.astype(bool)].copy()
X["code"] = X.code.astype(str).str.zfill(10)
obs = X.groupby(["unit_id", "wave"]).size().unstack(fill_value=0).reindex(columns=WAVES, fill_value=0) > 0
full = obs.all(axis=1)
b = X[X.wave == 2005].unit_id
o = obs.loc[b.values].reset_index(drop=True)
nos = N_BASE - len(b)
cum = pd.Series(True, index=o.index)
rows = [f"2005 & -- & -- & -- & -- & {ribu(N_BASE - nos)}"]
for w in WAVES[1:]:
    miss = int((~o[w]).sum()) + nos
    cum &= o[w]
    cm = int((~cum).sum()) + nos
    rows.append(f"{w} & {ribu(miss)} & {pct(miss / N_BASE)} & {ribu(cm)} & {pct(cm / N_BASE)} & {ribu(N_BASE - cm)}")
tabel("tab_atrisi.tex", "lrrrrr",
      "Gelombang & Tak teramati & Atrisi & Kumulatif & Atrisi kumulatif & Tetap tertaut", rows)
mac("nBase", ribu(N_BASE))
mac("nAtrisi", ribu(cm))
mac("pAtrisi", pct(cm / N_BASE))
mac("nTertaut", ribu(N_BASE - cm))
mac("nTanpaSatuan", ribu(nos))
mac("nHanyaDuaRibuLima", ribu(int((~o[WAVES[1:]].any(axis=1)).sum())))
mac("nSatuanTotal", ribu(len(obs)))
mac("nSatuanSeimbang", ribu(int(full.sum())))
mac("nBarisSeimbang", ribu(int(full.sum()) * len(WAVES)))

rows = []
for w in WAVES:
    x = X[X.wave == w]
    k = int(x.unit_id.map(full).sum())
    nias = int(x.code.str[:4].isin(NIAS_KAB).sum())
    no05 = ~obs.loc[x.unit_id, 2005].values
    rows.append(f"{w} & {ribu(len(x))} & {ribu(k)} & {pct(k / len(x))} & {ribu(nias)} & {ribu(int(no05.sum()))}")
    if w == 2024:
        mac("nDesaDuaEmpat", ribu(len(x)))
        mac("nDesaDuaEmpatSeimbang", ribu(k))
        mac("nNiasDuaEmpat", ribu(nias))
        gap = ~obs.loc[x.unit_id, [2008, 2011, 2014, 2018, 2021]].all(axis=1).values
        mac("nTanpaLimaLainLengkap", ribu(int((no05 & ~gap).sum())))
        mac("nTanpaLimaNiasLengkap", ribu(int((no05 & ~gap & x.code.str[:4].isin(NIAS_KAB).values).sum())))
tabel("tab_tertaut.tex", "lrrrrr",
      "Gelombang & Desa PODES & Di satuan seimbang & Persen & Desa Nias & Satuan tanpa rekaman 2005", rows)

# ── balanced panel: conflict any-member rule ────────────────────────────────────────────────────────────────
B = pd.read_parquet(CLEAN / "p01_panel_seimbang_2005_2024.parquet")
assert B.unit_id.nunique() == int(full.sum()) and len(B) == int(full.sum()) * len(WAVES)
rows = []
for w in WAVES:
    x = B[B.wave == w]
    rows.append(f"{w} & {pct(x.conf_any_ada.mean())} & {pct(x.conf_any.mean())} & "
                f"{ribu(x.conf_any_ada.isna().sum())} & {ribu(x.conf_any_ada_lg.isna().sum())} & "
                f"{ribu((x.n_vil > 1).sum())}")
tabel("tab_konflik.tex", "lrrrrr",
      r"Gelombang & Ada konflik (\texttt{conf\_any\_ada}) & Pangsa lama & Kosong ketat & Kosong longgar"
      r" & Satuan $>$1 desa", rows)
mac("nLengkapKonflik", ribu(int(B.groupby("unit_id").conf_any_ada.apply(lambda s: s.notna().all()).sum())))

# ── treated / control, A1 definition ────────────────────────────────────────────────────────────────────────
D = pd.read_stata(CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(CLEAN / "d21b_krb_satuan_v3.dta")[["unit_id", "krb_sedang_tinggi"]]
D = D.merge(KRB, on="unit_id", how="left", validate="m:1")
D = D.merge(B[["unit_id", "wave", "n_vil"]], on=["unit_id", "wave"], how="inner", validate="1:1")
mac("nSeimbangTakDiPaparan", ribu(B.unit_id.nunique() - D.unit_id.nunique()))
mac("nKrbKosong", ribu(D[D.krb_sedang_tinggi.isna()].unit_id.nunique()))
mac("nDropFeKrb", ribu(D[(D.drop_fe == 1) & (D.krb_sedang_tinggi == 1)].unit_id.nunique()))


def status(x: pd.DataFrame) -> pd.DataFrame:
    """Status per unit-wave in the first-exposure design."""
    x = x[x.drop_fe == 0].copy()
    ok = x.y_fe.notna()
    x["stat"] = "kosong"
    x.loc[ok & (x.d_fe == 1), "stat"] = "T"
    x.loc[ok & (x.d_fe == 0) & (x.G_fe > x.t), "stat"] = "Cb"
    x.loc[ok & (x.d_fe == 0) & (x.G_fe == 0), "stat"] = "Cn"
    x["baru"] = ok & (x.d_fe == 1) & (x.G_fe == x.t)
    return x


for lab, sub in (("krb", D[D.krb_sedang_tinggi == 1]), ("semua", D)):
    x = status(sub)
    u = pd.crosstab(x.wave, x.stat).reindex(columns=["T", "Cb", "Cn", "kosong"], fill_value=0)
    v = x.pivot_table(index="wave", columns="stat", values="n_vil", aggfunc="sum").reindex(
        columns=["T", "Cb", "Cn", "kosong"]).fillna(0)
    nb = x[x.baru].groupby("wave").size().reindex(WAVES, fill_value=0)
    rows = [f"{w} & {ribu(u.loc[w, 'T'])} & {ribu(nb[w])} & {ribu(u.loc[w, 'Cb'])} & {ribu(u.loc[w, 'Cn'])} & "
            f"{ribu(u.loc[w, 'kosong'])} & {ribu(v.loc[w, 'T'])} & {ribu(v.loc[w, 'Cb'] + v.loc[w, 'Cn'])}"
            for w in WAVES]
    tabel(f"tab_tc_{lab}.tex", "lrrrrrrr",
          "Gelombang & Perlakuan & Baru & Kontrol belum & Kontrol tidak pernah & Kosong & Desa perlakuan"
          " & Desa kontrol", rows)
    S = "Krb" if lab == "krb" else "Semua"
    mac(f"nSatuan{S}", ribu(x.unit_id.nunique()))
    mac(f"nT{S}", ribu(u.loc[2024, "T"]))
    mac(f"nCn{S}", ribu(u.loc[2024, "Cn"]))
    for w, nm in ((2008, "A"), (2011, "B"), (2014, "C"), (2018, "D"), (2021, "E"), (2024, "F")):
        mac(f"nBaru{S}{nm}", ribu(nb[w]))
    if lab == "krb":
        xk = x

# per province, KRB, cohort sizes (units) as of 2024
x = xk[xk.wave == 2024].copy()
x["pk"] = x.adm1.str[2:]
coh = xk[xk.baru].copy()
coh["pk"] = coh.adm1.str[2:]
cc = pd.crosstab(coh.pk, coh.wave).reindex(columns=WAVES[1:], fill_value=0)
g = x.groupby("pk").agg(n=("unit_id", "size"), T=("stat", lambda s: (s == "T").sum()),
                        Cn=("stat", lambda s: (s == "Cn").sum()))
g = g.join(cc).fillna(0)
rows = []
for pk, r in g.sort_index().iterrows():
    nm = PROV.get(pk, f"kode {pk}") if pk else "Provinsi tidak tercatat"
    rows.append(f"{nm} & {ribu(r.n)} & {ribu(r['T'])} & {ribu(r.Cn)} & "
                + " & ".join(ribu(r[w]) for w in WAVES[1:]))
rows.append(r"\midrule Total & " + f"{ribu(g.n.sum())} & {ribu(g['T'].sum())} & {ribu(g.Cn.sum())} & "
            + " & ".join(ribu(g[w].sum()) for w in WAVES[1:]))
tabel("tab_provinsi.tex", "lrrrrrrrrr",
      "Provinsi & Satuan & Perlakuan 2024 & Tidak pernah & 2008 & 2011 & 2014 & 2018 & 2021 & 2024", rows)
mac("nProvPerlakuan", str(int((g["T"] > 0).sum())))
mac("nProv", str(len(g)))

(OUT / "angka.tex").write_text("\n".join(macros) + "\n")
log.info(f"written {len(macros)} macros and 6 tables to {OUT}")
