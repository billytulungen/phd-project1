"""
q15_populasi_pu2010.py  (v2_fable; deviation D131, logged BEFORE this code; EXPLORATORY until the PAP is amended)
----------------------
Re-runs q06_indeks_bertahap_2011.py unchanged except for the population: balanced 2011 units in which at least half
of the classified 2011 villages have PGA >= threshold on the PU 2010 hazard map (Figure 3, 10% in 50 years, bedrock;
q12, D128) instead of PVMBG KRB class 4. The q06 source is executed with three text replacements (population,
log name, output folder); estimators, indices, mu draws (seed 20261210), RI draws (seed 20261212) are those of q06.

Usage : HZ_AMBANG=040 /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q15_populasi_pu2010.py"
        HZ_AMBANG = 040 (main, pre-set in D131: ~MMI 8.0, analogue of KRB high) or 025 (companion, ~MMI 7.2).
Output: 5. output/tables/q15_pu2010_ge{AMBANG}/q06_*.csv; 4. cleandata/q15_indeks_pu2010_ge{AMBANG}.parquet;
        2. log/q15_populasi_pu2010_ge{AMBANG}.log
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AMB = os.environ.get("HZ_AMBANG", "040")
assert AMB in ("040", "025", "030", "020"), AMB
HZCOL = f"hz_ge{AMB}"
OUTQ = HERE.parent / "5. output" / "tables" / f"q15_pu2010_ge{AMB}"
OUTQ.mkdir(parents=True, exist_ok=True)

SRC = (HERE / "q06_indeks_bertahap_2011.py").read_text()
REPL = {
    'log = K.get_log("q06_indeks_bertahap_2011" + ("_smoke" if SMOKE else ""))':
        f'log = K.get_log("q15_populasi_pu2010_ge{AMB}")',
    'OUT = Path(os.environ["Q06_OUT"]) if SMOKE else TAB': f'OUT = Path(r"{OUTQ}")',
    'POP = SAT[(SAT.balanced == 1) & (SAT.krb_tinggi == 1)]':
        f'SAT = SAT.merge(pd.read_parquet(CLEAN / "q12_hazard_pu2010_satuan.parquet")[["unit11_id", "{HZCOL}"]], '
        f'on="unit11_id", how="left", validate="1:1")\n'
        f'log.info("D131 population: balanced units with PU 2010 PGA >= 0.{AMB[1:]} g (majority of classified villages)")\n'
        f'POP = SAT[(SAT.balanced == 1) & (SAT["{HZCOL}"] == 1)]',
    'CLEAN / ("q06_indeks_2011" + ("_smoke" if SMOKE else "") + ".parquet")':
        f'CLEAN / "q15_indeks_pu2010_ge{AMB}.parquet"',
}
missing = [a for a in REPL if SRC.count(a) != 1]
assert not missing, missing
for a, b in REPL.items():
    SRC = SRC.replace(a, b)
os.environ["Q06_SMOKE"] = "0"
sys.argv = [str(HERE / "q06_indeks_bertahap_2011.py")]
g = {"__name__": "__main__", "__file__": str(HERE / "q06_indeks_bertahap_2011.py")}
exec(compile(SRC, f"q06_via_q15_ge{AMB}", "exec"), g)
