"""
p78a_d109_utama.py  (v2_fable; deviations D109 and D108b, logged BEFORE this code; EXPLORATORY)
------------------
D109 part (1): the main models of D107 (M1-M5, S3 and S4, placebo and the old gate) recomputed with the corrected
province code (the 9 Papua units with province code 0 moved into the Papua cell; p77_umum.koreksi_provinsi). The source
of p76a_utama.py is executed unchanged except for the correction call, the names of the log and of the outputs
(p76_ -> p78_). Spec (1) must reproduce p76 exactly; the differences in spec (2) are reported per coefficient.
Output: 5. output/tables/p78_{utama,plasebo_gerbang,banding_katalog,skala,cek,banding_d109}.csv; 2. log/p78a_d109_utama.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p78a_d109_utama.py"   (smoke: P76_SMOKE=1 P76_OUT=dir)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
src = (HERE / "p76a_utama.py").read_text()
a = "import p76_umum as E  # noqa: E402\n"
assert src.count(a) == 1 and src.count('K.get_log("p76a_utama"') == 1
src = src.replace(a, a + "import p77_umum as E7  # noqa: E402\nKOREKSI = E7.koreksi_provinsi()\n")
src = src.replace('K.get_log("p76a_utama"', 'K.get_log("p78a_d109_utama"').replace("p76_umum", "@@").replace("p76_", "p78_").replace("@@", "p76_umum")
g = {"__name__": "p76a_d109", "__file__": str(HERE / "p76a_utama.py")}
exec(compile(src, "p76a_with_corrected_province", "exec"), g)
log, K, SMOKE, OUT = g["log"], g["K"], g["SMOKE"], g["OUT"]
log.info(f"D109 correction applied: {g['KOREKSI']}")
if not SMOKE:
    key = ["skema", "model", "spek", "koef"]
    for nm in ("utama", "plasebo_gerbang"):
        A, B = pd.read_csv(K.TAB / f"p76_{nm}.csv"), pd.read_csv(K.TAB / f"p78_{nm}.csv")
        if "skema" not in A:
            A["skema"], B["skema"] = "S3", "S3"
        M = A.merge(B, on=key, suffixes=("_p76", "_d109"), validate="1:1")
        assert len(M) == len(A) == len(B)
        s1 = M[M.spek == "1_FE"]
        d1 = max(float(np.nanmax(np.abs(s1[c + "_d109"] - s1[c + "_p76"]))) for c in ("b", "se_kab", "p_ri_A", "lo_ri_A", "hi_ri_A"))
        assert d1 < 1e-12, (nm, d1)
        s2 = M[M.spek == "2_ProvGel"].copy()
        for c in ("b", "p_ri_A", "lo_ri_A", "hi_ri_A", "se_kab"):
            s2["selisih_" + c] = s2[c + "_d109"] - s2[c + "_p76"]
        s2["bintang_berubah"] = s2.bintang_p76.fillna("") != s2.bintang_d109.fillna("")
        cols = key + ["b_p76", "b_d109", "selisih_b", "bintang_p76", "bintang_d109", "bintang_berubah", "p_ri_A_p76", "p_ri_A_d109", "selisih_p_ri_A", "lo_ri_A_d109",
                      "hi_ri_A_d109", "selisih_lo_ri_A", "selisih_hi_ri_A", "selisih_se_kab"] + (["gerbang_p76", "gerbang_d109"] if "gerbang_p76" in s2 else [])
        s2[cols].to_csv(OUT / f"p78_banding_d109{'' if nm == 'utama' else '_plasebo'}.csv", index=False)
        with pd.option_context("display.width", 330, "display.max_columns", 40, "display.max_rows", 200):
            log.info(f"D109 against p76, {nm}: spec 1 identical (max |diff| {d1:.1e}); spec 2: max |diff b| {s2.selisih_b.abs().max():.4f}, max |diff RI p| "
                     f"{s2.selisih_p_ri_A.abs().max():.4f}, stars changed in {int(s2.bintang_berubah.sum())} of {len(s2)} rows\n"
                     + s2[key + ["b_p76", "b_d109", "selisih_b", "bintang_p76", "bintang_d109", "p_ri_A_p76", "p_ri_A_d109"]].round(4).to_string(index=False))
    for f in sorted(K.TAB.glob("p78_*.csv")):
        log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info("# done (D109 part 1)")
