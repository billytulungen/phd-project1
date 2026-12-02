"""
q51_audit_waktu.py  (v2_fable; deviation D190, logged BEFORE this code; exposure only, no conflict outcome)
------------------
Audit of earthquake timing against the PODES census calendar for the v8 stock (ShakeMap [10] MMI_SM and [9] PGA_SM,
half-life 72 months, quakes since 2000, stock at the enumeration start s_t of schedule v2):
  (a) G(s_t) = G_pre + W_in, G_pre = quakes before the start of the 12-month recall window (win_start), W_in = quakes in
      [win_start, s_t), both weighted by their age at s_t; shares in the total stock and in the residual variation used
      by the v8 regression (unit + province x wave effects, ln pop 2010 x wave; PU040 / PU025, SP2010-matched units);
      the matched quakes that contribute most to W_in;
  (b) quakes during enumeration [s_t, enum_end] (2018, 2021, 2024; 2011/2014 have no end date: 30 days assumed, flagged);
  (c) quakes that change side of a boundary (s_t, win_start, enum_end) when UTC is converted to local time (offset by
      epicentre longitude: < 114.5 E +7 h, 114.5-126.5 E +8 h, > 126.5 E +9 h; an approximation, flagged);
  (d) quakes between the start dates of the BPS-sourced schedule (jadwal_pencacahan.csv) and schedule v2.
Gate: G_pre + W_in at the unit level = q17 (G_MMI_SM, G_PGA_SM).
Output: 5. output/tables/q51/q51_{ringkas,gempa_jendela,gempa_cacah,zona_waktu,jadwal,cek}.csv; 2. log/q51_audit_waktu.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q51_audit_waktu.py"
"""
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
OUT = TAB / "q51"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q51_audit_waktu")
log.info("# q51 started (D190)")
CEK = []
B11 = [2011, 2014, 2018, 2021, 2024]
HALF_D = 6.0 * 365.25            # 72 months, in days


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    pd.DataFrame(CEK).to_csv(OUT / "q51_cek.csv", index=False)
    assert lolos, nama


def day(d):
    return float((pd.Timestamp(d) - U.T0).days)


# ── q31 front (matching), as q50a ──────────────────────────────────────────────────────────────────────────────
src = (HERE / "q31_paparan_desa_sm.py").read_text()
a, b = src.index('log = K.get_log("q31_paparan_desa_sm")'), src.index("# ═════ village stocks")
front = src[:a] + "log = LOGQ\n" + src[src.index("\n", a) + 1:b]
front = front.replace('log.info("# q31 started (D151)")', 'log.info("q31 front running inside q51")')
g = {"__name__": "q31_front", "__file__": str(HERE / "q31_paparan_desa_sm.py"), "LOGQ": log}
exec(compile(front, "q31_front", "exec"), g)
ME, SM, match, AT, EM = g["ME"], g["SM"], g["match"], g["AT"], g["EM"]
tq = np.asarray(ME["tq"], float)
mag = EM["mag"].to_numpy(float) if "mag" in EM.columns else np.full(len(EM), np.nan)
qlat, qlon = EM.latitude.to_numpy(float), EM.longitude.to_numpy(float)
qtime = pd.to_datetime(EM.time.to_numpy())

s = SM[SM.event_id.isin(list(match))].astype({"mmi_mean": float, "pga_mean": float}).copy()
s["q"] = s.event_id.map(match).astype(int)
s["x_PGA_SM"] = s.pga_mean / 100.0
s["x_MMI_SM"] = np.maximum(0.0, s.mmi_mean - 5.0)
codes = np.unique(AT.code2011.astype(str))
cix = pd.Series(np.arange(len(codes)), index=codes)
s = s[s.code2011.astype(str).isin(cix.index)]
vi = cix[s.code2011.astype(str)].to_numpy()
qi = s.q.to_numpy()

XW = pd.read_parquet(CLEAN / "q01_crosswalk_2011.parquet", columns=["wave", "code", "unit11_id", "has_podes"])
mem = XW[(XW.wave == 2011) & XW.has_podes.astype(bool)][["code", "unit11_id"]].rename(columns={"code": "code2011"})
mem["code2011"] = mem.code2011.astype(str)
Q17 = pd.read_parquet(CLEAN / "q17_indeks_semua.parquet", columns=["unit11_id", "wave", "G_PGA_SM", "G_MMI_SM"])
mp = mem[mem.unit11_id.isin(Q17.unit11_id.unique())].merge(AT[["code2011", "area_km2"]].astype({"code2011": str}), on="code2011", how="left")
mp["w"] = mp.area_km2 / mp.groupby("unit11_id").area_km2.transform("sum")
noa = mp.groupby("unit11_id").area_km2.transform(lambda x: x.isna().any())
mp.loc[noa, "w"] = 1.0 / mp[noa].groupby("unit11_id").unit11_id.transform("size")
mp["vi"] = cix.reindex(mp.code2011).to_numpy()
has = mp.vi.notna().to_numpy()
vix = np.nan_to_num(mp.vi.to_numpy(), nan=0).astype(int)


def unit_stock(k, wq):
    """wq: weight per quake (len NQ) -> unit stock Series."""
    x = s[f"x_{k}"].to_numpy(float)
    Gv = np.bincount(vi, x * wq[qi], minlength=len(codes))
    df = pd.DataFrame({"unit11_id": mp.unit11_id.to_numpy(), "g": np.where(has, Gv[vix], 0.0) * mp.w.to_numpy()})
    return df.groupby("unit11_id").g.sum()


J2 = pd.read_csv(V2 / "4. cleandata/jadwal_pencacahan_v2.csv").set_index("wave")
J1 = pd.read_csv(CLEAN.parent.parent / "4. cleandata/jadwal_pencacahan.csv").set_index("wave")
ok = tq >= U.T_MULAI


def w_age(S, lo=-np.inf, hi=None):
    """Weight 2^(-age/72 months) at date S for matched quakes with lo <= tq < hi (hi defaults to S)."""
    hi = S if hi is None else hi
    m = ok & (tq >= lo) & (tq < hi)
    return np.where(m, 2.0 ** (-(S - tq) / HALF_D), 0.0)


# ── (a) decomposition and gate ─────────────────────────────────────────────────────────────────────────────────
ROWS = []
STK = {}
for w in B11:
    S, WS = day(J2.loc[w, "enum_start"]), day(J2.loc[w, "win_start"])
    for k in ("MMI_SM", "PGA_SM"):
        tot, pre = unit_stock(k, w_age(S)), unit_stock(k, w_age(S, hi=WS))
        q = Q17[Q17.wave == w].set_index("unit11_id")[f"G_{k}"]
        d = float(np.abs(tot.reindex(q.index).fillna(0) - q).max())
        cek(f"G0 {w} {k} total stock = q17", f"max |diff| {d:.1e}", d < 1e-9)
        STK[(w, k)] = pd.DataFrame({"G": tot, "G_pre": pre, "W_in": tot - pre})

SP = pd.read_stata(ROOT / "00. input/cassidy/extracted/census/pop_village_2010.dta", columns=["id_sp2010", "pop_2010"])
SP["code"] = SP.id_sp2010.astype("int64").astype(str)
M11 = mem.rename(columns={"code2011": "code"}).copy()
M11["code"] = M11.code.str.zfill(10)
UP = M11.merge(SP[["code", "pop_2010"]], on="code", how="left").groupby("unit11_id").agg(n=("code", "size"), m=("pop_2010", "count"),
                                                                                       pop=("pop_2010", "sum"))
LENGKAP = set(UP.index[UP.n == UP.m])
SAT = pd.read_parquet(CLEAN / "q01_satuan_2011.parquet", columns=["unit11_id", "prov"]).set_index("unit11_id")


def demean(A, ui, gi, tol=1e-12, it=10000):
    nu, ng = np.bincount(ui), np.bincount(gi)
    R = A.copy()
    for _ in range(it):
        prev = R.copy()
        R = R - np.vstack([np.bincount(ui, R[:, j], minlength=len(nu)) / nu for j in range(R.shape[1])]).T[ui]
        R = R - np.vstack([np.bincount(gi, R[:, j], minlength=len(ng)) / ng for j in range(R.shape[1])]).T[gi]
        if np.abs(R - prev).max() < tol:
            break
    return R


for pop, fn in (("PU040", "q30_pop_pu040_v2.parquet"), ("PU025", "q30_pop_pu025_v2.parquet")):
    units = pd.read_parquet(CLEAN / fn, columns=["unit11_id"]).unit11_id.drop_duplicates()
    units = units[units.isin(LENGKAP)].to_numpy()
    for k in ("MMI_SM", "PGA_SM"):
        P = pd.concat([STK[(w, k)].reindex(units).assign(wave=w, unit11_id=units) for w in B11], ignore_index=True).fillna(0.0)
        P = P.join(SAT, on="unit11_id")
        lnpop = np.log(UP.reindex(P.unit11_id)["pop"].to_numpy(float))
        ui = np.unique(P.unit11_id, return_inverse=True)[1]
        gi = np.unique(P.prov.astype(str) + "_" + P.wave.astype(str), return_inverse=True)[1]
        Zc = np.column_stack([(P.wave == w).to_numpy(float) * lnpop for w in B11[1:]])
        A = demean(np.column_stack([P.G, P.G_pre, P.W_in, Zc]).astype(float), ui, gi)
        Pm = np.linalg.lstsq(A[:, 3:], A[:, :3], rcond=None)[0]
        Rr = A[:, :3] - A[:, 3:] @ Pm
        vG = float((Rr[:, 0] ** 2).sum())
        for w in B11 + ["all"]:
            m = np.ones(len(P), bool) if w == "all" else (P.wave == w).to_numpy()
            ROWS.append(dict(populasi=pop, indeks=k, wave=w, stock_total=float(P.G[m].sum()),
                             share_W_in_stock=float(P.W_in[m].sum() / P.G[m].sum()) if P.G[m].sum() > 0 else np.nan,
                             units_W_in_pos=int((P.W_in[m] > 0).sum()),
                             share_resid_var_wave=float((Rr[m, 0] ** 2).sum() / vG),
                             cov_share_W_in_resid=float((Rr[m, 0] * Rr[m, 2]).sum() / vG)))
R1 = pd.DataFrame(ROWS)
R1.to_csv(OUT / "q51_ringkas.csv", index=False)

# quakes contributing to W_in and quakes during enumeration (PU040 sample, MMI)
u40 = pd.read_parquet(CLEAN / "q30_pop_pu040_v2.parquet", columns=["unit11_id"]).unit11_id.drop_duplicates()
u40 = set(u40[u40.isin(LENGKAP)])
vil40 = set(mem[mem.unit11_id.isin(u40)].code2011)
s40 = s[s.code2011.astype(str).isin(vil40)]
contrib = s40.groupby("q").x_MMI_SM.agg(["sum", "size"]).rename(columns={"sum": "sum_mmi_above_v", "size": "villages_rows"})
GQ, GC = [], []
for w in B11:
    S, WS = day(J2.loc[w, "enum_start"]), day(J2.loc[w, "win_start"])
    E = day(J2.loc[w, "enum_end"]) + 1 if pd.notna(J2.loc[w, "enum_end"]) else S + 30
    for (lo, hi, lst, lab) in ((WS, S, GQ, "recall window"), (S, E, GC, "during enumeration")):
        sel = [q for q in contrib.index if lo <= tq[q] < hi]
        for q in sel:
            lst.append(dict(wave=w, window=lab, time_utc=str(qtime[q]), mag=mag[q], lat=qlat[q], lon=qlon[q],
                            sum_mmi_above_v_pu040=float(contrib.loc[q, "sum_mmi_above_v"]),
                            village_rows_pu040=int(contrib.loc[q, "villages_rows"]),
                            end_assumed=bool(pd.isna(J2.loc[w, "enum_end"]))))
pd.DataFrame(GQ).sort_values("sum_mmi_above_v_pu040", ascending=False).to_csv(OUT / "q51_gempa_jendela.csv", index=False)
pd.DataFrame(GC).to_csv(OUT / "q51_gempa_cacah.csv", index=False)

# (c) local time flips, (d) schedule differences (all matched quakes with any village row)
allq = np.array(sorted(set(qi)))
off = np.where(qlon < 114.5, 7, np.where(qlon <= 126.5, 8, 9)) / 24.0
Z, JD = [], []
for w in B11:
    bounds = {"enum_start": day(J2.loc[w, "enum_start"]), "win_start": day(J2.loc[w, "win_start"])}
    if pd.notna(J2.loc[w, "enum_end"]):
        bounds["enum_end"] = day(J2.loc[w, "enum_end"]) + 1
    for bn, B in bounds.items():
        for q in allq:
            if (tq[q] < B) != (tq[q] + off[q] < B):
                Z.append(dict(wave=w, boundary=bn, time_utc=str(qtime[q]), local_offset_h=int(off[q] * 24), mag=mag[q],
                              lat=qlat[q], lon=qlon[q], in_pu040=q in contrib.index))
    a1, a2 = sorted([day(J1.loc[w, "enum_start"]), day(J2.loc[w, "enum_start"])])
    for q in allq:
        if a1 <= tq[q] < a2:
            JD.append(dict(wave=w, project_start=J1.loc[w, "enum_start"], v2_start=J2.loc[w, "enum_start"], time_utc=str(qtime[q]),
                           mag=mag[q], lat=qlat[q], lon=qlon[q], in_pu040=q in contrib.index))
pd.DataFrame(Z).to_csv(OUT / "q51_zona_waktu.csv", index=False)
pd.DataFrame(JD).to_csv(OUT / "q51_jadwal.csv", index=False)
with pd.option_context("display.width", 250, "display.max_rows", 200, "display.max_columns", 20):
    log.info("summary:\n" + R1.round(4).to_string(index=False))
    log.info("top recall-window quakes (PU040, MMI above V):\n" + pd.DataFrame(GQ).sort_values("sum_mmi_above_v_pu040", ascending=False)
             .head(15).round(3).to_string(index=False))
    log.info("quakes during enumeration:\n" + (pd.DataFrame(GC).round(3).to_string(index=False) if GC else "none"))
    log.info("local-time flips:\n" + (pd.DataFrame(Z).to_string(index=False) if Z else "none"))
    log.info("schedule differences:\n" + (pd.DataFrame(JD).to_string(index=False) if JD else "none"))
log.info(f"checks: {len(CEK)} passed\n# done (D190)")
