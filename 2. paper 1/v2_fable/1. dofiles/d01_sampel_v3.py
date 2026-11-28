"""
d01_sampel_v3.py  (v2_fable, PAP v3)
----------------
PAP v3 sample on the CAS26-R crosswalk. Derived from the frozen c01_sampel.py through c11_sampel_cas26.py.
  1. unit x wave outcome panel with the MEAN-of-members rule (strict: all member villages non-missing; lenient
     variant suffix _lg), n_vil, the v1 max-of-members outcome (conf_any_max), and every outcome, mechanism and
     moderator item of PAP v3 sections 3.1, 10, 11;
  2. unit attributes (province, location source, KRB hazard class);
  3. unit x episode exposure rows for every candidate episode, read from the A3 exposure rebuild on the same
     partition (hash-checked; unit scope asserted equal to the exposure universe);
  4. the episode table under PAP section 4 rules 1-6 (exposure and schedule ONLY).
Changes against c11_sampel_cas26.py:
  - crosswalk rows from K.muat_crosswalk_v3 (CAS26-R, partition asserted identical to A2 on our records);
  - the B12 panel is gone: the second-best crosswalk of R7 is CW2, whose sample is the frozen c01 output;
  - new function kontaminasi_antara(): the lead rule exactly as PAP section 7 words it (no MMI >= VI shock between
    the lead wave's contamination-window start and the pre wave's enumeration), fixing audit finding B2;
  - outputs d01_*_v3.parquet and D1_tabel_episode_v3.csv; data-only identity checks against the A3 files.
No outcome is paired with an episode-aligned pre/post pair here: the episode table counts units, nothing else.

Input:  crosswalk_cassidy_v3.parquet (hash-checked), A2_crosswalk_cas26.parquet (Nias 2005 lineage rows, partition
        check), 4. cleandata/{podes_desa_gelombang, podes_desa_tambahan, mmi_gempa_ringkas,
        podes_satuan_2000_2003_induk2005, crosswalk_unit_induk2005}.parquet, KRB - desa.dta,
        v2_fable/4. cleandata/{c11_units_titik, c11_episode, c11_satuan_episode, c11_mmi_satuan_gempa,
        c01b_mmi_alt_titik}_CAS26.parquet
Output: v2_fable/4. cleandata/d01_{panel_satuan, satuan_atribut, satuan_episode, guncangan, episode,
        panel_2000_2003}_v3.parquet; v2_fable/5. output/tables/D1_tabel_episode_v3.csv (no village codes)
"""
from __future__ import annotations

import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import d00_konfig_v3 as K  # noqa: E402

VIL_02A = ["conf_any", "conf_death_any", "conf_injury_any", "eq_rep_any", "eq_rep_deaths", "pop_m", "pop_f",
           "conf_n_gov", "conf_n_total", "conf_cause_prop", "conf_cause_power", "conf_cause_policy"]
VIL_02C = ["crime_theft", "crime_assault", "crime_robbery", "musy_n", "multi_ethnic", "coastal", "agri_main",
           "st_kel", "urban", "fac_sd_n", "fac_pusk", "fac_market", "aid_center", "aid_kab", "aid_prov", "aid_vgov",
           "dis_any"]


# ── 1. village items -> unit x wave panel ──────────────────────────────────────────────────────────────────────
def muat_desa() -> pd.DataFrame:
    """Village x wave items from 02a and 02c with the derived village-level items."""
    A = pd.read_parquet(K.CLEAN_OLD / "podes_desa_gelombang.parquet", columns=["code", "wave"] + VIL_02A)
    B = pd.read_parquet(K.CLEAN_OLD / "podes_desa_tambahan.parquet", columns=["code", "wave"] + VIL_02C)
    A = A.merge(B, on=["code", "wave"], how="inner", validate="1:1")
    A = A[A.wave.isin(K.WAVES)].copy()
    A["conf_gov_any"] = (A.conf_n_gov > 0).astype(float).where(A.conf_n_gov.notna())
    A["eq_death_any"] = (A.eq_rep_deaths > 0).astype(float).where(A.eq_rep_deaths.notna())
    both = A.conf_cause_prop.notna() & A.conf_cause_policy.notna()
    A["cause_prop_policy"] = np.fmax(A.conf_cause_prop, A.conf_cause_policy).where(both)
    A["pop"] = (A.pop_m + A.pop_f).where(A.pop_m.notna() & A.pop_f.notna())
    return A


def tambah_rekaman_kosong(A: pd.DataFrame, X: pd.DataFrame, log) -> pd.DataFrame:
    """CAS26: villages with a PODES record (has_podes) but no outcome row get a row with every item missing."""
    k = X[X.has_podes & X.wave.isin(K.WAVES)][["wave", "code"]].merge(A[["wave", "code"]], on=["wave", "code"],
                                                                     how="left", indicator=True)
    add = k[k._merge == "left_only"][["wave", "code"]]
    log.info(f"records without an outcome row, added with all items missing: {add.wave.value_counts().sort_index().to_dict()}")
    assert len(add) < 100 and set(add.wave) <= {2005, 2008}
    return pd.concat([A, add], ignore_index=True)


def panel_2000_2003_cas26(X: pd.DataFrame, log) -> pd.DataFrame:
    """2000/2003 history for CAS26 units: value of the CW2 parent unit(s) of the unit's 2005 member villages
    (mean over parents; missing when any parent is missing)."""
    P03 = pd.read_parquet(K.CLEAN_OLD / "podes_satuan_2000_2003_induk2005.parquet")
    C = pd.read_parquet(K.CROSSWALK_CW2, columns=["wave", "code", "unit_id", "in_2005_unit", "keluar_papua05"])
    C = C[(C.wave == 2005) & C.in_2005_unit & C.unit_id.notna() & ~C.keluar_papua05][["code", "unit_id"]]
    L = X[X.wave == 2005][["code", "unit_id"]].merge(C, on="code", suffixes=("", "_cw2"))[["unit_id", "unit_id_cw2"]]
    L = L.drop_duplicates()
    out = []
    for w in (2000, 2003):
        d = L.merge(P03[P03.wave == w][["unit_id", "conf_any"]].rename(columns={"unit_id": "unit_id_cw2"}),
                    on="unit_id_cw2", how="left")
        g = d.groupby("unit_id").conf_any
        v = g.mean().where(g.count() == g.size()).dropna().reset_index()
        out.append(v.assign(wave=w))
    out = pd.concat(out, ignore_index=True)
    log.info(f"2000/2003 history carried to CAS26-R units: {out.groupby('wave').size().to_dict()} unit-waves; CAS26 units "
             f"with > 1 CW2 parent {int((L.groupby('unit_id').size() > 1).sum()):,}")
    return out


def agregasi(A: pd.DataFrame, X: pd.DataFrame, log) -> pd.DataFrame:
    """Unit x wave panel: strict mean (all members answered), lenient mean (_lg), max (conf_any_max), n_vil."""
    M = A.merge(X[["wave", "code", "unit_id"]], on=["wave", "code"], how="inner", validate="1:1")
    g = M.groupby(["wave", "unit_id"], sort=True)
    out = g.size().rename("n_vil").to_frame()
    n = out.n_vil
    for c in K.BIN_ITEMS + K.CNT_ITEMS:
        cnt = g[c].count()
        mean = g[c].mean()
        out[c] = mean.where(cnt == n)            # strict: every member village answered
        out[c + "_lg"] = mean.where(cnt > 0)     # lenient: members that answered
        out["n_" + c] = cnt
    for c in K.SUM_ITEMS:
        cnt = g[c].count()
        out[c] = g[c].sum(min_count=1).where(cnt == n)
    for c in K.MAX_ITEMS:
        cnt = g[c].count()
        out[c + "_max"] = g[c].max().where(cnt == n)
    out = out.reset_index()
    out["conf_miss"] = out.conf_any.isna().astype(float)     # item non-response given a record (R10)
    log.info(f"panel: {len(out):,} unit-waves, {out.unit_id.nunique():,} units; multi-member share by wave "
             f"{out.groupby('wave').n_vil.apply(lambda s: round((s > 1).mean(), 4)).to_dict()}")
    return out


# ── 2. unit attributes ─────────────────────────────────────────────────────────────────────────────────────────
def atribut_satuan(X: pd.DataFrame, log) -> pd.DataFrame:
    T = pd.read_parquet(K.UNITS_TITIK,
                        columns=["unit_id", "has_podes05", "adm1", "geo_src", "lon", "lat", "area_km2"])
    krb = pd.read_stata(K.KRB_DTA, convert_categoricals=False, columns=["cc_4", "krb_majority"])
    krb = krb[krb.cc_4.str.len() == 10].copy()
    krb["high"] = (krb.krb_majority == 4).astype(float).where(krb.krb_majority > 0)   # 0 = no data
    # village codes in the KRB file match the 2011 vintage best (97.7%); fall back to other waves for the rest
    m = []
    left = krb.copy()
    for w in (2011, 2014, 2008, 2018, 2021, 2024, 2005):
        xw = X[X.wave == w][["code", "unit_id"]].drop_duplicates("code")
        hit = left.merge(xw, left_on="cc_4", right_on="code", how="inner")
        m.append(hit[["unit_id", "high"]].assign(wave_match=w))
        left = left[~left.cc_4.isin(hit.cc_4)]
    m = pd.concat(m, ignore_index=True)
    log.info(f"KRB: {len(krb):,} villages, matched {len(m):,} ({len(m) / len(krb):.1%}); by vintage "
             f"{m.wave_match.value_counts().to_dict()}")
    u = m.dropna(subset=["high"]).groupby("unit_id").high.agg(["mean", "size"])
    T["krb_high"] = T.unit_id.map((u["mean"] >= 0.5).astype(float))
    T["krb_n_vil"] = T.unit_id.map(u["size"])
    log.info(f"units with a KRB class: {T.krb_high.notna().sum():,} of {len(T):,}; high share "
             f"{T.krb_high.mean():.3f}")
    return T


# ── 3. episodes and unit x episode exposure ───────────────────────────────────────────────────────────────────
def muat_episode(log) -> tuple[pd.DataFrame, pd.DataFrame]:
    """All 04d episodes with main-shock date and depth; candidate flag."""
    E = pd.read_parquet(K.EPISODE)
    S = pd.read_parquet(K.CLEAN_OLD / "mmi_gempa_ringkas.parquet",
                        columns=["event_id", "time_utc", "lat", "lon", "depth_km", "mag"])
    S["t"] = pd.to_datetime(S.time_utc, format="ISO8601").dt.tz_localize(None)
    S = S.set_index("event_id")
    E["main_date"] = E.main_event.map(S.t).dt.normalize()         # UTC date, as 04d dates events
    E["main_lat"], E["main_lon"], E["main_depth"] = (E.main_event.map(S[c]) for c in ("lat", "lon", "depth_km"))
    E["end_date"] = E.end.dt.normalize()
    E["kandidat"] = (E.main_date > K.ENUM_START[2005]) & (E.main_date < K.ENUM_START[2024]) & (E.n_vi >= 1)
    es = K.ENUM_START.to_numpy()
    E["j_act"] = np.searchsorted(es, E.main_date.to_numpy(), side="left") - 1      # last wave enumerated before
    E.loc[(E.j_act < 0) | (E.j_act >= K.NW - 1), "j_act"] = -1
    log.info(f"episodes {len(E)}; candidates 2005-2024 with >= 1 VI unit: {int(E.kandidat.sum())}")
    return E, S


def hav(lon1, lat1, lon2, lat2):
    p = np.pi / 180
    a = np.sin((lat2 - lat1) * p / 2) ** 2 + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(a))


def baris_satuan_episode(E: pd.DataFrame, T: pd.DataFrame, log) -> pd.DataFrame:
    """Unit x candidate-episode rows: episode MMI (max over member events), std, point/alt MMI, distance."""
    cand = E[E.kandidat]
    SE = pd.read_parquet(K.SATUAN_EPISODE, columns=["unit_id", "ep", "mmi"])
    R = SE[SE.ep.isin(cand.ep)].merge(T[["unit_id", "adm1", "geo_src", "lon", "lat", "krb_high"]], on="unit_id",
                                      how="left")
    assert R.geo_src.notna().all()
    R = R[R.geo_src != "none"].copy()         # units without any location have no exposure (PAP §3.5)
    # ShakeMap std and event-level alternatives: take the member event that gives the unit's episode maximum
    ev2ep = {x: r.ep for r in cand.itertuples() for x in r.events.split(";")}
    G = pd.read_parquet(K.MMI_SATUAN_GEMPA, columns=["event_id", "unit_id", "mmi_mean", "mmi_std"])
    G = G[G.event_id.isin(ev2ep)].copy()
    G["ep"] = G.event_id.map(ev2ep)
    G = G.sort_values(["unit_id", "ep", "mmi_mean"], ascending=[True, True, False]).drop_duplicates(["unit_id", "ep"])
    R = R.merge(G[["unit_id", "ep", "mmi_std"]], on=["unit_id", "ep"], how="left")
    alt_p = K.MMI_ALT_TITIK
    if alt_p.exists():
        AP = pd.read_parquet(alt_p)
        AP["ep"] = AP.event_id.map(ev2ep)
        AP = AP.dropna(subset=["ep"])
        AP["ep"] = AP.ep.astype(int)
        # episode value = max over member events; alt only if every member event has an alternative grid
        n_ev = cand.set_index("ep").n_events
        has_alt = AP.groupby("ep").apply(lambda d: d.alt_code.notna().groupby(d.event_id).any().sum()) == n_ev
        a = AP.groupby(["unit_id", "ep"]).agg(mmi_point=("mmi_point", "max"), mmi_alt=("mmi_alt", "max")).reset_index()
        a.loc[~a.ep.map(has_alt).fillna(False).astype(bool), "mmi_alt"] = np.nan
        R = R.merge(a, on=["unit_id", "ep"], how="left")
        log.info(f"c01b merged: episodes with a complete alternative ShakeMap: {int(has_alt.sum())} "
                 f"({sorted(has_alt[has_alt].index.tolist())})")
    else:
        R["mmi_point"], R["mmi_alt"] = np.nan, np.nan
        log.warning(f"{alt_p.name} not found: mmi_point and mmi_alt left missing (R5 unavailable)")
    R = R.merge(cand[["ep", "main_lat", "main_lon", "main_depth"]], on="ep")
    epi = hav(R.lon, R.lat, R.main_lon, R.main_lat)
    R["dist_hypo_km"] = np.sqrt(epi ** 2 + R.main_depth.fillna(0) ** 2)
    R["band"] = pita(R.mmi)
    R = R.drop(columns=["main_lat", "main_lon", "main_depth", "lon", "lat", "geo_src"])
    log.info(f"unit x candidate-episode rows {len(R):,}; band counts {R.band.value_counts().to_dict()}")
    return R


def pita(mmi: pd.Series | np.ndarray) -> np.ndarray:
    m = np.asarray(mmi, float)
    return np.select([m >= K.MMI_T, m >= K.MMI_VI, m >= K.MMI_C_LO], ["T", "VI", "C"], "R")


def guncangan(E: pd.DataFrame) -> pd.DataFrame:
    """Every unit x episode exposure at MMI >= VI (all episodes 1990-2024), dated by the episode's main shock."""
    SE = pd.read_parquet(K.SATUAN_EPISODE, columns=["unit_id", "ep", "mmi"])
    SH = SE[SE.mmi >= K.MMI_CONTAM].merge(E[["ep", "main_date"]], on="ep")
    return SH.rename(columns={"main_date": "date"})[["unit_id", "ep", "date", "mmi"]]


# ── 4. contamination (shared with c02) ─────────────────────────────────────────────────────────────────────────
def kontaminasi(rows: pd.DataFrame, SH: pd.DataFrame, j: np.ndarray, j_act: np.ndarray, months: int = K.CONTAM_MONTHS,
                lead_waves: bool = False, window_days: int | None = None):
    """
    keep mask for unit x episode rows under pair (pre = WAVES[j[e]], post = WAVES[j[e]+1]):
    a row is dropped when ANY MMI >= VI episode shakes the unit inside [WIN_START[pre] - months, ENUM_START[post]],
    except the focal episode itself when the pair is the episode's actual pair (PAP §4 rule 6; §6.1).
    `window_days` (v1 replication) replaces the calendar-month offset by a fixed number of days.
    With lead_waves=True also returns an (n_rows x NW) mask for single waves w: dropped when a shock other than
    the focal episode at its actual post wave lies in [WIN_START[w] - months, ENUM_START[w]].
    rows: columns e (episode position), u (unit position), ep; SH: columns u, ep, date.
    """
    e = rows.e.to_numpy()
    jr = j[e]
    if window_days is None:
        lo_w = np.array([(K.WIN_START[w] - pd.DateOffset(months=months)).to_datetime64() for w in K.WAVES])
    else:
        lo_w = np.array([(K.WIN_START[w] - pd.Timedelta(days=window_days)).to_datetime64() for w in K.WAVES])
    hi_w = K.ENUM_START.to_numpy()
    sh = SH.merge(rows[["u", "e", "ep"]].reset_index().rename(columns={"ep": "focal", "index": "row"}), on="u")
    r = sh.row.to_numpy()
    d = sh.date.to_numpy()
    own = (sh.ep.to_numpy() == sh.focal.to_numpy())
    at_actual = (jr[r] == j_act[e[r]])
    inwin = (d >= lo_w[jr[r]]) & (d <= hi_w[jr[r] + 1])
    keep = np.ones(len(rows), bool)
    keep[r[inwin & ~(own & at_actual)]] = False
    if not lead_waves:
        return keep
    keep_w = np.ones((len(rows), K.NW), bool)
    for w in range(K.NW):
        inw = (d >= lo_w[w]) & (d <= hi_w[w])
        own_post = own & (w == j_act[e[r]] + 1)
        keep_w[r[inw & ~own_post], w] = False
    return keep, keep_w


def kontaminasi_antara(rows: pd.DataFrame, SH: pd.DataFrame, j_act: np.ndarray,
                       months: int = K.CONTAM_MONTHS) -> np.ndarray:
    """
    Lead rule of PAP v3 section 7 (the stricter wording of PAP v2 section 7; audit finding B2).
    Returns keep_b, an (n_rows x NW x NW) mask: keep_b[r, w, jp] is True when NO MMI >= VI shock of any episode hits
    the unit inside [WIN_START[w] - months, ENUM_START[jp]], for a lead wave w <= pre wave jp. The single exception
    is the one the frozen code already had and that never arises at an actual pair: the focal episode's own quake
    when the lead wave is that episode's actual post wave (placebo pairs after the quake). Entries with w > jp are
    False. For w == jp the window is the pre wave's own window, a subset of the pair window of kontaminasi().
    rows: columns e, u, ep; SH: columns u, ep, date.
    """
    e = rows.e.to_numpy()
    lo_w = np.array([(K.WIN_START[w] - pd.DateOffset(months=months)).to_datetime64() for w in K.WAVES])
    hi_w = K.ENUM_START.to_numpy()
    sh = SH.merge(rows[["u", "e", "ep"]].reset_index().rename(columns={"ep": "focal", "index": "row"}), on="u")
    r = sh.row.to_numpy()
    d = sh.date.to_numpy()
    own = (sh.ep.to_numpy() == sh.focal.to_numpy())
    ja = j_act[e[r]]
    keep_b = np.zeros((len(rows), K.NW, K.NW), bool)
    for w in range(K.NW):
        own_post = own & (w == ja + 1)
        for jp in range(w, K.NW):
            inw = (d >= lo_w[w]) & (d <= hi_w[jp])
            k = np.ones(len(rows), bool)
            k[r[inw & ~own_post]] = False
            keep_b[:, w, jp] = k
    return keep_b


# ── 5. episode table (exposure and schedule only) ──────────────────────────────────────────────────────────────
def tabel_episode(E: pd.DataFrame, R: pd.DataFrame, SH: pd.DataFrame, log) -> pd.DataFrame:
    cand = E[E.kandidat].reset_index(drop=True)
    pos = pd.Series(np.arange(len(cand)), index=cand.ep)
    units = np.sort(R.unit_id.unique())
    upos = pd.Series(np.arange(len(units)), index=units)
    rows = R.assign(e=pos.loc[R.ep].to_numpy(), u=upos.loc[R.unit_id].to_numpy()).reset_index(drop=True)
    sh = SH[SH.unit_id.isin(units)].assign(u=lambda d: upos.loc[d.unit_id].to_numpy())
    j_act = cand.j_act.to_numpy()
    valid_j = j_act >= 0
    keep = kontaminasi(rows, sh, np.where(valid_j, j_act, 0), j_act)
    keep &= valid_j[rows.e.to_numpy()]
    keep &= ~rows.adm1.isin(K.PROV_EXCLUDED).to_numpy()
    rows["keep_act"] = keep
    # same-province flag: province contains >= 1 T unit of the episode (exposure only, pair-independent)
    tp = rows[(rows.band == "T") & ~rows.adm1.isin(K.PROV_EXCLUDED)].groupby("e").adm1.apply(set)
    rows["samep"] = [a in tp.get(e, set()) for e, a in zip(rows.e, rows.adm1)]
    rr = rows[rows.keep_act]
    cnt = rr.groupby("e").apply(lambda d: pd.Series({
        "n_T": int((d.band == "T").sum()), "n_C": int(((d.band == "C") & d.samep).sum()),
        "n_C_jauh": int(((d.band == "C") & ~d.samep).sum()), "n_C_semua": int((d.band == "C").sum()),
        "n_VI": int((d.band == "VI").sum()), "n_VII": int(((d.mmi >= K.MMI_T) & (d.mmi < K.MMI_VIII)).sum()),
        "n_VIII": int((d.mmi >= K.MMI_VIII).sum()), "n_T75": int((d.mmi >= K.MMI_T75).sum()),
        "n_R": int((d.band == "R").sum()), "n_T6": int((d.mmi >= K.MMI_VI).sum()),
        "n_prov_T": int(d[d.band == "T"].adm1.nunique())}), include_groups=False)
    tab = cand[["ep", "main_event", "main_date", "end_date", "start", "mag", "n_events", "mmi_max", "j_act"]].copy()
    tab["label"] = tab.ep.map(K.EPISODE_LABEL).fillna("")
    tab = tab.join(cnt.reindex(range(len(cand))).fillna(0).astype(int))
    pre = np.where(valid_j, np.array(K.WAVES)[np.clip(j_act, 0, K.NW - 1)], 0)
    post = np.where(valid_j, np.array(K.WAVES)[np.clip(j_act + 1, 0, K.NW - 1)], 0)
    tab["pra"], tab["sesudah"] = pre, post
    ws = pd.Series([K.WIN_START[w] if w else pd.NaT for w in post])
    es = pd.Series([K.ENUM_START[w] if w else pd.NaT for w in post])
    tab["h_e"] = K.months_between(tab.main_date, ws).round(1)                   # months quake -> post window start
    tab["h_e_akhir"] = K.months_between(tab.main_date, es).round(1)             # months quake -> post enumeration
    tab["aturan3_jendela_utuh"] = (ws.to_numpy() >= tab.end_date.to_numpy())
    tab["aturan1_rentang"] = tab.kandidat if "kandidat" in tab else True
    tab["aturan4_min_TC"] = (tab.n_T >= K.MIN_T) & (tab.n_C >= K.MIN_C)
    tab["utama"] = valid_j & tab.aturan3_jendela_utuh & tab.aturan4_min_TC
    tab["perluasan_VI"] = valid_j & tab.aturan3_jendela_utuh & (tab.n_T6 >= K.MIN_T) & (tab.n_C >= K.MIN_C) & ~tab.utama
    tab["K_lead"] = np.where(valid_j, j_act, 0)
    # recall-window position, COVID overlap, first-stage observability
    pre_ws = pd.Series([K.WIN_START[w] if w else pd.NaT for w in pre])
    pre_es = pd.Series([K.ENUM_START[w] if w else pd.NaT for w in pre])
    ov = lambda a, b: (a <= K.COVID[1]) & (b >= K.COVID[0])
    tab["covid_pra"] = ov(pre_ws, pre_es).fillna(False).to_numpy()
    tab["covid_sesudah"] = ov(ws, es).fillna(False).to_numpy()
    dw = [K.DISASTER_WINDOW[w] if w else (pd.NaT, pd.NaT) for w in post]
    tab["tahap1_teramati"] = [(w[0] <= t <= w[1]) if w[0] is not pd.NaT else False for w, t in zip(dw, tab.main_date)]
    tab["fase"] = np.select([tab.h_e <= K.PHASE_EARLY_MAX, tab.h_e > K.PHASE_LATE_MIN], ["awal", "akhir"], "tengah")
    # v1 rules (PAP §5.4 replication): ambiguity 61 days, >= 10 T before contamination, horizon >= 6 months
    es_all = K.ENUM_START.to_numpy()
    amb = np.zeros(len(tab), bool)
    for t in es_all:
        dd = (tab.main_date - t).dt.days
        amb |= (dd >= 0) & (dd < K.V1["AMBIG_DAYS"])
    tab["v1_ambigu"] = amb
    nT_raw = rows[rows.band == "T"].groupby("e").size().reindex(range(len(cand)), fill_value=0).to_numpy()
    nC_raw = rows[rows.band == "C"].groupby("e").size().reindex(range(len(cand)), fill_value=0).to_numpy()
    tab["v1_horizon"] = ((es - tab.main_date).dt.days / K.V1["DAYS_PER_MONTH"]).round(1)
    tab["v1_utama"] = valid_j & ~amb & (nT_raw >= K.V1["MIN_T"]) & (nC_raw > 0) & (tab.v1_horizon >= K.V1["MIN_H_MONTHS"])
    tab = tab.drop(columns=["aturan1_rentang"]) if "aturan1_rentang" in tab else tab
    log.info(f"main episodes (rules 1-6): {int(tab.utama.sum())}  -> {tab[tab.utama].ep.tolist()}; "
             f"VI expansion: {int(tab.perluasan_VI.sum())}; v1 main set: {tab[tab.v1_utama].ep.tolist()}")
    return tab, rows[["ep", "unit_id", "e", "u", "keep_act", "samep"]]


def cek_identitas(panel: pd.DataFrame, R: pd.DataFrame, tab: pd.DataFrame, log) -> None:
    """Data-only checks against the A3 files on the same partition (no outcome is paired with an episode)."""
    for f, new, keys in (("c01_panel_satuan_CAS26.parquet", panel, ["wave", "unit_id"]),
                         ("c01_satuan_episode_CAS26.parquet", R, ["ep", "unit_id"]),
                         ("c01_episode_CAS26.parquet", tab, ["ep"])):
        p = K.CLEAN / f
        if not p.exists():
            log.warning(f"{f} not on disk: identity check skipped")
            continue
        old = pd.read_parquet(p).sort_values(keys).reset_index(drop=True)
        new = new.sort_values(keys).reset_index(drop=True)[old.columns]
        pd.testing.assert_frame_equal(old, new, check_dtype=False, check_exact=False, rtol=0, atol=1e-12)
        log.info(f"identical to {f}: {len(new):,} rows x {new.shape[1]} columns")


def main() -> None:
    t0 = time.time()
    log = K.get_log("d01_sampel_v3")
    K.check_crosswalk(log)
    K.check_inputs(log, K.INPUT_SHA256, K.CLEAN)
    K.check_schedule(log)
    X = K.muat_crosswalk_v3(log)
    # the exposure of the A3 run was built for exactly these units
    uni = set(pd.read_parquet(K.UNITS_TITIK, columns=["unit_id"]).unit_id)
    assert set(X.unit_id) == uni, "unit scope differs from the exposure universe of the A3 run"
    log.info(f"unit scope equals the exposure universe of the A3 run: {len(uni):,} units")
    A = muat_desa()
    A = tambah_rekaman_kosong(A, X, log)
    log.info(f"village x wave items: {len(A):,} rows")
    panel = agregasi(A, X, log)
    panel.to_parquet(K.CLEAN / f"d01_panel_satuan{K.SUFX}.parquet", index=False)

    T = atribut_satuan(X, log)
    T.to_parquet(K.CLEAN / f"d01_satuan_atribut{K.SUFX}.parquet", index=False)
    P03 = panel_2000_2003_cas26(X, log)
    P03.to_parquet(K.CLEAN / f"d01_panel_2000_2003{K.SUFX}.parquet", index=False)

    E, _ = muat_episode(log)
    R = baris_satuan_episode(E, T, log)
    SH = guncangan(E)
    tab, keepact = tabel_episode(E, R, SH, log)
    R = R.merge(keepact[["ep", "unit_id", "keep_act", "samep"]], on=["ep", "unit_id"], how="left")
    R.to_parquet(K.CLEAN / f"d01_satuan_episode{K.SUFX}.parquet", index=False)
    SH.to_parquet(K.CLEAN / f"d01_guncangan{K.SUFX}.parquet", index=False)
    tab.to_parquet(K.CLEAN / f"d01_episode{K.SUFX}.parquet", index=False)
    pub = tab[tab.utama | tab.perluasan_VI | tab.v1_utama | (tab.n_T > 0)].copy()
    pub = pub[["ep", "label", "main_date", "end_date", "mag", "n_events", "mmi_max", "pra", "sesudah", "h_e", "h_e_akhir",
               "n_T", "n_C", "n_C_jauh", "n_C_semua", "n_VI", "n_VII", "n_VIII", "n_T75", "n_R", "n_prov_T", "K_lead",
               "aturan3_jendela_utuh", "aturan4_min_TC", "utama", "perluasan_VI", "covid_pra", "covid_sesudah",
               "tahap1_teramati", "fase", "v1_ambigu", "v1_horizon", "v1_utama"]]
    pub.to_csv(K.TAB / f"D1_tabel_episode{K.SUFX}.csv", index=False)
    pd.set_option("display.width", 300)
    log.info("episode table (main and expansion):\n" + pub[pub.utama | pub.perluasan_VI | pub.v1_utama][
        ["ep", "label", "main_date", "pra", "sesudah", "h_e", "n_T", "n_C", "n_C_jauh", "n_VI", "n_VII", "n_VIII",
         "K_lead", "covid_pra", "covid_sesudah", "tahap1_teramati", "utama", "perluasan_VI", "v1_utama"]].to_string(index=False))
    cek_identitas(panel, R, tab, log)
    for f in ["d01_panel_satuan", "d01_satuan_atribut", "d01_satuan_episode", "d01_guncangan", "d01_episode",
              "d01_panel_2000_2003"]:
        p = K.CLEAN / f"{f}{K.SUFX}.parquet"
        assert p.exists()
        log.info(f"Output: {p.name} ({p.stat().st_size / 1e6:.1f} MB)")
    log.info(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
