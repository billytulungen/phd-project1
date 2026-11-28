"""
p69_jadwal_v2.py  (v2_fable; deviation D100, logged in log_deviasi_v3.md BEFORE this code; EXPLORATORY like D93, D96,
D97; requested by Billy on 23 Nov 2026)
----------------
Recomputes, with Billy's enumeration schedule (4. cleandata/jadwal_pencacahan_v2.csv), every number the promotor
report reads from p59, p62, p63 and p65. Against the project schedule the enumeration START changes for 2018
(2018-05-01 -> 2018-05-02) and 2021 (2021-06-01 -> 2021-06-02); 2005 becomes 2005-05-01 (not in the 2011-2024
analysis). No stock uses an enumeration END date, so the v2 end dates only sit in the schedule file.
The unit x quake kernels do not depend on enumeration dates: they are taken from p56 / p62 (code executed, not
copied) and only the wave boundaries and quake ages change. Nothing else differs from D93 / D95 / D96 / D97:
  sample   17,505 balanced B11 KRB 4 units, waves 2011-2024, no PODES controls;
  stocks   ShakeMap (2^(-a/6) max(0, MMI - 5)), promotor with depth (p54), promotor without depth (epicentral, 10 km
           floor, p65), PGA (p56 main cell), Allen V and Allen VI (p62); quakes since 2000-01-01;
  mu       2,000 counterfactual catalogues, seed 20261210 (ShakeMap unmatched events: generator [seed, 58]);
  tables   p62-style descriptives and sequence shares of the Allen index, its correlations, D87 MDE; p65-style
           descriptives and correlations of the promotor variants; the 12-cell TWFE comparison (beta, % of mean,
           district-clustered SE and interval, RI p and 95% RI set from 5,000 catalogues, seed 20261212; placebo; MDE).
  NOT paired with the outcome: z_max / z_ulang and any F / S split.
Outputs carry the columns of the files they replace, so the report generator can switch inputs:
  p69_deskripsi = p62_deskripsi, p69_rangkaian = p62_rangkaian, p69_g2 = p62_g2, p69_korelasi_allen = p62_korelasi,
  p69_gempa_m6 = p62_gempa_m6, p69_deskripsi_promotor = p65_deskripsi, p69_korelasi_promotor = p65_korelasi,
  p69_banding_enam = p65_banding_enam.
Comparison old against v2 for every number (p69_banding_lama_v2.csv), with a flag for numbers that change at display
precision (shares and correlations 3 decimals, percentages 1, p values 3, counts exact, everything else 2), and the
list of catalogue quakes that change side of a wave boundary (p69_gempa_pindah.csv).
Binding check: P69_JADWAL=lama runs this same code with the OLD schedule and must reproduce p62 / p63 / p65.
Input : as p62, p65; 4. cleandata/{jadwal_pencacahan_v2.csv, p04_ide3_krb_B11.dta};
        5. output/tables/{p62_*, p65_*}.csv (comparison)
Output: 5. output/tables/p69_*.csv (aggregates only); 5. output/figures/p69_peta_allen.{pdf,png};
        3. temp/p69_twfe.dta (temporary input of p69_reghdfe.do, deleted by the caller); 2. log/p69_jadwal_v2.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p69_jadwal_v2.py"
        validation: P69_JADWAL=lama P69_OUT=dir;  smoke: P69_SMOKE=1 P69_OUT=dir
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
LAMA = os.environ.get("P69_JADWAL", "v2") == "lama"
SMOKE_ = os.environ.get("P69_SMOKE", "0") == "1"
os.environ["P62_SMOKE"] = "1" if (SMOKE_ or LAMA) else "0"      # p62 head: smoke flag also redirects its output folder
if SMOKE_ or LAMA:
    os.environ["P62_OUT"] = os.environ["P69_OUT"]
src = (HERE / "p62_indeks_allen.py").read_text()
head = src[src.index("import hashlib\n"):src.index("# ── toy check: one unit, two sequences")]
a_ = '"p62_indeks_allen" + ("_smoke" if SMOKE else "")'
assert head.count(a_) == 1
head = head.replace(a_, '"p69_jadwal_v2" + ("_ceklama" if os.environ.get("P69_JADWAL", "v2") == "lama" else "") '
                        '+ ("_smoke" if os.environ.get("P69_SMOKE", "0") == "1" else "")')
g: dict = {"__name__": "p62_head", "__file__": str(HERE / "p62_indeks_allen.py")}
exec(compile(head, "p62_head", "exec"), g)
ns = g["ns"]                                                   # namespace of the p56 code (owns w_prom and its EN)
log, K, cek, CEK, Kern = g["log"], g["K"], g["cek"], g["CEK"], g["Kern"]
UID, tq, zones, WAVES, NW, NU, NQ, NR = (g[k] for k in ("UID", "tq", "zones", "WAVES", "NW", "NU", "NQ", "NR"))
heads, draw, w_gmpe, Z, T_MULAI, mag, depth = (g[k] for k in ("heads", "draw", "w_gmpe", "Z", "T_MULAI", "mag", "depth"))
SEED_MU, SEED_RI, OUT_TAB, HALF, B11, cB = (g[k] for k in ("SEED_MU", "SEED_RI", "OUT_TAB", "HALF", "B11", "cB"))
SIDX, NS_, SEQ_LABEL, sq_codes, au, aq, av = (g[k] for k in ("SIDX", "NS_", "SEQ_LABEL", "sq_codes", "au", "aq", "av"))
ulat_r, ulon_r, qlat_r, qlon_r = (g[k] for k in ("ulat_r", "ulon_r", "qlat_r", "qlon_r"))
NMU, NRI = (20, 30) if SMOKE_ else (2000, 5000)
OUT_FIG = OUT_TAB if (SMOKE_ or LAMA) else K.FIG
EN_OLD = g["EN"].copy()
log.info(f"p69: p62 / p56 code executed up to the kernel blocks; mode {'OLD schedule (validation)' if LAMA else 'schedule v2'}; "
         f"draws {NMU} / {NRI}")

# ── schedule ─────────────────────────────────────────────────────────────────────────────────────────────────
J = pd.read_csv(K.CLEAN / "jadwal_pencacahan_v2.csv", parse_dates=["enum_start"]).set_index("wave")
J0 = pd.read_csv(K.CLEAN_OLD / "jadwal_pencacahan.csv", parse_dates=["enum_start"]).set_index("wave")
t0 = pd.Timestamp("1990-01-01")
EN_V2 = np.array([(J.loc[w, "enum_start"] - t0).days for w in WAVES], float)
assert np.array_equal(np.array([(J0.loc[w, "enum_start"] - t0).days for w in WAVES], float), EN_OLD), "old schedule != kernel"
log.info("enumeration starts, old -> v2 (shift in days): " + ", ".join(
    f"{w}: {J0.loc[w, 'enum_start']:%Y-%m-%d} -> {J.loc[w, 'enum_start']:%Y-%m-%d} ({int(EN_V2[c] - EN_OLD[c]):+d})"
    for c, w in enumerate(WAVES)))
cek("H0 schedule v2 differs from the project schedule only as stated in D100 (shift in days by wave)",
    str(dict(zip(WAVES, (EN_V2 - EN_OLD).astype(int)))), list((EN_V2 - EN_OLD).astype(int)) == [30, 0, 0, 0, 1, 1, 0])
EN = EN_OLD.copy() if LAMA else EN_V2
ns["EN"] = EN                                                  # w_prom of p56 reads EN from its own namespace
w_prom = ns["w_prom"]
wg = lambda t: w_gmpe(t, HALF, EN)                             # noqa: E731  (w_gmpe takes the dates as an argument)
moved = []
for c, w in enumerate(WAVES):
    lo, hi = min(EN_OLD[c], EN_V2[c]), max(EN_OLD[c], EN_V2[c])
    for j in np.flatnonzero((tq >= lo) & (tq < hi)):
        moved.append(dict(gelombang=w, tanggal_gempa=str(t0 + pd.Timedelta(days=float(tq[j])))[:16], magnitudo=float(mag[j]),
                          kedalaman_km=float(depth[j]), zona=str(zones[j]), rangkaian=SEQ_LABEL[SIDX[j]],
                          lama="sesudah awal pencacahan (tidak masuk stok gelombang ini)" if EN_V2[c] > EN_OLD[c] else "sebelum",
                          v2="sebelum awal pencacahan (masuk stok gelombang ini)" if EN_V2[c] > EN_OLD[c] else "sesudah",
                          dipakai_di_analisis_2011_2024=int(w in B11)))
MOV = pd.DataFrame(moved)
log.info(f"catalogue quakes that change side of a wave boundary: {len(MOV)} ({int(MOV.dipakai_di_analisis_2011_2024.sum()) if len(MOV) else 0} "
         "at a 2011-2024 boundary)\n" + (MOV.to_string(index=False) if len(MOV) else "(none)"))
MOV.to_csv(OUT_TAB / "p69_gempa_pindah.csv", index=False)

# ── sample (p59 / p63 / p65) ─────────────────────────────────────────────────────────────────────────────────
S = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "wave", "prov", "kabn", "y"])
Yw = S.pivot(index="uid", columns="wave", values="y")
Yw = Yw[Yw.notna().all(axis=1)]
U1 = S.drop_duplicates("uid").set_index("uid").reindex(Yw.index)
uid, kab = Yw.index.to_numpy(), U1.kabn.to_numpy()
assert [int(c) for c in Yw.columns] == B11
N, nw = len(uid), len(cB)
ROWS = pd.Index(UID).get_indexer(uid)
assert (ROWS >= 0).all() and N == 17505
prov_i = np.unique(U1.prov.to_numpy(), return_inverse=True)[1]
prov_n = np.bincount(prov_i).astype(float)

# ── kernels on the sample rows (date-free) ───────────────────────────────────────────────────────────────────
ii_, jj_, dd_ = [], [], []
for i0 in range(0, N, 2000):
    r_ = ROWS[i0:i0 + 2000]
    h_ = (np.sin((qlat_r[None, :] - ulat_r[r_, None]) / 2) ** 2
          + np.cos(ulat_r[r_, None]) * np.cos(qlat_r[None, :]) * np.sin((qlon_r[None, :] - ulon_r[r_, None]) / 2) ** 2)
    d_ = 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(h_, 0, 1)))
    x_, y_ = np.nonzero(d_ <= 100.0)
    ii_.append(x_ + i0), jj_.append(y_), dd_.append(d_[x_, y_])
pi, pj, pd_ = np.concatenate(ii_), np.concatenate(jj_), np.concatenate(dd_)
del ii_, jj_, dd_, h_, d_
mk = lambda v: sparse.csr_matrix((v, (pi, pj)), shape=(N, NQ))   # noqa: E731
kcsr = lambda kern: sparse.csr_matrix((kern.v, (kern.u, kern.q)), shape=(NU, NQ))[ROWS]   # noqa: E731
m6 = av >= 1.0
KK = {"mmi": ns["KMM"][ROWS], "prom": kcsr(ns["KPROM"]), "epi10": mk(mag[pj] / np.maximum(pd_, 10.0) ** 2),
      "usulan": kcsr(ns["KV"][5.0]), "allen_V": sparse.csr_matrix((av, (au, aq)), shape=(NU, NQ))[ROWS],
      "allen_VI": sparse.csr_matrix((av[m6], (au[m6], aq[m6])), shape=(NU, NQ))[ROWS]}
K_NOFLOOR = mk(mag[pj] / np.maximum(pd_, 0.1) ** 2)
dk = abs(mk(mag[pj] / (pd_ ** 2 + depth[pj] ** 2)) - KK["prom"]).max()
cek("H1 pairs within 100 km rebuilt here reproduce the p56 promotor kernel (max |diff|)", f"{dk:.2e}", dk < 1e-12)
KD = {"V": Kern(au, aq, av, NU).sub(ROWS), "VI": Kern(au[m6], aq[m6], av[m6], NU).sub(ROWS)}
IDX = ["mmi", "prom", "epi10", "usulan", "allen_V", "allen_VI"]
LABEL = {"mmi": "MMI ShakeMap", "prom": "Promotor dengan kedalaman", "epi10": "Promotor tanpa kedalaman",
         "usulan": "PGA (usulan p59)", "allen_V": "Allen V", "allen_VI": "Allen VI"}
r_t, r_j, r_zone = Z["r_t"].astype(float), Z["r_j"].astype(int), Z["r_zone"].astype(str)
unm = np.flatnonzero(r_j < 0)
POOL = {z_: tq[heads][zones[heads] == z_] for z_ in np.unique(r_zone[unm])}


def ev_times(t: np.ndarray, rng2=None) -> np.ndarray:
    """ShakeMap event dates for catalogue dates t (p58): unmatched events observed or drawn within zone."""
    te = np.where(r_j >= 0, t[np.maximum(r_j, 0)], r_t)
    if rng2 is not None:
        for r in unm:
            pool = POOL[r_zone[r]]
            k = int(rng2.integers(0, len(pool) + 1))
            te[r] = pool[k] if k < len(pool) else r_t[r]
    return te


def w_fut(t: np.ndarray) -> np.ndarray:
    """Weight 1 for quakes after the wave-t enumeration start up to the next one (last wave: zero, not used)."""
    W = np.zeros((len(t), NW))
    for c in range(NW - 1):
        W[:, c] = ((t > EN[c]) & (t <= EN[c + 1]) & (t >= T_MULAI)).astype(float)
    return W


def expo(t: np.ndarray, rng2=None) -> dict:
    """Stock and future component (N x 5) of the six indices, and z_max of the two Allen cells, for one catalogue."""
    te = ev_times(t, rng2)
    Wg, Wp, Wf = wg(t)[:, cB], w_prom(t)[:, cB], w_fut(t)[:, cB]
    out = {k: (np.asarray(KK[k] @ (Wp if k in ("prom", "epi10") else Wg)), np.asarray(KK[k] @ Wf))
           for k in ("prom", "epi10", "usulan", "allen_V", "allen_VI")}
    out["mmi"] = (np.asarray(KK["mmi"] @ wg(te)[:, cB]), np.asarray(KK["mmi"] @ w_fut(te)[:, cB]))
    out["dec"] = {c: KD[c].waves(Wg) for c in KD}          # (z, z_max) from the same summation, as p62 (exact zeros in z - z_max)
    return out


OBS = expo(tq)
for c, k in (("V", "allen_V"), ("VI", "allen_VI")):
    assert np.abs(OBS["dec"][c][0] - OBS[k][0]).max() < 1e-10
rng, rng2 = np.random.default_rng(SEED_MU), np.random.default_rng([SEED_MU, 58])
MU = {k: [np.zeros((N, nw)), np.zeros((N, nw))] for k in IDX}
MUM = {c: np.zeros((N, nw)) for c in KD}
MUZ = {c: np.zeros((N, nw)) for c in KD}
for b in range(NMU):
    E_ = expo(draw(rng), rng2)
    for k in IDX:
        MU[k][0] += E_[k][0]
        MU[k][1] += E_[k][1]
    for c in KD:
        MUZ[c] += E_["dec"][c][0]
        MUM[c] += E_["dec"][c][1]
    if (b + 1) % 250 == 0:
        log.info(f"  mu: {b + 1}/{NMU}")
for k in IDX:
    MU[k][0] /= NMU
    MU[k][1] /= NMU
for c in KD:
    MUM[c] /= NMU
    MUZ[c] /= NMU


def within(A: np.ndarray) -> np.ndarray:
    A = A - A.mean(1, keepdims=True)
    return (A - A.mean(0, keepdims=True)).ravel()


def demean(A: np.ndarray, fe: str) -> np.ndarray:
    Ai = A - A.mean(-1, keepdims=True)
    if fe == "N":
        return (Ai - Ai.mean(0, keepdims=True)).ravel()
    out = np.empty_like(Ai)
    for j in range(Ai.shape[1]):
        out[:, j] = Ai[:, j] - (np.bincount(prov_i, Ai[:, j]) / prov_n)[prov_i]
    return out.ravel()


SPECS = {"1_FE": "N", "2_ProvGel": "P"}
# ── p62-style descriptives and sequence shares of the Allen index (exposure only) ────────────────────────────
DES, SEQ = [], []
Wobs = wg(tq)
for cell, k in (("V", "allen_V"), ("VI", "allen_VI")):
    z, zm = OBS["dec"][cell]
    zu, mM, mU = z - zm, MUM[cell], MUZ[cell] - MUM[cell]
    xm, xu = (zm - mM) / zm.std(ddof=1), (zu - mU) / zu.std(ddof=1)
    ks = KD[cell]
    live = (tq[ks.q] >= T_MULAI) & (tq[ks.q] < EN[cB[-1]])
    DES.append(dict(sel=cell, n_satuan=N, n_gelombang=nw, pangsa_z_pos=(z > 0).mean(),
                    pangsa_satuan_pernah_pos=(z > 0).any(1).mean(), pangsa_zulang_pos=(zu > 0).mean(),
                    pangsa_zulang_pos_bila_z_pos=(zu[z > 0] > 0).mean(), median_z_pos=np.median(z[z > 0]),
                    p90_z_pos=np.quantile(z[z > 0], 0.9), median_z_pos_sd=np.median(z[z > 0]) / z.std(ddof=1),
                    p90_z_pos_sd=np.quantile(z[z > 0], 0.9) / z.std(ddof=1), pangsa_indeks_zulang=zu.sum() / z.sum(),
                    kor_xmax_xulang=np.corrcoef(xm.ravel(), xu.ravel())[0, 1],
                    kor_xmax_xulang_dalam=np.corrcoef(within(xm), within(xu))[0, 1],
                    n_gempa_menyumbang=len(np.unique(ks.q[live])), n_rangkaian_menyumbang=len(np.unique(SIDX[ks.q[live]])),
                    n_pasangan=int(live.sum()), pangsa_satuan_z_naik=(np.diff(z, axis=1) > 0).any(1).mean(),
                    pangsa_satuan_zulang_naik=(np.diff(zu, axis=1) > 0).any(1).mean(),
                    sd_z=z.std(ddof=1), sd_zmax=zm.std(ddof=1), sd_zulang=zu.std(ddof=1),
                    rata_z_per_gelombang=str(dict(zip(B11, z.mean(0).round(3)))),
                    pangsa_z_pos_per_gelombang=str(dict(zip(B11, (z > 0).mean(0).round(3))))))
    for sp, fe in SPECS.items():
        for comp_nm, target in (("total", z), ("ulang", zu), ("max", zm)):
            R = demean(target, fe).reshape(N, nw)
            num, anyc = np.zeros(NS_), np.zeros(NS_, bool)
            for j, c in enumerate(cB):
                zs = ks.comp(Wobs[:, c])[2]
                ismax = zs >= zm[ks.gu, j] - 1e-15
                use = {"total": zs, "ulang": np.where(ismax, 0.0, zs), "max": np.where(ismax, zs, 0.0)}[comp_nm]
                num += np.bincount(ks.gs, use * R[ks.gu, j], minlength=NS_)
                anyc |= np.bincount(ks.gs, use > 0, minlength=NS_) > 0
            tot = float((R ** 2).sum())
            assert abs(num.sum() - tot) <= 1e-6 * tot
            sh = num / tot
            o = np.argsort(-sh)
            cum = np.cumsum(sh[o])
            SEQ.append(dict(sel=cell, spek=sp, komponen=comp_nm, n_rangkaian_menyumbang=int(anyc.sum()),
                            n_pangsa_di_atas_1pct=int((sh > 0.01).sum()), n_efektif_varians=1.0 / (sh ** 2).sum(),
                            n_untuk_50pct=int(np.searchsorted(cum, 0.5) + 1), n_untuk_90pct=int(np.searchsorted(cum, 0.9) + 1),
                            pangsa_terbesar=sh[o[0]], pangsa_rangkaian_sebelum_2011=sh[tq[sq_codes] < EN[cB[0]]].sum(),
                            lima_terbesar="; ".join(f"{SEQ_LABEL[s_]} {100 * sh[s_]:.1f}%" for s_ in o[:5])))
DESdf, SEQdf = pd.DataFrame(DES), pd.DataFrame(SEQ)


def kor_row(nm: str, xa, mua, zz, mu_) -> dict:
    return dict(terhadap=nm, pearson_mentah=np.corrcoef(xa.ravel(), zz.ravel())[0, 1],
                spearman_mentah=stats.spearmanr(xa.ravel(), zz.ravel()).statistic,
                pearson_terekentering=np.corrcoef((xa - mua).ravel(), (zz - mu_).ravel())[0, 1],
                pearson_dalam_satuan=np.corrcoef(within(xa), within(zz))[0, 1],
                pearson_terekentering_dalam_satuan=np.corrcoef(within(xa - mua), within(zz - mu_))[0, 1], n_satuan=N)


o_ = lambda k: (OBS[k][0], MU[k][0])                           # noqa: E731
KORA = pd.DataFrame([kor_row(nm, *o_("allen_V"), *o_(k)) for nm, k in (("pga_p56", "usulan"), ("promotor", "prom"),
                                                                       ("shakemap", "mmi"), ("allen_ambang_VI", "allen_VI"))])
KORP = pd.DataFrame([kor_row("promotor_dengan_kedalaman", *o_("epi10"), *o_("prom")),
                     kor_row("allen_V", *o_("epi10"), *o_("allen_V")),
                     kor_row("allen_V (promotor DENGAN kedalaman, pembanding)", *o_("prom"), *o_("allen_V")),
                     kor_row("shakemap", *o_("epi10"), *o_("mmi")),
                     kor_row("shakemap (promotor DENGAN kedalaman, pembanding)", *o_("prom"), *o_("mmi"))])
DP = []
for nm, zz in (("promotor_tanpa_kedalaman_lantai_10km", OBS["epi10"][0]), ("promotor_dengan_kedalaman", OBS["prom"][0]),
               ("episentral_tanpa_lantai (hanya deskripsi)", np.asarray(K_NOFLOOR @ w_prom(tq)[:, cB]))):
    p_ = zz[zz > 0]
    DP.append(dict(indeks=nm, n_satuan=N, n_gelombang=nw, pangsa_positif=(zz > 0).mean(), median_positif=np.median(p_),
                   p99_positif=np.quantile(p_, .99), maks=p_.max(), rasio_maks_median=p_.max() / np.median(p_),
                   rasio_p99_median=np.quantile(p_, .99) / np.median(p_), sd=zz.std(ddof=1),
                   maks_dalam_sd=p_.max() / zz.std(ddof=1),
                   pangsa_jumlah_dari_1pct_teratas=np.sort(p_)[-max(1, len(p_) // 100):].sum() / p_.sum()))
DPdf = pd.DataFrame(DP)
gs = OBS["allen_V"][0] / OBS["allen_V"][0].std(ddof=1)
M6 = []
for j, w in enumerate(B11):
    c = WAVES.index(w)
    new = (tq > EN[c - 1]) & (tq <= EN[c]) & (mag >= 6.0)
    M6.append(dict(gelombang=w, n_gempa_m6_sejak_pencacahan_sebelumnya=int(new.sum()), n_m7=int((new & (mag >= 7.0)).sum()),
                   m_maks=float(mag[new].max()), rata_stok_sd=float(gs[:, j].mean()), median_stok_sd=float(np.median(gs[:, j])),
                   p99_stok_sd=float(np.quantile(gs[:, j], .99)), pangsa_nol=float((gs[:, j] == 0).mean())))
M6df = pd.DataFrame(M6)
cek("H2 exposure-only tables finished before the outcome enters any statistic", "deskripsi, rangkaian, korelasi, gempa_m6", True)

# map (p62 / p38 style; written to the figures folder only, the report's own figure is not overwritten)
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402
lon_all, lat_all, qlat, qlon = Z["ulon"], Z["ulat"], Z["qlat"], Z["qlon"]
pos_vals = gs[gs > 0]
norm = LogNorm(vmin=float(np.quantile(pos_vals, 0.02)), vmax=float(np.quantile(pos_vals, 0.995)))
plt.rcParams.update({"font.size": 8})
fig, axs = plt.subplots(3, 2, figsize=(11.5, 7.6))
fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.12, hspace=0.18, wspace=0.08)
axs = axs.ravel()
for ax, w, j in zip(axs[:5], B11, range(5)):
    ax.scatter(lon_all, lat_all, s=0.15, color="#e3e7eb", rasterized=True, zorder=1)
    o = np.argsort(gs[:, j])
    v_, lo_, la_ = gs[o, j], lon_all[ROWS][o], lat_all[ROWS][o]
    ax.scatter(lo_[v_ == 0], la_[v_ == 0], s=0.4, color="#c9ced3", rasterized=True, zorder=2)
    sc = ax.scatter(lo_[v_ > 0], la_[v_ > 0], s=0.5, c=v_[v_ > 0], cmap=plt.get_cmap("YlGnBu"), norm=norm, rasterized=True, zorder=3)
    c = WAVES.index(w)
    new = (tq > EN[c - 1]) & (tq <= EN[c]) & (mag >= 6.0)
    ax.scatter(qlon[new], qlat[new], s=3 * (mag[new] - 5.0) ** 3, facecolors="none", edgecolors="#c0553a", linewidths=0.6, zorder=4)
    ax.set_title(f"PODES {w}  (gempa M$\\geq$6 baru: {int(new.sum())})", fontsize=8.5, loc="left")
    ax.set_xlim(94.5, 141.5)
    ax.set_ylim(-11.5, 6.5)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp_ in ax.spines.values():
        sp_.set_visible(False)
cb = fig.colorbar(sc, cax=fig.add_axes([0.06, 0.055, 0.42, 0.014]), orientation="horizontal")
cb.set_label("Indeks (satuan SD panel 2011–2024, skala log)\nabu-abu = nol: tidak ada guncangan prediksi di atas MMI V", fontsize=7.5)
ax = axs[5]
bins = np.logspace(np.log10(pos_vals.min()), np.log10(pos_vals.max()), 50)
for j, (w, col) in enumerate(zip(B11, plt.get_cmap("Blues")(np.linspace(0.35, 0.95, 5)))):
    ax.hist(gs[:, j][gs[:, j] > 0], bins=bins, histtype="step", color=col, lw=1.1,
            label=f"{w}: rerata {gs[:, j].mean():.2f}, nol {100 * (gs[:, j] == 0).mean():.1f}%".replace(".", ","))
ax.set_xscale("log")
ax.set_xlabel("Indeks (satuan SD, skala log)")
ax.set_ylabel("Jumlah satuan")
ax.set_title("Sebaran indeks per gelombang", fontsize=8.5, loc="left")
ax.legend(frameon=False, fontsize=7)
for sp_ in ("top", "right"):
    ax.spines[sp_].set_visible(False)
fig.suptitle("Paparan gempa per desa, indeks Allen: $\\sum 2^{-a/6}\\,\\max(0,\\mathrm{MMI}-5)$, MMI prediksi Allen et al. (2012), "
             "jarak hiposentral, gempa sejak 2000\n17.505 satuan KRB tinggi; lingkaran merah: gempa M$\\geq$6 sejak "
             "pencacahan sebelumnya", fontsize=9, color="#2f3e4e")
axs[5].set_position([0.58, 0.12, 0.38, 0.22])
fig.savefig(OUT_FIG / "p69_peta_allen.pdf", bbox_inches="tight", dpi=200)
fig.savefig(OUT_FIG / "p69_peta_allen.png", bbox_inches="tight", dpi=150)
plt.close(fig)

# ── TWFE comparison and D87 power (EXPLORATORY): the outcome enters from here ────────────────────────────────
Y = Yw.to_numpy(float)
ybar, ybar_p = Y.mean(), Y[:, :-1].mean()
GRID = np.round(np.arange(-8.0, 8.0 + 1e-9, 0.005), 3)
log.info(f"sample: {N:,} units, {len(np.unique(kab))} districts, {len(prov_n)} provinces, waves {B11}, mean y {ybar:.4f}")


def cl_se(A: np.ndarray, e: np.ndarray, g_: np.ndarray) -> tuple:
    XtX_inv = np.linalg.pinv(A.T @ A)
    S_ = np.zeros((A.shape[1], A.shape[1]))
    order = np.argsort(g_, kind="stable")
    for blk in np.split(order, np.flatnonzero(np.diff(g_[order])) + 1):
        v = A[blk].T @ e[blk]
        S_ += np.outer(v, v)
    G = len(np.unique(g_))
    return np.sqrt(np.diag(XtX_inv @ S_ @ XtX_inv * G / (G - 1))), G


def inv_ci(a: float, c: float, ab: np.ndarray, cb_: np.ndarray) -> tuple:
    Tobs = a - GRID * c
    Tb = ab[:, None] - GRID[None, :] * cb_[:, None]
    acc = GRID[(np.abs(Tb) >= np.abs(Tobs)[None, :] - 1e-15).mean(0) >= 0.05]
    return (acc.min(), acc.max()) if acc.size else (np.nan, np.nan)


CELLS, PLAC = {}, {}
for sp, fe in SPECS.items():
    for k in IDX:
        sd = OBS[k][0].std(ddof=1)
        CELLS[sp, k] = dict(fe=fe, sd=sd, yt=demean(Y, fe), mo=demean(MU[k][0] / sd, fe), zo=demean(OBS[k][0] / sd, fe))
        sdz, sdf = OBS[k][0][:, :-1].std(ddof=1), OBS[k][1][:, :-1].std(ddof=1)
        PLAC[sp, k] = dict(fe=fe, sdz=sdz, sdf=sdf, yt=demean(Y[:, :-1], fe),
                           mo=np.column_stack([demean(MU[k][0][:, :-1] / sdz, fe), demean(MU[k][1][:, :-1] / sdf, fe)]))
zV, zmV = OBS["dec"]["V"]
SDc = dict(max=zmV.std(ddof=1), ulang=(zV - zmV).std(ddof=1))
MOc = {sp: dict(max=demean(MUM["V"] / SDc["max"], fe), ulang=demean((MUZ["V"] - MUM["V"]) / SDc["ulang"], fe))
       for sp, fe in SPECS.items()}


def stat(S_: dict, G: np.ndarray) -> tuple:
    x = demean(G / S_["sd"], S_["fe"]) - S_["mo"]
    dd = x @ x
    return (x @ S_["yt"]) / dd, (x @ S_["zo"]) / dd


def plac(S_: dict, G: np.ndarray, F: np.ndarray) -> tuple:
    A = np.column_stack([demean(G[:, :-1] / S_["sdz"], S_["fe"]), demean(F[:, :-1] / S_["sdf"], S_["fe"])]) - S_["mo"]
    return np.linalg.lstsq(A, S_["yt"], rcond=None)[0], A


rng, rng2 = np.random.default_rng(SEED_RI), np.random.default_rng([SEED_RI, 58])
RS, RP = {key: [] for key in CELLS}, {key: [] for key in PLAC}
NULL2 = {sp: [] for sp in SPECS}
for b in range(NRI):
    E_ = expo(draw(rng), rng2)
    for key, S_ in CELLS.items():
        RS[key].append(stat(S_, E_[key[1]][0]))
    for key, S_ in PLAC.items():
        RP[key].append(plac(S_, *E_[key[1]])[0])
    zb, zmb = E_["dec"]["V"]
    for sp, fe in SPECS.items():                               # D87: y residual x COUNTERFACTUAL components only
        A2 = np.column_stack([demean(zmb / SDc["max"], fe) - MOc[sp]["max"], demean((zb - zmb) / SDc["ulang"], fe) - MOc[sp]["ulang"]])
        NULL2[sp].append(np.linalg.lstsq(A2, CELLS[sp, "allen_V"]["yt"], rcond=None)[0])
    if (b + 1) % 500 == 0:
        log.info(f"  RI: {b + 1}/{NRI} draws")
OUT, G2 = [], []
for sp in SPECS:
    for k in IDX:
        S_ = CELLS[sp, k]
        a, c = stat(S_, OBS[k][0])
        R = np.array(RS[sp, k])
        x = S_["zo"] - S_["mo"]
        se, Gn = cl_se(x[:, None], S_["yt"] - a * x, np.repeat(kab, nw))
        t_ = stats.t.ppf(0.975, Gn - 1)
        lo, hi = inv_ci(a, c, R[:, 0], R[:, 1])
        sd0 = R[:, 0].std(ddof=1)
        bb, _ = plac(PLAC[sp, k], *OBS[k])
        d = np.array(RP[sp, k])[:, 1]
        OUT.append(dict(indeks=LABEL[k], spek=sp, b=a, pct_rata=100 * a / ybar, se_kab=se[0], lo_kab=a - t_ * se[0],
                        hi_kab=a + t_ * se[0], p_ri=float((np.abs(R[:, 0]) >= abs(a) - 1e-15).mean()), lo_ri=lo, hi_ri=hi,
                        ri_tepi_grid=int(lo <= GRID.min() + 1e-9 or hi >= GRID.max() - 1e-9), sd_nol=sd0, mde_pp=2.8 * sd0,
                        mde_pct=100 * 2.8 * sd0 / ybar, n_satuan=N, n_gelombang=nw, n_kab=Gn, rata_y=ybar, sd_indeks=S_["sd"],
                        sumber="p69 (D100)", plasebo_b=bb[1],
                        plasebo_p_ri=float((np.abs(d - d.mean()) >= abs(bb[1] - d.mean()) - 1e-15).mean()), sumber_mde="p69 (D100)"))
    n2 = np.array(NULL2[sp])
    for koef, sd_ in (("beta_total", np.array(RS[sp, "allen_V"])[:, 0].std(ddof=1)), ("beta_max", n2[:, 0].std(ddof=1)),
                      ("beta_ulang", n2[:, 1].std(ddof=1))):
        G2.append(dict(spek=sp, koef=koef, sd_nol=sd_, mde_pp=2.8 * sd_, rata_y=ybar, mde_pct=100 * 2.8 * sd_ / ybar,
                       n_satuan=N, n_gelombang=nw, n_tarikan=NRI))
BDdf, G2df = pd.DataFrame(OUT), pd.DataFrame(G2)
with pd.option_context("display.width", 320, "display.max_columns", 40, "display.max_colwidth", 160):
    log.info("Allen descriptives:\n" + DESdf.round(4).T.to_string())
    log.info("sequence shares:\n" + SEQdf.round(3).to_string(index=False))
    log.info("D87 power of the Allen index:\n" + G2df.round(4).to_string(index=False))
    log.info("TWFE comparison, 12 cells (EXPLORATORY):\n" + BDdf.drop(columns=["sumber", "sumber_mde", "ri_tepi_grid", "n_satuan",
             "n_gelombang", "n_kab", "rata_y", "sd_indeks", "sd_nol"]).round(3).to_string(index=False))
NEW = {"p69_deskripsi": DESdf, "p69_rangkaian": SEQdf, "p69_g2": G2df, "p69_korelasi_allen": KORA, "p69_gempa_m6": M6df,
       "p69_deskripsi_promotor": DPdf, "p69_korelasi_promotor": KORP, "p69_banding_enam": BDdf}
for nm, df in NEW.items():
    df.to_csv(OUT_TAB / f"{nm}.csv", index=False)

# ── comparison with the files of the old schedule ────────────────────────────────────────────────────────────
OLD = {"p69_deskripsi": ("p62_deskripsi", ["sel"]), "p69_rangkaian": ("p62_rangkaian", ["sel", "spek", "komponen"]),
       "p69_g2": ("p62_g2", ["spek", "koef"]), "p69_korelasi_allen": ("p62_korelasi", ["terhadap"]),
       "p69_gempa_m6": ("p62_gempa_m6", ["gelombang"]), "p69_deskripsi_promotor": ("p65_deskripsi", ["indeks"]),
       "p69_korelasi_promotor": ("p65_korelasi", ["terhadap"]), "p69_banding_enam": ("p65_banding_enam", ["indeks", "spek"])}


def prec(col: str) -> int:
    if col.startswith(("pangsa", "kor_", "pearson", "spearman")):
        return 3
    if col in ("p_ri", "plasebo_p_ri"):
        return 3
    if "pct" in col:
        return 1
    return 2


CMP = []
for nm, (old_nm, keys) in OLD.items():
    A = pd.read_csv(K.TAB / f"{old_nm}.csv")
    B = pd.read_csv(OUT_TAB / f"{nm}.csv")                     # re-read so both sides went through the same csv round trip
    assert list(A.columns) == list(B.columns), (nm, set(A.columns) ^ set(B.columns))
    M = A.merge(B, on=keys, suffixes=("_lama", "_v2"), validate="1:1")
    assert len(M) == len(A) == len(B), nm
    for col in A.columns:
        if col in keys or col in ("sumber", "sumber_mde"):
            continue
        for _, r in M.iterrows():
            lama, v2 = r[f"{col}_lama"], r[f"{col}_v2"]
            key = " | ".join(str(r[k_]) for k_ in keys)
            if isinstance(lama, str) or isinstance(v2, str):
                CMP.append(dict(berkas=nm, pembanding=old_nm, baris=key, kolom=col, lama=lama, v2=v2, selisih=np.nan,
                                berubah_pada_presisi_tampil=int(lama != v2)))
            else:
                p_ = prec(col)
                CMP.append(dict(berkas=nm, pembanding=old_nm, baris=key, kolom=col, lama=lama, v2=v2, selisih=v2 - lama,
                                berubah_pada_presisi_tampil=int(round(float(lama), p_) != round(float(v2), p_))))
CMPdf = pd.DataFrame(CMP)
CMPdf.to_csv(OUT_TAB / "p69_banding_lama_v2.csv", index=False)
numc = CMPdf[CMPdf.selisih.notna()]
summ = numc.assign(a=numc.selisih.abs()).groupby(["berkas", "kolom"]).a.max().reset_index().rename(columns={"a": "maks_abs_selisih"})
with pd.option_context("display.width", 250, "display.max_rows", 400, "display.max_colwidth", 150):
    log.info(f"old schedule against {'OLD (validation)' if LAMA else 'v2'}: max |diff| by file and column:\n"
             + summ.to_string(index=False, float_format=lambda v: f"{v:.3g}"))
    ch = CMPdf[CMPdf.berubah_pada_presisi_tampil == 1]
    log.info(f"numbers that change at display precision: {len(ch)} of {len(CMPdf)}\n" + (ch.to_string(index=False) if len(ch) else "(none)"))
if LAMA and not SMOKE_:
    worst = float(numc.selisih.abs().max())
    cek("H3 VALIDATION: this code with the OLD schedule reproduces p62 / p65 tables (max |diff| over all numbers; strings equal)",
        f"{worst:.2e}", worst < 1e-8 and int(CMPdf[CMPdf.selisih.isna()].berubah_pada_presisi_tampil.sum()) == 0)

if not (SMOKE_ or LAMA):                        # temporary file for reghdfe: internal numeric unit id only
    fr = []
    for j, w in enumerate(B11):
        df = pd.DataFrame({"uid": uid, "wave": w, "prov": prov_i, "kab": kab, "y": Y[:, j]})
        for k in IDX:
            df[f"z_{k}"], df[f"mu_{k}"] = OBS[k][0][:, j], MU[k][0][:, j]
        fr.append(df)
    tmp = K.V2 / "3. temp" / "p69_twfe.dta"
    pd.concat(fr, ignore_index=True).to_stata(tmp, write_index=False, version=118)
    log.info(f"temporary file for reghdfe written: {tmp.name} ({N * nw:,} rows)")
pd.DataFrame(CEK).to_csv(OUT_TAB / "p69_cek.csv", index=False)
for f in sorted(OUT_TAB.glob("p69_*.csv")):
    log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info("# done; z_max / z_ulang and F / S were not paired with the outcome")
