"""
d21c_daftar_episode.py  (v2_fable; D8/D8b/D8c helper)
Prints the defining episodes that have treated units in the analysis population (design, sample, threshold), one per
line, for the leave-one-earthquake-out replicates of d21_jalan.sh and d22.  Usage: d21c_daftar_episode.py fe|ab all|krb 7|6
"""
import sys
from pathlib import Path

import pandas as pd

V2 = Path(__file__).resolve().parent.parent


def episodes(des: str, smp: str, thr: str) -> list[int]:
    vs = "_vi" if str(thr) in ("6", "6.0") else ""
    U = pd.read_stata(V2 / "4. cleandata" / f"d10_panel_paparan_v3{vs}.dta", columns=["uid", "t", f"G_{des}", f"ep_{des}"])
    U = U[(U.t == 1) & (U[f"G_{des}"] > 0)]
    if smp == "krb":
        k = pd.read_stata(V2 / "4. cleandata" / "d21b_krb_satuan_v3.dta")
        U = U[U.uid.isin(k[k.krb_sedang_tinggi == 1].uid)]
    return sorted(int(e) for e in U[f"ep_{des}"].unique())


if __name__ == "__main__":
    print("\n".join(str(e) for e in episodes(*sys.argv[1:4])))
