"""
q20_mekanisme_susenas.py  (v2_fable; deviation D138, logged BEFORE this code; EXPLORATORY until the PAP is amended)
------------------------
Susenas mechanism tests (village ID) under the D136 design: index 3 (GMPE-ensemble PGA, reference rock), exact P6 mu
(only sequences that start on or after the 2011 PODES enumeration are permuted), populations of q18 (U1 = PU 2010
>= 0.40 g MAIN, U0 all located balanced units, KRB comparator). Families and reading rules of PAP v5 (sections 3.2, 6):
  M1 lexp, kerja_share, tani_share, food_share   M2 bs_any, bs_pkh, bs_kks, bs_bpnt   M3 migran_kab_share (2012-2021)
  V  V1 bencana_alami and V2 bencana_trauma (Kor 2017 cross-section, 12-month component, province FE), V3 lantai_tanah,
     atap_rapuh, rumah_milik (panel)
Susenas village x year aggregates (s01, D86a) are linked to 2011 units by (link_wave, code) through the q01 crosswalk
and averaged to unit x year with weights = households answering. Reference dates as PAP v5: 1 March t; 2012-2014 mean
of 1 Mar / 1 Jun / 1 Sep / 1 Dec. Years 2012-2024. Model y_it = a_i + d_{p(i)t} + b z_it (spec 2 MAIN; spec 1 = year FE),
exact FWL for the unbalanced panel, unweighted, district-clustered SE beside RI. Lead placebo F = quakes in the 12
months after the last reference date, recentred with its own exact P6 mu, years <= 2023. RI: 2,000 P6 draws, seed
20261303 (the D136 stream: draw b here is draw b of q18). Westfall-Young step-down max-|t| (t = |b| / SD of draws)
within each family and population. No village or unit identifier is written.
Usage : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q20_mekanisme_susenas.py"    Q20_SMOKE=1: 10 draws
Output: 5. output/tables/q20[_smoke]/q20_{1_hasil,2_plasebo,3_label,4_sampel,cek}.csv; 2. log/q20_mekanisme_susenas[_smoke].log
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
Q18 = (HERE / "q18_populasi_predetermined.py").read_text()
SRC = Q18[:Q18.index("PO = {k: Pop(m) for k, m in MASK.items()}")]
REPL = {
    'SMOKE = os.environ.get("Q18_SMOKE", "0") == "1"': 'SMOKE = os.environ.get("Q20_SMOKE", "0") == "1"',
    'log = K.get_log("q18_populasi_predetermined" + SUF)': 'log = K.get_log("q20_mekanisme_susenas" + SUF)',
    'OUT = TAB / f"q18{SUF}"': 'OUT = TAB / f"q20{SUF}"',
    'pd.DataFrame(CEK).to_csv(OUT / "q18_cek.csv", index=False)': 'pd.DataFrame(CEK).to_csv(OUT / "q20_cek.csv", index=False)',
}
assert all(SRC.count(a) == 1 for a in REPL), [a for a in REPL if SRC.count(a) != 1]
for a, b in REPL.items():
    SRC = SRC.replace(a, b)
exec(compile(SRC, "q18_front_q20", "exec"), globals())
log.info("D138: q18 front executed (q18 log and outputs untouched)")

DAY0 = pd.Timestamp("1990-01-01")
YEARS = list(range(2012, 2025))
NY = len(YEARS)
EN24 = EN[U.WAVES.index(2024)]
FAM = {"M1": ["lexp", "kerja_share", "tani_share", "food_share"], "M2": ["bs_any", "bs_pkh", "bs_kks", "bs_bpnt"],
       "M3": ["migran_kab_share"], "V": ["lantai_tanah", "atap_rapuh", "rumah_milik"]}
VCROSS = ["bencana_alami", "bencana_trauma"]
YMAX = {"migran_kab_share": 2021}
POPS = {"U1": MASK[K_MAIN], "U0": MASK[K_U0], "KRB": MASK[K_KRB]}


def day(s):
    return float((pd.Timestamp(s) - DAY0).days)


# ═════ (1) Susenas panel at the 2011 units ════════════════════════════════════════════════════════════════════
VARS = sum(FAM.values(), []) + VCROSS
SD_ = pd.read_parquet(CLEAN / "s01_susenas_desa_tahun.parquet", columns=["code", "year", "link_wave", "n_households"] + VARS
                      + [f"n_{v}" for v in VARS])
CW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id"]).rename(columns={"wave": "link_wave"})
CW["link_wave"] = CW.link_wave.astype(float)
SD_ = SD_[SD_.year.between(2012, 2024)].merge(CW, on=["link_wave", "code"], how="left", validate="m:1")
lk = SD_.groupby("year").apply(lambda d: d.loc[d.unit11_id.notna(), "n_households"].sum() / d.n_households.sum(), include_groups=False)
cek("S1 households linked to a 2011 unit, every year 2012-2024 (>= 99%)", "; ".join(f"{y}: {100 * v:.2f}%" for y, v in lk.items()),
    bool((lk >= 0.99).all()))
SD_ = SD_[SD_.unit11_id.isin(set(POP.unit11_id))]
rows = []
for v in VARS:
    d = SD_[SD_[f"n_{v}"] > 0][["unit11_id", "year", v, f"n_{v}"]]
    g = d.assign(w=d[v] * d[f"n_{v}"]).groupby(["unit11_id", "year"]).agg(s=("w", "sum"), n=(f"n_{v}", "sum"))
    rows.append((g.s / g.n).rename(v))
PAN = pd.concat(rows, axis=1).reset_index()
PAN["r"] = pd.Index(POP.unit11_id).get_indexer(PAN.unit11_id)
PAN["j"] = PAN.year - 2012
assert (PAN.r >= 0).all()
PAN = PAN.drop(columns="unit11_id")
note("panel Susenas", f"{len(PAN):,} unit-years, {PAN.r.nunique():,} units in U0", "(no identifier written)")

# ═════ (2) exposure at the Susenas reference dates (index 3, P6) ══════════════════════════════════════════════
REFD = {y: ([f"{y}-03-01", f"{y}-06-01", f"{y}-09-01", f"{y}-12-01"] if y <= 2014 else [f"{y}-03-01"]) for y in YEARS}
ALLD = np.array([day(s) for y in YEARS for s in REFD[y]])
AV = np.zeros((len(ALLD), NY))
k_ = 0
for j, y in enumerate(YEARS):
    AV[k_:k_ + len(REFD[y]), j] = 1.0 / len(REFD[y])
    k_ += len(REFD[y])
DEND = np.array([day(REFD[y][-1]) for y in YEARS])
DEND1 = np.array([day(pd.Timestamp(REFD[y][-1]) + pd.DateOffset(years=1)) for y in YEARS])
cek("S2 lead windows observed in the catalogue for 2012-2023 only", f"last window end {DAY0 + pd.Timedelta(days=DEND1[-2]):%Y-%m-%d} "
    f"<= catalogue end {DAY0 + pd.Timedelta(days=float(EN24)):%Y-%m-%d}", DEND1[-2] <= EN24 and DEND1[-1] > EN24)
V0, V1d = day("2016-03-01"), day("2017-03-01")


def wsus(t):
    """Quake x 13 index-3 weights at the Susenas reference dates (mean over pooled quarters)."""
    return ME["w_gmpe"](t, 6.0, ALLD) @ AV


def wleads(t):
    """Undecayed indicator of quakes in the 12 months after the last reference date (2024 column zero)."""
    out = ((t[:, None] >= DEND[None, :]) & (t[:, None] < DEND1[None, :])).astype(float)
    out[:, -1] = 0.0
    return out


def wv(t):
    """Index-3 weight at 1 Mar 2017 of quakes in the 12 months before it (V1/V2 component)."""
    return ME["w_gmpe"](t, 6.0, np.array([V1d])) * (t >= V0)[:, None]


isF = np.isin(hpos, H6)
Ws, EWs = wsus(tq), ew_perm(GRP6, wsus)
cek("S3 E[w] = w for every quake outside the permuted sequences (Susenas dates)", f"{float(np.abs(EWs[~isF] - Ws[~isF]).max()):.1e}",
    float(np.abs(EWs[~isF] - Ws[~isF]).max()) < 1e-12)
GS, MUS = np.asarray(KER @ Ws, float), np.asarray(KER @ EWs, float)
FS, MUFS = np.asarray(KER @ wleads(tq), float), np.asarray(KER @ ew_perm(GRP6, wleads), float)
VS, MUVS = np.asarray(KER @ wv(tq), float), np.asarray(KER @ ew_perm(GRP6, wv), float)
e_chk = float(np.abs(np.asarray(KER @ ME["w_gmpe"](tq, 6.0, np.array([EN[cB[1]]])), float)[:, 0] - G[:, 1]).max())
cek("S4 the Susenas weight path reproduces q18 G at the 2014 PODES date", f"{e_chk:.1e}", e_chk < 1e-9)

PROV = PP.prov.astype(str).to_numpy()
KAB = PP.kab.astype(str).to_numpy()


class Proj:
    """Exact FWL residual maker for unit FE + group FE on an unbalanced panel (group = province x year or year)."""

    def __init__(self, ui, gi):
        self.ui = np.unique(ui, return_inverse=True)[1]
        self.gi = np.unique(gi, return_inverse=True)[1]
        self.nu, self.ng = self.ui.max() + 1, self.gi.max() + 1
        self.cu = np.bincount(self.ui, minlength=self.nu).astype(float)
        H = np.zeros((self.nu, self.ng))
        np.add.at(H, (self.ui, self.gi), 1.0)                  # unit x group counts (units are few enough here)
        HQH = np.diag(np.bincount(self.gi, minlength=self.ng).astype(float)) - (H / self.cu[:, None]).T @ H
        self.P = np.linalg.pinv(HQH, rcond=1e-10)

    def qu(self, v):
        return v - (np.bincount(self.ui, v, minlength=self.nu) / self.cu)[self.ui]

    def __call__(self, v):
        q = self.qu(v)
        gam = self.P @ np.bincount(self.gi, q, minlength=self.ng)
        return q - self.qu(gam[self.gi])


class Proj1:
    """Group demeaning only (cross-section with province FE)."""

    def __init__(self, gi):
        self.gi = np.unique(gi, return_inverse=True)[1]
        self.c = np.bincount(self.gi).astype(float)

    def __call__(self, v):
        return v - (np.bincount(self.gi, v) / self.c)[self.gi]


# exactness check against an explicit dummy regression on a small random panel
rt = np.random.default_rng(7)
ut, yt = rt.integers(0, 40, 400), rt.integers(0, 6, 400)
gt = (ut % 4) * 10 + yt
vt = rt.normal(size=400)
Dm = np.column_stack([np.eye(40)[ut], np.eye(60)[gt]])
ref = vt - Dm @ np.linalg.lstsq(Dm, vt, rcond=None)[0]
e_p = float(np.abs(Proj(ut, gt)(vt) - ref).max())
cek("S5 FWL residual maker = explicit dummy regression (toy panel)", f"{e_p:.1e}", e_p < 1e-8)

# ═════ (3) samples ════════════════════════════════════════════════════════════════════════════════════════════
SAMPLES = {}          # key -> dict(r, j, y, proj, ci, kind)


def add(key, d, kind, gi):
    ci = np.unique(KAB[d.r.to_numpy()], return_inverse=True)[1]
    pj = Proj1(gi) if kind == "cross" else Proj(d.r.to_numpy(), gi)
    SAMPLES[key] = dict(r=d.r.to_numpy(), j=d.j.to_numpy(), y=d.iloc[:, 0].to_numpy(float), proj=pj, ci=ci, kind=kind)


RS = []
SDP = {}
for pk, m in POPS.items():
    inpop = m[PAN.r.to_numpy()]
    allrows = PAN[inpop]
    SDP[pk] = float(GS[allrows.r.to_numpy(), allrows.j.to_numpy()].std(ddof=1))
    for fam, vs in FAM.items():
        for v in vs:
            d = PAN.loc[inpop & PAN[v].notna() & (PAN.year <= YMAX.get(v, 2024)), [v, "r", "j", "year"]]
            d = d[d.r.map(d.r.value_counts()) >= 2]
            for sp in (1, 2):
                for sn, keep in (("2012-2024", np.ones(len(d), bool)), ("tanpa 2020-2022", ~d.year.between(2020, 2022).to_numpy()),
                                 ("plasebo", (d.year <= 2023).to_numpy())):
                    if sp == 1 and sn != "2012-2024":
                        continue
                    dd = d[keep]
                    dd = dd[dd.r.map(dd.r.value_counts()) >= 2]
                    gi = (PROV[dd.r.to_numpy()].astype(object) + "_" + dd.year.astype(str).to_numpy()) if sp == 2 else dd.year.to_numpy()
                    add((pk, fam, v, sp, sn), dd, "panel", gi)
                    RS.append(dict(populasi=pk, keluarga=fam, luaran=v, spek=sp, sampel=sn, n_obs=len(dd), n_satuan=dd.r.nunique(),
                                   n_kab=int(np.unique(KAB[dd.r.to_numpy()]).size), tahun=",".join(map(str, sorted(dd.year.unique())))))
    for v in VCROSS:
        d = PAN.loc[inpop & PAN[v].notna() & (PAN.year == 2017), [v, "r", "j", "year"]]
        add((pk, "V", v, 0, "2017"), d, "cross", PROV[d.r.to_numpy()])
        RS.append(dict(populasi=pk, keluarga="V", luaran=v, spek=0, sampel="2017", n_obs=len(d), n_satuan=d.r.nunique(),
                       n_kab=int(np.unique(KAB[d.r.to_numpy()]).size), tahun="2017"))
D4 = pd.DataFrame(RS)
D4.to_csv(OUT / "q20_4_sampel.csv", index=False)
log.info("SAMPLES:\n" + D4.to_string(index=False))
cek("S6 every main sample (U1, spec 2, 2012-2024) has >= 100 units", int(D4[(D4.populasi == "U1") & (D4.spek == 2) & (D4.sampel == "2012-2024")].n_satuan.min()),
    int(D4[(D4.populasi == "U1") & (D4.spek == 2) & (D4.sampel == "2012-2024")].n_satuan.min()) >= 100)
for key, s in SAMPLES.items():
    s["My"] = s["proj"](s["y"])
    sd = SDP[key[0]]
    if s["kind"] == "cross":
        s["sdv"] = float(VS[s["r"], 0].std(ddof=1))
        s["Mx"] = s["proj"](VS[s["r"], 0] / s["sdv"])
    else:
        s["Mx"] = s["proj"](GS[s["r"], s["j"]] / sd)
        if key[4] == "plasebo":
            s["sdf"] = float(FS[s["r"], s["j"]].std(ddof=1))
NOVAR = [k for k, s in SAMPLES.items() if s.get("sdv", 1.0) == 0 or s.get("sdf", 1.0) == 0 or float(s["Mx"] @ s["Mx"]) == 0]
for k in NOVAR:
    note("sampel tanpa variasi paparan dibuang", str(k))
    del SAMPLES[k]


def zvec(key, Gx, Fx, Vx):
    """Projected recentred regressor(s) of one sample for one catalogue (observed or a draw)."""
    s = SAMPLES[key]
    if s["kind"] == "cross":
        return s["proj"]((Vx[s["r"], 0] - MUVS[s["r"], 0]) / s["sdv"])
    zg = s["proj"]((Gx[s["r"], s["j"]] - MUS[s["r"], s["j"]]) / SDP[key[0]])
    if key[4] != "plasebo":
        return zg
    return np.column_stack([zg, s["proj"]((Fx[s["r"], s["j"]] - MUFS[s["r"], s["j"]]) / s["sdf"])])


def stats(key, Z):
    s = SAMPLES[key]
    if Z.ndim == 2:
        return np.linalg.solve(Z.T @ Z, Z.T @ s["My"])
    return np.array([Z @ s["My"], Z @ s["Mx"], Z @ Z])


Z0 = {k: zvec(k, GS, FS, VS) for k in SAMPLES}
O = {k: stats(k, Z0[k]) for k in SAMPLES}

# ═════ (4) draws ══════════════════════════════════════════════════════════════════════════════════════════════
ST = {k: [] for k in SAMPLES}
rng = np.random.default_rng(SEED_P6)
for b in range(NRI):
    t = draw_p6(rng)
    Gd = np.asarray(KER @ wsus(t), float)
    Fd = np.asarray(KER @ wleads(t), float)
    Vd = np.asarray(KER @ wv(t), float)
    for k in SAMPLES:
        ST[k].append(stats(k, zvec(k, Gd, Fd, Vd)))
    if (b + 1) % 100 == 0 or SMOKE:
        log.info(f"  draws P6: {b + 1}/{NRI}, {time.time() - T_START:.0f} s")
ST = {k: np.array(v) for k, v in ST.items()}

# ═════ (5) results ════════════════════════════════════════════════════════════════════════════════════════════


def ptwo(d, o, tol=1e-15):
    return float((np.abs(d) >= np.abs(o) - tol).mean())


def clse(Z, e, ci):
    ng = ci.max() + 1
    return float(np.sqrt((np.bincount(ci, Z * e, minlength=ng) ** 2).sum() * ng / (ng - 1)) / (Z @ Z))


R1, R2 = [], []
for k, s in SAMPLES.items():
    pk, fam, v, sp, sn = k
    if sn == "plasebo":
        bo, bd = O[k], ST[k]
        Z = Z0[k]
        e = s["My"] - Z @ bo
        R2.append(dict(populasi=pk, keluarga=fam, luaran=v, spek=sp, b_G=bo[0], b_F=bo[1], p_ri_F=ptwo(bd[:, 1], bo[1]),
                       p_ri_G=ptwo(bd[:, 0], bo[0]), n_obs=len(e)))
        continue
    A0, B0, C0 = O[k]
    A, B, C = ST[k].T
    brf = A0 / C0
    bdr = A / C
    e = s["My"] - brf * Z0[k]
    biv = A0 / B0
    sdiv = float(np.std(A, ddof=1) / abs(B0))
    grid = np.linspace(biv - 8 * sdiv, biv + 8 * sdiv, 3201)
    pv = (np.abs(A[:, None] - grid[None, :] * B[:, None]) >= np.abs(A0 - grid * B0)[None, :] - 1e-12).mean(0)
    acc = np.flatnonzero(pv > 0.05)
    rata = float(s["y"].mean())
    sdg = SDP[pk] if s["kind"] == "panel" else s["sdv"]
    R1.append(dict(populasi=pk, keluarga=fam, luaran=v, spek=sp, sampel=sn, b_rf=brf, se_kab=clse(Z0[k], e, s["ci"]),
                   p_ri=ptwo(bdr, brf), sd_tarikan=float(np.std(bdr, ddof=1)), mde=2.8 * float(np.std(bdr, ddof=1)),
                   b_iv=biv, ci_bawah=grid[acc[0]] if len(acc) else np.nan, ci_atas=grid[acc[-1]] if len(acc) else np.nan,
                   ci_tersambung=bool(len(acc) and (np.diff(acc) == 1).all()),
                   ci_batas_grid=bool(len(acc) and (acc[0] == 0 or acc[-1] == len(grid) - 1)), p_kov0=ptwo(A, A0),
                   rata_y=rata, pct_rata=100 * brf / rata if rata else np.nan, sd_g=sdg, b_per_g=brf / sdg, n_obs=len(e),
                   n_satuan=int(np.unique(s["r"]).size), n_tarikan=len(A)))
D1 = pd.DataFrame(R1)
# Westfall-Young step-down within family x population (main: spec 2 full sample; V includes V1/V2)
D1["p_wy"] = np.nan
for pk in POPS:
    for fam in FAM:
        sel = D1[(D1.populasi == pk) & (D1.keluarga == fam) & (((D1.spek == 2) & (D1.sampel == "2012-2024")) | (D1.spek == 0))]
        keys = [(pk, fam, r.luaran, r.spek, r.sampel) for r in sel.itertuples()]
        sdv = np.array([np.std(ST[k][:, 0] / ST[k][:, 2], ddof=1) for k in keys])
        tobs = np.abs(sel.b_rf.to_numpy()) / sdv
        tdr = np.column_stack([np.abs(ST[k][:, 0] / ST[k][:, 2]) for k in keys]) / sdv
        order = np.argsort(-tobs)
        pw, prev = np.empty(len(keys)), 0.0
        for i, ix in enumerate(order):
            pw_i = float((tdr[:, order[i:]].max(1) >= tobs[ix] - 1e-12).mean())
            prev = max(prev, pw_i)
            pw[ix] = prev
        D1.loc[sel.index, "p_wy"] = pw
D1.to_csv(OUT / "q20_1_hasil.csv", index=False)
D2 = pd.DataFrame(R2)
D2.to_csv(OUT / "q20_2_plasebo.csv", index=False)
pd.set_option("display.width", 250)
log.info("RESULTS (b per SD of the raw stock in the population's Susenas unit-years; V1/V2 per SD of the 12-month component):\n"
         + D1.drop(columns=["n_tarikan"]).round(5).to_string(index=False))
log.info("LEAD PLACEBO (spec 2, years <= 2023; p nominal, sharp null of all effects):\n" + D2.round(5).to_string(index=False))

# reading rules (PAP v5 section 6, D138), main population U1, spec 2
RL = []
for r in D1[(D1.populasi == "U1") & (((D1.spek == 2) & (D1.sampel == "2012-2024")) | (D1.spek == 0))].itertuples():
    lab, cov = "", ""
    if r.keluarga in ("M1", "M2", "M3"):
        pf = D2[(D2.populasi == "U1") & (D2.luaran == r.luaran)].p_ri_F.iloc[0]
        lab = (f"konsisten dengan jalur {r.keluarga}" if (r.p_wy < 0.05 and pf >= 0.10)
               else f"estimasi beserta himpunan dan MDE (syarat jalur tidak terpenuhi: p WY {r.p_wy:.3f}, plasebo p {pf:.3f})")
        nc = D1[(D1.populasi == "U1") & (D1.luaran == r.luaran) & (D1.sampel == "tanpa 2020-2022")].iloc[0]
        cov = ("tidak bergantung pada COVID" if (np.sign(nc.b_rf) == np.sign(r.b_rf) and r.ci_bawah <= nc.b_rf <= r.ci_atas)
               else "bergantung pada 2020-2022 atau tidak dapat dinilai")
    elif r.luaran == "bencana_alami":
        lab = "tervalidasi oleh pelapor rumah tangga" if (r.b_rf > 0 and r.p_ri < 0.05) else "validasi tidak terpenuhi (butir mencakup semua bencana)"
    else:
        lab = "validasi (dilaporkan, tanpa aturan label)"
    RL.append(dict(keluarga=r.keluarga, luaran=r.luaran, b_rf=r.b_rf, p_ri=r.p_ri, p_wy=r.p_wy, label=lab, covid=cov))
D3 = pd.DataFrame(RL)
D3.to_csv(OUT / "q20_3_label.csv", index=False)
log.info("READING RULES (U1, spec 2):\n" + D3.to_string(index=False))
log.info(f"# done (D138) in {time.time() - T_START:.0f} s")
