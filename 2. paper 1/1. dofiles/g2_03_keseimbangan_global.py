"""
g2_03_keseimbangan_global.py
----------------------------
G2 desain global: struktur sampel dan keseimbangan kovariat non-luaran antara pita (T = MMI >= 7, C = IV-V,
R = cincin luar, tetangga vs jauh), di dalam urutan dan sesudah sel tercemar dibuang pada tanggal aktual.
Tidak ada luaran yang dibaca (objek Tanggal dibuat dengan hanya_paparan=True, yang mematikan semua fungsi luaran).

Input : 4. cleandata/global_gempa, global_paparan_sel_gempa, global_atribut_sel (.parquet)
Output: 5. output/tables/g2_03_keseimbangan_global.csv, g2_03_urutan_global.csv;
        quality_reports/qa/g2_03_keseimbangan_global.md; log 2. log/g2_03_keseimbangan_global.log
"""
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import global_desain as gd  # noqa: E402

PR = gd.PROJECT_ROOT
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g2_03_keseimbangan_global.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g2_03")


def md(d: pd.DataFrame) -> str:
    return "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]]
                     + ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)])


def main() -> None:
    S = gd.bangun("0.5")
    R = S.rows
    t = gd.Tanggal(S, S.seqs.month.to_numpy(), hanya_paparan=True)
    k = t.keep
    log.info(f"sequences {len(S.seqs)}; rows {len(R):,}; kept after contamination {k.mean():.1%}")
    cnt = R.assign(keep=k).groupby("band").agg(sel=("unit", "size"), sel_bersih=("keep", "sum"),
                                                urutan=("s", "nunique")).reset_index()
    log.info("\n" + cnt.to_string(index=False))
    R = R.assign(lpop=np.log1p(R["pop"].fillna(0)), alat=R.lat.abs(), pop_density=R["pop"] / (R.land_share * 3086))
    covs = {"lpop": "log(1 + penduduk 2005)", "land_share": "porsi daratan", "alat": "|lintang|",
            "dist_km": "jarak ke episentrum (km)"}
    rows = []
    for nameA, A, nameB, B in (("T", R["T"].to_numpy(), "C", (R.band == "C").to_numpy()),
                               ("C", (R.band == "C").to_numpy(), "R", (R.band == "R").to_numpy()),
                               ("C tetangga", R.nbT.to_numpy(), "C jauh", ((R.band == "C") & ~R.nbT).to_numpy())):
        for c, lab in covs.items():
            v = R[c].to_numpy(dtype=float)
            ok = ~np.isnan(v)
            dvec = t.kontras(np.nan_to_num(v), A & ok, B & ok)
            mA = t.kontras(np.nan_to_num(v), A & ok, np.zeros(len(v), bool))  # NaN by construction; mean below
            sel = k & ok
            sd = np.sqrt(0.5 * (v[A & sel].var() + v[B & sel].var()))
            rows.append(dict(kontras=f"{nameA} - {nameB}", kovariat=lab, rata_A=round(float(v[A & sel].mean()), 3),
                             rata_B=round(float(v[B & sel].mean()), 3),
                             selisih_dalam_urutan=round(gd.rata(dvec), 3),
                             selisih_baku=round(gd.rata(dvec) / sd, 3), n_urutan=int((~np.isnan(dvec)).sum())))
            del mA
    B = pd.DataFrame(rows)
    B.to_csv(PR / "5. output" / "tables" / "g2_03_keseimbangan_global.csv", index=False)
    Q = S.seqs.copy()
    Q["n_T"] = R[R["T"] & k].groupby("s").size().reindex(Q.index, fill_value=0).to_numpy()
    Q["n_C"] = R[(R.band == "C") & k].groupby("s").size().reindex(Q.index, fill_value=0).to_numpy()
    Q["pop_T"] = R[R["T"] & k].groupby("s")["pop"].sum().reindex(Q.index, fill_value=0).to_numpy()
    Q["iso3_T"] = R[R["T"]].sort_values("pop", ascending=False).drop_duplicates("s").set_index("s").iso3.reindex(Q.index).to_numpy()
    Q["year"] = pd.to_datetime(Q.time).dt.year
    Q.drop(columns=["place"]).to_csv(PR / "5. output" / "tables" / "g2_03_urutan_global.csv", index=False)
    usable = Q[(Q.n_T > 0) & (Q.n_C > 0)]
    lines = ["# QA g2_03_keseimbangan_global", "", "Tanpa luaran. Tanggal aktual hanya untuk aturan pencemaran.", "",
             f"- Urutan layak: {len(Q)}; dengan sel T dan C bersih: {len(usable)}.",
             f"- Era ShakeMap (urutan layak): {Q.era.value_counts(dropna=False).to_dict()}.",
             f"- Magnitudo gempa utama: median {Q.mag.median():.1f}, rentang {Q.mag.min():.1f}-{Q.mag.max():.1f}.",
             f"- Negara (sel T terpadat): {Q.iso3_T.nunique()} negara; terbanyak "
             f"{Q.iso3_T.value_counts().head(8).to_dict()}.",
             f"- Sel T bersih per urutan: median {usable.n_T.median():.0f}, maks {usable.n_T.max()}; "
             f"penduduk T bersih total {Q.pop_T.sum() / 1e6:.1f} juta; 1/HHI bobot penduduk "
             f"{1 / ((Q.pop_T / Q.pop_T.sum()) ** 2).sum():.1f}.",
             f"- Tahun: {Q.year.value_counts().sort_index().to_dict()}", "",
             "## Sel per pita", "", md(cnt), "", "## Keseimbangan (kovariat non-luaran)", "", md(B), ""]
    (PR / "quality_reports" / "qa" / "g2_03_keseimbangan_global.md").write_text("\n".join(lines))
    log.info("\n".join(lines[3:9]))
    log.info("\n" + B.to_string(index=False))


if __name__ == "__main__":
    main()
