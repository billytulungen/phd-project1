"""
g2_04_gerbang_indonesia.py
--------------------------
Gerbang G2 desain pendamping Indonesia: struktur episode dan MDE lewat pasangan gelombang plasebo (setiap episode
diberi pasangan gelombang bersebelahan acak yang bukan pasangan aktualnya; sel tercemar dibuang menurut pasangan itu).
Pasangan aktual tidak pernah dipakai untuk luaran (asersi di indonesia_desain.Pasangan).

Input : 4. cleandata/episode, satuan_episode, units_titik, podes_satuan_gelombang (.parquet), jadwal_pencacahan.csv
Output: 5. output/tables/g2_04_gerbang_indonesia.csv, g2_04_episode_indonesia.csv;
        quality_reports/qa/g2_04_gerbang_indonesia.md; log 2. log/g2_04_gerbang_indonesia.log
"""
import logging
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/1. dofiles")
import indonesia_desain as idd  # noqa: E402

PR = idd.PROJECT_ROOT
K, SEED, Z = 1000, 20261108, 1.959964 + 0.841621
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PR / "2. log" / "g2_04_gerbang_indonesia.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger("g2_04")


def md(d: pd.DataFrame) -> str:
    return "\n".join(["| " + " | ".join(map(str, d.columns)) + " |", "|" + "---|" * d.shape[1]]
                     + ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)])


def main() -> None:
    S = idd.bangun()
    R = S.rows
    ep = S.eps.copy()
    ep["pra"] = [idd.WAVES[j] for j in ep.j]
    ep["sesudah"] = [idd.WAVES[j + 1] for j in ep.j]
    cnt = R.groupby(["e", "band"]).size().unstack(fill_value=0)
    ep = ep.join(cnt, on=ep.index.name or None) if False else ep.join(cnt)
    out_ep = ep[["ep", "start", "mag", "mmi_max", "pra", "sesudah", "horizon_bln", "T", "VI", "C", "R"]].copy()
    out_ep["horizon_bln"] = out_ep.horizon_bln.round(1)
    out_ep.to_csv(PR / "5. output" / "tables" / "g2_04_episode_indonesia.csv", index=False)
    log.info(f"eligible episodes {len(ep)}\n" + out_ep.to_string(index=False))
    T, C = (R.band == "T").to_numpy(), (R.band == "C").to_numpy()
    rng = np.random.default_rng(SEED)
    cols = ["conf_any", "crime_theft", "crime_assault", "eq_rep_any"]
    # episode sets: all eligible; >= 10 T units (the set used before the PAP was frozen); >= 10 T units and
    # horizon >= 6 months (the PAP's primary set). Same placebo draws for every set.
    nT = ep["T"].to_numpy()
    SETS = {"semua_layak": np.ones(len(ep), bool), "T_min10": nT >= 10,
            "T_min10_horizon_min6": (nT >= 10) & (ep.horizon_bln.to_numpy() >= 6.0)}
    draws = {(h, c): [] for h in SETS for c in cols}
    base = {(h, c): [] for h in SETS for c in cols}
    neps = {h: [] for h in SETS}
    for _ in range(K):
        p = idd.Pasangan(S, idd.undi_plasebo(S, rng))
        for c in cols:
            dv = p.kontras(p.delta(c), T, C)
            pre = S.Y[c][p.u, p.jr]
            ok = T & p.keep & ~np.isnan(pre)
            per = pd.Series(pre[ok]).groupby(p.e[ok]).mean()
            for h, M in SETS.items():
                dh = np.where(M, dv, np.nan)
                draws[(h, c)].append(np.nanmean(dh) if (~np.isnan(dh)).any() else np.nan)
                base[(h, c)].append(per[per.index.isin(np.where(M)[0])].mean())
        live = ~np.isnan(p.kontras(p.delta("conf_any"), T, C))
        for h, M in SETS.items():
            neps[h].append(int((live & M).sum()))
    rows = []
    for h, c in draws:
        d = np.array(draws[(h, c)], float)
        se = np.nanstd(d, ddof=1)
        bb = float(np.nanmean(base[(h, c)]))
        rows.append(dict(himpunan=h, luaran=c, n_episode_layak=int(SETS[h].sum()), n_episode_rata2=round(np.mean(neps[h]), 1),
                         mean_plasebo=round(float(np.nanmean(d)), 5), se=round(se, 5), mde=round(Z * se, 5),
                         dasar_pra_T=round(bb, 4), mde_pct_dasar=round(100 * Z * se / bb, 1),
                         bias_per_se=round(abs(np.nanmean(d)) / se, 3)))
    G = pd.DataFrame(rows)
    G.to_csv(PR / "5. output" / "tables" / "g2_04_gerbang_indonesia.csv", index=False)
    lines = ["# QA g2_04_gerbang_indonesia", "", "Pasangan gelombang plasebo saja (1.000 undian, seed 20261108).", "",
             "## Episode layak", "", md(out_ep), "", "## MDE (T = MMI >= 7 vs C = IV-V)", "", md(G), ""]
    (PR / "quality_reports" / "qa" / "g2_04_gerbang_indonesia.md").write_text("\n".join(lines))
    log.info("\n" + G.to_string(index=False))


if __name__ == "__main__":
    main()
