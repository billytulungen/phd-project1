"""
d46_gambar_wd_v4.py  (v2_fable; D30, logged in log_deviasi_v3.md 20:00 before this code)
-------------------
(a) Leave-one-earthquake-out replicates of the main estimator (D22 = rung R2 of d39, overlap 30): the replicates the
    CV3 jackknife of d39 already uses, now saved per earthquake and plotted. Points are shifted by the full-sample mean
    of the redraws (d39 rata_tarikan) so that they compare with the recentred estimate. Asserts the full-sample value.
(b) Map of the hazard-zone population, the 3,043 switching units by cohort and the epicentres of the 41 defining
    earthquakes (exposure only; the outcome is not read).
Input : as d39; 4. cleandata/{c11_units_peta_CAS26.gpkg, c11_episode_CAS26.parquet}
Output: 5. output/tables/d46_buang_satu_utama_v4.csv; 5. output/figures/{fig_F9_buang_satu_utama_v4.pdf,
        fig_F10_peta_41_gempa_v4.pdf}
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/d46_gambar_wd_v4.py"
"""
from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

log = K.get_log("d46_gambar_wd_v4")
T, MINC = 7, 30
COV = ["multi_ethnic", "coastal", "agri_main", "st_kel", "urban", "fac_pusk", "fac_market", "fac_sd_n",
       "log_pop", "n_vil", "conf_any", "crime_theft", "crime_assault"]
WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]

L = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta")
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").set_index("uid").krb_sedang_tinggi
L = L[L.uid.isin(KRB[KRB == 1].index)].sort_values(["uid", "t"])
uids = np.sort(L.uid.unique())


def wide(col: str) -> np.ndarray:
    return L.pivot(index="uid", columns="t", values=col).reindex(index=uids, columns=range(1, T + 1)).to_numpy(float)


U1 = L[L.t == 1].set_index("uid").reindex(uids)
prov, ep = U1.prov.to_numpy(int), U1.ep_fe.to_numpy(int)
Y0, D0 = wide("y_fe"), wide("d_fe").astype(int)
X = pd.read_stata(K.CLEAN / "d24_kovariat2005_v3.dta").set_index("uid").reindex(uids)[COV].to_numpy(float)
assert int(np.isfinite(X).all(1).sum()) == 45980


def cell_fm2(Y: np.ndarray) -> np.ndarray:
    s = np.full(Y.shape, 2, int)
    prev = Y[:, :-1]
    s[:, 1:] = np.where(np.isfinite(prev), (prev > 0).astype(int), 2)
    return prov[:, None] * 3 + s


def dcdh_x(Y, D, cell, Xm, minc, L_=2, P_=1):
    """copy of d39.dcdh_x with adj=True"""
    n_, T_ = Y.shape
    D1 = D[:, 0]
    chg = D != D1[:, None]
    F = np.where(chg.any(1), chg.argmax(1), T_ + 99)
    sw = (D1 == 0) & (F < T_) & (F >= 1)
    base0 = D1 == 0
    xok = np.isfinite(Xm).all(1)
    cell2 = cell
    excl = {}
    for f in np.unique(F[sw]):
        ok = np.isfinite(Y[:, f]) & np.isfinite(Y[:, f - 1]) & xok
        ca = cell2[:, f - 1]
        cs = np.unique(ca[sw & (F == f) & ok])
        cnt = pd.Series(ca[base0 & (F > f) & ok]).value_counts()
        excl[f] = [c for c in cs if cnt.get(c, 0) < minc]
    out = {}
    for kind, rng in (("Effect", range(1, L_ + 1)), ("Placebo", range(1, P_ + 1))):
        for l in rng:
            num = den = 0.0
            for f in np.unique(F[sw]):
                a = f - 1
                b = f - 1 + l if kind == "Effect" else f - 1 - l
                lim = f - 1 + l
                if b < 0 or b >= T_ or lim >= T_:
                    continue
                dy = Y[:, b] - Y[:, a]
                ok = np.isfinite(dy) & xok
                if kind == "Placebo":
                    ok &= np.isfinite(Y[:, lim])
                ca = cell2[:, a]
                s_i = sw & (F == f) & ok & ~np.isin(ca, excl.get(f, []))
                c_i = base0 & (F > lim) & ok & np.isin(ca, np.unique(ca[s_i]))
                s_i &= np.isin(ca, np.unique(ca[c_i]))
                if not s_i.any():
                    continue
                uc, inv = np.unique(ca[c_i], return_inverse=True)
                cnt = np.bincount(inv)
                my = np.bincount(inv, weights=dy[c_i]) / cnt
                Xc = Xm[c_i]
                mx = np.vstack([np.bincount(inv, weights=Xc[:, q]) for q in range(Xc.shape[1])]).T / cnt[:, None]
                beta = np.linalg.lstsq(Xc - mx[inv], dy[c_i] - my[inv], rcond=None)[0]
                js = np.searchsorted(uc, ca[s_i])
                pred = my[js] + (Xm[s_i] - mx[js]) @ beta
                num += (dy[s_i] - pred).sum()
                den += int(s_i.sum())
            out[f"{kind}_{l}"] = 100 * num / den if den else np.nan
            out[f"N_{kind}_{l}"] = den
    return out


D39 = pd.read_csv(K.TAB / "d39_tangga_v4.csv")
D39 = D39[(D39.aturan_overlap == MINC) & (D39.anak_tangga == "R2")].set_index("horizon")
full = dcdh_x(Y0, D0, cell_fm2(Y0), X, MINC)
for k, h in (("Effect_1", "l=0"), ("Effect_2", "l=1"), ("Placebo_1", "k=-2")):
    assert abs(full[k] - D39.loc[h, "tau_hat"]) < 1e-9, (h, full[k])
log.info("check: full-sample R2 equals d39 (l=0, l=1, k=-2)")

EP = pd.read_parquet(K.CLEAN / "c11_episode_CAS26.parquet").set_index("ep")
sw = (D0[:, 0] == 0) & (D0.max(1) > 0)
eps = sorted(int(e) for e in np.unique(ep[sw]) if e > 0)
rows = []
for e in eps:
    Yk = Y0.copy()
    Yk[ep == e] = np.nan
    r = dcdh_x(Yk, D0, cell_fm2(Yk), X, MINC)
    rows.append(dict(ep=e, tanggal=str(EP.loc[e, "start"])[:10], mag=EP.loc[e, "mag"], lon=EP.loc[e, "lon"],
                     lat=EP.loc[e, "lat"], n_berpindah=int((sw & (ep == e)).sum()),
                     l0=r["Effect_1"], l1=r["Effect_2"], k2=r["Placebo_1"]))
R = pd.DataFrame(rows)
for h, c in (("l=0", "l0"), ("l=1", "l1"), ("k=-2", "k2")):
    R[c + "_rc"] = R[c] - D39.loc[h, "rata_tarikan"]
R.to_csv(K.TAB / "d46_buang_satu_utama_v4.csv", index=False)
big = R[R.n_berpindah >= 20].sort_values("n_berpindah", ascending=False)
log.info(f"earthquakes {len(R)}; with >= 20 switchers {len(big)}")
log.info("leave-one-out (recentred) for earthquakes with >= 20 switchers:\n"
         + big[["ep", "tanggal", "mag", "n_berpindah", "l0_rc", "l1_rc", "k2_rc"]].round(2).to_string(index=False))
for c in ("l0_rc", "l1_rc", "k2_rc"):
    log.info(f"{c}: range over all {len(R)} deletions [{R[c].min():.2f}; {R[c].max():.2f}]")

# ── (a) figure ──
lab = {84: "West Sumatra 2009", 128: "Lombok 2018", 129: "Palu 2018", 64: "Yogyakarta 2006"}
fig, axes = plt.subplots(1, 3, figsize=(7.4, 4.2), sharey=True)
order = big.sort_values("n_berpindah").reset_index(drop=True)
names = [f"{r.tanggal[:7]}  M{r.mag:.1f}  ({r.n_berpindah})" for r in order.itertuples()]
for ax, (c, h, ttl) in zip(axes, (("k2_rc", "k=-2", "Placebo"), ("l0_rc", "l=0", "First wave after"),
                                  ("l1_rc", "l=1", "Second wave after"))):
    row = D39.loc[h]
    ax.axvspan(row.lo, row.hi, color="#4C78A8", alpha=0.15, lw=0)
    ax.axvline(row.tau_rc, color="#1B3A5C", lw=1.2)
    ax.axvline(0, color="0.4", lw=0.7, ls=":")
    ax.plot(order[c], range(len(order)), "o", color="#1B3A5C", ms=4)
    ax.set_title(ttl, fontsize=8.5)
    ax.tick_params(labelsize=7)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[0].set_yticks(range(len(order)))
axes[0].set_yticklabels(names, fontsize=6.5)
fig.supxlabel("Estimate without the earthquake (percentage points)", fontsize=8)
fig.tight_layout()
out = K.FIG / "fig_F9_buang_satu_utama_v4.pdf"
fig.savefig(out)
log.info(f"wrote {out}")

# ── (b) map ──
G = gpd.read_file(K.CLEAN / "c11_units_peta_CAS26.gpkg")
uid_of = L[L.t == 1].set_index("unit_id").uid
G = G[G.unit_id.isin(uid_of.index)].copy()
G["geometry"] = G.geometry.simplify(0.01, preserve_topology=False)
Fc = np.where(sw, D0.argmax(1), -1)
coh = pd.Series(np.where(Fc >= 0, np.array(WAVES)[np.clip(Fc, 0, 6)], 0), index=uids)
G["coh"] = G.unit_id.map(uid_of).map(coh).fillna(0).astype(int)
log.info(f"map: KRB polygons {len(G):,}; switching polygons {(G.coh > 0).sum():,}")
fig, ax = plt.subplots(figsize=(7.4, 3.6))
G[G.coh == 0].plot(ax=ax, color="0.85", lw=0)
cols = {2008: "#9ecae1", 2011: "#6baed6", 2014: "#4292c6", 2018: "#2171b5", 2021: "#08519c", 2024: "#08306b"}
for c, colr in cols.items():
    sub = G[G.coh == c]
    if len(sub):
        sub.plot(ax=ax, color=colr, lw=0, label=f"First shaken, {c} wave")
E41 = R[["lon", "lat", "n_berpindah"]]
ax.scatter(E41.lon, E41.lat, s=8 + E41.n_berpindah / 6, facecolors="none", edgecolors="#C0392B", lw=0.8,
           label="Epicentre (size: switching units)")
ax.set_xlim(94.5, 141.5)
ax.set_ylim(-11.5, 6.5)
ax.set_axis_off()
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
hs = [Patch(color="0.85", label="Hazard-zone unit, not first shaken")]
hs += [Patch(color=v, label=f"First shaken, {k} wave") for k, v in cols.items() if (G.coh == k).any()]
hs += [Line2D([], [], marker="o", ls="", mfc="none", mec="#C0392B", label="Epicentre (size: switching units)")]
ax.legend(handles=hs, fontsize=6, frameon=False, loc="lower left", ncol=2)
fig.tight_layout()
out = K.FIG / "fig_F10_peta_41_gempa_v4.pdf"
fig.savefig(out, dpi=300)
log.info(f"wrote {out}")
log.info("# done")
