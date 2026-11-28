"""
q17_populasi_semua.py  (v2_fable; deviation D135, logged BEFORE this code; EXPLORATORY until the PAP is amended)
---------------------
Re-runs q06_indeks_bertahap_2011.py unchanged except for the population: ALL balanced 2011 units with a location
(no hazard restriction; includes units without a PVMBG KRB class) instead of PVMBG KRB class 4. D135a: units with
neither a 2011 polygon nor a q03 point cannot be given exposure and are dropped (counted by province in the log). Reason (D135): in the recentred
design the restriction is not needed to remove bias, and the KRB map (compiled 2009-2014) postdates some of the
identifying earthquakes, so restricting on it can select the sample on treatment. The q06 source is executed with text
replacements (population, log name, output folder, parquet name), as in q15 (D131); estimators, indices, mu draws
(seed 20261210) and RI draws (seed 20261212) are those of q06.

Usage : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q17_populasi_semua.py"
        Q17_SMOKE=1 for a 20-draw smoke run (separate log, output folder and parquet).
Output: 5. output/tables/q17_semua[_smoke]/q06_*.csv; 4. cleandata/q17_indeks_semua[_smoke].parquet (restricted);
        2. log/q17_populasi_semua[_smoke].log
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SMOKE = os.environ.get("Q17_SMOKE", "0") == "1"
SUF = "_smoke" if SMOKE else ""
OUTQ = HERE.parent / "5. output" / "tables" / f"q17_semua{SUF}"
OUTQ.mkdir(parents=True, exist_ok=True)

SRC = (HERE / "q06_indeks_bertahap_2011.py").read_text()
REPL = {
    'log = K.get_log("q06_indeks_bertahap_2011" + ("_smoke" if SMOKE else ""))':
        f'log = K.get_log("q17_populasi_semua{SUF}")',
    'OUT = Path(os.environ["Q06_OUT"]) if SMOKE else TAB': f'OUT = Path(r"{OUTQ}")',
    'POP = SAT[(SAT.balanced == 1) & (SAT.krb_tinggi == 1)]':
        'log.info("D135 population: ALL balanced 2011 units with a location, no hazard restriction")\n'
        '_loc = set(MAP.code2011) | set(AT.loc[AT.lon.notna() & AT.lat.notna(), "code2011"])\n'
        '_hasloc = set(mem.loc[mem.code2011.isin(_loc), "unit11_id"])\n'
        '_nol = SAT[(SAT.balanced == 1) & ~SAT.unit11_id.isin(_hasloc)]\n'
        'note("D135a tanpa lokasi", f"{len(_nol):,} satuan seimbang dibuang (tanpa poligon dan titik q03)", '
        '"per provinsi: " + "; ".join(f"{k}: {v}" for k, v in _nol.prov.astype(str).value_counts().items()))\n'
        'POP = SAT[(SAT.balanced == 1) & SAT.unit11_id.isin(_hasloc)]',
    'CLEAN / ("q06_indeks_2011" + ("_smoke" if SMOKE else "") + ".parquet")':
        f'CLEAN / "q17_indeks_semua{SUF}.parquet"',
}
missing = [a for a in REPL if SRC.count(a) != 1]
assert not missing, missing
for a, b in REPL.items():
    SRC = SRC.replace(a, b)
os.environ["Q06_SMOKE"] = "1" if SMOKE else "0"
sys.argv = [str(HERE / "q06_indeks_bertahap_2011.py")]
g = {"__name__": "__main__", "__file__": str(HERE / "q06_indeks_bertahap_2011.py")}
exec(compile(SRC, "q06_via_q17" + SUF, "exec"), g)
