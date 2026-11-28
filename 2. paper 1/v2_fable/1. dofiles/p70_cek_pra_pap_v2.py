"""
p70_cek_pra_pap_v2.py  (v2_fable; deviation D101, logged BEFORE this code; rerun of D98 under enumeration schedule v2;
OUTCOME-FREE except the D87 power rule, exactly as p66)
---------------------
Executes the source of p66_cek_pra_pap.py unchanged except for (i) the enumeration start dates, replaced in place by
schedule v2 right after the p62 head has run (block of p70_jadwal_v2_inj.py), (ii) the names of the log and outputs
(p66_ -> p70_), (iii) checks C0a, C0f and C1, which compare with old-schedule files (p62 parquet, p62_g2.csv) and are
reported without being binding. p66 itself is not edited.
Input : as p66; 4. cleandata/jadwal_pencacahan_v2.csv (checked if present)
Output: 5. output/tables/p70_{c1_deskripsi,c1_korelasi,c1_rangkaian,c1_mde,c1_daya,c2_mc,c2_jenis,c2_mw,c3_skema,
        c3_poisson,c4_awal,c5_titik,cek}.csv (same columns as the p66 files); 2. log/p70_cek_pra_pap.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p70_cek_pra_pap_v2.py"  (smoke: P70_SMOKE=1 P70_OUT=dir)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p70_jadwal_v2_inj as INJ  # noqa: E402

src = (HERE / "p66_cek_pra_pap.py").read_text()
anchor = 'Cq, member, offset = G56["Cq"], G56["member"], G56["offset"]\n'
assert src.count(anchor) == 1
src = src.replace(anchor, anchor + INJ.block("G62", ("C0a", "C0f", "C1")))
assert src.count("p66_") == 10 and src.count("P66_") == 4
src = src.replace("p66_", "p70_").replace("P66_", "P70_")
exec(compile(src, "p66_under_schedule_v2", "exec"), {"__name__": "p66_v2", "__file__": str(HERE / "p66_cek_pra_pap.py")})
