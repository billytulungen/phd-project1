"""
p74_indeks_lebar.py  (v2_fable; deviations D105 and D105a, logged BEFORE this code; NO conflict data, no regression)
-------------------
Step 2 of plans/2026-11-23_perbaikan_katalog_indeks.md: G, N, L and the sequence-frequency measure rebuilt on the
WIDE catalogue (00. input/usgs_comcat_m45_lebar) with the shaking measure chosen by the D104 rule (read from
p73_pemilihan.csv), for the 17,505 balanced KRB 4 units, schedule v2, waves 2011-2024.
   G_it = sum_q 2^(-a/6) max(0, MMI_hat - 5), quakes since 2000 before E_t        (stock)
   L_it = 2^(-gap/6) G_{i,t-1}                                                     (old stock, decayed)
   N_it = sum over E_{t-1} <= tau < E_t of 2^(-(E_t - tau)/6) max(0, MMI_hat - 5)  (new shaking)      G = N + L
   K_it = sum_s 2^(-a_is/6) over Gardner-Knopoff sequences s with at least one quake of predicted MMI > 5 at unit i
          (since 2000, before E_t); a_is = age of the FIRST such quake of the sequence; each sequence counted once.
   mu of every measure (and of N x L, needed later for the centred interaction): 2,000 draws, scheme S3
   (sequence start dates permuted within Slab2 zone), seed 20261210.
Zone and regime (p12), Gardner-Knopoff sequences (p14), Allen formula (p62/p04c), Kern, weights and draw (p56) are
executed from their sources through p73_umum.py, on the wide catalogue. The same chain on the OLD catalogue gives the
check against p62 and the comparison "old G" under schedule v2.
Sensitivity inputs: C (ShakeMap unit value from c11 where the quake has a map, by event id; Allen otherwise; units
outside a map get zero for that quake) and D (expected exceedance, pairs with value >= 0.05 only).
Province (for the province x wave effects of the identifying-variation shares): column `prov` ONLY of
p04_ide3_krb_B11.dta; the outcome column is not read.
Output: 4. cleandata/p74_indeks_lebar.parquet (internal: unit id, wave, measures and mu);
        5. output/tables/p74_{deskripsi,rangkaian,identifikasi,gempa_baru,korelasi,cek}.csv (aggregates only);
        2. log/p74_indeks_lebar.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p74_indeks_lebar.py"   (smoke: P74_SMOKE=1 P74_OUT=dir)
"""
import os
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p73_umum as U  # noqa: E402

K = U.K
SMOKE = os.environ.get("P74_SMOKE", "0") == "1"
log = K.get_log("p74_indeks_lebar" + ("_smoke" if SMOKE else ""))
NMU, SEED_MU = (20 if SMOKE else 2000), 20261210
OUT_TAB = Path(os.environ["P74_OUT"]) if SMOKE else K.TAB
OUT_CLEAN = Path(os.environ["P74_OUT"]) if SMOKE else K.CLEAN
EN, cB, cP, DEC, HALF, NW5, B11, T0 = U.EN, U.cB, U.cP, U.DEC, U.HALF, U.NW5, U.B11, U.T0
CEK = []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    assert lolos, nama


def save(name: str, df: pd.DataFrame) -> None:
    df.to_csv(OUT_TAB / f"p74_{name}.csv", index=False)
    with pd.option_context("display.width", 330, "display.max_columns", 50, "display.max_colwidth", 150, "display.max_rows", 400):
        log.info(f"table p74_{name}.csv:\n" + df.round(4).to_string(index=False))


PL = pd.read_csv(K.TAB / "p73_pemilihan.csv").iloc[0]
SEL = str(PL.kandidat_terpilih)
assert SEL in ("A", "B")
log.info(f"shaking measure chosen by the D104 rule (p73_pemilihan.csv, sha256 {K.sha256(K.TAB / 'p73_pemilihan.csv')}): {SEL}. {PL.alasan}")
KW = dict(mcap=7.9, rmax=300.0) if SEL == "B" else {}
S = U.satuan()
N = len(S["uid"])
ipe = U.allen_ipe()
EO = U.kernel_katalog(U.katalog(K.INPUT / "usgs_comcat_m45"))
EL = U.kernel_katalog(U.katalog(K.INPUT / "usgs_comcat_m45_lebar"))
MO, ML = U.mesin(EO), U.mesin(EL)
NQ, tq, w_gmpe, w_new, draw = len(EL), ML["tq"], ML["w_gmpe"], ML["w_new"], ML["draw"]
i00 = tq >= U.T_MULAI
log.info(f"index catalogue (M >= 5, 1990 to {T0 + pd.Timedelta(days=float(EN[-1])):%Y-%m-%d}): wide {NQ:,} quakes ({int(i00.sum()):,} since 2000), "
         f"{len(ML['sq_codes']):,} sequences, zones {dict(zip(*np.unique(ML['zones'], return_counts=True)))}; old {len(EO):,} quakes, "
         f"{len(MO['sq_codes']):,} sequences; schedule v2 enumeration starts {[str((T0 + pd.Timedelta(days=float(e))).date()) for e in EN]}")

# ── checks on the OLD catalogue ──────────────────────────────────────────────────────────────────────────────
C14 = pd.read_csv(K.CLEAN / "p14_gempa_rangkaian.csv")
cek("L0 chain on the old catalogue = p14_gempa_rangkaian.csv (ids, sequences, zones, regimes)", f"{len(EO):,} quakes",
    (C14.id.to_numpy() == EO.id.to_numpy()).all() and (C14.seq.to_numpy() == EO.seq.to_numpy()).all()
    and (C14.zone.to_numpy() == EO.zone.to_numpy()).all() and (C14.regime.to_numpy() == EO.regime.to_numpy()).all())
KOA = U.kernel_allen(S["lat_r"], S["lon_r"], EO, ipe)
P62 = (pd.read_parquet(K.CLEAN / "p62_indeks_allen.parquet", columns=["uid", "wave", "z_V"]).query("wave == 2011").set_index("uid").z_V
       .reindex(S["uid"]).to_numpy())
g11 = np.asarray(KOA @ MO["w_gmpe"](MO["tq"], HALF)[:, [cB[0]]]).ravel()
cek("L1 old catalogue, candidate A: G 2011 = z_V 2011 of p62_indeks_allen.parquet (max |diff|)", f"{np.abs(g11 - P62).max():.2e}",
    np.abs(g11 - P62).max() < 1e-10)
KO = KOA if SEL == "A" else U.kernel_allen(S["lat_r"], S["lon_r"], EO, ipe, **KW)


def gnl(KK, Wg: np.ndarray, Wn: np.ndarray) -> dict:
    A_ = np.asarray(KK @ np.hstack([Wg[:, 1:], Wg[:, cB] * Wn]))
    return dict(G=A_[:, 1:6], L=A_[:, 0:5] * DEC[None, :], N=A_[:, 6:11])


OLD = gnl(KO, MO["w_gmpe"](MO["tq"], HALF), MO["w_new"](MO["tq"]))

# ── kernels on the wide catalogue ────────────────────────────────────────────────────────────────────────────
KA = U.kernel_allen(S["lat_r"], S["lon_r"], EL, ipe, **KW)
coo = KA.tocoo()
kern = ML["Kern"](coo.row.astype(np.int64), coo.col.astype(np.int64), coo.data, N)
GST = np.flatnonzero(np.r_[True, np.diff(kern.gid) > 0])           # first pair of every (unit, sequence) group
log.info(f"kernel {SEL} on the wide catalogue: {KA.nnz:,} unit x quake pairs with predicted MMI > 5 ({int(i00[coo.col].sum()):,} since 2000), "
         f"{kern.G:,} unit x sequence groups; on the old catalogue {KO.nnz:,} pairs")
# C: ShakeMap unit value where the quake has a map
ID = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "unit_id"]).drop_duplicates("uid").set_index("uid").unit_id.reindex(S["uid"])
SM = pd.read_parquet(K.CLEAN / "c11_mmi_satuan_gempa_CAS26.parquet", columns=["event_id", "unit_id", "mmi_mean"])
maps = set(pd.read_parquet(K.CLEAN / "c11_mmi_gempa_ringkas_CAS26.parquet", columns=["event_id"]).event_id)
qix = pd.Series(np.arange(NQ), index=EL.id.to_numpy())
uix = pd.Series(np.arange(N), index=ID.to_numpy())
SM = SM[SM.unit_id.isin(uix.index) & SM.event_id.isin(qix.index)]
n_nan = int(SM.mmi_mean.isna().sum())
SM = SM[SM.mmi_mean > U.THR]
mapped = EL.id.isin(maps).to_numpy()
KC = (KA @ sparse.diags((~mapped).astype(float))
      + sparse.csr_matrix((SM.mmi_mean.to_numpy(float) - U.THR, (uix[SM.unit_id].to_numpy(), qix[SM.event_id].to_numpy())), shape=(N, NQ))).tocsr()
log.info(f"C: quakes of the wide index catalogue with a ShakeMap in c11: {int(mapped.sum()):,} ({int((mapped & i00).sum()):,} since 2000; "
         f"{int((mapped & EL.luar_kotak_lama.to_numpy()).sum())} outside the old box); ShakeMap pairs MMI > 5 on sample units {len(SM):,}; missing "
         f"unit values (not filled) {n_nan}; Allen pairs dropped because the quake has a map {int(KA.nnz - (KA @ sparse.diags((~mapped).astype(float))).nnz):,}")
# D: expected exceedance, pairs >= 0.05; the full observed stock is accumulated to report what the cut keeps
Wg_obs, Wn_obs = w_gmpe(tq, HALF), w_new(tq)
di, dj, dv, Dfull = [], [], [], np.zeros((N, NW5))
for jq, R, ma in U.pasangan(S["lat_r"], S["lon_r"], EL, ipe):
    val = U.lampaui(ma, R)
    Dfull += val @ Wg_obs[jq][:, cB]
    a_, b_ = np.nonzero(val >= 0.05)
    di.append(a_), dj.append(jq[b_]), dv.append(val[a_, b_])
KD = sparse.csr_matrix((np.concatenate(dv), (np.concatenate(di), np.concatenate(dj))), shape=(N, NQ))
del di, dj, dv
KS = {"": KA, "_C": KC, "_D": KD}


def frek(Wg: np.ndarray) -> np.ndarray:
    """K: decayed count of distinct sequences; age of the first qualifying quake of the sequence at the unit."""
    out = np.zeros((N, NW5))
    for j, c in enumerate(cB):
        w = Wg[kern.q, c]
        m = np.minimum.reduceat(np.where(w > 0, w, np.inf), GST)
        out[:, j] = np.bincount(kern.gu, np.where(np.isfinite(m), m, 0.0), minlength=N)
    return out


def ukur(t: np.ndarray) -> dict:
    Wg, Wn = w_gmpe(t, HALF), w_new(t)
    out = {}
    for sfx, KK in KS.items():
        d = gnl(KK, Wg, Wn)
        for k, v in d.items():
            out[k + sfx] = v
        out["NL" + sfx] = d["N"] * d["L"]
    out["K"] = frek(Wg)
    return out


OBS = ukur(tq)
cek("L2 G = N + L on the wide catalogue (max |diff|; also C and D)",
    "; ".join(f"{np.abs(OBS['G' + s] - OBS['N' + s] - OBS['L' + s]).max():.1e}" for s in KS),
    all(np.abs(OBS["G" + s] - OBS["N" + s] - OBS["L" + s]).max() < 1e-12 for s in KS))
cek("L3 D with the 0.05 cut against the full expected-exceedance stock (share kept, pooled B11 waves)",
    f"{OBS['G_D'].sum() / Dfull.sum():.4f}", True, f"pairs kept {KD.nnz:,}; correlation with the full D stock {np.corrcoef(OBS['G_D'].ravel(), Dfull.ravel())[0, 1]:.5f}")
# toy check of K: one unit, sequence with two qualifying quakes counts once, at the age of the first
_w = np.array([0.5, 0.8, 0.0, 0.3])
_m = np.minimum.reduceat(np.where(_w > 0, _w, np.inf), np.array([0, 2]))
cek("L4 toy K: groups (0.5, 0.8) and (0, 0.3) give 0.5 + 0.3", float(np.where(np.isfinite(_m), _m, 0).sum()), abs(np.where(np.isfinite(_m), _m, 0).sum() - 0.8) < 1e-12)
rng = np.random.default_rng(SEED_MU)
MU = {k: np.zeros((N, NW5)) for k in OBS}
for b in range(NMU):
    D = ukur(draw(rng))
    for k in MU:
        MU[k] += D[k]
    if (b + 1) % 250 == 0:
        log.info(f"  mu: {b + 1}/{NMU}")
for k in MU:
    MU[k] /= NMU
frames = []
for j, w in enumerate(B11):
    df = pd.DataFrame({"uid": S["uid"], "wave": w})
    for k in OBS:
        if not k.startswith("NL"):
            df[k] = OBS[k][:, j]
        df["mu_" + k] = MU[k][:, j]
    for k in ("G", "N", "L"):
        df[k + "_katalog_lama"] = OLD[k][:, j]
    frames.append(df)
PQ = pd.concat(frames, ignore_index=True)
assert PQ.notna().all().all()
PQ.to_parquet(OUT_CLEAN / "p74_indeks_lebar.parquet", index=False)
log.info(f"written p74_indeks_lebar.parquet: {len(PQ):,} unit-waves x {PQ.shape[1]} columns: {list(PQ.columns)}")

# ── descriptives ─────────────────────────────────────────────────────────────────────────────────────────────
DS = []
for k in ("G", "N", "L", "K", "G_C", "G_D"):
    for j, w in list(enumerate(B11)) + [(None, "semua")]:
        x, m = (OBS[k], MU[k]) if j is None else (OBS[k][:, j], MU[k][:, j])
        pos = x[x > 0]
        DS.append(dict(ukuran=k, gelombang=w, pangsa_positif=(x > 0).mean(), rata=x.mean(), rata_mu=m.mean(), sd=x.std(ddof=1),
                       p50_pos=np.median(pos) if len(pos) else np.nan, p90_pos=np.quantile(pos, .9) if len(pos) else np.nan,
                       p99_pos=np.quantile(pos, .99) if len(pos) else np.nan, maks=x.max(), kor_dengan_mu=np.corrcoef(np.ravel(x), np.ravel(m))[0, 1]))
save("deskripsi", pd.DataFrame(DS))
kk = OBS["K"]
log.info("K (distinct sequences, age-decayed): distribution of the UNDECAYED number of sequences per unit at 2024: "
         + str(pd.Series(np.bincount(kern.gu[np.minimum.reduceat(np.where(Wg_obs[kern.q, cB[-1]] > 0, 1.0, np.inf), GST) < np.inf], minlength=N))
               .clip(upper=6).value_counts().sort_index().to_dict()) + f"; corr(K, G) levels {np.corrcoef(kk.ravel(), OBS['G'].ravel())[0, 1]:.3f}")

# ── fixed effects (province column only) ─────────────────────────────────────────────────────────────────────
PR = pd.read_stata(K.CLEAN / "p04_ide3_krb_B11.dta", columns=["uid", "prov"]).drop_duplicates("uid").set_index("uid").prov.reindex(S["uid"])
assert PR.notna().all()
pi_ = np.unique(PR.to_numpy(), return_inverse=True)[1]
G63 = dict(np=np, prov_i=pi_, prov_n=np.bincount(pi_).astype(float))
p63 = (Path(__file__).resolve().parent / "p63_twfe_allen.py").read_text()
exec(compile(p63[p63.index("def demean(A"):p63.index("def cl_se(A")], "p63_demean", "exec"), G63)
demean = G63["demean"]
SPECS = {"1_FE": "N", "2_ProvGel": "P"}
NS_, hd, lab = len(ML["sq_codes"]), tq[ML["sq_codes"]], ML["label"]
new12 = np.flatnonzero(EL.luar_kotak_lama.to_numpy() & (EL.mag.to_numpy() >= 8.0) & (EL.time.dt.strftime("%Y-%m-%d").to_numpy() == "2012-04-11"))
cek("L5 the two 11 April 2012 Indian Ocean quakes (M8.6, M8.2) are in the wide catalogue and absent from the old one",
    str(EL.mag.to_numpy()[new12].tolist()), len(new12) == 2 and not EL.id.iloc[new12].isin(set(EO.id)).any())
seq12 = np.unique(ML["SIDX"][new12])


def shares(Rm: np.ndarray, Wcol: np.ndarray, scale: float) -> dict:
    """Shares of <x_s, R> by sequence, x_s = contribution of sequence s to the regressor (weights Wcol, NQ x 5)."""
    num, anyc = np.zeros(NS_), np.zeros(NS_, bool)
    for j in range(NW5):
        zs = kern.comp(Wcol[:, j])[2] / scale
        num += np.bincount(kern.gs, zs * Rm[kern.gu, j], minlength=NS_)
        anyc |= np.bincount(kern.gs, zs > 0, minlength=NS_) > 0
    sh = num / num.sum()
    o = np.argsort(-sh)
    cum = np.cumsum(sh[o])
    return dict(n_rangkaian_menyumbang=int(anyc.sum()), n_pangsa_di_atas_1pct=int((sh > 0.01).sum()), n_efektif=1 / (sh ** 2).sum(),
                n_untuk_50pct=int(np.argmax(cum >= .5) + 1), n_untuk_90pct=int(np.argmax(cum >= .9) + 1), pangsa_terbesar=sh[o[0]],
                pangsa_rangkaian_mulai_sebelum_2000=sh[hd < U.T_MULAI].sum(), pangsa_rangkaian_mulai_sebelum_pencacahan_2011=sh[hd < EN[cB[0]]].sum(),
                pangsa_rangkaian_gempa_11apr2012=sh[seq12].sum(), rasio_teramati_thd_residual=num.sum() / (Rm ** 2).sum(),
                lima_terbesar="; ".join(f"{lab[s_]} {100 * sh[s_]:.1f}%" for s_ in o[:5]))


W_G, W_N, W_L = Wg_obs[:, cB], Wg_obs[:, cB] * Wn_obs, Wg_obs[:, cP] * DEC[None, :]
sdv = {k: OBS[k].std(ddof=1) for k in ("G", "N", "L")}
IDN = [dict(spek="tanpa efek tetap", regresor="G (pangsa tingkat: jumlah G semua satuan-gelombang)", **shares(np.ones((N, NW5)), W_G, 1.0))]
for sp, fe in SPECS.items():
    X = {k: demean((OBS[k] - MU[k]) / sdv[k], fe) for k in ("G", "N", "L")}
    IDN.append(dict(spek=sp, regresor="G~ (model utama)", **shares(X["G"].reshape(N, NW5), W_G, sdv["G"])))
    rN = X["N"] - X["L"] * (X["L"] @ X["N"]) / (X["L"] @ X["L"])
    rL = X["L"] - X["N"] * (X["N"] @ X["L"]) / (X["N"] @ X["N"])
    IDN.append(dict(spek=sp, regresor="N~ | L~ (FWL, model dinamika)", **shares(rN.reshape(N, NW5), W_N, sdv["N"])))
    IDN.append(dict(spek=sp, regresor="L~ | N~ (FWL, model dinamika)", **shares(rL.reshape(N, NW5), W_L, sdv["L"])))
    log.info(f"{sp}: corr(N~, L~) within {np.corrcoef(X['N'], X['L'])[0, 1]:.3f}; SD of G~ after FE {X['G'].std(ddof=1):.4f} (per SD of G)")
save("identifikasi", pd.DataFrame(IDN))
tot_s = np.zeros(NS_)
for j in range(NW5):
    tot_s += np.bincount(kern.gs, kern.comp(W_G[:, j])[2], minlength=NS_)
o = np.argsort(-tot_s)[:20]
nq_s = np.bincount(ML["SIDX"], minlength=NS_)
RG = pd.DataFrame({"rangkaian": lab[o], "n_gempa": nq_s[o], "awal": [str((T0 + pd.Timedelta(days=float(hd[s_]))).date()) for s_ in o],
                   "pangsa_G_gabungan": tot_s[o] / tot_s.sum(), "memuat_gempa_baru": [bool(EL.luar_kotak_lama.to_numpy()[ML["SIDX"] == s_].any()) for s_ in o]})
for j, w in enumerate(B11):
    v = np.bincount(kern.gs, kern.comp(W_G[:, j])[2], minlength=NS_)
    RG[f"pangsa_G_{w}"] = v[o] / v.sum()
save("rangkaian", RG)

# ── new events and their contribution ────────────────────────────────────────────────────────────────────────
baru = ~EL.id.isin(set(EO.id)).to_numpy()
KAc = KA.tocsc()
GB = []
for j in np.flatnonzero(baru & i00):
    col = KAc[:, j]
    if col.nnz:
        c_ = col.toarray().ravel()[:, None] * W_G[j][None, :]      # contribution of this quake to G, N x 5
        GB.append(dict(gempa=f"M{EL.mag.iloc[j]:.1f} {EL.time.iloc[j]:%Y-%m-%d %H:%M}", lintang=EL.latitude.iloc[j], bujur=EL.longitude.iloc[j],
                       kedalaman=EL.depth.iloc[j], zona=EL.zone.iloc[j], di_luar_kotak_lama=bool(EL.luar_kotak_lama.iloc[j]),
                       rangkaian=lab[ML["SIDX"][j]], n_satuan_mmi_gt5=int(col.nnz), mmi_maks=float(col.data.max() + U.THR),
                       **{f"pangsa_G_{w}": float(c_[:, k].sum() / OBS["G"][:, k].sum()) for k, w in enumerate(B11)}))
GBdf = pd.DataFrame(GB).sort_values("n_satuan_mmi_gt5", ascending=False) if GB else pd.DataFrame()
save("gempa_baru", GBdf)
c12 = np.asarray(KAc[:, new12] @ W_G[new12])
log.info(f"new quakes (not in the old download, M >= 5 since 2000): {int((baru & i00).sum()):,}; with >= 1 sample pair MMI > 5: {len(GBdf)}; their joint "
         f"share of G by wave {dict(zip(B11, (np.asarray(KAc[:, np.flatnonzero(baru & i00)] @ W_G[baru & i00]).sum(0) / OBS['G'].sum(0)).round(4)))}; "
         f"the two 11 Apr 2012 quakes: units reached {int((np.asarray(KAc[:, new12].sum(1)).ravel() > 0).sum()):,}, share of G by wave "
         f"{dict(zip(B11, (c12.sum(0) / OBS['G'].sum(0)).round(4)))}, share of N 2014 {float((np.asarray(KAc[:, new12] @ W_N[new12])[:, 1].sum()) / OBS['N'][:, 1].sum()):.4f}")
old_head = pd.Series(EO.id.to_numpy()[EO.seq.to_numpy()], index=EO.id.to_numpy())
new_head = pd.Series(EL.id.to_numpy()[EL.seq.to_numpy()], index=EL.id.to_numpy())
both = old_head.index.intersection(new_head.index)
chg = both[(old_head[both].to_numpy() != new_head[both].to_numpy())]
log.info(f"sequence membership: quakes in both catalogues {len(both):,}; with a different sequence head on the wide catalogue {len(chg):,} "
         f"({int((pd.Series(EL.set_index('id').tq[chg]) >= U.T_MULAI).sum())} since 2000); old-catalogue quakes absent from the wide one "
         f"{len(old_head) - len(both)}")

# ── correlations: new against old catalogue; C and D against the chosen measure ──────────────────────────────
wu = lambda A: (A - A.mean(1, keepdims=True)).ravel()              # noqa: E731
cc = lambda a, b: float(np.corrcoef(np.ravel(a), np.ravel(b))[0, 1])   # noqa: E731
KR = []
for k in ("G", "N", "L"):
    KR.append(dict(pasangan=f"{k} katalog lebar ~ {k} katalog lama (jadwal v2)", tingkat=cc(OBS[k], OLD[k]), dalam_satuan=cc(wu(OBS[k]), wu(OLD[k])),
                   dalam_spek1=cc(demean(OBS[k], "N"), demean(OLD[k], "N")), dalam_spek2=cc(demean(OBS[k], "P"), demean(OLD[k], "P")),
                   rasio_rata=OBS[k].mean() / OLD[k].mean(), maks_selisih_abs=float(np.abs(OBS[k] - OLD[k]).max()),
                   pangsa_satuan_gelombang_berubah=float((np.abs(OBS[k] - OLD[k]) > 1e-9).mean())))
for sfx, nm in (("_C", "C (ShakeMap bila ada peta)"), ("_D", "D (expected exceedance, potong 0,05)")):
    for k in ("G", "N", "L"):
        KR.append(dict(pasangan=f"{k} {nm} ~ {k} terpilih ({SEL})", tingkat=cc(OBS[k + sfx], OBS[k]), dalam_satuan=cc(wu(OBS[k + sfx]), wu(OBS[k])),
                       dalam_spek1=cc(demean(OBS[k + sfx], "N"), demean(OBS[k], "N")), dalam_spek2=cc(demean(OBS[k + sfx], "P"), demean(OBS[k], "P")),
                       rasio_rata=OBS[k + sfx].mean() / OBS[k].mean(),
                       terekentering=cc(OBS[k + sfx] - MU[k + sfx], OBS[k] - MU[k])))
KR.append(dict(pasangan="K (frekuensi rangkaian) ~ G", tingkat=cc(OBS["K"], OBS["G"]), dalam_satuan=cc(wu(OBS["K"]), wu(OBS["G"])),
               dalam_spek1=cc(demean(OBS["K"], "N"), demean(OBS["G"], "N")), dalam_spek2=cc(demean(OBS["K"], "P"), demean(OBS["G"], "P")),
               terekentering=cc(OBS["K"] - MU["K"], OBS["G"] - MU["G"])))
save("korelasi", pd.DataFrame(KR))
pd.DataFrame(CEK).to_csv(OUT_TAB / "p74_cek.csv", index=False)
for f in [OUT_CLEAN / "p74_indeks_lebar.parquet"] + sorted(OUT_TAB.glob("p74_*.csv")):
    log.info(f"output {f.name}  sha256 {K.sha256(f)}")
log.info("# done; no conflict data were opened")
