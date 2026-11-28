"""
d36_regresi_rata_rata_v4.py  (v2_fable; deviations D19 and D20, logged in log_deviasi_v3.md 09:01 before this code)
---------------------------
Regression to the mean in the A1 main specification (dCdH-P FE, KRB 3-4, MMI >= VI).

  --tahap diagnosis   (D19, observed assignment only; CV3 leave-one-earthquake-out, t(16))
      (a) comparator cells = province x status of the outcome at F-2 (0, 1, none): placebo k=-2, l=0, l=1;
      (b) placebo k=-2 leave-one-earthquake-out replicate per defining earthquake, with switcher counts;
      (c) outcome level at F-2 and F-1, switchers vs comparators of the (province, F) cell, dCdH weights.
  --tahap penanganan  (D20)
      D15 estimator (cells = province x 1[Y_{F-1} > 0]; overlap >= 30 in the fine cells = main, 0 = beside) on the
      observed assignment and on every d34 draw (same npz, no new draws; cells rebuilt per draw from that draw's
      censored Y). Conditional RI (draws with switchers within +-25% of observed, D18 rule) = main inference;
      unconditional beside. Leave-one-earthquake-out sign. Balance of 13 2005 covariates (level difference within
      (cell, F), dCdH weights, SD of x), observed vs conditional draws, joint sum of z^2. Bracket with A1 (d34b).
Input : 4. cleandata/{d10_panel_paparan_v3_vi.dta, d21b_krb_satuan_v3.dta, d34_tarikan_waktu_v4.npz,
        d24_kovariat2005_v3.dta}, 5. output/tables/{d31_hasil_v3.csv, d24_utama_v3.csv, d34b_ri_bersyarat_v4.csv}
Output: 5. output/tables/d36_diagnosis_v4.csv, d36_plasebo_per_gempa_v4.csv, d36_level_pra_v4.csv,
        d36_penanganan_v4.csv, d36_keseimbangan_v4.csv, d36_kurung_v4.csv, d36_tarikan_v4.csv
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d36_regresi_rata_rata_v4.py" --tahap diagnosis
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d31_endogenitas_v3 import dcdh_g  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tahap", choices=["diagnosis", "penanganan"], required=True)
TAHAP = ap.parse_args().tahap
log = K.get_log(f"d36_regresi_rata_rata_v4_{TAHAP}")
T, MINC, ESTAR, TOL = 7, 30, 17, 1e-8
TQ = stats.t.ppf(0.975, ESTAR - 1)
SEED = 20261115
KEYS = [("Placebo_1", "k=-2"), ("Effect_1", "l=0"), ("Effect_2", "l=1")]
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]

# ── A1 population and observed panel (as d34) ──────────────────────────────────────────────────────────────────
L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())
n = len(uids)


def wide(col: str) -> np.ndarray:
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov = U1.prov.to_numpy(int)
ep = U1.ep_fe.to_numpy(int)
Yraw = wide("y")
Y0 = wide("y_fe")
D0 = wide("d_fe").astype(int)
ti = np.arange(T)[None, :]
log.info(f"A1 population {n:,} units")


def cell_fm1(Y: np.ndarray) -> np.ndarray:
    """D15 cells: province x 1[Y > 0] read at F-1 (dcdh_g reads column f-1); -1 if Y missing."""
    return np.where(np.isfinite(Y), prov[:, None] * 2 + (Y > 0), -1).astype(int)


def cell_fm2(Y: np.ndarray) -> np.ndarray:
    """D19a cells: province x status of Y at F-2 (column t holds Y[:, t-1]); 2 = none (t = 0 or missing)."""
    s = np.full(Y.shape, 2, int)
    prev = Y[:, :-1]
    s[:, 1:] = np.where(np.isfinite(prev), (prev > 0).astype(int), 2)
    return prov[:, None] * 3 + s


def cv3(Y, D, cell, minc, P_=1):
    """full estimate + leave-one-earthquake-out replicates (switchers of earthquake e set to missing)."""
    full = dcdh_g(Y, D, cell, minc=minc, L_=2, P_=P_)
    eps = sorted(int(e) for e in np.unique(ep[(D.max(1) > 0) & (D[:, 0] == 0)]) if e > 0)
    reps = {}
    for e in eps:
        Yk = Y.copy()
        Yk[ep == e] = np.nan
        reps[e] = dcdh_g(Yk, D, cell, minc=minc, L_=2, P_=P_)
    return full, reps


def summarize(full, reps, label, minc):
    rows = []
    for k, h in KEYS:
        b = full[k]
        v = np.array([r[k] for r in reps.values()], float)
        v = v[np.isfinite(v)]
        c = v[np.abs(v - b) > TOL]
        E = len(c)
        se = float(np.sqrt((E - 1) / E * ((c - c.mean()) ** 2).sum())) if E >= 2 else np.nan
        rows.append(dict(varian=label, aturan_overlap=minc, horizon=h, b=100 * b, se=100 * se,
                         lo=100 * (b - TQ * se), hi=100 * (b + TQ * se), p=float(2 * stats.t.sf(abs(b / se), ESTAR - 1)),
                         N_berpindah=int(full[f"N_{k}"]), dasar_T=100 * full[f"Ybase_{k}"],
                         sel_dibuang=full["n_sel_dibuang"], loo_min=100 * c.min() if E else np.nan,
                         loo_max=100 * c.max() if E else np.nan,
                         tanda_stabil=bool(E > 0 and np.all(np.sign(c) == np.sign(b))), E=E))
    return rows


def groups(Y, D, cell, minc):
    """yield (f, a, s_mask, c_mask) for the l = 0 sample of dcdh_g, with the same overlap exclusion."""
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T + 99)
    sw = (D1 == 0) & (F < T) & (F >= 1)
    base0 = D1 == 0
    cell2 = cell if cell.ndim == 2 else np.repeat(cell[:, None], T, axis=1)
    for f in np.unique(F[sw]):
        a = f - 1
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, a])
        ca = cell2[:, a]
        s_i, c_i = sw & (F == f) & ok, base0 & (F > f) & ok
        yield f, a, s_i, c_i, ca, minc


def weighted_gap(X, Y, D, cell, minc):
    """dCdH-weighted (switchers per cell) mean of x among switchers minus comparators of their (cell, F); X (n, k).
    Missing x is skipped within the cell. Returns gap per column and switcher weight."""
    k = X.shape[1]
    fin = np.isfinite(X)
    Xz = np.where(fin, X, 0.0)
    num = np.zeros(k)
    den = np.zeros(k)
    for f, a, s_i, c_i, ca, mc in groups(Y, D, cell, minc):
        cs, cc = ca[s_i], ca[c_i]
        if not len(cs):
            continue
        u, inv_s = np.unique(cs, return_inverse=True)
        pos = {c: j for j, c in enumerate(u)}
        jc = np.array([pos.get(c, -1) for c in cc]) if len(cc) else np.zeros(0, int)
        m = jc >= 0
        nc_cnt = np.bincount(jc[m], minlength=len(u))
        keep = nc_cnt >= max(mc, 1)
        ns = np.bincount(inv_s, minlength=len(u))
        for q in range(k):
            ss = np.bincount(inv_s, weights=Xz[s_i, q], minlength=len(u))
            sn = np.bincount(inv_s, weights=fin[s_i, q], minlength=len(u))
            cs_ = np.bincount(jc[m], weights=Xz[c_i][m, q], minlength=len(u))
            cn = np.bincount(jc[m], weights=fin[c_i][m, q], minlength=len(u))
            g = keep & (sn > 0) & (cn > 0)
            num[q] += (ns[g] * (ss[g] / sn[g] - cs_[g] / cn[g])).sum()
            den[q] += ns[g].sum()
    return num / np.maximum(den, 1)


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════
if TAHAP == "diagnosis":
    rows = []
    # identity: province cells reproduce d24
    M24 = pd.read_csv(K.TAB / "d24_utama_v3.csv")
    M24 = M24[M24.desain == "fe"]
    for minc in (0, MINC):
        full, reps = cv3(Y0, D0, prov, minc)
        for k, h in KEYS[1:]:
            ref = M24[(M24.aturan_overlap == minc) & (M24.horizon == h)].b.iloc[0]
            assert abs(100 * full[k] - ref) < 1e-6, (minc, h, 100 * full[k], ref)
        rows += summarize(full, reps, "A1 (sel provinsi)", minc)
        if minc == MINC:
            # (b) placebo per earthquake
            Fsw = np.where((D0.max(1) > 0) & (D0[:, 0] == 0), D0.argmax(1), -1)
            pe = []
            for e, r in reps.items():
                pe.append(dict(gempa=e, plasebo_tanpa_gempa=100 * r["Placebo_1"],
                               geser_plasebo=100 * (full["Placebo_1"] - r["Placebo_1"]),
                               efek_l1_tanpa_gempa=100 * r["Effect_2"],
                               n_berpindah=int(((ep == e) & (Fsw > 0)).sum()),
                               kohort=",".join(sorted({str(K.WAVES[g]) for g in Fsw[(ep == e) & (Fsw > 0)]}))))
            PE = pd.DataFrame(pe).sort_values("geser_plasebo", key=np.abs, ascending=False)
            PE.to_csv(K.TAB / "d36_plasebo_per_gempa_v4.csv", index=False)
            log.info(f"(b) placebo k=-2 (overlap 30) = {100 * full['Placebo_1']:.3f}; leave-one-earthquake-out, "
                     "sorted by |shift| (geser = full - without e):\n" + PE.round(3).to_string(index=False))
            # (c) outcome levels at F-2 and F-1
            lv = []
            for f, a, s_i, c_i, ca, mc in groups(Y0, D0, prov, minc):
                for c in np.unique(ca[s_i]):
                    s, cc = s_i & (ca == c), c_i & (ca == c)
                    if cc.sum() < mc or not s.any():
                        continue
                    r = dict(kohort=K.WAVES[f], provinsi=int(c), n_s=int(s.sum()), n_c=int(cc.sum()),
                             s_Fm1=Y0[s, a].mean(), c_Fm1=Y0[cc, a].mean())
                    if a >= 1:
                        s2, c2 = s & np.isfinite(Y0[:, a - 1]), cc & np.isfinite(Y0[:, a - 1])
                        r.update(s_Fm2=Y0[s2, a - 1].mean() if s2.any() else np.nan,
                                 c_Fm2=Y0[c2, a - 1].mean() if c2.any() else np.nan)
                    lv.append(r)
            LV = pd.DataFrame(lv)
            LV.to_csv(K.TAB / "d36_level_pra_v4.csv", index=False)
            w = LV.n_s
            agg = {c: float(np.average(LV[c].dropna(), weights=w[LV[c].notna()])) for c in
                   ("s_Fm2", "c_Fm2", "s_Fm1", "c_Fm1")}
            log.info("(c) outcome level (share with mass fight), switcher-weighted over (province, F) cells, overlap 30: "
                     + str({k: round(100 * v, 2) for k, v in agg.items()}) + " (pp)")
            for coh, gq in LV.groupby("kohort"):
                ww = gq.n_s
                log.info(f"    cohort {coh}: switchers {int(ww.sum())}: " + str(
                    {c: round(100 * float(np.average(gq[c].dropna(), weights=ww[gq[c].notna()])), 2)
                     for c in ("s_Fm2", "c_Fm2", "s_Fm1", "c_Fm1") if c in gq and gq[c].notna().any()}))
    # (a) cells = province x status at F-2
    C2 = cell_fm2(Y0)
    for minc in (0, MINC):
        full, reps = cv3(Y0, D0, C2, minc)
        rows += summarize(full, reps, "D19a sel provinsi x status F-2", minc)
    R = pd.DataFrame(rows)
    R.to_csv(K.TAB / "d36_diagnosis_v4.csv", index=False)
    log.info("(a) A1 vs cells province x status at F-2 (pp; CV3 t(16)):\n" + R.round(3).to_string(index=False))
    log.info("# done (diagnosis)")
    sys.exit(0)

# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# penanganan (D20)
Z = np.load(K.CLEAN / "d34_tarikan_waktu_v4.npz")
assert np.array_equal(Z["uids"], uids) and int(Z["seed"]) == SEED
Gb, Cb, Db = Z["G"].astype(int), Z["C"].astype(int), Z["D"]
B = len(Gb)
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)
sdx = np.nanstd(X, axis=0, ddof=1)


def stat(Y: np.ndarray, D: np.ndarray) -> dict:
    cell = cell_fm1(Y)
    o = {}
    for minc in (0, MINC):
        r = dcdh_g(Y, D, cell, minc=minc, L_=2, P_=1)
        for k, h in KEYS:
            o[f"{h}|{minc}"] = 100 * r[k]
        o[f"N|{minc}"] = r["N_Effect_1"]
    gap = weighted_gap(X, Y, D, cell, MINC) / sdx
    for c, g in zip(COV, gap):
        o[f"bal|{c}"] = g
    return o


obs = stat(Y0, D0)
D31 = pd.read_csv(K.TAB / "d31_hasil_v3.csv")
D31 = D31[D31.varian.str.startswith("D15") & (D31.desain == "fe")]
for minc in (0, MINC):
    for h in ("l=0", "l=1"):
        ref = D31[(D31.aturan_overlap == minc) & (D31.horizon == h)].b.iloc[0]
        assert abs(obs[f"{h}|{minc}"] - ref) < 1e-6, (h, minc, obs[f"{h}|{minc}"], ref)
log.info("check: observed D20 statistics reproduce D15 in d31_hasil_v3.csv (l = 0, 1; overlap 0 and 30)")
OBS_SW = int(pd.read_parquet(K.CLEAN / "d34_mu_v4.parquet").switcher.sum())
nsw = ((Gb > 0) & ~Db).sum(1)
sel = (nsw >= 0.75 * OBS_SW) & (nsw <= 1.25 * OBS_SW)
log.info(f"observed switchers {OBS_SW}; draws within +-25%: {int(sel.sum())} of {B}")

draws = []
for b in range(B):
    Y = np.where((ti < Cb[b][:, None]) & ~Db[b][:, None], Yraw, np.nan)
    D = ((Gb[b][:, None] > 0) & (ti >= Gb[b][:, None])).astype(int)
    draws.append(stat(Y, D))
    if (b + 1) % 200 == 0:
        log.info(f"  {b + 1}/{B} draws")
DR = pd.DataFrame(draws)
DR["n_berpindah_tarikan"] = nsw
DR.to_csv(K.TAB / "d36_tarikan_v4.csv", index=False)

# leave-one-earthquake-out on the observed assignment (sign stability)
_, reps30 = cv3(Y0, D0, cell_fm1(Y0), MINC)
_, reps0 = cv3(Y0, D0, cell_fm1(Y0), 0)
rows = []
for minc, reps in ((MINC, reps30), (0, reps0)):
    for k, h in KEYS:
        v = obs[f"{h}|{minc}"]
        loo = np.array([100 * r[k] for r in reps.values()], float)
        loo = loo[np.isfinite(loo)]
        for nm, s in (("bersyarat", sel), ("tanpa syarat", np.ones(B, bool))):
            d = DR.loc[s, f"{h}|{minc}"].to_numpy(float)
            d = d[np.isfinite(d)]
            m, sd = d.mean(), d.std(ddof=1)
            rc = v - m
            rows.append(dict(aturan_overlap=minc, horizon=h, ri=nm, tau_hat=v, tarikan=len(d), rata_tarikan=m,
                             sd_tarikan=sd, tau_rc=rc, lo_rc=rc - TQ * sd, hi_rc=rc + TQ * sd,
                             p_ri=float((np.abs(d - m) >= abs(v - m) - 1e-12).mean()),
                             loo_min_rc=(loo - m).min(), loo_max_rc=(loo - m).max(),
                             tanda_stabil_loo=bool(np.all(np.sign(loo - m) == np.sign(rc))),
                             N_berpindah=int(obs[f"N|{minc}"]) if h == "l=0" else np.nan))
R = pd.DataFrame(rows)
R.to_csv(K.TAB / "d36_penanganan_v4.csv", index=False)
log.info("D20: D15 estimator, time recentering (pp; interval = tau_rc +- t(16) SD of draws):\n"
         + R.round(3).to_string(index=False))

# balance (conditional draws)
bal = []
zb = []
for c in COV:
    o = obs[f"bal|{c}"]
    d = DR.loc[sel, f"bal|{c}"].to_numpy(float)
    m, sd = np.nanmean(d), np.nanstd(d, ddof=1)
    zb.append((d - m) / sd)
    bal.append(dict(kovariat=c, teramati=o, rata_tarikan=m, sd_tarikan=sd, z=(o - m) / sd,
                    p_ri=float((np.abs(d - m) >= abs(o - m) - 1e-12).mean())))
S = pd.DataFrame(bal)
jb = (np.vstack(zb) ** 2).sum(0)
jo = float((S.z ** 2).sum())
S = pd.concat([S, pd.DataFrame([dict(kovariat="gabungan (jumlah z^2)", teramati=jo,
                                     p_ri=float((jb >= jo - 1e-12).mean()))])], ignore_index=True)
S.to_csv(K.TAB / "d36_keseimbangan_v4.csv", index=False)
log.info("D20 balance of 2005 covariates within (province x Y_{F-1}, F) cells, overlap 30, SD of x, conditional "
         "draws:\n" + S.round(3).to_string(index=False))

# bracket with A1 (d34b conditional)
A = pd.read_csv(K.TAB / "d34b_ri_bersyarat_v4.csv")
kb = []
for h in ("l=0", "l=1"):
    a = A[(A.aturan_overlap == MINC) & (A.horizon == h)].iloc[0]
    d = R[(R.aturan_overlap == MINC) & (R.horizon == h) & (R.ri == "bersyarat")].iloc[0]
    kb.append(dict(horizon=h, A1_rc=a.tau_rc, A1_lo=a.lo_rc, A1_hi=a.hi_rc, D20_rc=d.tau_rc, D20_lo=d.lo_rc,
                   D20_hi=d.hi_rc, kurung_titik=f"[{min(a.tau_rc, d.tau_rc):.2f}; {max(a.tau_rc, d.tau_rc):.2f}]",
                   himpunan_lo=min(a.lo_rc, d.lo_rc), himpunan_hi=max(a.hi_rc, d.hi_rc)))
KB = pd.DataFrame(kb)
KB.to_csv(K.TAB / "d36_kurung_v4.csv", index=False)
log.info("bracket A1 (parallel trends) vs D20 (lagged-outcome conditioning), overlap 30, conditional RI:\n"
         + KB.round(3).to_string(index=False))
log.info("# done (penanganan)")
