"""
p84_d116.py  (v2_fable; deviations D116 and D116a, logged BEFORE this code; EXPLORATORY)
-----------
Stacked dose event study per earthquake episode inside the PODES 2011-2024 panel, with the dose from the PuSGeN GMPE
index (candidate P of D113, the main measure since D115).
  Measure : the source of p82_ukuran_pusgen.py is executed from the top to just before its mu loop (as p83; p82 log
            and output folders redirected to a temporary folder): Mw catalogue, Gardner-Knopoff sequences on Mw,
            kernel P (MMI_P > 5), p74 machinery on the Mw catalogue. MMI_P of every unit for the quakes of the
            candidate sequences through gmpe_all of p82 (rrup <= 700 km).
  Episodes: sequences whose first quake falls in [2011-04-01, 2024-05-02), max Mw >= 6.0 and >= 30 sample units at
            max MMI_P >= 6; sequences with the same k0 whose MMI_P >= 4 regions share a unit are merged (transitively).
  Region  : max MMI_P >= 4 over the episode quakes (sensitivity >= 5). Dose D = sum max(0, MMI_P - 5), no decay.
  Stock   : L_c = L_P at k0 minus its mean over the episode region. post = 1{t > k0}.
  Control : Ntil_other = (N_other - mu_other) / SD(N_P), episode quakes removed from kernel P; mu from the S3 stream
            of the Mw catalogue (2,000 draws, seed 20261210, the p82 stream).
  Model   : rows unit x episode x wave; per episode: D x 1{t = w} for every w != k0, Ntil_other, D x L_c x post;
            spec 1 unit x episode + wave x episode FE, spec 2 unit x episode + province x wave x episode FE. Unit x
            episode FE (nested in kabupaten) partialled; the other FE as dummies (D112 correction).
  Groups  : H (first post wave != 2021; HEADLINE = equal-weight mean of b_pos1), C (first post wave = 2021), S (all).
  Inference: kabupaten CR1 SE with t(G-1) (complement); WCR Webb 999 (main p, stars), CI by test inversion;
            joint pre-trend Wald tests. Block-diagonal algebra (every coefficient is episode specific; episodes are
            coupled only through the pooled kabupaten clusters), checked against the dense Fit class of p81.
  Sensitivity: dose from Allen (candidate A, wide catalogue); region MMI_P >= 5. Leave-one-episode-out (H).
  Cross-check: Stata 19 reghdfe + boottest on group H spec 1 (p84b_boottest_cek.do), temporary file in scratchpad;
            boottest does not count ties, so C10 compares it with the python p without ties (D116b).
Output: 5. output/tables/p84_{0_episode,1_rata,2_uji_bersama,3_per_episode,4_buang_satu,5_cek_silang,catatan,cek}.csv
        (aggregates only, no unit identifiers); 2. log/p84_d116.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p84_d116.py"   (smoke: P84_SMOKE=1 P84_OUT=dir)
"""
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p76_umum as E  # noqa: E402
import p77_umum as E7  # noqa: E402
import p73_umum as U  # noqa: E402

K, N, B11 = E.K, E.N, E.B11
SMOKE = os.environ.get("P84_SMOKE", "0") == "1"
log = K.get_log("p84_d116" + ("_smoke" if SMOKE else ""))
NMU, NB = 2000, (49 if SMOKE else 999)
SEED_MU, SEED_WB = 20261210, 20261216
OUT = Path(os.environ["P84_OUT"]) if SMOKE else K.TAB
SCR = Path("/private/tmp/claude-501/-Users-billytulungen/d88d0e90-4801-48ea-82d4-2fcefd110620/scratchpad/p84")
SCR.mkdir(parents=True, exist_ok=True)
STATA = "/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp"
WEBB = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])
ENW = {w: U.EN[U.WAVES.index(w)] for w in U.WAVES}
T_START = time.time()
CEK, NOTE = [], []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "p84_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=str(nilai), keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")
    pd.DataFrame(NOTE).to_csv(OUT / "p84_catatan.csv", index=False)


def tanggal(tq: float) -> str:
    return f"{U.T0 + pd.Timedelta(days=float(tq)):%Y-%m-%d}"


log.info(f"EXPLORATORY (D116/D116a): {N:,} units, waves {B11}; mu {NMU}; wild bootstrap {NB}; smoke={SMOKE}")
KOR = E7.koreksi_provinsi()
cek("C0 province correction of D109", KOR, KOR["n_dikoreksi"] == 9 and (E.PROV != 0).all())
cek("C0b outcome: balanced 2011-2024, no missing (y = 100 x mass fight, p04_ide3_krb_B11.dta)", f"shape {E.Y.shape}, missing {int(np.isnan(E.Y).sum())}",
    E.Y.shape == (N, 5) and not np.isnan(E.Y).any())

# ── p82 chain (top to just before its mu loop) ────────────────────────────────────────────────────────────────
P82 = (HERE / "p82_ukuran_pusgen.py").read_text()
REPL = {'SMOKE = os.environ.get("P82_SMOKE", "0") == "1"': "SMOKE = False",
        'log = K.get_log("p82_ukuran_pusgen" + ("_smoke" if SMOKE else ""))': "log = LOG84",
        'OUT_TAB = Path(os.environ["P82_OUT"]) if SMOKE else K.TAB': "OUT_TAB = SCR82",
        'OUT_CLEAN = Path(os.environ["P82_OUT"]) if SMOKE else K.CLEAN': "OUT_CLEAN = SCR82"}
END = 'MS = ("G", "N", "L", "NL", "K")'
assert P82.count(END) == 1 and all(P82.count(a) == 1 for a in REPL)
src = P82[:P82.index(END)]
for a, b in REPL.items():
    src = src.replace(a, b)
TD = tempfile.TemporaryDirectory()
g82 = {"__name__": "p82_exec", "__file__": str(HERE / "p82_ukuran_pusgen.py"), "LOG84": log, "SCR82": Path(TD.name)}
log.info("executing p82 source (top to its mu loop), p82 outputs redirected to a temporary folder")
exec(compile(src, "p82_ukuran_pusgen_segment", "exec"), g82)
assert np.array_equal(g82["S"]["uid"], E.S["uid"])
EM, ELw, RP, SC, KP, KER, ME = g82["EM"], g82["EL"], g82["RP"], g82["SC"], g82["KP"].tocsc(), g82["KER"], g82["ME"]
gmpe_all, worden, THR, HALF, cB = g82["gmpe_all"], g82["worden"], g82["THR"], g82["HALF"], U.cB
OBSP = g82["OBS"]["P"]
Q82 = pd.read_parquet(K.CLEAN / "p82_indeks_pusgen.parquet")
piv = lambda df, c: df.pivot(index="uid", columns="wave", values=c).reindex(index=E.S["uid"], columns=B11).to_numpy()   # noqa: E731
e_ = max(float(np.abs(OBSP[k] - piv(Q82, f"{k}_P")).max()) for k in ("G", "N", "L"))
cek("C1 observed G, N, L of P (executed p82 chain) = p82_indeks_pusgen.parquet (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
KA = E.KA.tocsc()
dA = abs(KER["A"] - E.KA)
cek("C2 Allen kernel of the p82 chain (wide catalogue) = p76 KA (nnz, max |diff|)", f"nnz {KER['A'].nnz:,} vs {E.KA.nnz:,}; {dA.max() if dA.nnz else 0.0:.1e}",
    KER["A"].nnz == E.KA.nnz and (dA.max() if dA.nnz else 0.0) < 1e-12 and len(ELw) == E.NQ and (ELw.id.to_numpy() == E.EL.id.to_numpy()).all())
LP = piv(Q82, "L_P")

# ── sequences, MMI_P of every unit, selection ────────────────────────────────────────────────────────────────
seq, tqM, mwM = EM.seq.to_numpy(), EM.tq.to_numpy(), EM.mag.to_numpy()
SQ = pd.DataFrame({"seq": seq, "tq": tqM, "mw": mwM}).groupby("seq").agg(mulai=("tq", "min"), akhir=("tq", "max"), mw_maks=("mw", "max"), n=("tq", "size"))
cand = SQ[(SQ.mulai >= ENW[2011]) & (SQ.mulai < ENW[2024]) & (SQ.mw_maks >= 6.0)]
note("rangkaian katalog Mw", f"{len(SQ):,}", f"mulai di [2011-04-01, 2024-05-02): {int(((SQ.mulai >= ENW[2011]) & (SQ.mulai < ENW[2024])).sum()):,}; "
     f"di antaranya Mw maks >= 6,0: {len(cand)}")
MMI = {}                                                              # quake row -> (unit indices, MMI_P)


def mmi_p(j: int) -> tuple:
    if j not in MMI:
        sids, _, lp = gmpe_all(RP.loc[EM.id.iloc[j]], SC)
        MMI[j] = (sids, worden(lp.mean(0)) if len(sids) else np.zeros(0))
    return MMI[j]


SEQI = {s: np.flatnonzero(seq == s) for s in cand.index}
mx_d = 0.0
RS = []
for s, qs in SEQI.items():
    mmax, dose = np.full(N, -np.inf), np.zeros(N)
    for j in qs:
        sids, m = mmi_p(j)
        if len(sids):
            np.maximum.at(mmax, sids, m)
            np.add.at(dose, sids, np.where(m > THR, m - THR, 0.0))
    mx_d = max(mx_d, float(np.abs(dose - np.asarray(KP[:, qs].sum(1)).ravel()).max()))
    RS.append(dict(seq=s, mulai=SQ.mulai[s], mw_maks=SQ.mw_maks[s], n_gempa=len(qs), n_vi=int((mmax >= 6.0).sum()), n_iv=int((mmax >= 4.0).sum()),
                   reg_iv=mmax >= 4.0, mmax=mmax))
cek("C3 dose of the candidate sequences from MMI_P of all units = column sums of kernel P (max |diff|)", f"{mx_d:.1e} over {len(SEQI)} sequences", mx_d < 1e-9)
RS = [r for r in RS if r["n_vi"] >= 30]
note("rangkaian terpilih (Mw maks >= 6,0 dan >= 30 satuan MMI_P >= VI)", len(RS),
     "; ".join(f"seq {r['seq']} {tanggal(r['mulai'])} Mw{r['mw_maks']:.2f} n_VI {r['n_vi']}" for r in RS))
for r in RS:
    r["k0"] = max(w for w in B11 if ENW[w] <= r["mulai"])
# merge: same k0 and shared region unit, transitively (union-find)
par = list(range(len(RS)))


def root(i: int) -> int:
    while par[i] != i:
        par[i] = par[par[i]]
        i = par[i]
    return i


for i in range(len(RS)):
    for j in range(i + 1, len(RS)):
        if RS[i]["k0"] == RS[j]["k0"] and (RS[i]["reg_iv"] & RS[j]["reg_iv"]).any():
            par[root(j)] = root(i)
comp = {}
for i in range(len(RS)):
    comp.setdefault(root(i), []).append(i)
EPI = []
for members in comp.values():
    ss = [RS[i]["seq"] for i in members]
    q = np.sort(np.concatenate([SEQI[s] for s in ss]))
    EPI.append(dict(seqs=sorted(ss), q=q, mulai=float(tqM[q].min()), k0=RS[members[0]]["k0"]))
EPI.sort(key=lambda d: d["mulai"])
for i, d in enumerate(EPI):
    d["id"] = f"E{i + 1:02d}"
    d["pos1"] = B11[B11.index(d["k0"]) + 1]
    jm = d["q"][np.argmax(mwM[d["q"]])]
    d["jm"] = jm
    mmax, dose = np.full(N, -np.inf), np.zeros(N)
    for j in d["q"]:
        sids, m = mmi_p(j)
        if len(sids):
            np.maximum.at(mmax, sids, m)
            np.add.at(dose, sids, np.where(m > THR, m - THR, 0.0))
    d["mmax"], d["D_P"] = mmax, dose
    late = d["q"][tqM[d["q"]] >= ENW[d["pos1"]]]
    d["late_share"] = float(np.asarray(KP[:, late].sum(1)).ravel().sum() / max(dose.sum(), 1e-300)) if len(late) else 0.0
    d["n_late"] = len(late)
    eli = ELw.reset_index(drop=True).reset_index().set_index("id")["index"]
    inA = EM.id.iloc[d["q"]].isin(eli.index).to_numpy()
    d["D_A"] = np.asarray(KA[:, eli.loc[EM.id.iloc[d["q"]][inA]].to_numpy()].sum(1)).ravel() if inA.any() else np.zeros(N)
    d["n_tidak_di_A"] = int((~inA).sum())
    d["nama"] = (f"Mw{mwM[jm]:.1f} {EM.time.iloc[jm]:%Y-%m-%d} " + str(EM.place.iloc[jm]) if "place" in EM else f"Mw{mwM[jm]:.1f} {EM.time.iloc[jm]:%Y-%m-%d}")
assert len({d["id"] for d in EPI}) == len(EPI)
note("episode", len(EPI), "; ".join(f"{d['id']} {d['nama']} (k0 {d['k0']}, pos1 {d['pos1']}, rangkaian {d['seqs']})" for d in EPI))

# ── Ntil_other: N of P with the episode quakes removed, recentred by the S3 mu ──────────────────────────────────
MEP = ME["P"]


def nbaru(KK, t: np.ndarray) -> np.ndarray:
    Wg, Wn = MEP["w_gmpe"](t, HALF), MEP["w_new"](t)
    return np.asarray(KK @ (Wg[:, cB] * Wn))


KPr = KP.tocsr()
KM = {}
for d in EPI:
    m = np.ones(KP.shape[1])
    m[d["q"]] = 0.0
    KM[d["id"]] = (KPr @ sparse.diags(m)).tocsr()
N_obs = nbaru(KPr, MEP["tq"])
cek("C4 N of P recomputed here = p82 (max |diff|)", f"{np.abs(N_obs - OBSP['N']).max():.1e}", np.abs(N_obs - OBSP["N"]).max() < 1e-10)
NO = {k: nbaru(KK, MEP["tq"]) for k, KK in KM.items()}
rng, MU0, MUe = np.random.default_rng(SEED_MU), np.zeros((N, 5)), {k: np.zeros((N, 5)) for k in KM}
for b in range(NMU):
    t = MEP["draw"](rng)
    Wg, Wn = MEP["w_gmpe"](t, HALF), MEP["w_new"](t)
    W_ = Wg[:, cB] * Wn
    MU0 += np.asarray(KPr @ W_)
    for k, KK in KM.items():
        MUe[k] += np.asarray(KK @ W_)
    if (b + 1) % 500 == 0:
        log.info(f"  mu (P, all and without each episode): {b + 1}/{NMU}, {time.time() - T_START:.0f} s")
MU0 /= NMU
e_ = float(np.abs(MU0 - piv(Q82, "mu_N_P")).max())
cek("C5 mu N of P (2,000 S3 draws, seed 20261210, Mw stream) = p82 parquet (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
SDN = float(OBSP["N"].std(ddof=1))
note("skala Ñ^lain", f"{SDN:.6f}", "SD N_P teramati 2011-2024 semua satuan (ddof 1)")
for d in EPI:
    d["Nl"] = (NO[d["id"]] - MUe[d["id"]] / NMU) / SDN
    d["NO_share"] = float(1 - NO[d["id"]].sum() / max(N_obs.sum(), 1e-300))

# ── episode table ────────────────────────────────────────────────────────────────────────────────────────────
QS_ = [0.25, 0.50, 0.75, 0.90, 0.99]
ET = []
for d in EPI:
    r4, r5 = d["mmax"] >= 4.0, d["mmax"] >= 5.0
    D = d["D_P"][r4]
    jm = d["jm"]
    row = dict(episode=d["id"], gempa_terbesar=d["nama"], rangkaian=" ".join(map(str, d["seqs"])), n_rangkaian=len(d["seqs"]), n_gempa=len(d["q"]),
               mulai=tanggal(d["mulai"]), akhir=tanggal(tqM[d["q"]].max()), tanggal_terbesar=f"{EM.time.iloc[jm]:%Y-%m-%d %H:%M}", mw_maks=float(mwM[jm]),
               lat=float(EM.latitude.iloc[jm]), lon=float(EM.longitude.iloc[jm]), kedalaman_km=float(EM.depth.iloc[jm]),
               rezim=g82["REZ"][int(EM.regime.iloc[jm])], k0=d["k0"], sesudah_pertama=d["pos1"], kelompok="C (2021)" if d["pos1"] == 2021 else "H",
               bulan_mulai_ke_pos1=float((ENW[d["pos1"]] - d["mulai"]) / 30.4375),
               n_satuan_iv=int(r4.sum()), n_satuan_v=int(r5.sum()), n_satuan_vi=int((d["mmax"] >= 6.0).sum()), n_satuan_vii=int((d["mmax"] >= 7.0).sum()),
               n_kab_iv=len(np.unique(E.KAB[r4])), n_prov_iv=len(np.unique(E.PROV[r4])), n_kab_v=len(np.unique(E.KAB[r5])), n_prov_v=len(np.unique(E.PROV[r5])),
               mmi_maks=float(d["mmax"].max()), pangsa_dosis_nol=float((D == 0).mean()), dosis_rata=float(D.mean()),
               **{f"dosis_p{int(100 * q)}": float(np.quantile(D, q)) for q in QS_}, dosis_maks=float(D.max()),
               pangsa_dosis_sesudah_pos1=d["late_share"], n_gempa_sesudah_pos1=d["n_late"],
               n_gempa_tidak_di_katalog_lebar=d["n_tidak_di_A"], kor_dosis_P_A=float(np.corrcoef(D, d["D_A"][r4])[0, 1]) if d["D_A"][r4].std() > 0 else np.nan,
               dosis_A_rata=float(d["D_A"][r4].mean()), L_P_k0_rata=float(LP[r4, B11.index(d["k0"])].mean()), L_P_k0_sd=float(LP[r4, B11.index(d["k0"])].std()),
               **{f"rata_y_{w}": float(E.Y[r4, j].mean()) for j, w in enumerate(B11)})
    ET.append(row)
ETdf = pd.DataFrame(ET)
ETdf.to_csv(OUT / "p84_0_episode.csv", index=False)
with pd.option_context("display.width", 330, "display.max_columns", 80, "display.max_colwidth", 70):
    log.info("episodes:\n" + ETdf.T.to_string())


# ── block-diagonal estimation with pooled kabupaten clusters and WCR (Webb) ───────────────────────────────────
VAR = {"utama": dict(dosis="D_P", ambang=4.0, ket="dosis P, wilayah MMI_P >= IV"),
       "sens_dosis_A": dict(dosis="D_A", ambang=4.0, ket="dosis Allen (A), wilayah MMI_P >= IV"),
       "sens_wilayah_V": dict(dosis="D_P", ambang=5.0, ket="dosis P, wilayah MMI_P >= V")}
EPD = {d["id"]: d for d in EPI}
BLK = {}


def blok(ep: str, var: str, fe: str) -> dict:
    """Unit-demeaned design of one episode: slopes (D x wave != k0, Ntil_other, D x L_c x post) + FE dummies."""
    key = (ep, var, fe)
    if key in BLK:
        return BLK[key]
    d, v = EPD[ep], VAR[var]
    r = d["mmax"] >= v["ambang"]
    ri = np.flatnonzero(r)
    n = len(ri)
    D = d[v["dosis"]][ri]
    k0 = d["k0"]
    j0 = B11.index(k0)
    Lc = LP[ri, j0] - LP[ri, j0].mean()
    post = (np.arange(5) > j0).astype(float)
    regs, names = [], []
    for j, w in enumerate(B11):
        if w == k0:
            continue
        A = np.zeros((n, 5))
        A[:, j] = D
        regs.append(A), names.append(("D", w))
    regs.append(d["Nl"][ri]), names.append(("Nl", None))
    regs.append((D * Lc)[:, None] * post[None, :]), names.append(("DLpost", None))
    pv = E.PROV[ri]
    if fe == "N":
        dums = [np.repeat((np.arange(5) == j)[None, :].astype(float), n, 0) for j in range(1, 5)]
    else:
        dums = [((pv == p_)[:, None] * (np.arange(5) == j)[None, :]).astype(float) for p_ in np.unique(pv) for j in range(1, 5)]
    dm = lambda A: (A - A.mean(1, keepdims=True)).ravel()                # noqa: E731  unit demeaning (balanced panel)
    X = np.column_stack([dm(A) for A in regs + dums])
    y = dm(E.Y[ri])
    g = np.repeat(E.KAB[ri], 5)
    rk = np.linalg.matrix_rank(X)
    gl, gi = np.unique(g, return_inverse=True)
    p = X.shape[1]
    Ag = np.zeros((len(gl), p, p))
    for i in range(p):
        for j in range(i, p):
            Ag[:, i, j] = Ag[:, j, i] = np.bincount(gi, X[:, i] * X[:, j], minlength=len(gl))
    Xy = np.column_stack([np.bincount(gi, X[:, i] * y, minlength=len(gl)) for i in range(p)])
    BLK[key] = dict(ep=ep, var=var, fe=fe, names=names, ns=len(names), p=p, rank_ok=rk == p, rank=rk, kab=gl, Ag=Ag, Xy=Xy, nobs=len(y), n=n,
                    nprov=len(np.unique(pv)), k0=k0, pos1=d["pos1"], ri=ri, D=D, Lc=Lc)
    return BLK[key]


class BlockFit:
    """OLS with episode-specific coefficients (block-diagonal X'X) and kabupaten clusters pooled across episodes;
    WCR (Webb) tests of R b = r using only the blocks that R touches (same algebra as the p81 Fit class)."""

    def __init__(self, blocks: list, seed: list):
        self.kab = np.unique(np.concatenate([b["kab"] for b in blocks]))
        G = self.G = len(self.kab)
        self.fac = G / (G - 1)
        self.bl, off = [], 0
        for b in blocks:
            ix = np.searchsorted(self.kab, b["kab"])
            Ag = np.zeros((G, b["p"], b["p"]))
            Ag[ix] = b["Ag"]
            Xy = np.zeros((G, b["p"]))
            Xy[ix] = b["Xy"]
            XtXi = np.linalg.inv(Ag.sum(0))
            bb = XtXi @ Xy.sum(0)
            self.bl.append(dict(src=b, sl=slice(off, off + b["p"]), Ag=Ag, Xy=Xy, XtXi=XtXi, b=bb, sc=Xy - np.einsum("gij,j->gi", Ag, bb)))
            off += b["p"]
        self.p, self.b = off, np.concatenate([x["b"] for x in self.bl])
        self.nobs = sum(b["nobs"] for b in blocks)
        self.W = np.random.default_rng(seed).choice(WEBB, size=(G, NB))
        self.tq = stats.t.ppf(0.975, G - 1)

    def col(self, k: int, name) -> int:
        x = self.bl[k]
        return x["sl"].start + x["src"]["names"].index(name)

    def _touch(self, R):
        return [x for x in self.bl if np.any(R[:, x["sl"]] != 0)]

    def vcov(self, R: np.ndarray) -> np.ndarray:
        Ug = sum(x["sc"] @ (x["XtXi"] @ R[:, x["sl"]].T) for x in self._touch(R))
        return self.fac * Ug.T @ Ug

    def _boot(self, R: np.ndarray, r: np.ndarray) -> np.ndarray:
        T = self._touch(R)
        q = R.shape[0]
        S_ = sum(R[:, x["sl"]] @ x["XtXi"] @ R[:, x["sl"]].T for x in T)
        lam = np.linalg.solve(S_, R @ self.b - r)
        num = np.zeros((q, NB))
        P = np.zeros((self.G, NB, q))
        dM = np.zeros((self.G, q))
        for x in T:
            Rb = R[:, x["sl"]]
            br = x["b"] - x["XtXi"] @ Rb.T @ lam
            d = x["Xy"] - np.einsum("gij,j->gi", x["Ag"], br)
            dl = x["XtXi"] @ (d.T @ self.W)
            M = Rb @ x["XtXi"]
            MA = np.einsum("qi,gij->gqj", M, x["Ag"])
            num += Rb @ dl
            for k in range(q):
                P[:, :, k] -= MA[:, k, :] @ dl
            dM += d @ M.T
        P += self.W[:, :, None] * dM[:, None, :]
        if q == 1:
            return num[0] / np.sqrt(self.fac * (P[:, :, 0] ** 2).sum(0))
        Vb = self.fac * np.einsum("gbi,gbj->bij", P, P)
        return np.einsum("bi,bi->b", num.T, np.linalg.solve(Vb, num.T[:, :, None])[:, :, 0])

    def p_single(self, a: np.ndarray, r: float = 0.0) -> float:
        se = float(np.sqrt(self.vcov(a[None, :])[0, 0]))
        t0 = (a @ self.b - r) / se
        tb = self._boot(a[None, :], np.array([r]))
        return float((np.abs(tb) >= abs(t0) * (1 - 1e-12)).mean())

    def p_ties(self, a: np.ndarray) -> tuple:
        """D116b: p with ties counted (main convention), p without ties (boottest convention), share of ties."""
        se = float(np.sqrt(self.vcov(a[None, :])[0, 0]))
        t0 = abs(a @ self.b) / se
        tb = np.abs(self._boot(a[None, :], np.array([0.0])))
        ge, gt = tb >= t0 * (1 - 1e-12), tb > t0 * (1 + 1e-9)
        return float(ge.mean()), float(gt.mean()), float((ge & ~gt).mean())

    def single(self, a: np.ndarray, ci: bool = True) -> dict:
        bh, se = float(a @ self.b), float(np.sqrt(self.vcov(a[None, :])[0, 0]))
        p = self.p_single(a)
        lo, hi = self.ci_inv(a, bh, se) if ci else (np.nan, np.nan)
        return dict(b=bh, se_kab=se, p_t_kab=float(2 * stats.t.sf(abs(bh / se), self.G - 1)), lo_t=bh - self.tq * se, hi_t=bh + self.tq * se,
                    p_wcb=p, lo_wcb=lo, hi_wcb=hi, n_kab=self.G)

    def ci_inv(self, a, bh, se, alpha=0.05):
        out = []
        for s in (-1.0, 1.0):
            inn, outr = bh, None
            for k in range(1, 81):
                r = bh + s * k * se / 4
                if self.p_single(a, r) < alpha:
                    outr = r
                    break
                inn = r
            if outr is None:
                out.append(np.nan)
                continue
            for _ in range(25):
                mid = (inn + outr) / 2
                if self.p_single(a, mid) < alpha:
                    outr = mid
                else:
                    inn = mid
            out.append((inn + outr) / 2)
        return out[0], out[1]

    def joint(self, R: np.ndarray) -> dict:
        q = R.shape[0]
        Rb = R @ self.b
        V = self.vcov(R)
        if np.linalg.matrix_rank(V) < q:
            return dict(q=q, wald=np.nan, p_wcb=np.nan, p_F=np.nan, n_kab=self.G, ket="matriks CRVE tidak berpangkat penuh")
        Wd = float(Rb @ np.linalg.solve(V, Rb))
        wb = self._boot(R, np.zeros(q))
        if q == 1:
            wb = wb ** 2                                                 # D116c: the q = 1 branch of _boot returns t*, not t*^2
        return dict(q=q, wald=Wd, p_wcb=float((wb >= Wd * (1 - 1e-12)).mean()), p_F=float(stats.f.sf(Wd / q, q, self.G - 1)), n_kab=self.G, ket="")


NMOD = [0]
MODS = []


def fit(eps: list, var: str, fe: str, tag: str) -> tuple:
    bls, skip = [], []
    for ep in eps:
        b = blok(ep, var, fe)
        (bls if b["rank_ok"] else skip).append(b if b["rank_ok"] else ep)
    if skip:
        note(f"blok rank kurang ({tag})", " ".join(skip), "episode ini tidak diestimasi pada model ini")
    if not bls:
        return None, skip
    NMOD[0] += 1
    F = BlockFit(bls, [SEED_WB, NMOD[0]])
    MODS.append(dict(model=NMOD[0], tag=tag, seed=f"[{SEED_WB}, {NMOD[0]}]", n_episode=len(bls), n_kab=F.G, n_obs=F.nobs))
    return F, skip


# ── check: BlockFit = dense Fit class of p81 (one episode, spec 1 and spec 2 dummies) ─────────────────────────
P81 = (HERE / "p81a_d112.py").read_text()
g81 = dict(np=np, stats=stats, NB=NB, WEBB=WEBB)
exec(compile(P81[P81.index("class Fit:"):P81.index("def unit_dm_v(s_")], "p81_Fit", "exec"), g81)
ep_c = max(EPI, key=lambda d: int((d["mmax"] >= 4.0).sum()) if int((d["mmax"] >= 4.0).sum()) < 6000 else -1)["id"]
for fe in ("N", "P"):
    b = blok(ep_c, "utama", fe)
    if not b["rank_ok"]:
        continue
    d = EPD[ep_c]
    # rebuild the dense design to feed the p81 class
    ri = b["ri"]
    regs = []
    for j, w in enumerate(B11):
        if w != d["k0"]:
            A = np.zeros((len(ri), 5))
            A[:, j] = b["D"]
            regs.append(A)
    regs += [d["Nl"][ri], (b["D"] * b["Lc"])[:, None] * (np.arange(5) > B11.index(d["k0"]))[None, :]]
    pv = E.PROV[ri]
    dums = ([np.repeat((np.arange(5) == j)[None, :].astype(float), len(ri), 0) for j in range(1, 5)] if fe == "N" else
            [((pv == p_)[:, None] * (np.arange(5) == j)[None, :]).astype(float) for p_ in np.unique(pv) for j in range(1, 5)])
    dm = lambda A: (A - A.mean(1, keepdims=True)).ravel()            # noqa: E731
    X = np.column_stack([dm(A) for A in regs + dums])
    yv = dm(E.Y[ri])
    Fd = g81["Fit"](X, yv, np.repeat(E.KAB[ri], 5), [SEED_WB, 999000 + (fe == "P")])
    Fb = BlockFit([b], [SEED_WB, 999000 + (fe == "P")])
    a = np.zeros(b["p"])
    a[b["names"].index(("D", d["pos1"]))] = 1.0
    rd, rb_ = Fd.single(a), Fb.single(a)
    s_ = E.Sampel(ep_c, rows=np.isin(np.arange(N), ri))
    Afull = []
    for A in regs:
        Z = np.zeros((N, 5))
        Z[ri] = A
        Afull.append(s_.dm(Z, fe))
    b0 = np.linalg.lstsq(np.column_stack(Afull), s_.yt[fe], rcond=None)[0]
    e1 = max(abs(rd[k] - rb_[k]) for k in ("b", "se_kab", "p_wcb", "lo_wcb", "hi_wcb"))
    e2 = float(np.abs(Fb.b[:b["ns"]] - b0).max())
    cek(f"C6 {ep_c} spec {'1' if fe == 'N' else '2'}: BlockFit = dense p81 Fit (b, SE, p WCB, CI WCB of D x pos1) and slopes = FWL with both FE partialled (max |diff|)",
        f"{e1:.1e}; FWL {e2:.1e}", e1 < 1e-9 and e2 < 1e-8)

# ── estimation ───────────────────────────────────────────────────────────────────────────────────────────────
GRP = {"H": [d["id"] for d in EPI if d["pos1"] != 2021], "C": [d["id"] for d in EPI if d["pos1"] == 2021], "S": [d["id"] for d in EPI]}
note("kelompok", {k: len(v) for k, v in GRP.items()}, "H = sesudah pertama bukan 2021 (KEPALA); C = sesudah pertama 2021; S = semua")
SPEK = {"N": "1 FE satuan x episode + gelombang x episode", "P": "2 FE satuan x episode + provinsi x gelombang x episode"}
RATA, JNT, PER, LOO = [], [], [], []


def evt(b: dict, w: int) -> int:
    return B11.index(w) - B11.index(b["k0"])


def ringkas(F: BlockFit, var: str, grp: str, fe: str, eps_used: list):
    """Equal-weight means over the episodes of the fit: headline (pos1), every event time, delta, gamma; joint tests."""
    items = []
    k_by_e = {}
    for k, x in enumerate(F.bl):
        b = x["src"]
        for nm in b["names"]:
            if nm[0] == "D":
                k_by_e.setdefault(evt(b, nm[1]), []).append((k, nm))
    for e in sorted(k_by_e):
        sel = k_by_e[e]
        lab = (("KEPALA: " if grp == "H" else "") + "rata-rata b sesudah pertama (e = +1)") if e == 1 else ("lead" if e < 0 else "lag")
        items.append((f"D x waktu peristiwa e = {e:+d}", e, sel, lab))
    for nm, lab in ((("DLpost", None), "heterogenitas: D x L_c x post"), (("Nl", None), "gamma Ñ^lain")):
        items.append((lab, "", [(k, nm) for k in range(len(F.bl))], lab))
    for est, e, sel, lab in items:
        a = np.zeros(F.p)
        for k, nm in sel:
            a[F.col(k, nm)] = 1.0 / len(sel)
        res = F.single(a)
        wv = "; ".join(f"{F.bl[k]['src']['ep']} {nm[1] if nm[1] else ''}".strip() for k, nm in sel)
        memuat21 = any(nm[0] == "D" and nm[1] == 2021 for k, nm in sel)
        RATA.append(dict(varian=var, kelompok=grp, spek=SPEK[fe], estimand=est, waktu_peristiwa=e, jenis=lab, b=res["b"], bintang=E.bintang(res["p_wcb"]),
                         p_wcb=res["p_wcb"], lo_wcb=res["lo_wcb"], hi_wcb=res["hi_wcb"], se_kab=res["se_kab"], p_t_kab=res["p_t_kab"], lo_t=res["lo_t"],
                         hi_t=res["hi_t"], n_episode=len(sel), n_episode_regresi=len(F.bl), n_kab=F.G, n_obs=F.nobs,
                         n_satuan_episode=sum(x["src"]["n"] for x in F.bl), episode_gelombang=wv, memuat_2021="ya" if memuat21 else ""))
        log.info(f"  [{var} | {grp} | spec {fe}] {est}: b {res['b']:+.4f} {E.bintang(res['p_wcb']):3s} p_wcb {res['p_wcb']:.3f} "
                 f"CI wcb [{res['lo_wcb']:.3f}; {res['hi_wcb']:.3f}] se {res['se_kab']:.4f} p_t {res['p_t_kab']:.3f} (episodes {len(sel)}, kab {F.G})")
    # joint pre-trend tests
    leads = [(k, nm) for e in k_by_e if e < 0 for k, nm in k_by_e[e]]
    negs = sorted(e for e in k_by_e if e < 0)
    for uji, rows_ in (("semua lead episode = 0", [[(k, nm)] for k, nm in leads]),
                       ("semua rata-rata lead per e = 0", [k_by_e[e] for e in negs])):
        if not rows_:
            JNT.append(dict(varian=var, kelompok=grp, spek=SPEK[fe], uji=uji, q=0, wald=np.nan, p_wcb=np.nan, p_F=np.nan, bintang="", n_kab=F.G,
                            n_episode_regresi=len(F.bl), ket="tidak ada lead"))
            continue
        R = np.zeros((len(rows_), F.p))
        for i, sel in enumerate(rows_):
            for k, nm in sel:
                R[i, F.col(k, nm)] = 1.0 / len(sel)
        jt = F.joint(R)
        JNT.append(dict(varian=var, kelompok=grp, spek=SPEK[fe], uji=uji, **{k_: jt[k_] for k_ in ("q", "wald", "p_wcb", "p_F")}, bintang=E.bintang(jt["p_wcb"]),
                        n_kab=F.G, n_episode_regresi=len(F.bl), ket=jt["ket"]))
        log.info(f"  [{var} | {grp} | spec {fe}] joint {uji}: q {jt['q']} Wald {jt['wald']:.3f} p_wcb {jt['p_wcb']:.3f} p_F {jt['p_F']:.3f}")
    pd.DataFrame(RATA).to_csv(OUT / "p84_1_rata.csv", index=False)
    pd.DataFrame(JNT).to_csv(OUT / "p84_2_uji_bersama.csv", index=False)


FITS = {}
for var in VAR:
    for grp, eps in GRP.items():
        if not eps:
            note(f"kelompok {grp} ({var})", "kosong", "tidak ada episode")
            continue
        for fe in ("N", "P"):
            F, skip = fit(eps, var, fe, f"{var} {grp} spek {fe}")
            if F is None:
                continue
            FITS[var, grp, fe] = F
            ringkas(F, var, grp, fe, eps)
            log.info(f"part {var} {grp} spec {fe} written ({time.time() - T_START:.0f} s)")

# D116c check: a joint test with q = 1 gives the same WCB p as the single-coefficient test (same weights)
Fq = FITS["utama", "H", "N"]
a = np.zeros(Fq.p)
a[Fq.col(0, ("D", Fq.bl[0]["src"]["pos1"]))] = 1.0
pq1, ps = Fq.joint(a[None, :])["p_wcb"], Fq.p_single(a)
cek("C7b joint WCB test with q = 1 = single-coefficient WCB p (D116c)", f"{pq1:.4f} vs {ps:.4f}", abs(pq1 - ps) < 1e-12)
# checks on the stacked fits: episode coefficients equal the one-episode fits; group H spec 1 = per block
F = FITS["utama", "S", "N"]
e_ = max(float(np.abs(x["b"] - np.linalg.solve(x["src"]["Ag"].sum(0), x["src"]["Xy"].sum(0))).max()) for x in F.bl)
cek("C7 stacked episode coefficients = one-episode coefficients (group S, spec 1; max |diff|)", f"{e_:.1e}", e_ < 1e-10)

# ── per episode (main variant) ───────────────────────────────────────────────────────────────────────────────
for d in EPI:
    for fe in ("N", "P"):
        b = blok(d["id"], "utama", fe)
        if fe == "P" and b["nprov"] <= 1:
            note(f"{d['id']} spek 2 per episode", "tidak dijalankan", "wilayah satu provinsi (spek 2 = spek 1 untuk blok ini)")
            continue
        if len(b["kab"]) < 2:
            note(f"{d['id']} spek {'1' if fe == 'N' else '2'} per episode", "tidak dijalankan", f"wilayah hanya {len(b['kab'])} kabupaten (SE klaster dan WCB tidak terdefinisi)")
            continue
        F_, skip = fit([d["id"]], "utama", fe, f"per episode {d['id']} spek {fe}")
        if F_ is None:
            continue
        for nm in b["names"]:
            a = np.zeros(F_.p)
            a[F_.col(0, nm)] = 1.0
            res = F_.single(a)
            jenis = ("kontrol" if nm[0] == "Nl" else "heterogenitas" if nm[0] == "DLpost" else "lead" if nm[1] < d["k0"] else "lag")
            koef = {"Nl": "gamma Ñ^lain", "DLpost": "D x L_c x post"}.get(nm[0], f"D x {nm[1]}")
            PER.append(dict(episode=d["id"], gempa_terbesar=d["nama"], spek=SPEK[fe], koef=koef, waktu_peristiwa=evt(b, nm[1]) if nm[0] == "D" else "", jenis=jenis,
                            kepala="ya" if nm == ("D", d["pos1"]) else "", b=res["b"], bintang=E.bintang(res["p_wcb"]), p_wcb=res["p_wcb"], lo_wcb=res["lo_wcb"],
                            hi_wcb=res["hi_wcb"], se_kab=res["se_kab"], p_t_kab=res["p_t_kab"], n_kab=F_.G, n_satuan=b["n"], n_prov=b["nprov"], k0=d["k0"],
                            sesudah_pertama=d["pos1"]))
        leads = [nm for nm in b["names"] if nm[0] == "D" and nm[1] < d["k0"]]
        if leads:
            R = np.zeros((len(leads), F_.p))
            for i, nm in enumerate(leads):
                R[i, F_.col(0, nm)] = 1.0
            jt = F_.joint(R)
            JNT.append(dict(varian="utama", kelompok=f"per episode {d['id']}", spek=SPEK[fe], uji="semua lead = 0", **{k_: jt[k_] for k_ in ("q", "wald", "p_wcb", "p_F")},
                            bintang=E.bintang(jt["p_wcb"]), n_kab=F_.G, n_episode_regresi=1, ket=jt["ket"]))
    pd.DataFrame(PER).to_csv(OUT / "p84_3_per_episode.csv", index=False)
    pd.DataFrame(JNT).to_csv(OUT / "p84_2_uji_bersama.csv", index=False)
    log.info(f"part per-episode {d['id']} written ({time.time() - T_START:.0f} s)")

# ── leave one episode out (group H, headline) ────────────────────────────────────────────────────────────────
if len(GRP["H"]) < 2:
    note("buang-satu-episode", "tidak dijalankan", "kelompok H memuat kurang dari dua episode")
else:
    for fe in ("N", "P"):
        for out_ep in GRP["H"]:
            eps = [e for e in GRP["H"] if e != out_ep]
            F_, skip = fit(eps, "utama", fe, f"buang {out_ep} spek {fe}")
            a = np.zeros(F_.p)
            for k, x in enumerate(F_.bl):
                a[F_.col(k, ("D", x["src"]["pos1"]))] = 1.0 / len(F_.bl)
            res = F_.single(a)
            LOO.append(dict(spek=SPEK[fe], episode_dibuang=out_ep, gempa_dibuang=EPD[out_ep]["nama"], b=res["b"], bintang=E.bintang(res["p_wcb"]), p_wcb=res["p_wcb"],
                            lo_wcb=res["lo_wcb"], hi_wcb=res["hi_wcb"], se_kab=res["se_kab"], p_t_kab=res["p_t_kab"], n_episode=len(F_.bl), n_kab=F_.G, n_obs=F_.nobs))
            log.info(f"  LOO spec {fe} without {out_ep}: b {res['b']:+.4f} p_wcb {res['p_wcb']:.3f} CI [{res['lo_wcb']:.3f}; {res['hi_wcb']:.3f}] kab {F_.G}")
            pd.DataFrame(LOO).to_csv(OUT / "p84_4_buang_satu.csv", index=False)
note("model dan seed wild bootstrap", "; ".join(f"{m['model']}: {m['tag']} seed {m['seed']} episode {m['n_episode']} kab {m['n_kab']} obs {m['n_obs']}" for m in MODS),
     f"Webb enam titik, {NB} ulangan, WCR")

with pd.option_context("display.width", 330, "display.max_columns", 30, "display.max_rows", 500, "display.max_colwidth", 46):
    log.info("means:\n" + pd.DataFrame(RATA)[["varian", "kelompok", "spek", "estimand", "b", "bintang", "p_wcb", "lo_wcb", "hi_wcb", "se_kab", "p_t_kab",
                                               "n_episode", "n_kab"]].assign(spek=lambda x: x.spek.str[:1]).round(4).to_string(index=False))
    log.info("joint tests:\n" + pd.DataFrame(JNT).assign(spek=lambda x: x.spek.str[:1]).round(4).to_string(index=False))
    if LOO:
        log.info("leave one out:\n" + pd.DataFrame(LOO).drop(columns=["gempa_dibuang"]).assign(spek=lambda x: x.spek.str[:1]).round(4).to_string(index=False))

# ── Stata cross-check: reghdfe + boottest on group H, spec 1 ─────────────────────────────────────────────────
FH = FITS["utama", "H", "N"]
frames = []
for k, x in enumerate(FH.bl):
    b = x["src"]
    d = EPD[b["ep"]]
    n = b["n"]
    post = (np.arange(5) > B11.index(b["k0"])).astype(float)
    frames.append(pd.DataFrame({"ep": k + 1, "k0": b["k0"], "pos1": b["pos1"], "ue": np.repeat(np.arange(n) + 100000 * (k + 1), 5), "wave": np.tile(B11, n),
                                "y": E.Y[b["ri"]].ravel(), "kab": np.repeat(E.KAB[b["ri"]].astype(int), 5), "d": np.repeat(b["D"], 5),
                                "nl": d["Nl"][b["ri"]].ravel(), "dlp": ((b["D"] * b["Lc"])[:, None] * post[None, :]).ravel()}))
tmp = SCR / "p84_cek_satuan.dta"
pd.concat(frames, ignore_index=True).to_stata(tmp, write_index=False)
out_st = SCR / "p84_cek_stata.csv"
if out_st.exists():
    out_st.unlink()
cmd = [STATA, "-b", "do", f'"{HERE / "p84b_boottest_cek.do"}"', str(tmp), str(out_st), str(NB), "1" if SMOKE else "0", str(len(FH.bl))]
subprocess.run(cmd, cwd=str(SCR), check=True)
tmp.unlink()
note("berkas satuan sementara cek Stata", "dihapus", str(tmp))
ST = pd.read_csv(out_st)
CMP, mx_b, rat, mx_p = [], 0.0, [], 0.0
for r_ in ST.itertuples():
    if r_.var == "kepala":
        a = np.zeros(FH.p)
        for k, x in enumerate(FH.bl):
            a[FH.col(k, ("D", x["src"]["pos1"]))] = 1.0 / len(FH.bl)
        py = [r for r in RATA if r["varian"] == "utama" and r["kelompok"] == "H" and r["spek"].startswith("1") and r["waktu_peristiwa"] == 1][0]
        pyb, pyse, pyp = py["b"], py["se_kab"], py["p_wcb"]
        pyp_ge, pyp_gt, seri = FH.p_ties(a)
        assert abs(pyp_ge - pyp) < 1e-12
    else:
        parts = r_.var.removesuffix("_b").split("_")
        kind, k, w = parts[0], int(parts[1]) - 1, parts[2] if len(parts) == 3 else None
        nm = ("D", int(w)) if kind == "x" else ("Nl", None) if kind == "n" else ("DLpost", None)
        a = np.zeros(FH.p)
        a[FH.col(k, nm)] = 1.0
        pyb, pyse = float(a @ FH.b), float(np.sqrt(FH.vcov(a[None, :])[0, 0]))
        pyp = FH.p_single(a) if np.isfinite(r_.p_boot) else np.nan
        pyp_ge, pyp_gt, seri = FH.p_ties(a) if np.isfinite(r_.p_boot) else (np.nan, np.nan, np.nan)
    mx_b = max(mx_b, abs(pyb - r_.b))
    rat.append(r_.se / pyse)
    if np.isfinite(r_.p_boot):
        pb = (pyp_gt + r_.p_boot) / 2
        mx_p = max(mx_p, abs(pyp_gt - r_.p_boot) / np.sqrt(max(2 * pb * (1 - pb) / NB, 1 / NB ** 2)))
    CMP.append(dict(var=r_.var, b_py=pyb, b_stata=r_.b, se_py=pyse, se_stata=r_.se, p_wcb_py=pyp, p_wcb_py_tanpa_seri=pyp_gt, pangsa_seri=seri,
                    p_wcb_stata=r_.p_boot))
CMPdf = pd.DataFrame(CMP)
log.info("Stata cross-check:\n" + CMPdf.round(5).to_string(index=False))
cek("C8 Stata reghdfe coefficients (group H, spec 1, all slopes and the headline lincom) = python (max |diff|)", f"{mx_b:.1e} over {len(CMP)} values", mx_b < 1e-6)
cek("C9 Stata SE / python SE (reghdfe small-sample factor only)", f"{min(rat):.5f} to {max(rat):.5f}", 0.99 < min(rat) and max(rat) < 1.01)
cek("C10 boottest WCR Webb p vs python p without ties (D116b; headline and b_pos1 of every H episode; max |diff| in Monte Carlo SD units)", f"{mx_p:.2f}",
    mx_p < 4.0, "dua aliran bobot berbeda; toleransi 4 SD Monte Carlo; p utama tetap menghitung seri")
CMPdf.to_csv(OUT / "p84_5_cek_silang.csv", index=False)
note("cek silang Stata (ringkas)", f"p WCB kepala: python {CMPdf[CMPdf['var'] == 'kepala'].p_wcb_py.iloc[0]:.3f}, boottest {CMPdf[CMPdf['var'] == 'kepala'].p_wcb_stata.iloc[0]:.3f}",
     f"maks selisih p (semua yang diuji boottest) {np.nanmax(np.abs(CMPdf.p_wcb_py - CMPdf.p_wcb_stata)):.3f}")
out_st.unlink()
TD.cleanup()
for f in ("0_episode", "1_rata", "2_uji_bersama", "3_per_episode", "4_buang_satu", "5_cek_silang", "catatan", "cek"):
    if (OUT / f"p84_{f}.csv").exists():
        log.info(f"output p84_{f}.csv  sha256 {K.sha256(OUT / f'p84_{f}.csv')}")
log.info(f"# done (D116) in {time.time() - T_START:.0f} s")
