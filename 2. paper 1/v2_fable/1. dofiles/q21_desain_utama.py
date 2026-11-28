"""
q21_desain_utama.py  (v2_fable; deviations D139/D139a calendar, D140 design, D142 population; logged BEFORE this code)
-------------------
Main design after the external assessment of 28 Nov 2026: q18 (index 3, exact P6 recentring, RI) with
  D139  calendar: GK sequences on the catalogue extended by the ComCat buffer to 2026-11-27 (members after the 2024
        enumeration weigh zero in the actual history and count when a permutation moves them into the window);
        sequences headed at or after the 2024 enumeration are never permuted; quake times in local time (WIB/WITA/WIT of
        the unit with the largest kernel PGA); enumeration dates read as local midnight.
  D142  PU 2010 populations from the precise digitisation q12b (PU040 = 7,545 MAIN; ladder 0.20/0.25/0.30 g).
  D140  comparators: KRB PVMBG high, GSHAP 1999 (top 7,545 located balanced units by unit GSHAP PGA, q12c), U0.
        Processes: P6 (heads >= 2011 enumeration; seed 20261303) for all populations; P6-2015 (heads >= 2015-01-01;
        seed 20261304) for PU040 and KRB; P6 tanpa Palu (the M7.5 2018-09-28 sequence held fixed; seed 20261305) for
        PU040, KRB, GSHAP, U0. IV confidence sets by test inversion on a -40..40 SD grid (step 0.01).
        T6: does KRB-high predict the recentred exposure from sequences headed 2011-04..2014-12 (sequence identity
        fixed, dates permuted), within province x PU 2010 v2 class? RI p from the P6 draws; >= 2015 sequences as placebo.
Modes: Q21_SMOKE=1 (10 draws); Q21_REPRO=1 (D139 off, q12 populations, 10 draws: b_rf of PU040 and KRB must equal q18).
Usage : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q21_desain_utama.py"
Output: 5. output/tables/q21[_smoke|_repro]/q21_*.csv; 2. log/q21_desain_utama[_smoke|_repro].log
"""
import glob
import os
import re
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

HERE = Path(__file__).resolve().parent
import sys  # noqa: E402
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

REPRO = os.environ.get("Q21_REPRO", "0") == "1"
BUF_END = pd.Timestamp("2026-11-28")
TZ = {**{p_: 7 for p_ in (11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 31, 32, 33, 34, 35, 36, 61, 62)},
      **{p_: 8 for p_ in (51, 52, 53, 63, 64, 65, 71, 72, 73, 74, 75, 76)},
      **{p_: 9 for p_ in (81, 82, 91, 92, 94, 95, 96, 97)}}

# ── D139a: buffered catalogue (patched into the shared module before the q18 front runs) ─────────────────────────
_katalog0 = U.katalog


def katalog_buf(folder):
    E = _katalog0(folder)
    if Path(folder).name == "usgs_comcat_m45_lebar":
        B = _katalog0(U.K.INPUT / "usgs_comcat_m45_lebar_penyangga")
        E = pd.concat([E, B], ignore_index=True).drop_duplicates("id").sort_values("time").reset_index(drop=True)
    return E


def kernel_katalog_buf(E):
    """As p73_umum.kernel_katalog, but the catalogue runs to the buffer end (D139a) before GK."""
    E5 = E[(E.mag >= 5.0) & (E.time >= U.T0) & (E.time < BUF_END)].sort_values("time").reset_index(drop=True)
    with tempfile.TemporaryDirectory() as td:
        ns = dict(np=np, pd=pd, glob=glob, zipfile=zipfile, rasterio=rasterio, E=E5, SCR=Path(td), INP=U.K.INPUT)
        for pat in (r"^SLABS = \[.*\]$", r"^DD_INTERF, DD_INTRA, NOSLAB_CRUST = .*$"):
            exec(re.search(pat, U.P12, re.M).group(0), ns)
        exec(compile(U.P12[U.P12.index("SCR.mkdir(parents=True, exist_ok=True)"):U.P12.index('log.info(f"quakes {len(E):,}: with a slab model')],
                     "p12_zone_regime", "exec"), ns)
    nsg = dict(np=np, E=E5)
    exec(compile(U.P14[U.P14.index("mag, tdays = E.mag.to_numpy()"):U.P14.index('sz = E.groupby("seq").size()')], "p14_gk", "exec"), nsg)
    E5["tq"] = ((E5.time.to_numpy() - np.datetime64(U.T0)) / np.timedelta64(1, "D")).astype(float)
    E5["luar_kotak_lama"] = ~(E5.latitude.between(*U.KOTAK_LAMA["lat"]) & E5.longitude.between(*U.KOTAK_LAMA["lon"]))
    return E5


if not REPRO:
    U.katalog, U.kernel_katalog = katalog_buf, kernel_katalog_buf


def local_shift(KER, prov):
    """D139b: hours to add to each quake's UTC time = time zone of the unit with the largest kernel PGA (UTC+7 if none)."""
    KC = KER.tocsc()
    tzu = np.array([TZ[int(p_)] for p_ in prov], float)
    out = np.full(KER.shape[1], 7.0)
    for j in range(KER.shape[1]):
        a, b = KC.indptr[j], KC.indptr[j + 1]
        if b > a:
            out[j] = tzu[KC.indices[a + np.argmax(KC.data[a:b])]]
    return out


# ── the q18 front (units, kernel, P6 machinery, traits, populations, Pop) with the D139/D142/D140 replacements ──────
Q18 = (HERE / "q18_populasi_predetermined.py").read_text()
SRC = Q18[:Q18.index("PO = {k: Pop(m) for k, m in MASK.items()}")]
POP_OLD = SRC[SRC.index('HZ = pd.read_parquet(CLEAN / "q12_hazard_pu2010_satuan.parquet")'):SRC.index("\n\nclass Pop:")]
POP_NEW = '''HZ = pd.read_parquet(CLEAN / "q12b_hazard_pu2010_satuan.parquet").drop(columns=["balanced", "prov"]).rename(columns=lambda c: c.replace("hz2_ge", "hz_ge"))
GSH = pd.read_parquet(CLEAN / "q12c_gshap_satuan.parquet")[["unit11_id", "gshap_pga_satuan"]]
PP = (POP[["unit11_id", "prov", "kab", "krb_tinggi"]].merge(HZ, on="unit11_id", how="left", validate="1:1")
      .merge(GSH, on="unit11_id", how="left", validate="1:1"))
assert len(PP) == N and (PP.unit11_id.to_numpy() == POP.unit11_id.to_numpy()).all()
K_U0, K_MAIN, K_KRB = "U0 seluruh Indonesia", "PU040 PU 2010 v2 >= 0,40 g (UTAMA)", "KRB PVMBG tinggi (pembanding)"
K_GS = "GSHAP 1999 teratas (pembanding)"
MASK = {K_U0: np.ones(N, bool)}
for a in ("020", "025", "030", "040"):
    MASK[K_MAIN if a == "040" else f"PU{a} PU 2010 v2 >= 0,{a[1:]} g"] = (PP[f"hz_ge{a}"] == 1).to_numpy()
MASK[K_KRB] = (PP.krb_tinggi == 1).to_numpy()
_gv = PP.gshap_pga_satuan.to_numpy()
cek("C4b every U0 unit has a GSHAP value", int(np.isnan(_gv).sum()), not np.isnan(_gv).any())
_thr = np.sort(_gv)[::-1][int(MASK[K_MAIN].sum()) - 1]
MASK[K_GS] = _gv >= _thr
note("GSHAP", f"ambang {_thr:.4f} g (satuan ke-{int(MASK[K_MAIN].sum()):,}); populasi {int(MASK[K_GS].sum()):,} (seri ikut)")
for k, m in MASK.items():
    note("populasi", f"{k}: {int(m.sum()):,} satuan")
cek("C3 KRB population size = q06/q16 (18,819)", int(MASK[K_KRB].sum()), int(MASK[K_KRB].sum()) == 18819)
cek("C4 PU 0.40 v2 population size = D142 (7,545)", int(MASK[K_MAIN].sum()), int(MASK[K_MAIN].sum()) == 7545)'''
REPL = {
    'SMOKE = os.environ.get("Q18_SMOKE", "0") == "1"': 'SMOKE = os.environ.get("Q21_SMOKE", "0") == "1" or REPRO',
    'SUF = "_smoke" if SMOKE else ""': 'SUF = "_repro" if REPRO else ("_smoke" if SMOKE else "")',
    'log = K.get_log("q18_populasi_predetermined" + SUF)': 'log = K.get_log("q21_desain_utama" + SUF)',
    'OUT = TAB / f"q18{SUF}"': 'OUT = TAB / f"q21{SUF}"',
    'pd.DataFrame(CEK).to_csv(OUT / "q18_cek.csv", index=False)': 'pd.DataFrame(CEK).to_csv(OUT / "q21_cek.csv", index=False)',
    'GRID = np.round(np.arange(-12.0, 8.0 + 1e-9, 0.005), 3)': 'GRID = np.round(np.arange(-40.0, 40.0 + 1e-9, 0.01), 2)',
    'tq, seq, zones, heads = ME["tq"], ME["seq"], ME["zones"], ME["heads"]':
        'tq, seq, zones, heads = ME["tq"], ME["seq"], ME["zones"], ME["heads"]\n'
        'TQ_UTC = tq.copy()\n'
        'SHIFT_H = np.zeros(len(tq)) if REPRO else local_shift(KER, POP.prov.to_numpy())\n'
        'tq = tq + SHIFT_H / 24.0',
    'GRP6 = [ix[th[ix] >= EN11] for ix in GRP0]': 'EN24 = EN[-1]\nGRP6 = [ix[(th[ix] >= EN11) & (th[ix] < EN24)] for ix in GRP0]',
    'if P17.exists() and not SMOKE:': 'if P17.exists() and REPRO:',
}
if not REPRO:
    REPL[POP_OLD] = POP_NEW
assert all(SRC.count(a) == 1 for a in REPL), [a[:70] for a in REPL if SRC.count(a) != 1]
for a, b in REPL.items():
    SRC = SRC.replace(a, b)
exec(compile(SRC, "q18_front_q21", "exec"), globals())
if REPRO:
    K_GS = None
log.info(f"D139/D140/D142: q18 front executed (REPRO={REPRO}); q18 log and outputs untouched")
SEEDS = {"P6": 20261303, "P6-2015": 20261304, "P6 tanpa Palu": 20261305}
DAY0 = pd.Timestamp("1990-01-01")


def day(s):
    return float((pd.Timestamp(s) - DAY0).days)


# ═════ D139 diagnostics (no outcome) ════════════════════════════════════════════════════════════════════════════
qtime = DAY0 + pd.to_timedelta(TQ_UTC, unit="D")
n_after = int((TQ_UTC >= EN24 - 1).sum())
hm_ = EM.mag.to_numpy()[heads]
Tgk = np.where(hm_ >= 6.5, 10 ** (0.032 * hm_ + 2.7389), 10 ** (0.5409 * hm_ - 0.547))
open_h = (th + Tgk > day(BUF_END) if not REPRO else th + Tgk > EN24) & (th >= EN11) & (th < EN24)
note("D139a katalog", f"{NQ:,} gempa M>=5 di katalog indeks (sesudah awal pencacahan 2024: {n_after:,}); rangkaian dipermutasi P6 {len(H6):,}",
     f"jendela GK masih melewati akhir katalog: {int(open_h.sum()):,}")
mem_after = np.isin(hpos, H6) & (TQ_UTC >= EN24)
note("D139a anggota", f"anggota rangkaian P6 sesudah 2024-05-02 (dulu terpotong): {int(mem_after.sum()):,} gempa di "
     f"{len(np.unique(hpos[mem_after])):,} rangkaian")
cross = []
for c_ in cB:
    d_ = EN[c_]
    m_ = (TQ_UTC < d_) & (tq >= d_)
    cross.append(int(m_.sum()))
note("D139b waktu lokal", f"geser jam: {dict(zip(*np.unique(SHIFT_H, return_counts=True)))}",
     f"gempa yang pindah melewati tanggal pencacahan karena waktu lokal (per gelombang 2011-2024): {cross}")


# ═════ processes ═════════════════════════════════════════════════════════════════════════════════════════════════
def groups(lo, excl=()):
    gr = [ix[(th[ix] >= lo) & (th[ix] < EN24) & ~np.isin(ix, excl)] for ix in GRP0]
    return [ix for ix in gr if len(ix) > 1]


def draw(gr, rng):
    hs = th.copy()
    for ix in gr:
        hs[ix] = th[rng.permutation(ix)]
    return hs[hpos] + offset


hdate = DAY0 + pd.to_timedelta(th, unit="D")
palu = np.flatnonzero((hdate.strftime("%Y-%m-%d") == "2018-09-28") & (hmag >= 7.4))
ALLP = [k for k in MASK]
if REPRO:
    PROC = {"P6": dict(gr=GRP6, pops=[K_MAIN, K_KRB, K_U0])}
else:
    cek("Palu head unique (M>=7.4 on 2018-09-28)", f"{len(palu)} ({[ME['label'][h] for h in palu]})", len(palu) == 1)
    EN15 = day("2015-01-01")
    PROC = {"P6": dict(gr=GRP6, pops=ALLP),
            "P6-2015": dict(gr=groups(EN15), pops=[K_MAIN, K_KRB]),
            "P6 tanpa Palu": dict(gr=groups(EN11, palu), pops=[K_MAIN, K_KRB, K_GS, K_U0])}
for pn, P in PROC.items():
    P["EW"] = EW6 if pn == "P6" else ew_perm(P["gr"], wf)
    P["MU"] = MU if pn == "P6" else np.asarray(KER @ P["EW"], float)
    e_ = float(np.abs(P["MU"][:, 0] - G[:, 0]).max())
    cek(f"C1 {pn}: 2011 stock fixed (mu = G in 2011)", f"{e_:.1e}", e_ < 1e-9)
    note("proses", f"{pn}: {sum(len(ix) for ix in P['gr']):,} rangkaian dipermutasi di {len(P['gr'])} zona; populasi {len(P['pops'])}")

PO = {k: Pop(m) for k, m in MASK.items() if k is not None}
PRE = {}
for pn, P in PROC.items():
    for k in P["pops"]:
        p = PO[k]
        for sp in SPECS:
            for sn, c in SAMP.items():
                PJ = {"gamma_t S0": p.ctrl([p.s0], sp, c), "kovariat2011_t": p.ctrl(p.cov, sp, c)}
                for v in VAR:
                    def res(a, v=v, PJ=PJ):
                        if v == "dasar":
                            return a
                        Ct, Mi = PJ[v]
                        return a - Ct @ (Mi @ (Ct.T @ a))
                    PRE[pn, k, sp, sn, v] = dict(y=res(p.fe(p.y[:, c], sp).ravel()), x=res(p.fe(G[p.m][:, c] / p.sd, sp).ravel()),
                                                 z=res(p.fe((G[p.m] - P["MU"][p.m])[:, c] / p.sd, sp).ravel()), res=res)
            if pn == "P6":
                PRE[pn, k, sp, "lead"] = dict(y=p.fe(p.y[:, LEADC], sp).ravel(),
                                              z=np.column_stack([p.fe((G[p.m] - MU[p.m])[:, LEADC] / p.sd, sp).ravel(),
                                                                 p.fe((FL[p.m] - MUF[p.m])[:, LEADC] / p.sdf, sp).ravel()]))
        if pn == "P6":
            RR = np.column_stack([p.pwd(np.column_stack([cv] * 4)) for cv in p.cov])
            p.RR, p.RRi = RR, np.linalg.inv(RR.T @ RR)


def bal(p, zp):
    c_ = p.RRi @ (p.RR.T @ zp)
    return c_, float(zp @ (p.RR @ c_))


# ── T6 setup: sequence-identity masks and the within-cell design (U0, KRB defined) ─────────────────────────────────
if not REPRO:
    EN15 = day("2015-01-01")
    seqA = np.isin(hpos, H6[(th[H6] >= EN11) & (th[H6] < EN15)])
    seqB = np.isin(hpos, H6[th[H6] >= EN15])
    kcls = np.digitize(PP.hz2_pga_satuan.to_numpy(), [0.05, .1, .15, .2, .25, .3, .4, .5, .6])
    t6m = ~np.isnan(PP.krb_tinggi.to_numpy().astype(float)) & ~np.isnan(PP.hz2_pga_satuan.to_numpy())
    cell = pd.factorize(pd.Series(PP.prov.astype(str).to_numpy()) + "_" + pd.Series(kcls.astype(str)))[0][t6m]
    sdU0 = G.std(ddof=1)

    def dm(v):
        return v - (np.bincount(cell, v) / np.bincount(cell))[cell]
    kt = dm(PP.krb_tinggi.to_numpy().astype(float)[t6m])
    gi6 = pd.factorize(PP.kab.astype(str).to_numpy()[t6m])[0]

    def t6stat(zc):
        zb = dm((zc[t6m][:, 1:] / sdU0).mean(1))
        return float(kt @ zb / (kt @ kt)), zb

    T6O = {nm_: t6stat(np.asarray(KER @ ((wf(tq) - EW6) * msk[:, None]), float)) for nm_, msk in (("2011-2014", seqA), ("2015+", seqB))}
    T6D = {nm_: [] for nm_ in T6O}

# ═════ draws ══════════════════════════════════════════════════════════════════════════════════════════════════════
ST, STL, STB, STP = {}, {}, {}, {}
for pn, P in PROC.items():
    rng = np.random.default_rng(SEEDS[pn])
    for b in range(NRI):
        t = draw(P["gr"], rng)
        W_ = wf(t)
        Gs = np.asarray(KER @ W_, float)
        if pn == "P6":
            Fs = np.asarray(KER @ wlead(t), float)
            if not REPRO:
                for nm_, msk in (("2011-2014", seqA), ("2015+", seqB)):
                    T6D[nm_].append(t6stat(np.asarray(KER @ ((W_ - EW6) * msk[:, None]), float))[0])
        for k in P["pops"]:
            p = PO[k]
            Zd = (Gs[p.m] - P["MU"][p.m]) / p.sd
            if pn == "P6":
                Fd = (Fs[p.m] - MUF[p.m]) / p.sdf
                cb_, ssb_ = bal(p, p.pwd(Zd[:, 1:]))
                STB.setdefault(k, []).append(np.r_[cb_, ssb_])
                STP.setdefault(k, []).append(Zd[:, 1:].mean(0))
            for sp in SPECS:
                for sn, c in SAMP.items():
                    zb = p.fe(Zd[:, c], sp).ravel()
                    for v in VAR:
                        d = PRE[pn, k, sp, sn, v]
                        zr = d["res"](zb)
                        ST.setdefault((pn, k, sp, sn, v), []).append((zr @ d["y"], zr @ d["x"], zr @ zr))
                if pn == "P6":
                    Zl = np.column_stack([p.fe(Zd[:, LEADC], sp).ravel(), p.fe(Fd[:, LEADC], sp).ravel()])
                    STL.setdefault((k, sp), []).append(np.linalg.lstsq(Zl, PRE[pn, k, sp, "lead"]["y"], rcond=None)[0])
        if (b + 1) % 100 == 0 or SMOKE:
            log.info(f"  draws {pn}: {b + 1}/{NRI}, {time.time() - T_START:.0f} s")
ST, STL, STB, STP = ({kk: np.array(v) for kk, v in D_.items()} for D_ in (ST, STL, STB, STP))
exec(compile(Q18[Q18.index("def cl_se(X, e, gi):"):Q18.index("# ═════ design checks: balance and process")], "q18_inference", "exec"), globals())

# ═════ results ════════════════════════════════════════════════════════════════════════════════════════════════════
RA = []
for pn, P in PROC.items():
    for k in P["pops"]:
        p = PO[k]
        for sp in SPECS:
            for sn, c in SAMP.items():
                for v in VAR:
                    d = PRE[pn, k, sp, sn, v]
                    z, y, x = d["z"], d["y"], d["x"]
                    A = ST[pn, k, sp, sn, v]
                    b_rf, b_iv = (z @ y) / (z @ z), (z @ y) / (z @ x)
                    se_rf = cl_se(z, y - b_rf * z, np.repeat(p.gi, len(c)))[0]
                    pv, lo, hi, conn, edge = ci_inv(z @ y, z @ x, A[:, 0], A[:, 1])
                    RA.append(dict(proses=pn, populasi=k, spek=sp, sampel=sn, varian=v, b_rf=b_rf, se_rf_kab=se_rf,
                                   p_ri_rf=ptwo(A[:, 0] / A[:, 2], b_rf), ri_q95=float(np.quantile(np.abs(A[:, 0] / A[:, 2]), 0.95)),
                                   mde_80=2.8 * float(np.std(A[:, 0] / A[:, 2], ddof=1)),
                                   b_iv=b_iv, pi=(z @ x) / (z @ z), p_ri_iv_b0=float(pv[np.argmin(np.abs(GRID))]),
                                   ci_iv_bawah=lo, ci_iv_atas=hi, ci_tersambung=conn, ci_batas_grid=edge,
                                   sd_g=p.sd, b_rf_per_g=b_rf / p.sd, rata_y=p.y[:, c].mean(), pct_rata=100 * b_rf / p.y[:, c].mean(),
                                   n_satuan=p.n, n_kab=int(p.gi.max() + 1), n_tarikan=NRI))
DA = pd.DataFrame(RA)
DA.to_csv(OUT / "q21_1_hasil.csv", index=False)
MAIN = DA[(DA.spek == 2) & (DA.varian == "dasar")].copy()
MAIN.to_csv(OUT / "q21_0_utama.csv", index=False)
log.info("MAIN TABLE (spec 2, base; all processes):\n" + MAIN[["proses", "populasi", "sampel", "b_rf", "se_rf_kab", "p_ri_rf", "mde_80",
         "b_iv", "ci_iv_bawah", "ci_iv_atas", "ci_batas_grid", "pct_rata", "n_satuan", "n_kab"]].round(4).to_string(index=False))

if REPRO:
    Q = pd.read_csv(TAB / "q18" / "q18_1_hasil.csv")
    for k18, k21 in (("PU040 PU 2010 >= 0,40 g (UTAMA)", K_MAIN), ("KRB PVMBG tinggi (pembanding)", K_KRB), ("U0 seluruh Indonesia", K_U0)):
        for sn in SAMP:
            a = Q[(Q.populasi == k18) & (Q.spek == 2) & (Q.sampel == sn) & (Q.varian == "dasar")].b_rf.iloc[0]
            b_ = DA[(DA.populasi == k21) & (DA.spek == 2) & (DA.sampel == sn) & (DA.varian == "dasar")].b_rf.iloc[0]
            cek(f"R1 reproduction of q18 b_rf ({k18}, {sn})", f"{b_:.8f} vs {a:.8f}", abs(a - b_) < 1e-6)
    log.info(f"# done REPRO in {time.time() - T_START:.0f} s")
    raise SystemExit(0)

RL = []
for k in PROC["P6"]["pops"]:
    p = PO[k]
    for sp in SPECS:
        dl = PRE["P6", k, sp, "lead"]
        bo = np.linalg.lstsq(dl["z"], dl["y"], rcond=None)[0]
        se = cl_se(dl["z"], dl["y"] - dl["z"] @ bo, np.repeat(p.gi, len(LEADC)))
        D_ = STL[k, sp]
        for j, nm in enumerate(("G (stok)", "F (lead)")):
            RL.append(dict(populasi=k, spek=sp, regresor=nm, b_per_sd=bo[j], se_kab=se[j], p_ri=ptwo(D_[:, j], bo[j]),
                           rata_y=p.y[:, LEADC].mean(), n_satuan=p.n))
DL = pd.DataFrame(RL)
DL.to_csv(OUT / "q21_2_lead.csv", index=False)
log.info("LEAD (P6, waves 2011-2021):\n" + DL.round(4).to_string(index=False))

RB, RP = [], []
for k in PROC["P6"]["pops"]:
    p = PO[k]
    zp = p.pwd(((G[p.m] - MU[p.m]) / p.sd)[:, 1:])
    c_, ssf = bal(p, zp)
    e = zp - p.RR @ c_
    gi4 = np.repeat(p.gi, 4)
    ng = gi4.max() + 1
    Sg = np.column_stack([np.bincount(gi4, p.RR[:, j] * e, minlength=ng) for j in range(p.RR.shape[1])])
    se = np.sqrt(np.diag(p.RRi @ (Sg.T @ Sg) @ p.RRi * ng / (ng - 1)))
    bd = STB[k]
    for j, nm_ in enumerate(p.covn):
        RB.append(dict(populasi=k, kovariat=nm_, koef=c_[j], se_kab=se[j], p_ri=ptwo(bd[:, j], c_[j]),
                       r2=ssf / (zp @ zp), p_ri_gabungan=float((bd[:, -1] >= ssf - 1e-12).mean())))
    mo = ((G[p.m] - MU[p.m]) / p.sd)[:, 1:].mean(0)
    dp = STP[k]
    zs = (dp - dp.mean(0)) / dp.std(0, ddof=1)
    jo = float((((mo - dp.mean(0)) / dp.std(0, ddof=1)) ** 2).sum())
    for j, w in enumerate(B11[1:]):
        RP.append(dict(populasi=k, gelombang=w, rata_z_teramati=mo[j], p_ri=ptwo(dp[:, j] - dp[:, j].mean(), mo[j] - dp[:, j].mean()),
                       p_ri_gabungan=float(((zs ** 2).sum(1) >= jo - 1e-12).mean())))
pd.DataFrame(RB).to_csv(OUT / "q21_3_seimbang.csv", index=False)
pd.DataFrame(RP).to_csv(OUT / "q21_4_proses.csv", index=False)
log.info("BALANCE (P6):\n" + pd.DataFrame(RB).round(4).to_string(index=False))
log.info("PROCESS TEST (P6):\n" + pd.DataFrame(RP).round(4).to_string(index=False))

R6 = []
for nm_, (bo, zb) in T6O.items():
    d_ = np.array(T6D[nm_])
    se = cl_se(kt, zb - bo * kt, gi6)[0]
    R6.append(dict(komponen=f"rangkaian {nm_}", koef_krb_tinggi=bo, se_kab=se, p_ri=ptwo(d_, bo), sd_tarikan=float(d_.std(ddof=1)),
                   n_satuan=int(t6m.sum()), n_sel=int(len(np.unique(cell)))))
D6 = pd.DataFrame(R6)
D6.to_csv(OUT / "q21_5_t6_krb.csv", index=False)
log.info("T6 (KRB-high on recentred exposure by sequence period; province x PU v2 class FE; per SD of U0 stock):\n" + D6.round(5).to_string(index=False))

# per-sequence decomposition (P6), via the q18 code
DEC = Q18[Q18.index("# ═════ per-sequence decomposition"):Q18.index("# reproduction of D134 P6 (KRB) in the full run")]
DEC = DEC.replace("for k in (K_MAIN, K_U0, K_KRB):", "for k in (K_MAIN, K_KRB, K_GS, K_U0):").replace('OUT / "q18_6_rangkaian.csv"', 'OUT / "q21_6_rangkaian.csv"')
exec(compile(DEC, "q18_decomposition", "exec"), globals())
log.info(f"# done (D139/D140/D142) in {time.time() - T_START:.0f} s")
