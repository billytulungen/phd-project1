"""
p81a_d112.py  (v2_fable; deviations D112 and D112a, logged BEFORE this code; EXPLORATORY; main estimation unchanged)
------------
Per-quake dose event studies for three pre-COVID episodes whose first post-quake census is not 2021.
Wide catalogue, candidate A, 17,505 KRB 4 units, schedule v2, seven waves 2005-2024, y = 100 x mass fight
(p04_ide3_krb_B05.dta, as p79b), province corrected (D109). Missing y2008 (97 units) leaves the sample as unit-waves.
  Episodes (Gardner-Knopoff sequences of the wide catalogue, id = column seq):
     E1 Bengkulu 2007 (seq 6108 M8.4, 6125 M7.9), k0 = 2005; E2 Padang 2009 + Mentawai 2010 (7081, 7444), k0 = 2008;
     E3 Pidie Jaya 2016 (9158), k0 = 2014.
  Region: units with max Allen MMI_hat >= 4 over the quakes of the episode's sequences.
  Dose  : D_i = sum over those quakes of max(0, MMI_hat - 5), no decay (= column sums of the kernel KA).
  Model : y_it = a_i + l_t + sum_{k != k0} b_k D_i 1{t = k} + g Ntil_other_it + e;
          Ntil_other = (N_other - mu_other) / SD(N); N on seven waves as ukur7 of p79b (executed from its source)
          with the episode's quakes removed; mu from S3, 2,000 draws, seed 20261210.
          Spec 1: unit + wave FE; spec 2: unit + province x wave FE (only if the region spans > 1 province).
  Stack : unit x episode and wave x episode FE, episode-specific slopes; stacked coefficient at event time e =
          equal-weight mean of the episode coefficients present at e; clusters = kabupaten pooled across episodes.
  Inference: kabupaten-clustered SE (CR1, G/(G-1)) with t(G-1) (complement); wild cluster restricted bootstrap,
          Webb weights, 999 reps (main p, stars), CI by test inversion; joint Wald pre-trend test. Unit FE (nested in
          kabupaten) are partialled out; wave (or province x wave) FE enter as dummies so that every bootstrap draw
          re-estimates them (the first full run partialled them out once, which mis-scaled the bootstrap scores; found
          by the boottest cross-check and corrected before the reported run).
  Cross-check: Stata 19 reghdfe + boottest on E2 and E3 spec 1 (p81b_boottest_cek.do) with a temporary unit file
          in the scratchpad, deleted afterwards.
Output: 5. output/tables/p81_{0_deskripsi,1_episode,2_tumpuk,3_uji_bersama,catatan,cek}.csv (aggregates only);
        2. log/p81a_d112.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p81a_d112.py"   (smoke: P81_SMOKE=1 P81_OUT=dir)
"""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse, stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p76_umum as E  # noqa: E402
import p77_umum as E7  # noqa: E402

K, U, N, EN, HALF, T_MULAI = E.K, E.U, E.N, E.EN, E.HALF, E.T_MULAI
SMOKE = os.environ.get("P81_SMOKE", "0") == "1"
log = K.get_log("p81a_d112" + ("_smoke" if SMOKE else ""))
NMU, NB = 2000, (49 if SMOKE else 999)
SEED_MU, SEED_WB = 20261210, 20261213
OUT = Path(os.environ["P81_OUT"]) if SMOKE else K.TAB
SCR = Path("/private/tmp/claude-501/-Users-billytulungen/d88d0e90-4801-48ea-82d4-2fcefd110620/scratchpad/p81")
SCR.mkdir(parents=True, exist_ok=True)
STATA = "/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp"
W7 = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
NW7 = 7
WEBB = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])
CEK, NOTE = [], []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "p81_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=nilai, keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")
    pd.DataFrame(NOTE).to_csv(OUT / "p81_catatan.csv", index=False)


def bintang(p: float) -> str:
    return E.bintang(p)


log.info(f"EXPLORATORY (D112/D112a): {E.NQ:,} quakes, {N:,} units; mu {NMU}, wild bootstrap {NB}; smoke={SMOKE}")
KOR = E7.koreksi_provinsi()
cek("C0 province correction of D109", str(KOR), KOR["n_dikoreksi"] == 9 and (E.PROV != 0).all())

# ── episodes: sequences of the wide catalogue ──────────────────────────────────────────────────────────────
EL = E.EL
EPI = {"E1": dict(nama="Bengkulu 2007", seq=[6108, 6125], heads=[("2007-09-12", 8.4), ("2007-09-12", 7.9)], k0=2005, pos1=2008),
       "E2": dict(nama="Padang 2009 + Mentawai 2010", seq=[7081, 7444], heads=[("2009-09-30", 7.6), ("2010-10-25", 7.8)], k0=2008, pos1=2011),
       "E3": dict(nama="Pidie Jaya 2016", seq=[9158], heads=[("2016-12-06", 6.5)], k0=2014, pos1=2018)}
seqcol = EL.seq.to_numpy()
for ep, d in EPI.items():
    ok = all(EL.time.iloc[s].strftime("%Y-%m-%d") == dt and abs(EL.mag.iloc[s] - m) < 1e-9 and seqcol[s] == s for s, (dt, m) in zip(d["seq"], d["heads"]))
    d["q"] = np.flatnonzero(np.isin(seqcol, d["seq"]))
    rng_t = EL.time.iloc[d["q"]]
    cek(f"C1 {ep} head quakes of sequences {d['seq']} (date UTC, magnitude)", f"{len(d['q'])} quakes M>=5, {rng_t.min():%Y-%m-%d} to {rng_t.max():%Y-%m-%d}", ok)
    for s in d["seq"]:
        qs = EL[seqcol == s]
        note(f"{ep} rangkaian seq {s}", int(len(qs)), f"kepala M{EL.mag.iloc[s]:.1f} {EL.time.iloc[s]:%Y-%m-%d %H:%M} UTC; gempa {qs.time.min():%Y-%m-%d} s.d. {qs.time.max():%Y-%m-%d}; "
             f"M maks susulan {qs.mag.drop(s).max() if len(qs) > 1 else float('nan'):.1f}; gempa pada/sesudah sensus sesudah pertama ({d['pos1']}) "
             f"{int((qs.tq.to_numpy() >= EN[W7.index(d['pos1'])]).sum())}")

# ── region and dose ────────────────────────────────────────────────────────────────────────────────────────
KA = E.KA.tocsc()
for ep, d in EPI.items():
    sub = EL.iloc[d["q"]].reset_index(drop=True)
    mmax, dose = np.full(N, -np.inf), np.zeros(N)
    for jq, R, ma in U.pasangan(E.S["lat_r"], E.S["lon_r"], sub, E.ipe):
        mmax = np.maximum(mmax, ma.max(1))
        dose += np.where(ma > U.THR, ma - U.THR, 0.0).sum(1)
    dk = np.asarray(KA[:, d["q"]].sum(1)).ravel()
    cek(f"C2 {ep} dose by direct Allen computation = column sums of KA (max |diff|)", f"{np.abs(dose - dk).max():.1e}", np.abs(dose - dk).max() < 1e-9)
    late = d["q"][EL.tq.to_numpy()[d["q"]] >= EN[W7.index(d["pos1"])]]
    dl = np.asarray(KA[:, late].sum(1)).ravel() if len(late) else np.zeros(N)
    d["rows"], d["D"], d["mmax"] = mmax >= 4.0, dk, mmax
    r = d["rows"]
    note(f"{ep} pangsa dosis dari gempa pada/sesudah sensus sesudah pertama {d['pos1']}", f"{dl[r].sum() / max(dk[r].sum(), 1e-300):.4f}",
         f"gempa itu {len(late)}; satuan wilayah yang dosisnya berubah bila gempa itu dibuang {int((dl[r] > 0).sum())}")

# ── N on seven waves with and without the episode quakes (ukur7 of p79b, executed from its source) ──────────
P79B = (HERE / "p79b_uji_pratren.py").read_text()
SEG = P79B[P79B.index("def ukur7(t"):P79B.index("OBS = ukur7(tq)")]
DEC7 = np.r_[np.nan, 2.0 ** (-(EN[1:] - EN[:-1]) / 365.25 / HALF)]


def bind_ukur7(KK):
    ns = dict(np=np, w_gmpe=E.w_gmpe, HALF=HALF, EN=EN, T_MULAI=T_MULAI, KA=KK, N=N, NW7=NW7, DEC7=DEC7)
    exec(compile(SEG, "p79b_ukur7", "exec"), ns)
    return ns["ukur7"]


UK = {"semua": bind_ukur7(E.KA)}
for ep, d in EPI.items():
    m = np.ones(E.NQ)
    m[d["q"]] = 0.0
    UK[ep] = bind_ukur7((E.KA @ sparse.diags(m)).tocsr())
OBSN = {k: f(E.tq)["N"] for k, f in UK.items()}
P74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet", columns=["uid", "wave", "N", "mu_N"])
piv = lambda c: P74.pivot(index="uid", columns="wave", values=c).reindex(index=E.S["uid"], columns=E.B11).to_numpy()   # noqa: E731
e_ = float(np.abs(OBSN["semua"][:, 2:] - piv("N")).max())
cek("C3 seven-wave N (all quakes) on 2011-2024 = p74 (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
rng, MUN = np.random.default_rng(SEED_MU), {k: np.zeros((N, NW7)) for k in UK}
for b in range(NMU):
    t = E.DRAW["S3"](rng)
    for k, f in UK.items():
        MUN[k] += f(t)["N"]
    if (b + 1) % 500 == 0:
        log.info(f"  mu (seven waves; all and without each episode): {b + 1}/{NMU}")
for k in MUN:
    MUN[k] /= NMU
e_ = float(np.abs(MUN["semua"][:, 2:] - piv("mu_N")).max())
cek("C4 mu N (all quakes) on 2011-2024 = p74 (max |diff|)", f"{e_:.1e}", e_ < 1e-9)
SDN = OBSN["semua"][:, 2:].std(ddof=1)
note("skala Ñ^lain", f"{SDN:.6f}", "SD(N) teramati 2011-2024 semua satuan (ddof 1), skala utama p79b")
for ep in EPI:
    EPI[ep]["Nl"] = (OBSN[ep] - MUN[ep]) / SDN

# ── outcome on seven waves ─────────────────────────────────────────────────────────────────────────────────
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
Y7 = B05.pivot(index="uid", columns="wave", values="y").reindex(index=E.S["uid"], columns=W7).to_numpy(float)
OBS7 = ~np.isnan(Y7)
cek("C5 y of B05 on 2011-2024 = main outcome; missing only in 2008 (97 units)", f"missing {int((~OBS7).sum())}, in 2008 {int((~OBS7[:, 1]).sum())}",
    np.abs(Y7[:, 2:] - E.Y).max() == 0 and int((~OBS7).sum()) == 97 and int((~OBS7[:, 1]).sum()) == 97)

# ── descriptives ───────────────────────────────────────────────────────────────────────────────────────────
DS = []
QS = [0.10, 0.25, 0.50, 0.75, 0.90, 0.99]
for ep, d in EPI.items():
    r, D = d["rows"], d["D"][d["rows"]]
    pos = D[D > 0]
    row = dict(episode=ep, nama=d["nama"], rangkaian=" ".join(map(str, d["seq"])), n_gempa=len(d["q"]), k0=d["k0"], sesudah_pertama=d["pos1"],
               n_satuan=int(r.sum()), n_kab=len(np.unique(E.KAB[r])), n_prov=len(np.unique(E.PROV[r])), n_satuan_gelombang=int(OBS7[r].sum()),
               n_y2008_kosong=int((~OBS7[r, 1]).sum()), pangsa_dosis_nol=float((D == 0).mean()), n_dosis_positif=int(len(pos)),
               mmi_maks_p50=float(np.median(d["mmax"][r])), mmi_maks_maks=float(d["mmax"][r].max()), dosis_rata=float(D.mean()), dosis_maks=float(D.max()))
    for q in QS:
        row[f"dosis_p{int(100 * q)}"] = float(np.quantile(D, q))
    for q in QS:
        row[f"dosis_pos_p{int(100 * q)}"] = float(np.quantile(pos, q)) if len(pos) else np.nan
    for j, w in enumerate(W7):
        row[f"rata_y_{w}"] = float(np.nanmean(Y7[r, j]))
    DS.append(row)
DSdf = pd.DataFrame(DS)
DSdf.to_csv(OUT / "p81_0_deskripsi.csv", index=False)
with pd.option_context("display.width", 300, "display.max_columns", 60):
    log.info("descriptives:\n" + DSdf.T.to_string())
ov = EPI["E1"]["rows"] & EPI["E2"]["rows"]
note("tumpang tindih wilayah", f"E1∩E2 {int(ov.sum())}, E1∩E3 {int((EPI['E1']['rows'] & EPI['E3']['rows']).sum())}, E2∩E3 {int((EPI['E2']['rows'] & EPI['E3']['rows']).sum())}",
     "satuan muncul di lebih dari satu episode pada versi tumpuk")


# ── estimation and wild cluster restricted bootstrap ───────────────────────────────────────────────────────
class Fit:
    """OLS on FE-partialled data with kabupaten clusters; WCR (Webb) tests of linear restrictions R b = r."""

    def __init__(self, X: np.ndarray, y: np.ndarray, g: np.ndarray, seed: list):
        self.X, self.y = X, y
        self.g = np.unique(g, return_inverse=True)[1]
        self.G, self.p = int(self.g.max()) + 1, X.shape[1]
        cs = lambda v: np.bincount(self.g, v, minlength=self.G)   # noqa: E731
        self.Ag = np.zeros((self.G, self.p, self.p))
        for i in range(self.p):
            for j in range(i, self.p):
                self.Ag[:, i, j] = self.Ag[:, j, i] = cs(X[:, i] * X[:, j])
        self.Xy = np.column_stack([cs(X[:, i] * y) for i in range(self.p)])
        self.XtXi = np.linalg.inv(self.Ag.sum(0))
        self.b = self.XtXi @ self.Xy.sum(0)
        sc = self.Xy - self.Ag @ self.b
        self.fac = self.G / (self.G - 1)
        self.V = self.XtXi @ (sc.T @ sc) @ self.XtXi * self.fac
        self.W = np.random.default_rng(seed).choice(WEBB, size=(self.G, NB))
        self.tq = stats.t.ppf(0.975, self.G - 1)

    def _boot(self, R: np.ndarray, r: np.ndarray):
        """Bootstrap Wald statistics (q x q CRVE) under R b = r, null imposed."""
        XR = self.XtXi @ R.T
        br = self.b - XR @ np.linalg.solve(R @ XR, R @ self.b - r)
        d = self.Xy - self.Ag @ br                                       # G x p scores of the restricted residuals
        dl = self.XtXi @ (d.T @ self.W)                                  # p x B: beta* - beta_r
        M = R @ self.XtXi                                                # q x p
        MA = np.einsum("qi,gij->gqj", M, self.Ag)                        # G x q x p
        P = -np.einsum("gqj,jb->gbq", MA, dl) + self.W[:, :, None] * (d @ M.T)[:, None, :]   # G x B x q: projected bootstrap scores
        num = R @ dl                                                     # q x B
        if R.shape[0] == 1:
            return num[0] / np.sqrt(self.fac * (P[:, :, 0] ** 2).sum(0))
        Vb = self.fac * np.einsum("gbi,gbj->bij", P, P)
        return np.einsum("bi,bi->b", num.T, np.linalg.solve(Vb, num.T[:, :, None])[:, :, 0])

    def p_single(self, a: np.ndarray, r: float = 0.0) -> float:
        se = float(np.sqrt(a @ self.V @ a))
        t0 = (a @ self.b - r) / se
        tb = self._boot(a[None, :], np.array([r]))
        return float((np.abs(tb) >= abs(t0) * (1 - 1e-12)).mean())

    def single(self, a: np.ndarray) -> dict:
        bh, se = float(a @ self.b), float(np.sqrt(a @ self.V @ a))
        p = self.p_single(a)
        lo, hi = self.ci_inv(a, bh, se)
        return dict(b=bh, se_kab=se, p_t_kab=float(2 * stats.t.sf(abs(bh / se), self.G - 1)), lo_t=bh - self.tq * se, hi_t=bh + self.tq * se,
                    p_wcb=p, lo_wcb=lo, hi_wcb=hi, n_kab=self.G)

    def ci_inv(self, a, bh, se, alpha=0.05):
        out = []
        for s in (-1.0, 1.0):
            inn, outr = bh, None
            for k in range(1, 81):                                     # up to 20 SE on each side, step SE/4
                r = bh + s * k * se / 4
                if self.p_single(a, r) < alpha:
                    outr = r
                    break
                inn = r
            if outr is None:
                out.append(np.nan)
                continue
            for _ in range(30):
                mid = (inn + outr) / 2
                if self.p_single(a, mid) < alpha:
                    outr = mid
                else:
                    inn = mid
            out.append((inn + outr) / 2)
        return out[0], out[1]

    def joint(self, R: np.ndarray) -> dict:
        Rb = R @ self.b
        Wd = float(Rb @ np.linalg.solve(R @ self.V @ R.T, Rb))
        wb = self._boot(R, np.zeros(R.shape[0]))
        q = R.shape[0]
        return dict(q=q, wald=Wd, p_wcb=float((wb >= Wd * (1 - 1e-12)).mean()), p_F=float(stats.f.sf(Wd / q, q, self.G - 1)), n_kab=self.G)


def unit_dm_v(s_, v: np.ndarray) -> np.ndarray:
    """Unit demeaning of a vector over the observed unit-waves of the sample."""
    return v - (np.bincount(s_._ui, v) / np.bincount(s_._ui))[s_._ui]


def unit_dm(s_, A: np.ndarray) -> np.ndarray:
    return unit_dm_v(s_, A[np.ix_(s_.rows, s_.cols)][s_.obs].astype(float))


def chk_dm(s_, v: np.ndarray, fe: str) -> float:
    """Largest unit mean and largest wave (or province x wave) mean of a demeaned vector."""
    ui, gi = s_._ui, (s_._gN if fe == "N" else s_._gP)
    m1 = np.abs(np.bincount(ui, v) / np.bincount(ui)).max()
    cnt = np.bincount(gi)
    m2 = np.abs(np.bincount(gi, v)[cnt > 0] / cnt[cnt > 0]).max()
    return float(max(m1, m2))


RES, JNT, MOD, BLOK = [], [], [], {}
nmod = 0
for ep, d in EPI.items():
    r, D, k0 = d["rows"], d["D"], d["k0"]
    keys, regs = [], []
    for j, w in enumerate(W7):
        if w == k0:
            continue
        A = np.zeros((N, NW7))
        A[:, j] = D
        keys.append(w)
        regs.append(A)
    regs.append(d["Nl"])
    s_ = E.Sampel(f"{ep}", rows=r, cols=list(range(NW7)), obs=OBS7, y=np.where(OBS7, Y7, np.nan))
    nprov = len(np.unique(E.PROV[r]))
    for sp, fe in (("1 FE satuan + gelombang", "N"), ("2 FE satuan + provinsi x gelombang", "P")):
        if fe == "P" and nprov <= 1:
            note(f"{ep} spek 2", "tidak dijalankan", "wilayah satu provinsi")
            continue
        nmod += 1
        X0 = np.column_stack([s_.dm(A, fe) for A in regs])             # FWL reference: all FE partialled out
        y0 = s_.dm(np.where(OBS7, Y7, 0.0), fe)                        # unobserved cells are never read (obs mask)
        e_ = max(chk_dm(s_, y0, fe), max(chk_dm(s_, X0[:, c], fe) for c in range(X0.shape[1])))
        cek(f"C6 {ep} spec {sp[0]}: demeaned y and regressors have zero unit and cell means (max |mean|)", f"{e_:.1e}", e_ < 1e-8)
        # estimation design: unit FE (nested in kabupaten) partialled out; wave or province x wave FE as dummies, so that the
        # wild bootstrap re-estimates them in every draw (as boottest does with non-nested effects)
        cell = s_._gN if fe == "N" else s_._gP
        cu = np.unique(cell)
        grp = cell // NW7 if fe == "P" else np.zeros_like(cell)          # province (spec 2) or one group (spec 1)
        drop = {int(cell[grp == g_].min()) for g_ in np.unique(grp)}     # reference cell: first wave of each group
        DUM = np.column_stack([(cell == c_).astype(float) for c_ in cu if int(c_) not in drop])
        X = np.column_stack([unit_dm(s_, A) for A in regs] + [unit_dm_v(s_, DUM[:, j]) for j in range(DUM.shape[1])])
        yt = unit_dm(s_, np.where(OBS7, Y7, 0.0))
        gi = E.KAB[r][s_._ui]
        F = Fit(X, yt, gi, [SEED_WB, nmod])
        b0 = np.linalg.lstsq(X0, y0, rcond=None)[0]
        e_ = float(np.abs(F.b[:len(regs)] - b0).max())
        cek(f"C6b {ep} spec {sp[0]}: coefficients with FE dummies = FWL coefficients (max |diff|); dummies {DUM.shape[1]}, rank ok",
            f"{e_:.1e}", e_ < 1e-8 and np.linalg.matrix_rank(X) == X.shape[1])
        MOD.append(dict(model=nmod, episode=ep, spek=sp, seed=f"[{SEED_WB}, {nmod}]", n_obs=len(yt), n_kab=F.G))
        if fe == "N":
            BLOK[ep] = dict(X=X, y=yt, kab=gi, keys=keys, b=F.b.copy())
        for c, w in enumerate(keys + ["Nl"]):
            a = np.zeros(F.p)
            a[c] = 1.0
            res = F.single(a)
            jenis = "kontrol" if w == "Nl" else ("lead" if w < k0 else "lag")
            ket = []
            if w == d["pos1"]:
                ket.append("KEPALA: gelombang sesudah pertama")
            if w == 2021:
                ket.append("2021 (dilaporkan, bukan efek pertama)")
            RES.append(dict(episode=ep, nama=d["nama"], spek=sp, koef="gamma Ñ^lain (per SD N)" if w == "Nl" else f"D x {w}", gelombang="" if w == "Nl" else w,
                            waktu_peristiwa="" if w == "Nl" else W7.index(w) - W7.index(k0), jenis=jenis, **{k_: res[k_] for k_ in ("b",)}, bintang=bintang(res["p_wcb"]),
                            **{k_: v for k_, v in res.items() if k_ != "b"}, n_satuan=int(r.sum()), n_obs=len(yt), n_prov=nprov, rata_y=s_.ybar, k0=k0,
                            keterangan="; ".join(ket)))
            log.info(f"  {ep} {sp[:1]} {RES[-1]['koef']}: b {res['b']:+.4f} se {res['se_kab']:.4f} p_wcb {res['p_wcb']:.3f} p_t {res['p_t_kab']:.3f} "
                     f"CI wcb [{res['lo_wcb']:.3f}; {res['hi_wcb']:.3f}]")
        leads = [c for c, w in enumerate(keys) if w < k0]
        if leads:
            R = np.zeros((len(leads), F.p))
            for i, c in enumerate(leads):
                R[i, c] = 1.0
            jt = F.joint(R)
            JNT.append(dict(episode=ep, spek=sp, uji="semua lead = 0", lead=" ".join(str(keys[c]) for c in leads), **jt, bintang=bintang(jt["p_wcb"]), n_satuan=int(r.sum())))
        else:
            JNT.append(dict(episode=ep, spek=sp, uji="semua lead = 0", lead="tidak ada (k0 = 2005)", q=0, wald=np.nan, p_wcb=np.nan, p_F=np.nan, n_kab=F.G,
                            bintang="", n_satuan=int(r.sum())))
    pd.DataFrame(RES).to_csv(OUT / "p81_1_episode.csv", index=False)
    pd.DataFrame(JNT).to_csv(OUT / "p81_3_uji_bersama.csv", index=False)
    log.info(f"part {ep} written")

# ── stacked: block-diagonal episode designs, pooled kabupaten clusters, equal-weight means by event time ──────
nmod += 1
Xs, ys, gs, cols = [], [], [], []
ptot = sum(BLOK[ep]["X"].shape[1] for ep in EPI)
off = 0
for ep in EPI:
    Bk = BLOK[ep]
    Xb = np.zeros((len(Bk["y"]), ptot))
    Xb[:, off:off + Bk["X"].shape[1]] = Bk["X"]
    Xs.append(Xb), ys.append(Bk["y"]), gs.append(Bk["kab"])
    for c, w in enumerate(Bk["keys"] + ["Nl"]):
        cols.append(dict(ep=ep, w=w, col=off + c, e=None if w == "Nl" else W7.index(w) - W7.index(EPI[ep]["k0"])))
    off += Bk["X"].shape[1]
FS = Fit(np.vstack(Xs), np.concatenate(ys), np.concatenate(gs), [SEED_WB, nmod])
e_ = float(np.abs(FS.b - np.concatenate([BLOK[ep]["b"] for ep in EPI])).max())
cek("C7 stacked episode coefficients = per-episode spec 1 coefficients (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
MOD.append(dict(model=nmod, episode="tumpuk E1-E3", spek="1 FE satuan x episode + gelombang x episode", seed=f"[{SEED_WB}, {nmod}]", n_obs=len(FS.y), n_kab=FS.G))
CD = pd.DataFrame(cols)
TS = []
nst = sum(int(EPI[ep]["rows"].sum()) for ep in EPI)
ev = sorted(CD.e.dropna().unique().astype(int))
for e in ev:
    sel = CD[CD.e == e]
    a = np.zeros(FS.p)
    a[sel.col.to_numpy()] = 1.0 / len(sel)
    res = FS.single(a)
    wv = "; ".join(f"{r_.ep} {r_.w}" for r_ in sel.itertuples())
    ket = []
    if e == 1:
        ket.append("KEPALA: gelombang sesudah pertama")
    if (sel.w == 2021).any():
        ket.append("memuat 2021")
    TS.append(dict(waktu_peristiwa=e, jenis="lead" if e < 0 else "lag", episode_gelombang=wv, n_episode=len(sel), b=res["b"], bintang=bintang(res["p_wcb"]),
                   **{k_: v for k_, v in res.items() if k_ != "b"}, n_satuan_episode=nst, n_obs=len(FS.y), keterangan="; ".join(ket)))
    log.info(f"  stacked e={e:+d} ({wv}): b {res['b']:+.4f} se {res['se_kab']:.4f} p_wcb {res['p_wcb']:.3f} p_t {res['p_t_kab']:.3f} CI wcb [{res['lo_wcb']:.3f}; {res['hi_wcb']:.3f}]")
pd.DataFrame(TS).to_csv(OUT / "p81_2_tumpuk.csv", index=False)
neg = [e for e in ev if e < 0]
R = np.zeros((len(neg), FS.p))
for i, e in enumerate(neg):
    sel = CD[CD.e == e]
    R[i, sel.col.to_numpy()] = 1.0 / len(sel)
jt = FS.joint(R)
JNT.append(dict(episode="tumpuk E1-E3", spek="1", uji="semua lead rata-rata = 0", lead=" ".join(f"e={e}" for e in neg), **jt, bintang=bintang(jt["p_wcb"]), n_satuan=nst))
pd.DataFrame(JNT).to_csv(OUT / "p81_3_uji_bersama.csv", index=False)
note("model dan seed wild bootstrap", "; ".join(f"{m['model']}: {m['episode']} spek {m['spek'][:1]} seed {m['seed']} obs {m['n_obs']} kab {m['n_kab']}" for m in MOD),
     f"Webb enam titik, {NB} ulangan, WCR")

with pd.option_context("display.width", 330, "display.max_columns", 30, "display.max_rows", 200, "display.max_colwidth", 50):
    log.info("per episode:\n" + pd.DataFrame(RES)[["episode", "spek", "koef", "jenis", "b", "bintang", "p_wcb", "lo_wcb", "hi_wcb", "se_kab", "p_t_kab", "n_satuan", "n_kab"]]
             .round(4).to_string(index=False))
    log.info("stacked:\n" + pd.DataFrame(TS).drop(columns=["n_satuan_episode"]).round(4).to_string(index=False))
    log.info("joint pre-trend tests:\n" + pd.DataFrame(JNT).round(4).to_string(index=False))

# ── Stata cross-check: reghdfe + boottest on E2 and E3 spec 1 ──────────────────────────────────────────────
tmp = SCR / "p81_cek_satuan.dta"
frames = []
for ep in ("E2", "E3"):
    d = EPI[ep]
    ri = np.flatnonzero(d["rows"])
    for j, w in enumerate(W7):
        m = OBS7[ri, j]
        f = pd.DataFrame({"ep": int(ep[1]), "u": ri[m], "wave": w, "y": Y7[ri[m], j], "kab": E.KAB[ri[m]].astype(int), "nl": d["Nl"][ri[m], j]})
        for w2 in W7:
            f[f"d{w2}"] = d["D"][ri[m]] * (w2 == w)
        frames.append(f)
pd.concat(frames, ignore_index=True).to_stata(tmp, write_index=False)
out_st = SCR / "p81_cek_stata.csv"
if out_st.exists():
    out_st.unlink()
cmd = [STATA, "-b", "do", f'"{HERE / "p81b_boottest_cek.do"}"', str(tmp), str(out_st), str(NB), "1" if SMOKE else "0"]
subprocess.run(cmd, cwd=str(SCR), check=True)
tmp.unlink()
note("berkas satuan sementara cek Stata", "dihapus", str(tmp))
ST = pd.read_csv(out_st)
RD = pd.DataFrame(RES)
RD = RD[RD.spek.str.startswith("1") & RD.episode.isin(["E2", "E3"])]
mx_b, mx_p, rat = 0.0, 0.0, []
CMP = []
for r_ in ST.itertuples():
    ep = f"E{int(r_.ep)}"
    koef = "gamma Ñ^lain (per SD N)" if r_.var == "nl" else f"D x {r_.var[1:]}"
    py = RD[(RD.episode == ep) & (RD.koef == koef)].iloc[0]
    mx_b = max(mx_b, abs(py.b - r_.b))
    pb = (py.p_wcb + r_.p_boot) / 2
    mx_p = max(mx_p, abs(py.p_wcb - r_.p_boot) / np.sqrt(max(2 * pb * (1 - pb) / NB, 1 / NB ** 2)))
    rat.append(r_.se / py.se_kab)
    CMP.append(dict(episode=ep, koef=koef, b_py=py.b, b_stata=r_.b, se_py=py.se_kab, se_stata=r_.se, p_wcb_py=py.p_wcb, p_wcb_stata=r_.p_boot))
log.info("Stata cross-check:\n" + pd.DataFrame(CMP).round(5).to_string(index=False))
cek("C8 Stata reghdfe coefficients = python (max |diff|)", f"{mx_b:.1e}", mx_b < 1e-6)
cek("C9 Stata SE / python SE (reghdfe small-sample factor sqrt((n-1)/(n-k)) only)", f"{min(rat):.5f} to {max(rat):.5f}", 0.99 < min(rat) and max(rat) < 1.01)
cek("C10 boottest WCR Webb p vs python p (max |diff| in Monte Carlo SD units, SD = sqrt(2 p (1 - p) / B))", f"{mx_p:.2f}", mx_p < 4.0,
    "dua aliran bobot berbeda; toleransi 4 SD Monte Carlo")
out_st.unlink()

for f in ("0_deskripsi", "1_episode", "2_tumpuk", "3_uji_bersama", "catatan", "cek"):
    log.info(f"output p81_{f}.csv  sha256 {K.sha256(OUT / f'p81_{f}.csv')}")
log.info("# done (D112)")
