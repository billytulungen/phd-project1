"""
p67_jenis_perkelahian.py  (v2_fable; outcome description for the promotor report, 23 Nov 2026)
------------------------
Types of mass fighting reported by village heads, PODES 2011-2024 (all villages, village level; outcome only,
no exposure). Item R1301a ("Kejadian perkelahian massal di desa/kelurahan selama setahun terakhir", same wording
2011-2024 per the questionnaires) is the project outcome (conf_any); R1301b lists seven types with counts.
Shares are among villages reporting a mass fight (conf_any == 1). Aggregates only.
Input : ../4. cleandata/podes_desa_gelombang.parquet (built by 1. dofiles/indonesia/02_podes/02a_bersih_podes.py)
Output: 5. output/tables/p67_jenis_perkelahian.csv;
        quality_reports/laporan_promotor_2026-11-23b/tab_jenis_perkelahian.tex; 2. log/p67_jenis_perkelahian.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p67_jenis_perkelahian.py"
"""
import logging
from pathlib import Path

import pandas as pd

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
SRC = V2.parent / "4. cleandata/podes_desa_gelombang.parquet"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(V2 / "2. log/p67_jenis_perkelahian.log", mode="w"),
                              logging.StreamHandler()])
log = logging.getLogger("p67")
TY = ["conf_n_grp", "conf_n_vil", "conf_n_sec", "conf_n_gov", "conf_n_stu", "conf_n_eth", "conf_n_oth"]
d = pd.read_parquet(SRC, columns=["wave", "conf_any"] + TY)
d = d[d.wave.isin([2011, 2014, 2018, 2021, 2024])]
rows = []
for g, x in d.groupby("wave"):
    y = x[x.conf_any == 1]
    pos = y[TY].fillna(0) > 0
    other = pos.drop(columns=["conf_n_stu"]).sum(axis=1)
    rows.append(dict(gelombang=int(g), desa_terisi=int(x.conf_any.notna().sum()), desa_lapor=len(y),
                     pct_desa=100 * len(y) / x.conf_any.notna().sum(),
                     antar_kelompok=100 * pos.conf_n_grp.mean(), antar_desa=100 * pos.conf_n_vil.mean(),
                     antar_suku=100 * pos.conf_n_eth.mean(), aparat=100 * (pos.conf_n_sec | pos.conf_n_gov).mean(),
                     ada_pelajar=100 * pos.conf_n_stu.mean(), hanya_pelajar=100 * (pos.conf_n_stu & (other == 0)).mean()))
T = pd.DataFrame(rows)
log.info("types among villages reporting a mass fight (%):\n" + T.round(2).to_string(index=False))
assert int(T.loc[T.gelombang == 2024, "desa_lapor"].iloc[0]) == 2031
T.to_csv(V2 / "5. output/tables/p67_jenis_perkelahian.csv", index=False)


def f(x: float, dd: int = 1) -> str:
    return f"{x:,.{dd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


lines = [f"{r.gelombang} & {f(r.desa_lapor, 0)} & {f(r.pct_desa, 1)} & {f(r.antar_kelompok)} & {f(r.antar_desa)} & "
         f"{f(r.antar_suku)} & {f(r.aparat)} & {f(r.ada_pelajar)} & {f(r.hanya_pelajar)} \\\\" for r in T.itertuples()]
tab = ("\\begin{tabular}{lrrrrrrrr}\n\\toprule\n & \\multicolumn{2}{c}{Desa yang melapor} & "
       "\\multicolumn{6}{c}{\\% dari desa yang melapor, menurut jenis (boleh lebih dari satu)} \\\\\n"
       "\\cmidrule(lr){2-3}\\cmidrule(lr){4-9}\n"
       "Sensus & Jumlah & \\% desa & \\makecell{Antar\\\\kelompok} & \\makecell{Antar\\\\desa} & \\makecell{Antar\\\\suku} & "
       "\\makecell{Dengan\\\\aparat} & \\makecell{Melibatkan\\\\pelajar} & \\makecell{Hanya\\\\pelajar} \\\\\n\\midrule\n"
       + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
(V2 / "quality_reports/laporan_promotor_2026-11-23b/tab_jenis_perkelahian.tex").write_text(tab)
log.info("table written\n" + tab)
log.info("# done")
