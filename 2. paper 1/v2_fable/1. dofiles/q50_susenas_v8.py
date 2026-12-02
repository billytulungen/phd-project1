"""
q50_susenas_v8.py  (v2_fable; deviation D186, logged BEFORE this code; EXPLORATORY)
-----------------
Susenas (village ID) mechanism outcomes in the v8 specification (plain TWFE; no recentering):
  y_it = a_i + d_{p(i)t} + b Gs_it + sum_t g_t 1[year = t] ln P_i^2010 + e_it
  i = 2011 unit (sample sp2010 of PU040 / PU025, as q40-q48), t = Susenas year 2012-2025 (March);
  Gs = G / SD(G over the unit-years used) from q50a (stock at the Susenas reference dates);
  y = household-weighted village means of s01 (D86a), linked to 2011 units by (link_wave, code) through the q01 crosswalk
      and averaged to unit-year with weights = households answering (as q20); konstruksi_share added from q50b and 2024 lexp/food_share from q50c if present.
Unbalanced panel (villages rotate in the Susenas sample): two-way FE by alternating projections, ln pop x year by FWL;
CR1 SE by district and subdistrict, p from t(G - 1). Also: without Central Sulawesi (province 72), locked cell only.
Locked cell: PU040, index 10 (MMI_SM), province x year. No village identifier is written.
Output: 5. output/tables/q50/q50_{hasil,cek,cakupan}.csv; 2. log/q50_susenas_v8.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q50_susenas_v8.py"
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
ROOT = V2.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
OUT = TAB / "q50"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q50_susenas_v8")
log.info("# q50 started (D186)")
YEARS = list(range(2012, 2026))
IDX = ["MMI_SM", "PGA_SM"]
POPS = {"PU040": "q30_pop_pu040_v2.parquet", "PU025": "q30_pop_pu025_v2.parquet"}
VARS = {"lexp": "biaya peluang", "food_share": "biaya peluang", "kerja_share": "biaya peluang", "tani_share": "struktur kerja",
        "bs_any": "bantuan", "bs_pkh": "bantuan", "bs_bpnt": "bantuan", "bs_pemda": "bantuan",
        "atap_rapuh": "kerusakan", "lantai_tanah": "kerusakan", "rumah_milik": "kerusakan",
        "migran_kab_share": "migrasi", "korban_any": "kejahatan individu"}
CEK = []


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q50_cek.csv", index=False)
    assert lolos, nama


def demean(A, ui, gi, tol=1e-12, it=20000):
    nu, ng = np.bincount(ui), np.bincount(gi)
    R = A.copy()
    for _ in range(it):
        prev = R.copy()
        R = R - np.vstack([np.bincount(ui, R[:, j], minlength=len(nu)) / nu for j in range(R.shape[1])]).T[ui]
        R = R - np.vstack([np.bincount(gi, R[:, j], minlength=len(ng)) / ng for j in range(R.shape[1])]).T[gi]
        if np.abs(R - prev).max() < tol:
            break
    return R


def ols_cl(y, X, cl):
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ X.T @ y
    e = y - X @ b
    kk = np.unique(cl, return_inverse=True)[1]
    G_ = kk.max() + 1
    S = np.vstack([np.bincount(kk, X[:, j] * e, minlength=G_) for j in range(X.shape[1])]).T
    return b, XtXi @ (S.T @ S) @ XtXi * G_ / (G_ - 1), G_


def kec_of(codes, kab):
    k7 = pd.Series([str(c)[:7] for c in codes if str(c)[:4] == str(kab)])
    if k7.empty:
        return None
    vc = k7.value_counts()
    return sorted(vc[vc == vc.max()].index)[0]


# ═════ data ═══════════════════════════════════════════════════════════════════════════════════════════════════
SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
CW1 = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
M11 = CW1[CW1.has_podes & (CW1.wave == 2011)][["code", "unit11_id"]].copy()
M11["code"] = M11.code.astype(str).str.zfill(10)
UP = M11.merge(SP[["code", "pop_2010"]], on="code", how="left").groupby("unit11_id").agg(n=("code", "size"), m=("pop_2010", "count"),
                                                                                       pop=("pop_2010", "sum"))
LENGKAP = set(UP.index[UP.n == UP.m])
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov", "kab", "codes2011"]).set_index("unit11_id")
EXP = pd.read_parquet(CLEAN / "q50a_stok_susenas.parquet")

SD_ = pd.read_parquet(CLEAN / "s01_susenas_desa_tahun.parquet",
                      columns=["code", "year", "link_wave", "n_households"] + list(VARS) + [f"n_{v}" for v in VARS])
KON = CLEAN / "q50b_konstruksi_desa_tahun.parquet"
if KON.exists():
    kb = pd.read_parquet(KON, columns=["code", "year", "konstruksi_share", "n_konstruksi_share"])
    SD_ = SD_.merge(kb, on=["code", "year"], how="left", validate="1:1")
    VARS["konstruksi_share"] = "rekonstruksi"
    log.info("q50b construction share merged")
EXP24 = CLEAN / "q50c_pengeluaran_2024.parquet"                     # D202: 2024 expenditure from the KP module (q50c)
if EXP24.exists():
    e24 = pd.read_parquet(EXP24)
    SD_ = SD_.merge(e24, on=["code", "year"], how="left", suffixes=("", "_q50c"), validate="1:1")
    for v in ("lexp", "food_share"):
        m_ = SD_[f"{v}_q50c"].notna()
        assert SD_.loc[m_, v].isna().all(), f"{v}: q50c would overwrite s01"
        SD_.loc[m_, v] = SD_.loc[m_, f"{v}_q50c"]
        SD_.loc[m_, f"n_{v}"] = SD_.loc[m_, f"n_{v}_q50c"]
    SD_ = SD_.drop(columns=[c for c in SD_.columns if c.endswith("_q50c")])
    log.info(f"q50c 2024 expenditure merged: {int(e24.lexp.notna().sum()):,} villages")
SD_["code"] = SD_.code.astype(str).str.zfill(10)
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id"]).rename(columns={"wave": "link_wave"})
CW["code"] = CW.code.astype(str).str.zfill(10)
CW["link_wave"] = CW.link_wave.astype(float)
SD_ = SD_[SD_.year.between(2012, 2025)].merge(CW, on=["link_wave", "code"], how="left", validate="m:1")
lk = SD_.groupby("year").apply(lambda d: d.loc[d.unit11_id.notna(), "n_households"].sum() / d.n_households.sum(), include_groups=False)
log.info("household share linked to a 2011 unit by year:\n" + lk.round(3).to_string())
cek("C0 link rate >= 0.90 every year", f"min {lk.min():.3f}", lk.min() >= 0.90)
PAN = None
for v in VARS:
    d = SD_[SD_[f"n_{v}"] > 0][["unit11_id", "year", v, f"n_{v}"]].dropna(subset=["unit11_id", v])
    gsum = d.assign(w=d[v] * d[f"n_{v}"]).groupby(["unit11_id", "year"]).agg(s=("w", "sum"), n=(f"n_{v}", "sum"))
    col = (gsum.s / gsum.n).rename(v).reset_index()
    PAN = col if PAN is None else PAN.merge(col, on=["unit11_id", "year"], how="outer", validate="1:1")

R, COV = [], []
for pop, fn in POPS.items():
    units = pd.read_parquet(CLEAN / fn, columns=["unit11_id"]).unit11_id.drop_duplicates()
    units = units[units.isin(LENGKAP)].to_numpy()
    Q = PAN[PAN.unit11_id.isin(units)].merge(EXP, on=["unit11_id", "year"], how="left", validate="1:1")
    cek(f"C1 {pop} exposure defined for every Susenas unit-year", int(Q.G_MMI_SM.isna().sum()), Q.G_MMI_SM.notna().all())
    S = SAT.reindex(Q.unit11_id.unique()).copy()
    S["kec"] = [kec_of(c, k) for c, k in zip(S.codes2011, S.kab)]
    Q = Q.join(S[["prov", "kab", "kec"]], on="unit11_id")
    Q["prov"] = Q.prov.astype(str)
    Q["lnpop"] = np.log(UP.reindex(Q.unit11_id)["pop"].to_numpy(float))
    for v in VARS:
        d0 = Q[Q[v].notna()]
        multi = d0.groupby("unit11_id").year.transform("size") >= 2
        COV.append(dict(populasi=pop, luaran=v, satuan_tahun=len(d0), satuan=d0.unit11_id.nunique(),
                        satuan_berulang=d0[multi].unit11_id.nunique(), rata=float(d0[v].mean())))
        for k in IDX:
            for uji, dd in (("utama", d0), ("tanpa_sulteng", d0[d0.prov != "72"])):
                if uji == "tanpa_sulteng" and not (pop == "PU040" and k == "MMI_SM"):
                    continue
                dd = dd[dd.groupby("unit11_id").year.transform("size") >= 2]      # singletons carry no within-unit variation
                sd = dd[f"G_{k}"].std(ddof=1)
                ui = np.unique(dd.unit11_id, return_inverse=True)[1]
                gi = np.unique(dd.prov + "_" + dd.year.astype(str), return_inverse=True)[1]
                ys = sorted(dd.year.unique())
                Zc = np.column_stack([(dd.year == t).to_numpy(float) * dd.lnpop.to_numpy(float) for t in ys[1:]])
                A = demean(np.column_stack([dd[v].to_numpy(float), dd[f"G_{k}"].to_numpy(float) / sd, Zc]), ui, gi)
                P = np.linalg.lstsq(A[:, 2:], A[:, :2], rcond=None)[0]
                Rr = A[:, :2] - A[:, 2:] @ P
                row = dict(populasi=pop, luaran=v, keluarga=VARS[v], indeks=k, uji=uji, n_obs=len(dd), n_satuan=dd.unit11_id.nunique(),
                           rata=float(dd[v].mean()), sd_g=sd)
                for nm in ("kab", "kec"):
                    b, V, G_ = ols_cl(Rr[:, 0], Rr[:, 1:], dd[nm].to_numpy())
                    se = float(np.sqrt(V[0, 0]))
                    t_ = stats.t.ppf(0.975, G_ - 1)
                    row.update({"b": float(b[0]), f"se_{nm}": se, f"p_{nm}": float(2 * stats.t.sf(abs(b[0] / se), G_ - 1)),
                                f"G_{nm}": int(G_), f"ci_lo_{nm}": float(b[0]) - t_ * se, f"ci_hi_{nm}": float(b[0]) + t_ * se})
                R.append(row)

D = pd.DataFrame(R)
D.to_csv(OUT / "q50_hasil.csv", index=False)
pd.DataFrame(COV).to_csv(OUT / "q50_cakupan.csv", index=False)
with pd.option_context("display.width", 260, "display.max_rows", 300, "display.max_columns", 30):
    log.info("coverage:\n" + pd.DataFrame(COV).round(3).to_string(index=False))
    L = D[(D.populasi == "PU040") & (D.indeks == "MMI_SM")]
    log.info("LOCKED (PU040, index 10, province x year; per SD of the stock):\n" + L[[
        "luaran", "keluarga", "uji", "n_obs", "n_satuan", "rata", "b", "se_kab", "p_kab", "ci_lo_kab", "ci_hi_kab", "se_kec", "p_kec"]]
        .round(4).to_string(index=False))
    log.info("companions:\n" + D[D.uji == "utama"].pivot_table(index="luaran", columns=["populasi", "indeks"], values=["b", "p_kab"],
                                                                aggfunc="first").round(3).to_string())
log.info(f"checks: {len(CEK)} passed\n# done (D186)")
