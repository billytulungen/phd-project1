"""
q08_validasi_scordilis.py  (v2_fable; deviation D122a)
-------------------------
Re-runs the full p82 measurement package (incl. section 5, validation against observed USGS intensities and station PGA)
with the Scordilis (2006) magnitude conversion (q00_mw_scordilis). p82 itself is not modified and its outputs are not
overwritten: tables and clean files go to 5. output/tables/q08_validasi_scordilis/. No conflict data.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402
import q00_mw_scordilis as MWS  # noqa: E402

K = U.K
OUTD = HERE.parent / "5. output/tables/q08_validasi_scordilis"
OUTD.mkdir(parents=True, exist_ok=True)
LOG = K.get_log("q08_validasi_scordilis")
src = (HERE / "p82_ukuran_pusgen.py").read_text()
REPL = {'SMOKE = os.environ.get("P82_SMOKE", "0") == "1"': "SMOKE = False",
        'log = K.get_log("p82_ukuran_pusgen" + ("_smoke" if SMOKE else ""))': "log = LOGQ",
        'OUT_TAB = Path(os.environ["P82_OUT"]) if SMOKE else K.TAB': "OUT_TAB = OUTD",
        'OUT_CLEAN = Path(os.environ["P82_OUT"]) if SMOKE else K.CLEAN': "OUT_CLEAN = OUTD"}
assert all(src.count(a) == 1 for a in REPL)
for a, b in REPL.items():
    src = src.replace(a, b)
src = MWS.patch(src)
g = {"__name__": "p82_exec", "__file__": str(HERE / "p82_ukuran_pusgen.py"), "LOGQ": LOG, "OUTD": OUTD}
exec(compile(src, "p82_ukuran_pusgen_scordilis", "exec"), g)
LOG.info("# q08 done (D122a)")
