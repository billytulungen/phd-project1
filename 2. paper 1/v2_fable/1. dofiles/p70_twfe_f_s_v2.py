"""
p70_twfe_f_s_v2.py  (v2_fable; deviation D101, logged BEFORE this code; rerun of D99 under enumeration schedule v2;
EXPLORATORY, outside any frozen PAP, exactly as p68)
------------------
Executes the source of p68_twfe_f_s.py unchanged except for (i) the enumeration start dates (block of
p70_jadwal_v2_inj.py, inserted after the p62 head has run), (ii) the start of the 12-month window of F12, taken from
schedule v2 instead of K.WIN_START, (iii) names of log, outputs and temporary file (p68_ -> p70_; the check file is
p70_cek_twfe.csv; the scale check P2 reads p70_c1_mde.csv, so p70_cek_pra_pap_v2.py runs first), (iv) check P3, which
compares with the old-schedule p63_twfe_allen.csv and is reported without being binding. p68 itself is not edited.
Output: 5. output/tables/p70_{twfe_f_s,cek_twfe}.csv (same columns as p68); 3. temp/p70_twfe.dta (temporary, for
        p70_reghdfe.do, deleted by the caller); 2. log/p70_twfe_f_s.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p70_twfe_f_s_v2.py"  (smoke: P70_SMOKE=1 P70_OUT=dir)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p70_jadwal_v2_inj as INJ  # noqa: E402

src = (HERE / "p68_twfe_f_s.py").read_text()
anchor = 'log.info("p68 (D99, EXPLORATORY): p62 code executed up to the toy check (Allen kernel, weights, draw())")\n'
assert src.count(anchor) == 1
src = src.replace(anchor, anchor + INJ.block("g", ("P3",)))
assert src.count("K.WIN_START[w]") == 2
src = src.replace("K.WIN_START[w]", "(_pd.Timestamp(_J[int(w)]) - _pd.DateOffset(months=12))")
for a, b, n in (('"p68_cek.csv"', '"p70_cek_twfe.csv"', 2), ("p66_c1_mde.csv", "p70_c1_mde.csv", 2)):
    assert src.count(a) == n, (a, src.count(a))
    src = src.replace(a, b)
src = src.replace("p68_", "p70_").replace("P68_", "P70_")
exec(compile(src, "p68_under_schedule_v2", "exec"), {"__name__": "p68_v2", "__file__": str(HERE / "p68_twfe_f_s.py")})
