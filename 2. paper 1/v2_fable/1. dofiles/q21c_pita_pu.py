"""Compare disjoint PU 2010 v2 hazard bands under the q21 calendar and P6."""
import os
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
Q21 = (HERE / "q21_desain_utama.py").read_text()
front = Q21[:Q21.index("# ═════ processes")]
for old, new in {
    'q21_desain_utama" + SUF': 'q21c_pita_pu" + SUF',
    'f"q21{SUF}"': 'f"q21c{SUF}"',
    'q21_cek.csv': 'q21c_cek.csv',
}.items():
    assert front.count(old) == 1, old
    front = front.replace(old, new)
assert os.environ.get("Q21_REPRO", "0") == "0"
exec(compile(front, "q21c_calendar", "exec"), globals())
exec(compile(Q21[Q21.index("def groups(lo"):Q21.index("ALLP =")], "q21c_draw", "exec"), globals())
exec(compile(Q18[Q18.index("def cl_se("):Q18.index("# ═════ design checks: balance and process")],
             "q21c_inference", "exec"), globals())

high = MASK[K_MAIN]
union = PP.hz_ge030.eq(1).to_numpy()
mid = union & ~high
cek("B1 disjoint hazard bands and exact union", (int(mid.sum()), int(high.sum()), int(union.sum())),
    not (high & ~union).any() and (mid.sum(), high.sum(), union.sum()) == (10435, 7545, 17980))
cek("B2 unique Palu sequence", len(palu), len(palu) == 1)
ker = KER[union].tocsr()
g = G[union]
geo = PP.loc[union, ["prov", "kab"]].reset_index(drop=True)
bands = {"PU030-040": mid[union], "PU040+": high[union], "PU030+": np.ones(len(g), dtype=bool)}
setup = {}
for name, mask in bands.items():
    province = pd.factorize(geo.prov[mask])[0]
    district = pd.factorize(geo.kab[mask])[0]
    setup[name] = (mask, province, district)


def residual(matrix, province):
    result = matrix - matrix.mean(axis=-1, keepdims=True)
    for j, size in enumerate(np.bincount(province)):
        rows = province == j
        assert size
        result[rows] -= result[rows].mean(axis=0)
    return result


def dot(x, y):
    return float(np.vdot(x, y))


before = []
weights = wf(tq) - EW6
sorted_cols = np.argsort(hpos, kind="stable")
bounds = np.searchsorted(hpos[sorted_cols], np.arange(len(heads) + 1))
for name, (mask, prov, kab) in setup.items():
    observed = residual((G - MU)[union][mask], prov)
    kband = ker[mask].tocsc()
    total = dot(observed, observed)
    shares = []
    for h in H6:
        cols = sorted_cols[bounds[h]:bounds[h+1]]
        part = kband[:, cols]
        share = dot(observed, part @ weights[cols]) / total if part.nnz else 0.0
        shares.append(share)
    shares = np.array(shares)
    cek(f"B3 sequence contributions add to one {name}", shares.sum(), abs(shares.sum() - 1) < 1e-7)
    before.append(dict(pita=name, satuan=int(mask.sum()), provinsi=len(set(prov)), kabupaten=len(set(kab)),
                       rms_z_g=float(np.sqrt(np.mean(observed ** 2))),
                       rangkaian_efektif=1 / dot(shares, shares),
                       pangsa_Palu=float(shares[np.isin(H6, palu)].sum()),
                       pangsa_z2_2021=dot(observed[:, 3], observed[:, 3]) / total))
pd.DataFrame(before).to_csv(OUT / "q21c_dukungan.csv", index=False)
log.info("Design diagnostics before outcome estimation:\n" + pd.DataFrame(before).to_string(index=False))

y = Y[union]
saved = pd.read_csv(TAB / "q21" / "q21_0_utama.csv")
results = []
plans = [("P6", GRP6, MU[union], tuple(bands)),
         ("P6 tanpa Palu", groups(EN11, palu), None, ("PU030-040", "PU040+"))]
for process, gr, mu, names in plans:
    if mu is None:
        mu = np.asarray(ker @ ew_perm(gr, wf), dtype=float)
    cek(f"B4 {process} baseline fixed", np.abs(mu[:, 0] - g[:, 0]).max(),
        np.abs(mu[:, 0] - g[:, 0]).max() < 1e-9)
    rng = np.random.default_rng(SEEDS[process])
    work = {}
    for name in names:
        mask, province, district = setup[name]
        for sn, waves in SAMP.items():
            obs = residual((g - mu)[mask][:, waves], province)
            x = residual(g[mask][:, waves], province)
            yy = residual(y[mask][:, waves], province)
            work[name, sn] = (mask, province, district, waves, obs, x, yy, [])
    for b in range(0, NRI, 16):
        count = min(16, NRI - b)
        draw_weights = np.concatenate([wf(draw(gr, rng)) for _ in range(count)], axis=1)
        simulated = np.asarray(ker @ draw_weights).reshape(len(g), count, 5)
        dz = simulated - mu[:, None, :]
        for mask, province, _, waves, _, x, yy, stats in work.values():
            z = residual(dz[mask][:, :, waves], province)
            stats.extend(np.column_stack((np.einsum("ibw,iw->b", z, yy),
                                          np.einsum("ibw,iw->b", z, x),
                                          np.einsum("ibw,ibw->b", z, z))))
        if (b + count) % 160 == 0 or b + count == NRI:
            log.info(f"{process}: {b + count}/{NRI} draws in {time.time()-T_START:.0f}s")
    for (name, sn), (_, _, district, waves, obs, x, yy, stats) in work.items():
        d = np.asarray(stats)
        a0, b0, c0 = dot(obs, yy), dot(obs, x), dot(obs, obs)
        brf, biv = a0 / c0, a0 / b0
        p = ptwo(d[:, 0] / d[:, 2], brf)
        # Invert on the same physical scale and grid in all bands.
        pv, lo, hi, connected, edge = ci_inv(a0, b0, d[:, 0], d[:, 1])
        results.append(dict(proses=process, pita=name, sampel=sn, rf_per_g=brf,
                            se_kab_per_g=cl_se(obs.ravel(), (yy-brf*obs).ravel(),
                                               np.repeat(district, len(waves)))[0],
                            p_ri_rf=p, iv_per_g=biv, p_ri_iv_b0=pv[np.argmin(np.abs(GRID))],
                            iv_95_bawah=lo, iv_95_atas=hi, iv_tersambung=connected, iv_tepi_grid=edge,
                            rms_z_tandingan_g=float(np.sqrt(d[:, 2].mean() / obs.size)),
                            first_stage=b0/c0, n_satuan=len(district), n_tarikan=NRI))
        if name != "PU030-040":
            prefix = "PU040 " if name == "PU040+" else "PU030 "
            ref = saved[(saved.proses == process) & (saved.sampel == sn) & saved.populasi.str.startswith(prefix)].iloc[0]
            cek(f"B5 RF per g reproduces q21 {process} {name} {sn}", f"{brf:.8f}/{ref.b_rf_per_g:.8f}",
                abs(brf - ref.b_rf_per_g) < 1e-8)
            if not SMOKE:
                cek(f"B6 RI p reproduces q21 {process} {name} {sn}", f"{p:.4f}/{ref.p_ri_rf:.4f}",
                    abs(p - ref.p_ri_rf) < 1e-12)
    out = pd.DataFrame(results)
    out.to_csv(OUT / "q21c_hasil.csv", index=False)
    log.info("Band results in percentage points per g:\n" + out.to_string(index=False))
log.info(f"# done q21c in {time.time()-T_START:.0f}s")
