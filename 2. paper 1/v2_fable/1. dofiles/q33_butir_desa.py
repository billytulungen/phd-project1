"""
q33_butir_desa.py  (v2_fable; deviation D151, logged BEFORE this code)
-----------------
Village-level items for all waves 2005-2024, with definitions taken VERBATIM from the village-item blocks of
q25_mekanisme_twfe.py, q27_gotong_royong.py and q28_sinyal_bts.py (their source is executed slice by slice, so no item
is re-coded by hand), plus:
  conf_any (mass fight, 0/1; 2005-2024) from podes_desa_gelombang (gate R1202a 2005, R1201a 2008, R1301A 2011+);
  2005/2008 rows of the items that exist then with the same cleaned columns: inter-group fight types (2008; conf_n_* > 0)
  and the crimes theft, robbery, assault, arson, murder, drugs (2005, 2008; crime_* from podes_desa_tambahan).
Binary items x100 (as q25/q27/q28); counts as defined there.
Output: 4. cleandata/q33_butir_desa.parquet (restricted; wave, code, items); 5. output/tables/q33_cakupan.csv; 2. log/q33_butir_desa.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q33_butir_desa.py"
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
ROOT = V2.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
log = K.get_log("q33_butir_desa")
log.info("# q33 started (D151)")
spec = importlib.util.spec_from_file_location("bersih02a", ROOT / "1. dofiles/indonesia/02_podes/02a_bersih_podes.py")
A2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A2)
CEK, KODE = [], []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


def run_slice(fn, start, end, extra=None):
    src = (HERE / fn).read_text()
    assert src.count(start) == 1 and src.count(end) == 1, (fn, start[:30], end[:30])
    seg = src[src.index(start):src.index(end) + len(end)]
    ns = dict(np=np, pd=pd, A2=A2, cek=cek, KODE=KODE, ROOT=ROOT, CLEAN=CLEAN, log=log, W5=[2011, 2014, 2018, 2021, 2024])
    ns.update(extra or {})
    exec(compile(seg, f"{fn}[slice]", "exec"), ns)
    return ns


n25 = run_slice("q25_mekanisme_twfe.py", "def odd_yes(s):", "OUTC = BIN + CNT\n")
n27 = run_slice("q27_gotong_royong.py", 'G0 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_gelombang.parquet",', 'OUTC = BIN + ["musy_n"]\n')
n28 = run_slice("q28_sinyal_bts.py", "def ind(cond, valid):", 'V["code"] = V.code.astype(str).str.zfill(10)\n')
A = n25["VV"][["wave", "code"] + n25["OUTC"]].copy()
B = n27["VV"][["wave", "code"] + n27["OUTC"]].copy()
C = n28["V"][["wave", "code"] + n28["OUTC"]].copy()
for D in (A, B, C):
    D["code"] = D.code.astype(str).str.zfill(10)
    assert not D.duplicated(["wave", "code"]).any()

# 2005/2008 rows and conf_any
G0 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_gelombang.parquet",
                     columns=["wave", "code", "conf_any"] + [f"conf_n_{t}" for t in ["grp", "vil", "sec", "gov", "stu", "eth"]])
T0 = pd.read_parquet(ROOT / "4. cleandata/podes_desa_tambahan.parquet",
                     columns=["wave", "code"] + [f"crime_{c}" for c in ["theft", "robbery", "assault", "arson", "murder", "drugs"]])
G0["code"], T0["code"] = G0.code.astype(str).str.zfill(10), T0.code.astype(str).str.zfill(10)
Y = G0[G0.wave.isin(U.WAVES)][["wave", "code", "conf_any"]]
E = G0[G0.wave.isin([2005, 2008])].copy()
for t in ["grp", "vil", "sec", "gov", "stu", "eth"]:
    E[f"konflik_{t}"] = 100 * (E[f"conf_n_{t}"] > 0).astype(float).where(E[f"conf_n_{t}"].notna())
E = E[["wave", "code"] + [f"konflik_{t}" for t in ["grp", "vil", "sec", "gov", "stu", "eth"]]]
F = T0[T0.wave.isin([2005, 2008])].copy()
for c in ["theft", "robbery", "assault", "arson", "murder", "drugs"]:
    assert F[f"crime_{c}"].dropna().isin([0, 1]).all()
    F[f"kej_{c}"] = 100 * F[f"crime_{c}"]
F = F[["wave", "code"] + [f"kej_{c}" for c in ["theft", "robbery", "assault", "arson", "murder", "drugs"]]]
EF = E.merge(F, on=["wave", "code"], how="outer", validate="1:1")
A = pd.concat([A, EF], ignore_index=True)
assert not A.duplicated(["wave", "code"]).any()
OUT = (Y.merge(A, on=["wave", "code"], how="outer", validate="1:1").merge(B, on=["wave", "code"], how="outer", validate="1:1")
       .merge(C, on=["wave", "code"], how="outer", validate="1:1"))
cols = [c for c in OUT.columns if c not in ("wave", "code")]
cov = OUT.groupby("wave")[cols].apply(lambda x: x.notna().mean()).T.round(3)
log.info("item coverage by wave (share of village rows):\n" + cov.to_string())
cov.to_csv(TAB / "q33_cakupan.csv")
OUT.to_parquet(CLEAN / "q33_butir_desa.parquet", index=False, compression="zstd")
log.info(f"written q33_butir_desa.parquet: {len(OUT):,} village-waves, {len(cols)} items")
pd.DataFrame(CEK).to_csv(TAB / "q33_cek.csv", index=False)
log.info(f"checks: {len(CEK)} passed\n# done (D151)")
