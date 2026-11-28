"""
p60_validasi_kandidat.py  (v2_fable; deviation D94, logged in log_deviasi_v3.md BEFORE this code)
------------------------
OUTCOME-FREE validation of two candidate earthquake exposure indices against the index proposed in the PAP v6 draft.
No outcome file or outcome column is read; nothing is recentred; nothing is estimated on conflict data.

  usulan (current) : sum 2^(-a/6) PGA 1{MMI >= V}; Zhao et al. (2006) PGA with the p12 distances (crustal = ps2ff
                     rupture distance without depth, interface = sqrt(Rrup^2 + max(0, h - 20)^2), intraslab =
                     hypocentral), Vs30 site term, Worden et al. (2012) MMI. Recomputed with p12's own code and
                     checked against the stored kernel (p17_kernel_tiga_v4.npz) and against p56_indeks_v6.parquet.
  opsi 1 PGA-hipo  : the same Zhao PGA (same regime coefficients, site term, Worden MMI) but distance = hypocentral
                     sqrt(Repi^2 + depth^2) for ALL regimes. p12's ground() is executed with that one line replaced.
  opsi 2 Allen-IPE : MMI from Allen, Wald & Worden (2012), AllenEtAl2012Rhypo; coefficients parsed from the stored
                     OpenQuake source (00. input/ipe_allen2012, hash checked), formula = ipe() of p04c (executed).
                     Stock: sum 2^(-a/6) max(0, MMI_hat - 5).
  Common: ComCat M >= 5 quakes with 2000-01-01 <= date < enumeration start of the wave; a = age in years
  (days / 365.25) at the enumeration start; the 46,882 KRB 3-4 units and unit points of p12/p17.
  References (not rebuilt): promotor index and ShakeMap stock of p56_indeks_v6.parquet.

Checks (D94):
  1. unit x quake pairs with a ShakeMap value (c11; event-catalogue link of p17 = r_j in the kernel file), quakes
     since 2000: predicted MMI of the three against ShakeMap MMI (Pearson, Spearman, bias, MAE; by regime and depth
     bin; classification of MMI >= V and >= VI). Added to the D94 list: the same statistics on the subset with
     ShakeMap MMI >= 4 (defined on ShakeMap only, the same pairs for every model).
  2. stocks, B11 waves (2011-2024), on the 17,505 balanced KRB 4 units and on all KRB 3-4 units: Pearson, Spearman
     and within (unit and wave effects removed) correlations between the five stocks.
  3. monotonicity on a grid (M 5.0-8.0 step 0.5; epicentral 0-200 km and depth 0-200 km in 5 km steps; each regime).
  4. coverage: share of unit-waves with a positive stock, quakes and pairs that contribute.
  5. worked examples.
ShakeMap for many Indonesian events is itself largely model-based: checks 1-2 measure agreement, not ground truth.

Input (read only): 1. dofiles/{p12_paparan_gmpe.py, p04c_data_ide3v2_krb.py} (code segments executed);
  ../00. input/{gmpe_sumber, ps2ff, usgs_vs30, ipe_allen2012};
  4. cleandata/{p17_kernel_tiga_v4.npz, p14_gempa_rangkaian.csv, p56_indeks_v6.parquet,
  p17_perlakuan_tiga_v4.parquet (columns uid, wave, krb_high, seimbang), c11_mmi_satuan_gempa_CAS26.parquet,
  c11_mmi_gempa_ringkas_CAS26.parquet, d10_panel_paparan_v3_vi.dta (columns uid, unit_id ONLY)}
Output: 5. output/tables/p60_{pasangan,stok_korelasi,monoton,monoton_rinci,cakupan,contoh,cek}.csv (aggregates only, no ids);
        2. log/p60_validasi_kandidat.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p60_validasi_kandidat.py"
"""
import hashlib
import logging
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from scipy import sparse, stats

V2 = Path("/Users/billytulungen/PhD Project/2. paper 1/v2_fable")
INP, CODE, CLEAN, TAB = V2.parent / "00. input", V2 / "1. dofiles", V2 / "4. cleandata", V2 / "5. output/tables"
LOGF = "p60_validasi_kandidat.log"
HALF, THR_V, THR_VI = 6.0, 5.0, 6.0
B11 = [2011, 2014, 2018, 2021, 2024]
CEK = []


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ── p12 code: coefficients, Worden MMI, site term, Zhao PGA, ps2ff table, ground() (executed, not retyped) ───
p12 = (CODE / "p12_paparan_gmpe.py").read_text()
seg_coef = p12[p12.index("import glob"):p12.index("# ── catalogue and tectonic regime")]
seg_ps2ff = p12[p12.index("# ── ps2ff ratio table"):p12.index("# ── units, Vs30")]
GROUND_SRC = p12[p12.index("def ground("):p12.index("# ── validation against ShakeMap")]
assert seg_coef.count("p12_paparan_gmpe.log") == 1
NS: dict = {"__name__": "p12_part"}
exec(compile(seg_coef.replace("p12_paparan_gmpe.log", LOGF), "p12_coef", "exec"), NS)
log = logging.getLogger("p60")
log.info(f"# p60 started (D94, outcome-free); p12 sha256 {sha(CODE / 'p12_paparan_gmpe.py')[:16]}")
exec(compile(seg_ps2ff, "p12_ps2ff", "exec"), NS)
R_EARTH, G_ACC = NS["R_EARTH"], NS["G_ACC"]
mmi_from_pga, site_term = NS["mmi_from_pga"], NS["site_term"]

OLD_RR = ("    rr_ = repi * ratio_f(np.column_stack([np.log(np.minimum(repi, pt.Repi_km.max())), "
          "np.clip(mg, 4, 9)]))\n")
OLD_R = ("    r = np.select([rg == 0, rg == 1], [rr_, np.sqrt(rr_ ** 2 + np.maximum(0, hd - 20) ** 2)],\n"
         "                  default=np.sqrt(repi ** 2 + hd ** 2))\n")
assert GROUND_SRC.count(OLD_RR) == 1 and GROUND_SRC.count(OLD_R) == 1
GROUND_HIPO = GROUND_SRC.replace(OLD_RR, "").replace(OLD_R, "    r = np.sqrt(repi ** 2 + hd ** 2)\n")
assert "rr_" not in GROUND_HIPO


def cek(nama: str, nilai, lolos: bool, ket: str = "") -> None:
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    assert lolos, nama


def make_ground(Eq: pd.DataFrame, ulat: np.ndarray, ulon: np.ndarray, site: np.ndarray, hipo: bool):
    """p12's ground() bound to a quake table and unit points; hipo=True: hypocentral distance for every regime."""
    g = dict(NS)
    g.update(E=Eq, ulat=ulat, ulon=ulon, SITE=site)
    exec(compile(GROUND_HIPO if hipo else GROUND_SRC, "p12_ground", "exec"), g)
    return g["ground"]


# ── Allen, Wald & Worden (2012) Rhypo: coefficients from the stored OpenQuake source, formula from p04c ──────
IPE = INP / "ipe_allen2012"
assert sha(IPE / "allen_2012_ipe_openquake.py") == (IPE / "SHA256SUMS").read_text().split()[0]
oq = (IPE / "allen_2012_ipe_openquake.py").read_text()
blk = oq[oq.index("class AllenEtAl2012Rhypo"):]
tb = [l.split() for l in blk[blk.index('table="""'):].splitlines()[1:3]]
AL = dict(zip(tb[0][1:], map(float, tb[1][1:])))
assert tb[0][0] == "IMT" and tb[1][0] == "mmi" and "rhypo[idx] / 50." in oq and "C[\"m1\"] + C[\"m2\"] * np.exp(mag - 5.)" in oq
p04c = (CODE / "p04c_data_ide3v2_krb.py").read_text()
mm = re.search(r"C0, C1, C2, C4, M1, M2 = ([-\d., ]+?)\s+# AllenEtAl2012Rhypo", p04c)
assert tuple(float(x) for x in mm.group(1).split(",")) == tuple(AL[k] for k in ("c0", "c1", "c2", "c4", "m1", "m2"))
NS_A = dict(np=np, **{k.upper(): AL[k] for k in ("c0", "c1", "c2", "c4", "m1", "m2")})
exec(compile(p04c[p04c.index("def ipe("):p04c.index("man = pd.read_csv(CAT")], "p04c_ipe", "exec"), NS_A)
ipe = NS_A["ipe"]
cek("A0 Allen 2012 Rhypo coefficients: stored OpenQuake source (hash ok) = p04c constants", str(AL), True)

# ── kernel file, catalogue, units, Vs30 ──────────────────────────────────────────────────────────────────────
F_NPZ, F_SEQ, F_P56 = CLEAN / "p17_kernel_tiga_v4.npz", CLEAN / "p14_gempa_rangkaian.csv", CLEAN / "p56_indeks_v6.parquet"
for f in (F_NPZ, F_SEQ, F_P56, CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet"):
    log.info(f"input {f.name}  sha256 {sha(f)[:16]}")
Z = np.load(F_NPZ, allow_pickle=True)
UID, tq, mag = Z["uid"], Z["tq"].astype(float), Z["mag"].astype(float)
EN, WAVES = Z["enum_days"].astype(float), [int(w) for w in Z["waves"]]
NU, NQ, NR, NW = int(Z["nu"]), int(Z["nq"]), int(Z["nr"]), len(WAVES)
Cq = pd.read_csv(F_SEQ)
assert len(Cq) == NQ and np.allclose(Cq.mag.to_numpy(), mag) and Cq.depth.notna().all()
E = pd.DataFrame({"latitude": Z["qlat"], "longitude": Z["qlon"], "mag": mag, "depth": Cq.depth.to_numpy(float),
                  "regime": Cq.regime.to_numpy(int)})
T_MULAI = float((pd.Timestamp("2000-01-01") - pd.Timestamp("1990-01-01")).days)
S00 = np.flatnonzero((tq >= T_MULAI) & (tq < EN[-1]))
REG = {0: "kerak", 1: "antarmuka", 2: "intraslab"}
log.info(f"units {NU:,}; quakes in the kernel {NQ:,}, since 2000-01-01 and before the 2024 enumeration {len(S00):,}: "
         + str(E.regime.iloc[S00].map(REG).value_counts().to_dict()) + "; depth quantiles (km) by regime "
         + str({REG[r]: E.depth.iloc[S00][E.regime.iloc[S00] == r].quantile([.01, .5, .99]).round(0).tolist() for r in REG}))
ulat, ulon = np.radians(Z["ulat"]), np.radians(Z["ulon"])
with rasterio.open(INP / "usgs_vs30/vs30_usgs_global_idn_window.tif") as rr:
    vs30 = np.array([v[0] for v in rr.sample(zip(Z["ulon"], Z["ulat"]))], float)
vs30 = np.where(np.isfinite(vs30) & (vs30 > 0), vs30, 760.0)                    # p12 rule
SITE = site_term(vs30)
ground_cur, ground_h = make_ground(E, ulat, ulon, SITE, False), make_ground(E, ulat, ulon, SITE, True)
qlat_r, qlon_r, dep = np.radians(Z["qlat"]), np.radians(Z["qlon"]), E.depth.to_numpy()


def repi_km(ii: np.ndarray, jj: np.ndarray) -> np.ndarray:
    """Epicentral distance, the formula and the 0.1 km floor of p12's ground()."""
    h = (np.sin((qlat_r[jj] - ulat[ii]) / 2) ** 2
         + np.cos(ulat[ii]) * np.cos(qlat_r[jj]) * np.sin((qlon_r[jj] - ulon[ii]) / 2) ** 2)
    return np.maximum(2 * R_EARTH * np.arcsin(np.sqrt(np.clip(h, 0, 1))), 0.1)


KP = sparse.csr_matrix((Z["pga_data"], Z["pga_indices"], Z["pga_indptr"]), shape=(NU, NQ)).tocoo()
pga_chk, _ = ground_cur(KP.row.astype(np.int64), KP.col.astype(np.int64))
d_ = float(np.abs(pga_chk - KP.data).max())
cek("A1 p12 ground() re-executed here reproduces the stored PGA kernel on its pairs (max |diff|, g)", f"{d_:.2e}",
    d_ < 1e-10, f"pairs {KP.nnz:,}")
del pga_chk

# ── kernels for the quakes since 2000: usulan (recomputed), opsi 1, opsi 2 ───────────────────────────────────
seim = (pd.read_parquet(CLEAN / "p17_perlakuan_tiga_v4.parquet", columns=["uid", "wave", "krb_high", "seimbang"])
        .query("wave == 2011").set_index("uid").reindex(UID))
SEIM = seim.seimbang.to_numpy() == 1
cek("A2 balanced KRB 4 units flagged in p17 (no outcome file opened)", int(SEIM.sum()),
    SEIM.sum() == 17505 and (seim.krb_high[SEIM] == 1).all(), f"KRB 4 among all {int((seim.krb_high == 1).sum()):,}")
acc = {k: ([], [], []) for k in ("usulan", "opsi1", "opsi2")}
acc6 = {k: 0 for k in acc}
prom_q = np.zeros((2, NQ), bool)                         # quakes within 100 km of >= 1 unit (all, balanced)
for j0 in range(0, len(S00), 300):
    jq = S00[j0:j0 + 300]
    ii, jj = np.meshgrid(np.arange(NU), jq, indexing="ij")
    ii, jj = ii.ravel(), jj.ravel()
    rep = repi_km(ii, jj)
    near = (rep <= 100.0).reshape(NU, len(jq))
    prom_q[0, jq], prom_q[1, jq] = near.any(0), near[SEIM].any(0)
    for nm, fn in (("usulan", ground_cur), ("opsi1", ground_h)):
        pga, mmi = fn(ii, jj)
        k = mmi >= THR_V
        acc[nm][0].append(ii[k]), acc[nm][1].append(jj[k]), acc[nm][2].append(pga[k])
        acc6[nm] += int((mmi >= THR_VI).sum())
    ma = ipe(mag[jj], np.sqrt(rep ** 2 + dep[jj] ** 2))
    k = ma > THR_V
    acc["opsi2"][0].append(ii[k]), acc["opsi2"][1].append(jj[k]), acc["opsi2"][2].append(ma[k] - THR_V)
    acc6["opsi2"] += int((ma >= THR_VI).sum())
    if (j0 // 300) % 5 == 0:
        log.info(f"  kernels: quakes {j0 + len(jq):,}/{len(S00):,}")
KK = {nm: sparse.csr_matrix((np.concatenate(v), (np.concatenate(i), np.concatenate(j))), shape=(NU, NQ))
      for nm, (i, j, v) in acc.items()}
del acc
old = KP.tocsr()[:, S00]
new = KK["usulan"][:, S00]
cek("A3 recomputed usulan kernel = stored kernel for the quakes since 2000 (pairs; max |diff|)",
    f"{new.nnz:,} vs {old.nnz:,}; {abs(new - old).max():.2e}", new.nnz == old.nnz and abs(new - old).max() < 1e-10)
del old, new
age = (EN[None, :] - tq[:, None]) / 365.25
ok = (age > 0) & (tq[:, None] >= T_MULAI)
W = np.where(ok, 2.0 ** (-np.where(ok, age, 0.0) / HALF), 0.0)                   # quake x wave, as w_gmpe of p56
ST = {nm: np.asarray(K_ @ W) for nm, K_ in KK.items()}
P56 = pd.read_parquet(F_P56, columns=["uid", "wave", "shakemap_h6", "z_g_h6_V", "z_prom"])
piv = lambda c: P56.pivot(index="uid", columns="wave", values=c).reindex(index=UID, columns=WAVES).to_numpy()  # noqa: E731
ST["promotor"], ST["shakemap"] = piv("z_prom"), piv("shakemap_h6")
d_ = float(np.abs(ST["usulan"] - piv("z_g_h6_V")).max())
cek("A4 usulan stock rebuilt here = z_g_h6_V of p56_indeks_v6.parquet (max |diff|)", f"{d_:.2e}", d_ < 1e-10)
del P56
IDX = ["usulan", "opsi1", "opsi2", "promotor", "shakemap"]

# ── check 1: pairs with a ShakeMap value ─────────────────────────────────────────────────────────────────────
R = pd.read_parquet(CLEAN / "c11_mmi_gempa_ringkas_CAS26.parquet", columns=["event_id", "time_utc"])
R["t"] = ((pd.to_datetime(R.time_utc, utc=True, format="ISO8601").dt.tz_localize(None).to_numpy()
           - np.datetime64("1990-01-01")) / np.timedelta64(1, "D"))
R = R[R.t >= 0].reset_index(drop=True)                                           # p17's event list and order
r_j = Z["r_j"].astype(int)
assert len(R) == NR and np.allclose(R.t.to_numpy(), Z["r_t"].astype(float))
ID = pd.read_stata(CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid")
upos = pd.Series(np.arange(NU), index=UID).reindex(ID.uid.to_numpy())
upos = pd.Series(upos.to_numpy(), index=ID.unit_id.astype(str).to_numpy()).dropna().astype(int)
assert len(upos) == NU and upos.index.is_unique
A = pd.read_parquet(CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
n_all = len(A)
A = A[A.unit_id.astype(str).isin(upos.index) & A.event_id.isin(R.event_id)]
A["i"] = upos[A.unit_id.astype(str)].to_numpy()
A["j"] = pd.Series(r_j, index=R.event_id)[A.event_id].to_numpy()
n_krb = len(A)
n_unm = int((A.j < 0).sum())
A = A[A.j >= 0]
n_pre = int((tq[A.j.to_numpy()] < T_MULAI).sum())
A = A[tq[A.j.to_numpy()] >= T_MULAI].reset_index(drop=True)
assert A.mmi_mean.notna().all()
ev_since = (Z["r_t"] >= T_MULAI)
log.info(f"ShakeMap pairs: file {n_all:,}; on KRB 3-4 units {n_krb:,}; dropped: event not linked to a catalogue quake "
         f"{n_unm:,}, quake before 2000 {n_pre:,}; used {len(A):,} pairs of {A.event_id.nunique():,} events "
         f"({A.j.nunique():,} catalogue quakes). ShakeMap events since 2000: {int(ev_since.sum()):,}, linked "
         f"{int((ev_since & (r_j >= 0)).sum()):,}, not linked {int((ev_since & (r_j < 0)).sum()):,}")
cek("C1 event-catalogue link feasible (p17 rule): pairs used", f"{len(A):,}", len(A) > 100000)
ai, aj = A.i.to_numpy(), A.j.to_numpy()
PR = {"usulan": ground_cur(ai, aj)[1], "opsi1": ground_h(ai, aj)[1],
      "opsi2": ipe(mag[aj], np.sqrt(repi_km(ai, aj) ** 2 + dep[aj] ** 2))}
ob, rg, dp = A.mmi_mean.to_numpy(), E.regime.to_numpy()[aj], dep[aj]
log.info(f"ShakeMap MMI of the pairs: mean {ob.mean():.2f}, share >= 4 {np.mean(ob >= 4):.3f}, >= 5 {np.mean(ob >= 5):.3f}, "
         f">= 6 {np.mean(ob >= 6):.4f}; pairs on balanced KRB 4 units {int(SEIM[ai].sum()):,}")
GROUPS = [("semua", "semua", np.ones(len(A), bool))]
GROUPS += [("rezim", REG[r], rg == r) for r in REG]
GROUPS += [("kedalaman", lab, m_) for lab, m_ in (("<= 35 km", dp <= 35), ("35-70 km", (dp > 35) & (dp <= 70)),
                                                   ("> 70 km", dp > 70))]
rows = []
for sub, base in (("semua pasangan", np.ones(len(A), bool)), ("ShakeMap MMI >= 4", ob >= 4)):
    for dim, lab, m_ in GROUPS:
        m_ = m_ & base
        if m_.sum() < 30:
            continue
        for nm, p in PR.items():
            x, y = p[m_], ob[m_]
            r_ = dict(sampel=sub, dimensi=dim, kelompok=lab, model=nm, n_pasangan=int(m_.sum()),
                      n_gempa=int(len(np.unique(aj[m_]))), pearson=float(np.corrcoef(x, y)[0, 1]),
                      spearman=float(stats.spearmanr(x, y).statistic), bias=float((x - y).mean()),
                      mae=float(np.abs(x - y).mean()))
            for thr, t_ in ((THR_V, "V"), (THR_VI, "VI")):
                tp, fp, fn = ((x >= thr) & (y >= thr)).sum(), ((x >= thr) & (y < thr)).sum(), ((x < thr) & (y >= thr)).sum()
                r_.update({f"n_shakemap_{t_}": int(tp + fn), f"n_prediksi_{t_}": int(tp + fp),
                           f"presisi_{t_}": float(tp / (tp + fp)) if tp + fp else np.nan,
                           f"recall_{t_}": float(tp / (tp + fn)) if tp + fn else np.nan,
                           f"f1_{t_}": float(2 * tp / (2 * tp + fp + fn)) if 2 * tp + fp + fn else np.nan})
            rows.append(r_)
T1 = pd.DataFrame(rows)
T1.to_csv(TAB / "p60_pasangan.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 40):
    log.info("check 1, pairs against ShakeMap MMI:\n" + T1.round(3).to_string(index=False))

# ── check 2: stocks ──────────────────────────────────────────────────────────────────────────────────────────
cB = [WAVES.index(w) for w in B11]


def within(a: np.ndarray) -> np.ndarray:
    a = a - a.mean(1, keepdims=True)
    return (a - a.mean(0, keepdims=True)).ravel()


rows = []
for sub, m_ in (("B11 seimbang KRB 4 (17.505)", SEIM), ("semua KRB 3-4 (46.882)", np.ones(NU, bool))):
    X = {k: ST[k][m_][:, cB] for k in IDX}
    assert all(np.isfinite(v).all() for v in X.values())
    for a_ in ("usulan", "opsi1", "opsi2", "promotor"):
        for b_ in ("shakemap", "usulan", "promotor"):
            if a_ == b_ or (a_, b_) == ("promotor", "usulan"):
                continue
            rows.append(dict(sampel=sub, indeks=a_, terhadap=b_, n_satuan=int(m_.sum()), n_gelombang=len(cB),
                             pearson=float(np.corrcoef(X[a_].ravel(), X[b_].ravel())[0, 1]),
                             spearman=float(stats.spearmanr(X[a_].ravel(), X[b_].ravel()).statistic),
                             pearson_dalam_satuan=float(np.corrcoef(within(X[a_]), within(X[b_]))[0, 1])))
T2 = pd.DataFrame(rows)
T2.to_csv(TAB / "p60_stok_korelasi.csv", index=False)
log.info("check 2, stock correlations (B11 waves; within = unit and wave effects removed):\n"
         + T2.round(3).to_string(index=False))

# ── check 4: coverage ────────────────────────────────────────────────────────────────────────────────────────
KMM = sparse.csr_matrix((Z["mmi_data"].astype(float), Z["mmi_indices"], Z["mmi_indptr"]), shape=(NU, NR))
linked = np.zeros(NQ, bool)
linked[r_j[r_j >= 0]] = True                                   # catalogue quakes that have a ShakeMap
rows = []
for sub, m_ in (("B11 seimbang KRB 4 (17.505)", SEIM), ("semua KRB 3-4 (46.882)", np.ones(NU, bool))):
    for k in IDX:
        s = ST[k][m_]
        r_ = dict(sampel=sub, indeks=k, pangsa_positif_B11=float((s[:, cB] > 0).mean()),
                  pangsa_positif_7_gelombang=float((s > 0).mean()),
                  pangsa_satuan_pernah_positif=float((s > 0).any(1).mean()),
                  median_stok_positif_B11=float(np.median(s[:, cB][s[:, cB] > 0])))
        if k in KK:
            Ks = KK[k][m_]
            nq_ = Ks.getnnz(0) > 0
            tot = np.asarray(Ks @ W[:, cB]).sum()
            tot_l = np.asarray(Ks[:, linked] @ W[linked][:, cB]).sum()
            r_.update(n_gempa_menyumbang=int(nq_.sum()), n_pasangan=int(Ks.nnz),
                      n_gempa_menyumbang_tanpa_shakemap=int((nq_ & ~linked).sum()),
                      pangsa_stok_B11_dari_gempa_tanpa_shakemap=float(1 - tot_l / tot))
        elif k == "shakemap":
            Ks = KMM[m_][:, ev_since]
            r_.update(n_gempa_menyumbang=int((Ks.getnnz(0) > 0).sum()), n_pasangan=int(Ks.nnz))
        else:
            r_.update(n_gempa_menyumbang=int(prom_q[0 if m_.all() else 1].sum()))
        rows.append(r_)
T4 = pd.DataFrame(rows)
T4.to_csv(TAB / "p60_cakupan.csv", index=False)
log.info("check 4, coverage (quakes since 2000; promotor = quakes within 100 km of a unit; shakemap = events with "
         "unit MMI > 5):\n" + T4.round(4).to_string(index=False))
log.info("pairs with predicted MMI >= VI over all KRB 3-4 units, quakes since 2000: " + str(acc6))

# ── synthetic quakes for checks 3 and 5: one site on the equator, quake due east at the epicentral distance ──
VS_REF = float(np.median(vs30))
log.info(f"Vs30 of the units: median {VS_REF:.0f} m/s; Zhao site classes (share): "
         + str(pd.Series(np.select([vs30 > 1100, vs30 > 600, vs30 > 300, vs30 > 200], ["hard rock", "SC I", "SC II", "SC III"],
                                   "SC IV")).value_counts(normalize=True).round(3).to_dict()))


def synth(mg: np.ndarray, rep: np.ndarray, hd: np.ndarray, rgm: np.ndarray, vs: float) -> dict:
    """PGA (g) and MMI of usulan and opsi 1, MMI of opsi 2, for hypothetical quakes at a site with Vs30 = vs."""
    Es = pd.DataFrame({"latitude": 0.0, "longitude": np.degrees(rep / R_EARTH), "mag": mg, "depth": hd, "regime": rgm})
    z1, st, jj = np.zeros(1), site_term(np.array([vs])), np.arange(len(Es))
    ii = np.zeros(len(Es), np.int64)
    pc, mc = make_ground(Es, z1, z1, st, False)(ii, jj)
    ph, mh = make_ground(Es, z1, z1, st, True)(ii, jj)
    rep_ = np.maximum(rep, 0.1)
    return dict(pga_usulan=pc, mmi_usulan=mc, pga_opsi1=ph, mmi_opsi1=mh, mmi_opsi2=ipe(mg, np.sqrt(rep_ ** 2 + hd ** 2)))


# ── check 3: monotonicity ────────────────────────────────────────────────────────────────────────────────────
MG, RG_, DG = np.arange(5.0, 8.01, 0.5), np.arange(0.0, 200.1, 5.0), np.arange(0.0, 200.1, 5.0)
g_r, g_m, g_e, g_d = np.meshgrid(np.arange(3), MG, RG_, DG, indexing="ij")
S = synth(g_m.ravel(), g_e.ravel(), g_d.ravel(), g_r.ravel(), VS_REF)
shp = g_m.shape
DQ = {r: E.depth.iloc[S00][E.regime.iloc[S00] == r].quantile([.01, .99]).to_numpy() for r in REG}
rows = []
for nm, val, mmi_ in (("usulan", S["pga_usulan"], S["mmi_usulan"]), ("opsi1", S["pga_opsi1"], S["mmi_opsi1"]),
                      ("opsi2", S["mmi_opsi2"], S["mmi_opsi2"])):
    v, mi = val.reshape(shp), mmi_.reshape(shp)
    for r in ((0, 1, 2) if nm != "opsi2" else (0,)):
        for arah, ax in (("kedalaman naik (episentral tetap)", 2), ("episentral naik (kedalaman tetap)", 1)):
            a, b = np.moveaxis(v[r], ax, -1), np.moveaxis(mi[r], ax, -1)
            up = a[..., 1:] > a[..., :-1] * (1 + 1e-12) + 1e-15
            rel = np.maximum(b[..., 1:], b[..., :-1]) >= THR_V                    # a point that can enter the index
            dgrid = np.moveaxis(np.broadcast_to(DG, v[r].shape), ax, -1)
            inq = (dgrid[..., :-1] >= DQ[r][0]) & (dgrid[..., 1:] <= DQ[r][1])    # depths seen in the catalogue
            gain = np.where(up, a[..., 1:] / a[..., :-1] - 1 if nm != "opsi2" else a[..., 1:] - a[..., :-1], 0.0)
            rows.append(dict(indeks=nm, rezim=REG[r] if nm != "opsi2" else "semua (tanpa rezim)", arah=arah,
                             n_langkah=int(up.size), pangsa_naik=float(up.mean()),
                             n_langkah_mmi_V=int(rel.sum()), pangsa_naik_mmi_V=float(up[rel].mean()) if rel.any() else np.nan,
                             kedalaman_p1=float(DQ[r][0]) if nm != "opsi2" else np.nan,
                             kedalaman_p99=float(DQ[r][1]) if nm != "opsi2" else np.nan,
                             n_langkah_mmi_V_kedalaman_katalog=int((rel & inq).sum()) if nm != "opsi2" else np.nan,
                             pangsa_naik_mmi_V_kedalaman_katalog=(float(up[rel & inq].mean()) if (rel & inq).any() else np.nan)
                             if nm != "opsi2" else np.nan,
                             kenaikan_maks=float(gain.max()),
                             satuan_kenaikan="PGA relatif per 5 km" if nm != "opsi2" else "MMI per 5 km"))
T3 = pd.DataFrame(rows)
T3.to_csv(TAB / "p60_monoton.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 40):
    log.info(f"check 3, monotonicity (M {MG.tolist()}; epicentral and depth 0-200 km in 5 km steps; Vs30 {VS_REF:.0f}; "
             "'naik' = value at the next grid step is higher; mmi_V = at least one end of the step has MMI >= V; "
             "kedalaman katalog = step inside the 1st-99th percentile depth of that regime's quakes since 2000):\n"
             + T3.round(4).to_string(index=False))
# where opsi 1 still rises with depth: smallest epicentral distance by regime and magnitude
v1 = S["pga_opsi1"].reshape(shp)
up1 = v1[..., 1:] > v1[..., :-1] * (1 + 1e-12)
for r in REG:
    first = {float(MG[k]): (float(RG_[up1[r, k].any(1)].min()) if up1[r, k].any() else None) for k in range(len(MG))}
    dmax = float(DG[1:][up1[r].any((0, 1))].max()) if up1[r].any() else None
    log.info(f"opsi 1, {REG[r]}: smallest epicentral distance (km) with a rise in depth, by magnitude {first}; "
             f"deepest step end with a rise {dmax} km")

# detail of the depth direction: where the rise sits (shallow depths, by epicentral band) and its net size
rows = []
vv = {"usulan": (S["pga_usulan"].reshape(shp), S["mmi_usulan"].reshape(shp)),
      "opsi1": (S["pga_opsi1"].reshape(shp), S["mmi_opsi1"].reshape(shp))}
kd = {d__: int(np.flatnonzero(DG == d__)[0]) for d__ in (10.0, 30.0, 50.0)}
for nm, (v, mi) in vv.items():
    for r in REG:
        up = v[r][..., 1:] > v[r][..., :-1] * (1 + 1e-12)
        rel = np.maximum(mi[r][..., 1:], mi[r][..., :-1]) >= THR_V
        for dlab, dm in (("langkah kedalaman 0-50 km", DG[1:] <= 50.0), ("langkah kedalaman 50-125 km", (DG[1:] > 50.0) & (DG[1:] <= 125.0)),
                         ("langkah kedalaman 125-200 km", DG[1:] > 125.0)):
            for elab, em in (("episentral 0-50 km", RG_ <= 50.0), ("episentral 55-100 km", (RG_ > 50.0) & (RG_ <= 100.0)),
                             ("episentral 105-200 km", RG_ > 100.0)):
                u_, r_ = up[:, em][:, :, dm], rel[:, em][:, :, dm]
                rows.append(dict(indeks=nm, rezim=REG[r], kedalaman=dlab, episentral=elab, n_langkah=int(u_.size),
                                 pangsa_naik=float(u_.mean()), n_langkah_mmi_V=int(r_.sum()),
                                 pangsa_naik_mmi_V=float(u_[r_].mean()) if r_.any() else np.nan))
        for mg_ in (6.0, 6.5, 7.5):
            km = int(np.flatnonzero(np.isclose(MG, mg_))[0])
            for e_ in (0.0, 20.0, 50.0, 100.0, 150.0):
                ke = int(np.flatnonzero(RG_ == e_)[0])
                rows.append(dict(indeks=nm, rezim=REG[r], kedalaman="rasio PGA kedalaman 30 km / 10 km dan 50 km / 10 km",
                                 episentral=f"M{mg_:.1f}, episentral {e_:.0f} km",
                                 rasio_30_10=float(v[r, km, ke, kd[30.0]] / v[r, km, ke, kd[10.0]]),
                                 rasio_50_10=float(v[r, km, ke, kd[50.0]] / v[r, km, ke, kd[10.0]]),
                                 mmi_pada_10km=float(mi[r, km, ke, kd[10.0]])))
T3b = pd.DataFrame(rows)
T3b.to_csv(TAB / "p60_monoton_rinci.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 40, "display.max_rows", 400):
    log.info("check 3, detail of the depth direction (usulan and opsi 1):\n" + T3b.round(3).to_string(index=False))

# ── check 5: worked examples ─────────────────────────────────────────────────────────────────────────────────
ex = [("M6,0 dangkal (10 km), jarak episentral berubah", 6.0, e_, 10.0) for e_ in (5, 10, 25, 50, 100)]
ex += [("M6,5 pada 20 km episentral, kedalaman berubah", 6.5, 20.0, d__) for d__ in (10, 30, 60, 100)]
ex += [("cek latar D94: M6,5 pada 20 km episentral", 6.5, 20.0, d__) for d__ in (5.0, 30.0)]
rows = []
for vs in sorted({VS_REF, 760.0}):
    for r in REG:
        S5 = synth(np.array([e[1] for e in ex]), np.array([float(e[2]) for e in ex]), np.array([e[3] for e in ex]),
                   np.full(len(ex), r), vs)
        for k, e in enumerate(ex):
            rows.append(dict(contoh=e[0], vs30=vs, rezim=REG[r], M=e[1], episentral_km=e[2], kedalaman_km=e[3],
                             hiposentral_km=float(np.hypot(e[2], e[3])), **{c: float(S5[c][k]) for c in S5}))
T5 = pd.DataFrame(rows)
T5.to_csv(TAB / "p60_contoh.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 40):
    log.info("check 5, worked examples:\n" + T5.round(3).to_string(index=False))
bk = T5[T5.contoh.str.startswith("cek latar") & (T5.rezim == "kerak")]
log.info("background example of D94 (crustal, M6.5, 20 km; 0.164 g at 5 km and 0.203 g at 30 km in the task note):\n"
         + bk[["vs30", "kedalaman_km", "pga_usulan", "pga_opsi1"]].round(3).to_string(index=False))

pd.DataFrame(CEK).to_csv(TAB / "p60_cek.csv", index=False)
for f in sorted(TAB.glob("p60_*.csv")):
    log.info(f"written {f.name}  sha256 {sha(f)}")
log.info("# done; no outcome file or outcome column was read")
