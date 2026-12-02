"""
q35_butir_lain.py  (v2_fable; deviation D152/D152a, logged BEFORE this code; EXPLORATORY)
-----------------
Additional village-level mechanism candidates, PODES 2011-2024, definitions verified against the questionnaires and
layouts (D152a). Binary items x100; counts as stated. Missing stays missing (no zero fill).
  jalan_aspal      widest road surface asphalt/concrete (R1001B1 = 1; 2-4 = 0; 0/blank = missing)      2011-2024
  jalan_r4_tahun   road passable by 4-wheel vehicles all year (R1001B2 = 1; other valid codes = 0)       2011-2024
                   (2011 two categories, 2014+ four: wording break)
  lapangan_n       number of the 7 common sports-field types present (football, volleyball, badminton,
                   basketball, tennis, futsal, swimming); missing if any of the 7 missing                  2011-2024
  lapangan_rusak_n number of those 7 present but moderately/heavily damaged (codes 2/3)                    2018-2024
  pub_karaoke      functioning pub/discotheque/karaoke present                                            2011-2024
  penerangan_jalan main-road lighting present (2018+: "most" or "some" of the road)                       2011-2024
  pasar_bangunan   permanent or semi-permanent market present                                             2011-2024
  peringatan_dini  natural-disaster early-warning system present                                          2014-2024
  jalur_evakuasi   disaster signs/evacuation routes present                                               2014-2024
  keluarga_ln      ln(1 + families: PLN users + non-PLN users + non-users)                                2014-2024
Output: 4. cleandata/q35_butir_lain.parquet (restricted; wave, code, items); 5. output/tables/q35/q35_{kode,cakupan,cek}.csv;
        2. log/q35_butir_lain.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q35_butir_lain.py"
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
OUT = TAB / "q35"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q35_butir_lain")
log.info("# q35 started (D152/D152a)")
spec = importlib.util.spec_from_file_location("bersih02a", ROOT / "1. dofiles/indonesia/02_podes/02a_bersih_podes.py")
A2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A2)
CEK, KODE = [], []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


def num(s):
    return pd.to_numeric(s, errors="coerce")


def code_yes(s, yes, no):
    """100 if code in yes, 0 if in no, else missing."""
    s = num(s)
    return pd.Series(np.where(s.isin(yes), 100.0, np.where(s.isin(no), 0.0, np.nan)), index=s.index)


SP11 = [f"r903{c}k2" for c in "abcdefg"]                         # 2011: a-g = 7 common types
SP14 = [f"r903{c}_k2" for c in "abcdegh"]                        # 2014: f = tenis meja, g futsal, h renang
SP18 = [f"r901{c}k2" for c in "abcdegh"]                         # 2018+: same letters as 2014
RAW = {
    2011: dict(asp="r1001b1", r4="r1001b2", sp=SP11, pub="r902a", lamp="r502a", pasar=["r1205a"]),
    2014: dict(asp="r1001b1", r4="r1001b2", sp=SP14, pub="r902b1", lamp="r502a", pasar=["r1204a", "r1204b"],
               ews="r602a", evak="r602d", kel=["r501a1", "r501a2", "r501b"]),
    2018: dict(asp="r1001b1", r4="r1001b2", sp=SP18, pub="r902a", lamp="r502a", pasar=["r1206bk2", "r1206ck2"],
               ews="r602a", evak="r602d", kel=["r501a1", "r501a2", "r501b"]),
    2021: dict(asp="r1001b1", r4="r1001b2", sp=SP18, pub="r902a", lamp="r502b", pasar=["r1207bk2", "r1207ck2"],
               ews="r604a", evak="r604d", kel=["r501a1", "r501a2", "r501b"]),
    2024: dict(asp="r1001b1", r4="r1001b2", sp=SP18, pub="r902a", lamp="r502b", pasar=["r1209bk2", "r1209ck2"],
               ews="r604a", evak="r604d", kel=["r501a1", "r501a2", "r501b"]),
}
V = []
for w, m in RAW.items():
    want = []
    for v in m.values():
        want += v if isinstance(v, list) else [v]
    d = A2.load(w, want)
    miss = sorted({c for c in want if c not in d.columns})
    cek(f"C0 {w} all raw columns present", miss or "none", not miss)
    for c in want:
        s = num(d[c])
        top = s.value_counts(dropna=False).head(7).to_dict() if s.nunique() <= 8 else \
            {"n": int(s.notna().sum()), "kosong": int(s.isna().sum()), "p50": float(s.median()), "maks": float(s.max())}
        KODE.append(dict(gelombang=w, kolom=c, ringkas=str(top)))
        log.info(f"  {w} {c}: {top}")
    o = pd.DataFrame(index=d.index)
    o["jalan_aspal"] = code_yes(d[m["asp"]], [1], [2, 3, 4])
    o["jalan_r4_tahun"] = code_yes(d[m["r4"]], [1], [2] if w == 2011 else [2, 3, 4])
    if w <= 2014:
        sp = pd.concat([code_yes(d[c], [1], [2]) / 100 for c in m["sp"]], axis=1)
    else:
        sp = pd.concat([code_yes(d[c], [1, 2, 3], [4]) / 100 for c in m["sp"]], axis=1)
        rs = pd.concat([code_yes(d[c], [2, 3], [1, 4]) / 100 for c in m["sp"]], axis=1)
        o["lapangan_rusak_n"] = rs.sum(axis=1).where(rs.notna().all(axis=1))
    o["lapangan_n"] = sp.sum(axis=1).where(sp.notna().all(axis=1))
    o["pub_karaoke"] = code_yes(d[m["pub"]], [1], [2])
    o["penerangan_jalan"] = code_yes(d[m["lamp"]], [1], [2]) if w <= 2014 else code_yes(d[m["lamp"]], [1, 2], [3])
    if w == 2011:
        o["pasar_bangunan"] = code_yes(d["r1205a"], [1], [2])
    else:
        P = d[m["pasar"]].apply(num)
        o["pasar_bangunan"] = (100.0 * (P.sum(axis=1) > 0)).where(P.notna().all(axis=1))
    if "ews" in m:
        o["peringatan_dini"] = code_yes(d[m["ews"]], [1], [2])
        o["jalur_evakuasi"] = code_yes(d[m["evak"]], [7], [8]) if w < 2024 else code_yes(d[m["evak"]], [1], [2])
        F = d[m["kel"]].apply(num)
        o["keluarga_ln"] = np.log1p(F.sum(axis=1)).where(F.notna().all(axis=1))
    o["wave"] = w
    V.append(o.reset_index())
V = pd.concat(V, ignore_index=True)
V["code"] = V.code.astype(str).str.zfill(10)
cek("C1 one row per village-wave", int(V.duplicated(["wave", "code"]).sum()), not V.duplicated(["wave", "code"]).any())
ITEMS = [c for c in V.columns if c not in ("wave", "code")]
cov = V.groupby("wave")[ITEMS].apply(lambda x: x.notna().mean()).T.round(3)
mean = V.groupby("wave")[ITEMS].mean().T.round(2)
log.info("coverage (share of village rows with a value):\n" + cov.to_string())
log.info("mean by wave (binary x100):\n" + mean.to_string())
for it, waves in (("peringatan_dini", [2014, 2018, 2021, 2024]), ("lapangan_rusak_n", [2018, 2021, 2024])):
    got = sorted(V.loc[V[it].notna(), "wave"].unique().tolist())
    cek(f"C2 {it} waves", got, got == waves)
for it in ITEMS:                                                  # every item present where defined: coverage >= 90%
    c = cov.loc[it].dropna()
    c = c[c > 0]
    cek(f"C3 {it} coverage >= 0.90 where defined", c.round(3).to_dict(), bool((c >= 0.90).all()))
V.to_parquet(CLEAN / "q35_butir_lain.parquet", index=False, compression="zstd")
pd.DataFrame(KODE).to_csv(OUT / "q35_kode.csv", index=False)
cov.join(mean, lsuffix="_cakupan", rsuffix="_rata").to_csv(OUT / "q35_cakupan.csv")
pd.DataFrame(CEK).to_csv(OUT / "q35_cek.csv", index=False)
log.info(f"written q35_butir_lain.parquet: {len(V):,} village-waves, {len(ITEMS)} items; checks {len(CEK)} passed\n# done (D152)")
