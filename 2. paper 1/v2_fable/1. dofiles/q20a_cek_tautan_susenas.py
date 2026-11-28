"""
q20a_cek_tautan_susenas.py  (v2_fable; deviation D138a, logged BEFORE this code; no exposure, no mechanism inference)
--------------------------
Validates the link of Susenas village codes to 2011 units used by q20: (link_wave, code) -> q01 crosswalk -> unit11_id.
  (1) ambiguity: codes mapped to more than one 2011 unit across PODES waves (code reuse risk)
  (2) agriculture: Susenas tani_share against PODES agri_main of the same village (link_wave, code)
  (3) urban: Susenas urban (urban_share >= 0.5) against PODES urban of the same village (link waves 2021, 2024) and
      against the unit's PODES 2021 urban share (all years); 2024 against BPS's own flag r105_beda_podes
Every agreement measure is set against a baseline that re-pairs villages at random within the same district (first four
code digits; 50 shuffles, seed 20261127), and split by ambiguous vs unambiguous codes. Only aggregate rates are written.
Usage : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q20a_cek_tautan_susenas.py"
Output: 5. output/tables/q20a/q20a_{1_tahun,2_ringkas}.csv; 2. log/q20a_cek_tautan_susenas.log
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
log = K.get_log("q20a_cek_tautan_susenas")
V2 = HERE.parent
CLEAN, ROOTC = V2 / "4. cleandata", V2.parent / "4. cleandata"
OUT = V2 / "5. output/tables/q20a"
OUT.mkdir(parents=True, exist_ok=True)
NSH, SEED = 50, 20261127
rng = np.random.default_rng(SEED)

S = pd.read_parquet(CLEAN / "s01_susenas_desa_tahun.parquet",
                    columns=["code", "year", "link_wave", "n_households", "urban_share", "tani_share", "beda_podes_share",
                             "flag_r105_beda_podes"])
S = S[S.year.between(2012, 2024)].copy()
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id"])
T = pd.read_parquet(ROOTC / "podes_desa_tambahan.parquet", columns=["code", "wave", "urban", "agri_main"])
T = T[T.wave.isin([2011, 2014, 2018, 2021, 2024])]

# (1) ambiguity
nun = CW.groupby("code").unit11_id.nunique()
AMB = set(nun[nun > 1].index)
log.info(f"crosswalk codes {len(nun):,}; codes mapped to > 1 unit across waves {len(AMB):,} ({100 * len(AMB) / len(nun):.2f}%)")
S["lw"] = S.link_wave
S = S.merge(CW.rename(columns={"wave": "lw"}).assign(lw=lambda d: d.lw.astype(float)), on=["lw", "code"], how="left", validate="m:1")
S = S.merge(T.rename(columns={"wave": "lw"}).assign(lw=lambda d: d.lw.astype(float)), on=["lw", "code"], how="left", validate="m:1")
U21 = CW[CW.wave == 2021].merge(T[T.wave == 2021][["code", "urban"]], on="code").groupby("unit11_id").urban.mean()
S["urban_unit21"] = S.unit11_id.map(U21)
S["amb"] = S.code.isin(AMB)
S["kab"] = S.code.str[:4]
S["sus_urban"] = (S.urban_share >= 0.5).astype(float).where(S.urban_share.notna())


def shuffled(d, col):
    """col re-paired at random within year x district."""
    out = d[col].to_numpy().copy()
    for _, ix in d.groupby(["year", "kab"]).indices.items():
        out[ix] = out[rng.permutation(ix)]
    return out


def agree(a, b):
    m = ~(np.isnan(a) | np.isnan(b))
    return float((a[m] == b[m]).mean()) if m.any() else np.nan, int(m.sum())


def corr(a, b):
    m = ~(np.isnan(a) | np.isnan(b))
    return float(np.corrcoef(a[m], b[m])[0, 1]) if m.sum() > 2 else np.nan, int(m.sum())


ROWS = []
for (y, amb), d in list(S.groupby(["year", "amb"])) + [((y, "semua"), d) for y, d in S.groupby("year")]:
    d = d.reset_index(drop=True)
    r = dict(tahun=y, kode=("ambigu" if amb is True else "tidak ambigu" if amb is False else "semua"), desa=len(d),
             rt=int(d.n_households.sum()), tertaut_rt=float(d.loc[d.unit11_id.notna(), "n_households"].sum() / d.n_households.sum()))
    c, n = corr(d.tani_share.to_numpy(float), d.agri_main.to_numpy(float))
    r.update(kor_tani_agri=c, n_tani=n, kor_tani_agri_acak=np.mean([corr(d.tani_share.to_numpy(float), shuffled(d, "agri_main").astype(float))[0]
                                                                     for _ in range(NSH)]) if n > 2 else np.nan)
    a, n = agree(d.sus_urban.to_numpy(float), d.urban.to_numpy(float))
    r.update(cocok_kota_desa=a, n_kota_desa=n,
             cocok_kota_desa_acak=np.mean([agree(d.sus_urban.to_numpy(float), shuffled(d, "urban").astype(float))[0] for _ in range(NSH)]) if n else np.nan)
    u21 = (d.urban_unit21 >= 0.5).astype(float).where(d.urban_unit21.notna()).to_numpy(float)
    a, n = agree(d.sus_urban.to_numpy(float), u21)
    d["_u21"] = u21
    r.update(cocok_kota_satuan21=a, n_kota_satuan21=n,
             cocok_kota_satuan21_acak=np.mean([agree(d.sus_urban.to_numpy(float), shuffled(d, "_u21").astype(float))[0] for _ in range(NSH)]) if n else np.nan)
    if y == 2024:
        m = d.urban.notna() & d.sus_urban.notna() & d.flag_r105_beda_podes.notna()
        r.update(beda_kita_2024=float((d.sus_urban[m] != d.urban[m]).mean()) if m.any() else np.nan,
                 beda_bps_2024=float(d.flag_r105_beda_podes[m].mean()) if m.any() else np.nan,
                 sepakat_bendera_2024=float(((d.sus_urban[m] != d.urban[m]).astype(float) == d.flag_r105_beda_podes[m]).mean()) if m.any() else np.nan)
    ROWS.append(r)
D1 = pd.DataFrame(ROWS).sort_values(["tahun", "kode"])
D1.to_csv(OUT / "q20a_1_tahun.csv", index=False)
pd.set_option("display.width", 260)
log.info("BY YEAR (kor = correlation; cocok = agreement share; _acak = mean of 50 within-district random re-pairings):\n"
         + D1.round(4).to_string(index=False))
G = D1.groupby("kode").apply(lambda d: pd.Series({
    "desa": d.desa.sum(), "pangsa_rt": d.rt.sum(),
    "kor_tani_agri": np.average(d.kor_tani_agri.dropna(), weights=d.loc[d.kor_tani_agri.notna(), "n_tani"]),
    "kor_tani_agri_acak": np.average(d.kor_tani_agri_acak.dropna(), weights=d.loc[d.kor_tani_agri_acak.notna(), "n_tani"]),
    "cocok_kota_satuan21": np.average(d.cocok_kota_satuan21.dropna(), weights=d.loc[d.cocok_kota_satuan21.notna(), "n_kota_satuan21"]),
    "cocok_kota_satuan21_acak": np.average(d.cocok_kota_satuan21_acak.dropna(), weights=d.loc[d.cocok_kota_satuan21_acak.notna(), "n_kota_satuan21"]),
}), include_groups=False)
tot = G.loc["semua", "pangsa_rt"]
G["pangsa_rt"] = G.pangsa_rt / tot
G.reset_index().to_csv(OUT / "q20a_2_ringkas.csv", index=False)
log.info("POOLED 2012-2024 (weighted by villages with both values):\n" + G.round(4).to_string())
log.info("# done (D138a)")
