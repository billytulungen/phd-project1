"""
p20_cek_paparan_promotor.py  (v2_fable; deviation D58, logged before this code; data only, no outcome)
---------------------------
Is every unit exposed under the promotor's index? For the balanced high-hazard units (17,505) and waves 2005-2024,
with the index since 1990 (p17): share of unit-waves with index > 0; distribution; share of the index contributed by
quakes whose predicted shaking at the unit reaches MMI V (v4.1 kernel of p17) and by epicentral distance band;
share of unit-waves with no quake at MMI >= V (and >= VI) in the 15-year window.
Input : 4. cleandata/{p17_kernel_tiga_v4.npz, p17_perlakuan_tiga_v4.parquet, p04_ide3_krb_B05.dta}
Output: 5. output/tables/p20_cek_paparan_promotor.csv; 2. log/p20_cek_paparan_promotor.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p20_cek_paparan_promotor.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("p20_cek_paparan_promotor")
Z = np.load(K.CLEAN / "p17_kernel_tiga_v4.npz", allow_pickle=True)
UID, tq, mag, EN, WAVES = Z["uid"], Z["tq"], Z["mag"], Z["enum_days"], list(Z["waves"])
NW = len(WAVES)
units = np.sort(pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid"]).uid.unique())
rows = pd.Index(UID).get_indexer(units)
assert (rows >= 0).all() and len(units) == 17505
KP = sparse.csr_matrix((Z["pga_data"], Z["pga_indices"], Z["pga_indptr"]), shape=(int(Z["nu"]), int(Z["nq"])))[rows]
felt = (KP > 0).astype(np.float32)                                  # pairs with predicted MMI >= V
qlat, qlon = np.radians(Z["qlat"]), np.radians(Z["qlon"])
ulat, ulon = np.radians(Z["ulat"][rows]), np.radians(Z["ulon"][rows])

W = np.zeros((len(tq), NW))
for c in range(NW):
    age = (EN[c] - tq) / 365.25
    ok = (age > 0) & (age <= 15)
    W[ok, c] = 2.0 ** (-age[ok] / 6)

BANDS = [(0, 50), (50, 100), (100, 300), (300, 1e9)]
tot = np.zeros((len(units), NW))
from_felt = np.zeros((len(units), NW))
band = {b: np.zeros((len(units), NW)) for b in BANDS}
for i0 in range(0, len(units), 2000):
    sl = slice(i0, min(i0 + 2000, len(units)))
    h = (np.sin((qlat[None, :] - ulat[sl, None]) / 2) ** 2
         + np.cos(ulat[sl, None]) * np.cos(qlat[None, :]) * np.sin((qlon[None, :] - ulon[sl, None]) / 2) ** 2)
    d = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
    Kc = mag[None, :] / np.maximum(d, 10.0) ** 2
    tot[sl] = Kc @ W
    from_felt[sl] = (Kc * felt[sl].toarray()) @ W
    for lo, hi in BANDS:
        band[(lo, hi)][sl] = (Kc * ((d >= lo) & (d < hi))) @ W
P17 = pd.read_parquet(K.CLEAN / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "wave", "prom"])
ref = P17.pivot(index="uid", columns="wave", values="prom").reindex(index=units, columns=WAVES).to_numpy()
assert np.nanmax(np.abs(ref - tot) / ref) < 1e-9
nfelt = np.asarray(felt @ (W > 0).astype(np.float32), float)      # quakes at MMI >= V in the 15-year window
rows_out = []
for c, w in enumerate(WAVES):
    x = tot[:, c]
    rows_out.append(dict(gelombang=w, n=len(x), positif=(x > 0).mean(), minimum=x.min(), p10=np.quantile(x, .1),
                         median=np.median(x), p90=np.quantile(x, .9),
                         porsi_dari_gempa_terasa_MMI5=from_felt[:, c].sum() / x.sum(),
                         median_porsi_satuan_terasa=np.median(from_felt[:, c] / x),
                         satuan_tanpa_gempa_MMI5=(nfelt[:, c] == 0).mean(),
                         **{f"porsi_{int(lo)}_{'inf' if hi > 1e8 else int(hi)}km": band[(lo, hi)][:, c].sum() / x.sum()
                            for lo, hi in BANDS}))
R = pd.DataFrame(rows_out)
R.to_csv(K.TAB / "p20_cek_paparan_promotor.csv", index=False)
with pd.option_context("display.width", 250):
    log.info("promotor index on the balanced high-hazard units:\n" + R.round(4).to_string(index=False))
allw = dict(positif=(tot > 0).mean(), tanpa_terasa=(nfelt == 0).mean(),
            porsi_terasa=from_felt.sum() / tot.sum(), porsi_300km_lebih=band[(300, 1e9)].sum() / tot.sum())
log.info("all waves: " + str({k: round(float(v), 4) for k, v in allw.items()}))
log.info("# done")
