"""
d10_paparan_alternatif_v3.py  (v2_fable, PAP v3; deviation D3, exploratory)
----------------------------
Four exposure definitions, each placed against the PODES enumeration dates (rules in
quality_reports/plans/2026-11-13_paparan_alternatif_did.md; logged in log_deviasi_v3.md before any run):

  FE  first exposure  : first >= VI shaking since the 2005 enumeration; treated if that first shaking is >= VII;
                        units censored from the wave that sees any later >= VI shaking, and units whose first
                        shaking is VI-band only are censored from the wave that sees it.
  AB  absorbing       : D = 1 from the wave that first sees >= VII shaking; later shocks ignored.
  NA  non-absorbing   : D_iw = 1 if a >= VII shaking falls in [enum_{w-1}, enum_w); NA-R: only if it falls in the
                        12-month mass-fight recall window of wave w (unit-waves shaken in the interval but outside
                        the window are set missing).
  EP  episodic        : the seven main PAP v3 episodes stacked; T and C and contamination exactly as PAP v3 for the
                        (pre, post) pair; new horizon l = +1 (second wave after the quake) and leads -2, -3.

Timing (Billy, 13 Nov 2026): the wave that "sees" a shock is the first wave whose enumeration starts after the
shock. A shock straddles that wave's recall window when the episode ends inside the 12-month window; it is
ambiguous when its start or end lies within 61 days of any enumeration start or the episode spans an enumeration
start. FE/AB drop units whose defining shock straddles or is ambiguous; all designs drop units shaken >= VII
from Apr 2001 to enum_2005 + 61 days (covers Aceh 2004 and Nias 28 Mar 2005, so nothing rests on the unverified
first day of the 2005 enumeration).

Outputs: 4. cleandata/d10_panel_paparan_v3.dta (for d11_did_paparan_v3.do), 5. output/tables/d10_*_v3.csv,
log 2. log/d10_paparan_alternatif_v3.log. Reads frozen d01 outputs only; writes nothing frozen.
Run: /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d10_paparan_alternatif_v3.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

# D8c (14 Nov): D10_THR=6 builds the same panel with treatment = shaking >= VI (outputs with suffix _vi, no EP);
# the default (7) is unchanged.
import os  # noqa: E402
THR = float(os.environ.get("D10_THR", "7"))
assert THR in (6.0, 7.0), "D10_THR must be 6 or 7"
VSFX = "" if THR == 7.0 else "_vi"
log = K.get_log(f"d10_paparan_alternatif_v3{VSFX}")
log.info(f"treatment threshold MMI >= {THR}")
AMBIG = pd.Timedelta(days=61)
ENUM = K.ENUM_START
WS = K.WIN_START
W = K.WAVES
MAIN_EP = [64, 84, 121, 128, 129, 148, 149]
MPD = K.DAYS_PER_MONTH


def wave_seeing(d: pd.Series) -> np.ndarray:
    """index of the first wave whose enumeration starts strictly after date d (NW if none)"""
    return np.searchsorted(ENUM.to_numpy(), d.to_numpy(), side="right")


# ── units, kabupaten, outcome ─────────────────────────────────────────────────────────────────────────────────
A = pd.read_parquet(K.CLEAN / "d01_satuan_atribut_v3.parquet", columns=["unit_id", "adm1", "geo_src"])
n0 = len(A)
A = A[(A.geo_src != "none") & ~A.adm1.isin(K.PROV_EXCLUDED)].copy()
log.info(f"units in scope {n0}; after DKI and geo_src=none exclusion {len(A)}")

CW = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "unit_id"])
CW = CW[CW.unit_id.isin(A.unit_id)]
CW["kab"] = CW.code.astype(str).str[:4]
kab = (CW.sort_values("wave").groupby(["unit_id", "wave"]).kab.agg(lambda s: s.mode().iloc[0])
       .reset_index().drop_duplicates("unit_id", keep="first").set_index("unit_id").kab)
A["kab"] = A.unit_id.map(kab)
log.info(f"kabupaten assigned to {A.kab.notna().sum()} of {len(A)} units; {A.kab.nunique()} kabupaten")

P = pd.read_parquet(K.CLEAN / "d01_panel_satuan_v3.parquet", columns=["unit_id", "wave", "conf_any"])
P = P[P.unit_id.isin(A.unit_id)]
Y = P.pivot(index="unit_id", columns="wave", values="conf_any").reindex(index=A.unit_id, columns=W)

# ── shocks with episode start and end, timing against enumeration ───────────────────────────────────────────────
SH = pd.read_parquet(K.CLEAN / "d01_guncangan_v3.parquet")
EPI = pd.read_parquet(K.CLEAN / "c11_episode_CAS26.parquet", columns=["ep", "start", "end"])
SH = SH.merge(EPI, on="ep", how="left", validate="many_to_one")
assert SH.start.notna().all() and (SH.start <= SH.date).all() and (SH.date <= SH.end).all()
# `date` = main-event date of the episode (as in PAP v3 rules 1-2); start/end = first and last member event
SH = SH[SH.unit_id.isin(A.unit_id)].copy()
SH["g"] = wave_seeing(SH.date)
SH["g_end"] = wave_seeing(SH.end)
SH["g_start"] = wave_seeing(SH.start)
en = ENUM.to_numpy()
dist = np.minimum(np.abs(SH.start.to_numpy()[:, None] - en[None, :]).min(1),
                  np.abs(SH.end.to_numpy()[:, None] - en[None, :]).min(1))
dist = np.minimum(dist, np.abs(SH.date.to_numpy()[:, None] - en[None, :]).min(1))
SH["ambig"] = (dist <= AMBIG.to_timedelta64()) | (SH.g != SH.g_end) | (SH.g != SH.g_start)
gi = SH.g.clip(upper=K.NW - 1)
SH["straddle"] = (SH.g < K.NW) & (SH.end.to_numpy() >= WS.to_numpy()[gi])
SH["h"] = np.where(SH.g < K.NW, (WS.to_numpy()[gi] - SH.date.to_numpy()) / np.timedelta64(1, "D") / MPD, np.nan)
SH["vii"] = SH.mmi >= (K.MMI_T if THR == 7.0 else THR)   # treated band (name kept: >= threshold)
log.info(f"shock rows (unit x episode, MMI >= VI) in scope: {len(SH)}; >= VII: {SH.vii.sum()}")

pre_lo = pd.Timestamp("2001-04-01")
pre_hi = ENUM[2005] + AMBIG
prepanel = set(SH[SH.vii & (SH.end >= pre_lo) & (SH.start <= pre_hi)].unit_id)
log.info(f"units dropped for >= {THR:g} shaking Apr 2001 - enum2005+61d (pre-panel, incl. Aceh 2004, Nias 2005): "
         f"{len(prepanel)}")
inpan = SH[(SH.start > ENUM[2005]) & (SH.g < K.NW)].sort_values(["unit_id", "date"])   # 19:25 fix: was > pre_hi

timing = (inpan.assign(wave_seen=lambda d: [W[i] for i in d.g])
          .groupby(["ep", "wave_seen"]).agg(main=("date", "first"), start=("start", "first"), end=("end", "first"),
                                            n_VI=("vii", lambda s: int((~s).sum())), n_VII=("vii", "sum"),
                                            h_bulan=("h", "first"), straddle=("straddle", "first"),
                                            ambig=("ambig", "first")).reset_index())
timing = timing.merge(pd.Series(K.EPISODE_LABEL, name="label"), left_on="ep", right_index=True, how="left")
timing.to_csv(K.TAB / f"d10_waktu_guncangan_v3{VSFX}.csv", index=False)
log.info("episodes with >= VII shaking in panel, placed against enumeration:\n" +
         timing[timing.n_VII > 0][["ep", "label", "main", "end", "wave_seen", "h_bulan", "straddle", "ambig",
                                   "n_VII", "n_VI"]].to_string(index=False))

# ── FE and AB cohorts ───────────────────────────────────────────────────────────────────────────────────────
units = A.unit_id.to_numpy()
G_fe = pd.Series(0, index=units)        # 0 = never treated (within the observed span)
cens_fe = pd.Series(K.NW, index=units)  # first wave index censored (outcome set missing from here on)
drop_fe = pd.Series(False, index=units)
h_fe = pd.Series(np.nan, index=units)
G_ab = pd.Series(0, index=units)
drop_ab = pd.Series(False, index=units)
h_ab = pd.Series(np.nan, index=units)
reason = {"fe_straddle": 0, "fe_ambig": 0, "fe_vi_first": 0, "fe_later_shock_censor": 0,
          "ab_straddle": 0, "ab_ambig": 0}
for u, d in inpan.groupby("unit_id", sort=False):
    f = d.iloc[0]
    if f.straddle or f.ambig:                             # 19:25 fix: drop whatever the band (spec)
        drop_fe[u] = True
        reason["fe_ambig" if f.ambig else "fe_straddle"] += 1
    elif f.vii:
        G_fe[u] = int(f.g); h_fe[u] = f.h
        later = d[d.g > f.g]
        if len(later):
            l0 = later.iloc[0]
            cens_fe[u] = int(wave_seeing(pd.Series([l0.start - AMBIG]))[0]) if l0.ambig else int(l0.g)
            reason["fe_later_shock_censor"] += 1
    else:                                                 # first shaking VI-band only: censored from that wave
        cens_fe[u] = int(f.g)
        reason["fe_vi_first"] += 1
    v = d[d.vii]
    if len(v):
        f7 = v.iloc[0]
        if f7.straddle or f7.ambig:
            drop_ab[u] = True
            reason["ab_ambig" if f7.ambig else "ab_straddle"] += 1
        else:
            G_ab[u] = int(f7.g); h_ab[u] = f7.h
log.info(f"cohort rules: {reason}")
pp = pd.Series(units, index=units).isin(prepanel)
drop_fe |= pp
drop_ab |= pp
G_fe[drop_fe] = 0; G_ab[drop_ab] = 0                     # 19:25 fix: dropped units carry no cohort

# ── NA and NA-R ─────────────────────────────────────────────────────────────────────────────────────────────
vii = SH[SH.vii & (SH.g < K.NW)]
D_na = pd.DataFrame(0, index=units, columns=W)
D_nr = pd.DataFrame(0, index=units, columns=W)
miss_na = pd.DataFrame(False, index=units, columns=W)
miss_nr = pd.DataFrame(False, index=units, columns=W)
for r in vii.itertuples():
    w = W[r.g]
    if r.g == 0 and r.date < ENUM[2005] - pd.DateOffset(years=3):
        continue                                          # before the interval that the 2005 wave closes
    if r.ambig:
        g_lo = int(wave_seeing(pd.Series([r.start - AMBIG]))[0])
        for k in range(g_lo, min(r.g_end, K.NW - 1) + 1):
            miss_na.loc[r.unit_id, W[k]] = True; miss_nr.loc[r.unit_id, W[k]] = True
        continue
    D_na.loc[r.unit_id, w] = 1
    if r.start >= WS[w]:                                  # whole episode inside the recall window
        D_nr.loc[r.unit_id, w] = 1
    else:
        miss_nr.loc[r.unit_id, w] = True                  # shaken in the interval but before the recall window
na_drop = set(vii[vii.ambig].unit_id) | prepanel        # 19:25 fix: whole unit out (was: ambiguous wave only)
miss_na.loc[list(na_drop), :] = True
miss_nr.loc[list(na_drop), :] = True
D_na.loc[list(na_drop), :] = 0
D_nr.loc[list(na_drop), :] = 0
log.info(f"NA: units dropped (pre-panel or ambiguous >= {THR:g} shock) {len(na_drop)}")
log.info(f"NA: unit-waves on {int(D_na.values.sum())}; units ever on {int((D_na.sum(1) > 0).sum())}; "
         f"units on in >1 wave {int((D_na.sum(1) > 1).sum())}; ambiguous unit-waves set missing "
         f"{int(miss_na.values.sum())}")
log.info(f"NA-R: unit-waves on {int(D_nr.values.sum())}; units ever on {int((D_nr.sum(1) > 0).sum())}; "
         f"unit-waves shaken outside the window set missing {int(miss_nr.values.sum()) - int(miss_na.values.sum())}")

# ── long panel for Stata ────────────────────────────────────────────────────────────────────────────────────
L = Y.stack(future_stack=True).rename("y").reset_index()
L.columns = ["unit_id", "wave", "y"]
L["t"] = L.wave.map(K.WIDX) + 1                           # 1..7, evenly indexed (PODES spacing is uneven)
L = L.merge(A[["unit_id", "adm1", "kab"]], on="unit_id", how="left")
ti = L.t.to_numpy() - 1
uix = pd.Index(units).get_indexer(L.unit_id)

G = G_fe.to_numpy()[uix]; C = cens_fe.to_numpy()[uix]
L["y_fe"] = np.where((ti < C) & ~drop_fe.to_numpy()[uix], L.y, np.nan)
L["d_fe"] = ((G > 0) & (ti >= G)).astype(int)
L["G_fe"] = np.where(G > 0, G + 1, 0)                     # first treated period on the 1..7 index, 0 = never
L["drop_fe"] = drop_fe.to_numpy()[uix].astype(int)
Gb = G_ab.to_numpy()[uix]
L["y_ab"] = np.where(~drop_ab.to_numpy()[uix], L.y, np.nan)
L["d_ab"] = ((Gb > 0) & (ti >= Gb)).astype(int)
L["G_ab"] = np.where(Gb > 0, Gb + 1, 0)
L["drop_ab"] = drop_ab.to_numpy()[uix].astype(int)
L["d_na"] = D_na.to_numpy()[uix, ti]
L["y_na"] = np.where(~miss_na.to_numpy()[uix, ti], L.y, np.nan)
L["d_nr"] = D_nr.to_numpy()[uix, ti]
L["y_nr"] = np.where(~miss_nr.to_numpy()[uix, ti], L.y, np.nan)
L["h_fe"] = h_fe.to_numpy()[uix]
L["h_ab"] = h_ab.to_numpy()[uix]
L["uid"] = pd.factorize(L.unit_id)[0] + 1
L["prov"] = pd.factorize(L.adm1)[0] + 1
L["kabn"] = pd.factorize(L.kab.fillna("na"))[0] + 1
# episode of the defining first shock (for leave-one-episode-out jackknife in d11)
first_any = inpan.groupby("unit_id").first()
ep_fe = first_any[first_any.vii].ep
L["ep_fe"] = L.unit_id.map(ep_fe).where(L.G_fe > 0).fillna(0).astype(int)
L["ep_ab"] = L.unit_id.map(inpan[inpan.vii].groupby("unit_id").ep.first()).where(L.G_ab > 0).fillna(0).astype(int)

coh = []
for nm, Gs, dr in (("FE", G_fe, drop_fe), ("AB", G_ab, drop_ab)):
    for g in range(1, K.NW):
        sel = (Gs == g) & ~dr
        hh = (h_fe if nm == "FE" else h_ab)[sel]
        coh.append(dict(desain=nm, kohort=W[g], n_satuan=int(sel.sum()),
                        h_min=hh.min(), h_median=hh.median(), h_maks=hh.max()))
    coh.append(dict(desain=nm, kohort="tidak pernah", n_satuan=int(((Gs == 0) & ~dr).sum())))
    coh.append(dict(desain=nm, kohort="dibuang", n_satuan=int(dr.sum())))
COH = pd.DataFrame(coh)
COH.to_csv(K.TAB / f"d10_kohort_v3{VSFX}.csv", index=False)
log.info("cohorts (h = months from the shock to the opening of the recall window of the first wave that sees it):\n"
         + COH.to_string(index=False))
log.info(f"FE: units censored at some wave {int((cens_fe < K.NW).sum())}")
keep_cols = ["uid", "unit_id", "wave", "t", "prov", "adm1", "kabn", "y", "y_fe", "d_fe", "G_fe", "drop_fe", "ep_fe",
             "y_ab", "d_ab", "G_ab", "drop_ab", "ep_ab", "d_na", "y_na", "d_nr", "y_nr", "h_fe", "h_ab"]
L[keep_cols].to_stata(K.CLEAN / f"d10_panel_paparan_v3{VSFX}.dta", write_index=False, version=118)
log.info(f"wrote d10_panel_paparan_v3{VSFX}.dta: {len(L)} rows, {L.uid.nunique()} units")

if THR != 7.0:                              # EP uses the PAP v3 T/C definition (VII); not rebuilt
    log.info("# done (no EP at this threshold)")
    sys.exit(0)

# ── EP: stacked episodic event study ────────────────────────────────────────────────────────────────────────
SE = pd.read_parquet(K.CLEAN / "d01_satuan_episode_v3.parquet", columns=["unit_id", "ep", "band", "keep_act", "samep"])
EPT = pd.read_csv(K.TAB / "D1_tabel_episode_v3.csv").set_index("ep")
Yall = P.pivot(index="unit_id", columns="wave", values="conf_any").reindex(columns=W)
SHall = pd.read_parquet(K.CLEAN / "d01_guncangan_v3.parquet")


def clean_between(u_ids: pd.Index, own_ep: int, lo: pd.Timestamp, hi: pd.Timestamp) -> pd.Series:
    """True when no OTHER episode shook the unit >= VI with start in [lo, hi)"""
    s = SHall[(SHall.ep != own_ep) & (SHall.mmi >= K.MMI_CONTAM) & (SHall.date >= lo) & (SHall.date < hi)]
    return ~pd.Series(u_ids, index=u_ids).isin(set(s.unit_id))


rows = []
for e in MAIN_EP:
    pre, post = int(EPT.loc[e, "pra"]), int(EPT.loc[e, "sesudah"])
    ip = K.WIDX[pre]
    d = SE[(SE.ep == e) & SE.keep_act & SE.samep & SE.band.isin(["T", "C"])]
    T = pd.Index(d[d.band == "T"].unit_id); Cc = pd.Index(d[d.band == "C"].unit_id)
    for k in (-3, -2, 0, 1):
        iw = ip + 1 + k                                   # k = 0 post (ip+1); 1 -> ip+2; -2 -> ip-1; -3 -> ip-2
        if iw < 0 or iw >= K.NW or (k < 0 and iw >= ip):
            continue
        wk = W[iw]
        if k == 1:
            lo = WS[pre] - pd.DateOffset(months=K.CONTAM_MONTHS)
            okT = clean_between(T, e, lo, ENUM[wk]); okC = clean_between(Cc, e, lo, ENUM[wk])
        elif k < 0:
            lo = WS[wk] - pd.DateOffset(months=K.CONTAM_MONTHS)   # PAP v3 §7 lead rule
            okT = clean_between(T, e, lo, ENUM[pre]); okC = clean_between(Cc, e, lo, ENUM[pre])
        else:
            okT = pd.Series(True, index=T); okC = pd.Series(True, index=Cc)
        Tu, Cu = T[okT.to_numpy()], Cc[okC.to_numpy()]
        dyT = (Yall.loc[Tu, wk] - Yall.loc[Tu, pre]).dropna()
        dyC = (Yall.loc[Cu, wk] - Yall.loc[Cu, pre]).dropna()
        if len(dyT) == 0 or len(dyC) == 0:
            continue
        hh = (WS[wk] - pd.Timestamp(EPT.loc[e, "main_date"])).days / MPD if k >= 0 else np.nan
        rows.append(dict(ep=e, label=K.EPISODE_LABEL[e], k=k, gelombang=wk, pra=pre, nT=len(dyT), nC=len(dyC),
                         beta=dyT.mean() - dyC.mean(), dasar_T=Yall.loc[dyT.index, pre].mean(),
                         h_buka_jendela_bulan=hh))
EPR = pd.DataFrame(rows)
EPR.to_csv(K.TAB / "d10_episodik_per_episode_v3.csv", index=False)
log.info("EP per episode (beta = (T-C) change from the pre wave; k = 0 post, 1 second post, -2/-3 leads):\n"
         + EPR.to_string(index=False))


def cv3(v: np.ndarray, w: np.ndarray) -> tuple[float, float]:
    est = np.average(v, weights=w)
    E = len(v)
    loo = np.array([np.average(np.delete(v, i), weights=np.delete(w, i)) for i in range(E)])
    se = np.sqrt((E - 1) / E * ((loo - loo.mean()) ** 2).sum())
    return est, se


agg = []
for k, d in EPR.groupby("k"):
    for wn, w in (("bobot sama per episode", np.ones(len(d))), ("bobot jumlah T", d.nT.to_numpy(float))):
        if len(d) < 3:
            continue
        est, se = cv3(d.beta.to_numpy(), w)
        tq = stats.t.ppf(0.975, len(d) - 1)
        agg.append(dict(desain="EP", k=k, bobot=wn, estimasi_pp=100 * est, se_cv3_pp=100 * se,
                        ci_lo=100 * (est - tq * se), ci_hi=100 * (est + tq * se), E=len(d), nT=int(d.nT.sum()),
                        dasar_T_pp=100 * np.average(d.dasar_T, weights=w),
                        h_min=d.h_buka_jendela_bulan.min(), h_maks=d.h_buka_jendela_bulan.max()))
AGG = pd.DataFrame(agg)
AGG.to_csv(K.TAB / "d10_episodik_v3.csv", index=False)
log.info("EP aggregates (CV3 over episodes, t(E-1)):\n" + AGG.to_string(index=False))
t0 = AGG[(AGG.k == 0) & (AGG.bobot == "bobot sama per episode")].estimasi_pp.iloc[0]
assert abs(t0 - (-0.2307)) < 0.005, f"EP l=0 does not reproduce tau (-0.23): {t0}"
log.info(f"check: EP l = 0 equal-episode = {t0:.4f} pp reproduces PAP v3 tau = -0.2307 pp")
log.info("# done")
