"""
q19_diagnostik_desain.py  (v2_fable; deviation D137, logged BEFORE this code; no conflict outcome is used)
------------------------
Outcome-free design diagnostics requested by the 2026-11-27 audit handoff (Blok A of
quality_reports/plans/2026-11-27_tindak_lanjut_audit_handoff.md). Executes the front of q18 (units, Mw catalogue,
rock-ensemble kernel of index 3, exact P6 mu, populations) with its log and output folder redirected, then:
  A1  provenance of the q18 run (completion, draws, checks, sha256 of code and derived inputs, versions) and a
      regression test that the balance-test cluster index must be np.repeat, not np.tile (D136b)
  A2  stock decomposition G = S (quakes before the 2011 enumeration) + R (later members of sequences whose head is
      before 2011; fixed under P6) + F (quakes of permuted post-2011 sequences) + Ff (post-2011 sequences not
      permuted: alone in their zone); checks G - mu = F - E[F]; shares in G and in z'x (IV denominator, spec 2)
  A3  right censoring: permuted sequences whose Gardner-Knopoff time window passes the 2024 enumeration start
      (the kernel catalogue is cut there before declustering), their share of z'z, and the M >= 5 quakes after
      the cutoff in the buffer catalogues that fall inside their GK space-time windows
  A4  timing: quakes in [D - 9 h, D) UTC for every enumeration start D 2011-2024 (before D in the code, on or
      after D in local date WIB/WITA/WIT), with the population units that get them; schedule source status
  A5  sample flow 2011 units -> balanced -> located -> populations; coverage against 2011 size and district
      exposure
Usage : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q19_diagnostik_desain.py"   (after q18 has finished)
Output: 5. output/tables/q19/q19_{1_dekomposisi,2_sensor,2b_sensor_rangkaian,3_waktu,4_jadwal,5_aliran,6_manifest,cek}.csv
        2. log/q19_diagnostik_desain.log
"""
import hashlib
import importlib.metadata as im
import platform
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
Q18 = (HERE / "q18_populasi_predetermined.py").read_text()
SRC = Q18[:Q18.index("PO = {k: Pop(m) for k, m in MASK.items()}")]
REPL = {
    'SMOKE = os.environ.get("Q18_SMOKE", "0") == "1"': 'SMOKE = False',
    'log = K.get_log("q18_populasi_predetermined" + SUF)': 'log = K.get_log("q19_diagnostik_desain")',
    'OUT = TAB / f"q18{SUF}"': 'OUT = TAB / "q19"',
    'pd.DataFrame(CEK).to_csv(OUT / "q18_cek.csv", index=False)': 'pd.DataFrame(CEK).to_csv(OUT / "q19_cek.csv", index=False)',
}
assert all(SRC.count(a) == 1 for a in REPL), [a for a in REPL if SRC.count(a) != 1]
for a, b in REPL.items():
    SRC = SRC.replace(a, b)
exec(compile(SRC, "q18_front_q19", "exec"), globals())
log.info("D137: q18 front executed (q18 log and outputs untouched); no conflict outcome enters any diagnostic below")

POPS = {"U0": MASK[K_U0], "PU040": MASK[K_MAIN], "KRB": MASK[K_KRB]}
OUTQ18 = TAB / "q18"
PODES_DG = V2.parent / "4. cleandata/podes_desa_gelombang.parquet"   # as q18:196 (paper-1 root, not v2_fable)
W = wf(tq)                                                   # quake x 5 decayed weights at the 2011-2024 enumerations
EN11, EN24 = EN[U.WAVES.index(2011)], EN[U.WAVES.index(2024)]
DAY0 = pd.Timestamp("1990-01-01")


def cse(X, e, gi):
    """Cluster-robust SE (CR1) of OLS coefficients, clusters gi aligned with the rows of X."""
    XtXi = np.linalg.inv(X.T @ X)
    sc = np.zeros((gi.max() + 1, X.shape[1]))
    np.add.at(sc, gi, X * e[:, None])
    G_, n, k = gi.max() + 1, X.shape[0], X.shape[1]
    return np.sqrt(np.diag(XtXi @ (sc.T @ sc) @ XtXi * G_ / (G_ - 1) * (n - 1) / (n - k)))


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ═════ A1 provenance of q18 and the D136b regression test ═════════════════════════════════════════════════════
L18 = (V2 / "2. log/q18_populasi_predetermined.log").read_text()
done = re.search(r"# done.*", L18)
draws = re.findall(r"draws P6: (\d+)/(\d+)", L18)
chk = re.findall(r"CHECK (C\d[^:]*): (.*) -> (OK|FAILED)", L18)
cek("A1a q18 log records completion", done.group(0) if done else "no '# done'", done is not None)
cek("A1b q18 draws = 2000/2000", draws[-1] if draws else "none", bool(draws) and draws[-1] == ("2000", "2000"))
cek("A1c every q18 check passed (C1-C6)", "; ".join(f"{a}: {c}" for a, b, c in chk), all(c == "OK" for _, _, c in chk)
    and {f"C{i}" for i in range(1, 7)} <= {a.split()[0] for a, _, _ in chk})
t_log = (V2 / "2. log/q18_populasi_predetermined.log").stat().st_mtime
t_start = time.mktime(time.strptime(re.search(r"started (\S+ \S+)", L18).group(1), "%Y-%m-%d %H:%M:%S"))   # local time
stale = [f.name for f in sorted(OUTQ18.glob("q18_*.csv")) if not (t_start - 5 <= f.stat().st_mtime <= t_log + 5)]
cek("A1d every q18 CSV written during that run", stale if stale else "all", not stale)
MAN = []
for f in [HERE / n for n in ("q18_populasi_predetermined.py", "q06_indeks_bertahap_2011.py", "p73_umum.py", "p56_indeks_v6_g2.py",
                             "p82_ukuran_pusgen.py", "p14_paparan_v41.py", "p12_paparan_gmpe.py", "p70_jadwal_v2_inj.py",
                             "q12_peta_hazard_pu2010.py", "q19_diagnostik_desain.py")] + \
        [CLEAN / n for n in ("q12_hazard_pu2010_satuan.parquet", "q17_indeks_semua.parquet", "jadwal_pencacahan_v2.csv")] + \
        [PODES_DG] + sorted(OUTQ18.glob("q18_*.csv")):
    MAN.append(dict(jenis="berkas", nama=str(f.relative_to(V2.parent)), nilai=sha(f) if f.exists() else "TIDAK ADA"))
MAN += [dict(jenis="seed", nama="P6 RI q18", nilai=str(SEED_P6)), dict(jenis="versi", nama="python", nilai=platform.python_version())]
MAN += [dict(jenis="versi", nama=p_, nilai=im.version(p_)) for p_ in ("numpy", "pandas", "scipy", "geopandas", "openquake.engine")
        if p_ in {d.metadata["Name"] for d in im.distributions()}]
pd.DataFrame(MAN).to_csv(OUT / "q19_6_manifest.csv", index=False)
log.info("MANIFEST:\n" + pd.DataFrame(MAN).to_string(index=False))
# regression test: 3 units x 4 waves (unit-major rows), clusters of units [0, 0, 1]; reference = explicit long frame
rng_t = np.random.default_rng(1)
Xt, et, git = rng_t.normal(size=(12, 2)), rng_t.normal(size=12), np.array([0, 0, 1])
lf = pd.DataFrame({"unit": np.repeat(np.arange(3), 4), "wave": np.tile(np.arange(4), 3)})
ref = cse(Xt, et, git[lf.unit.to_numpy()])
ok_rep = np.allclose(cse(Xt, et, np.repeat(git, 4)), ref)
ok_tile = np.allclose(cse(Xt, et, np.tile(git, 4)), ref)
cek("A1e D136b: np.repeat reproduces the unit-major cluster SE and np.tile does not", f"repeat {ok_rep}, tile {ok_tile}",
    ok_rep and not ok_tile)
cek("A1f q18 source uses np.repeat for the balance-test clusters", "gi4 = np.repeat(p.gi, 4)" in Q18,
    "gi4 = np.repeat(p.gi, 4)" in Q18 and "np.tile(p.gi" not in Q18)

# ═════ A2 stock decomposition ═════════════════════════════════════════════════════════════════════════════════
pre = tq < EN11
headpre = th[hpos] < EN11
isF = np.isin(hpos, H6)
CL = {"S": pre, "R": ~pre & headpre, "F": isF, "Ff": ~pre & ~headpre & ~isF}
tot = sum(v.astype(int) for v in CL.values())
cek("A2a every quake in exactly one of S, R, F, Ff", f"counts {[int(v.sum()) for v in CL.values()]}", (tot == 1).all())
cek("A2b E[w] = w for every quake outside F", f"{float(np.abs(EW6[~isF] - W[~isF]).max()):.1e}",
    float(np.abs(EW6[~isF] - W[~isF]).max()) < 1e-12)
GC = {c: np.asarray(KER @ (W * m[:, None]), float) for c, m in CL.items()}
EF = np.asarray(KER @ (EW6 * isF[:, None]), float)
e_sum = float(np.abs(sum(GC.values()) - G).max())
e_z = float(np.abs((G - MU) - (GC["F"] - EF)).max())
cek("A2c G = S + R + F + Ff", f"{e_sum:.1e}", e_sum < 1e-6 * max(1.0, float(np.abs(G).max())))
cek("A2d G - mu = F - E[F] (before fixed effects)", f"{e_z:.1e}", e_z < 1e-6 * max(1.0, float(np.abs(G).max())))
cek("A2e instrument zero at 2011 (no permuted sequence before the 2011 enumeration)",
    f"{float(np.abs(GC['F'][:, 0]).max()):.1e}", float(np.abs(GC["F"][:, 0]).max()) == 0.0)
note("A2 quakes", f"S {int(CL['S'].sum()):,}; R {int(CL['R'].sum()):,}; F {int(CL['F'].sum()):,}; Ff {int(CL['Ff'].sum()):,}",
     f"(post-2011 sequences permuted {len(H6):,} in {len(GRP6)} zones)")
RD = []
for pk, m in POPS.items():
    p = Pop(m)
    for sn, c in SAMP.items():
        z = p.fe((G[m] - MU[m])[:, c] / p.sd, 2).ravel()
        x = p.fe(G[m][:, c] / p.sd, 2).ravel()
        zx, zz = float(z @ x), float(z @ z)
        for comp in CL:
            xc = p.fe(GC[comp][m][:, c] / p.sd, 2).ravel()
            row = dict(populasi=pk, sampel=sn, komponen=comp, pangsa_zx=float(z @ xc) / zx, pi=zx / zz, n_satuan=p.n)
            for j, w in enumerate(B11):
                row[f"pangsa_G_{w}"] = float(GC[comp][m][:, j].sum() / G[m][:, j].sum())
            RD.append(row)
D2 = pd.DataFrame(RD)
D2.to_csv(OUT / "q19_1_dekomposisi.csv", index=False)
log.info("A2 DECOMPOSITION (share of each component in the stock G by wave, and in z'x after spec-2 FE):\n"
         + D2.round(4).to_string(index=False))

# ═════ A3 right censoring ═════════════════════════════════════════════════════════════════════════════════════
mag = EM.mag.to_numpy()
qlat, qlon = EM.latitude.to_numpy(), EM.longitude.to_numpy()
hq = heads                                                   # quake index of each head (heads = sorted unique seq)
hm = mag[hq]
Tgk = np.where(hm >= 6.5, 10 ** (0.032 * hm + 2.7389), 10 ** (0.5409 * hm - 0.547))   # days (p14)
Lgk = 10 ** (0.1238 * hm + 0.983)                                                      # km (p14)
cens_h = (th + Tgk > EN24) & (th >= EN11)
H6c = np.intersect1d(H6, np.flatnonzero(cens_h))
note("A3 censored", f"post-2011 sequences whose GK window passes 2024-05-02: {int(cens_h.sum()):,}, of which permuted "
     f"{len(H6c):,} (of {len(H6):,} permuted)")


def hav(la1, lo1, la2, lo2):
    a = np.sin(np.radians(la2 - la1) / 2) ** 2 + np.cos(np.radians(la1)) * np.cos(np.radians(la2)) * np.sin(np.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(a))


BUF = pd.concat([U.katalog(K.INPUT / "usgs_comcat_m45_lebar"), U.katalog(K.INPUT / "usgs_comcat_m45")], ignore_index=True)
BUF = BUF.drop_duplicates("id")
cut_ts = DAY0 + pd.Timedelta(days=float(EN24))
BUF = BUF[BUF.time >= cut_ts].copy()
BUF["mbuf"] = BUF["Mw"] if "Mw" in BUF else BUF["mag"]
BUF["mbuf"] = BUF["mbuf"].fillna(BUF["mag"])
BUF["tq"] = (BUF.time - DAY0).dt.total_seconds() / 86400
note("A3 buffer", f"{len(BUF):,} quakes after {cut_ts:%Y-%m-%d} (last {BUF.time.max():%Y-%m-%d}); M >= 5: {int((BUF.mbuf >= 5).sum())}",
     "magnitude = Mw column when present, else catalogue magnitude")
RS = []
for h in np.flatnonzero(cens_h):
    jh = hq[h]
    memb = np.flatnonzero(hpos == h)
    b = BUF[(BUF.mbuf >= 5.0) & (BUF.mbuf <= hm[h]) & (BUF.tq <= th[h] + Tgk[h])]
    d = hav(qlat[jh], qlon[jh], b.latitude.to_numpy(), b.longitude.to_numpy()) if len(b) else np.array([])
    bb = b[d <= Lgk[h]]
    RS.append(dict(kepala=str(EM.id.iloc[jh]), tanggal=(DAY0 + pd.Timedelta(days=float(th[h]))).strftime("%Y-%m-%d"), M=hm[h],
                   zona=str(hz[h]), dipermutasi=bool(h in H6), akhir_jendela=(DAY0 + pd.Timedelta(days=float(th[h] + Tgk[h]))).strftime("%Y-%m-%d"),
                   anggota_di_katalog=len(memb), susulan_M5_hilang=len(bb), M_maks_hilang=float(bb.mbuf.max()) if len(bb) else np.nan,
                   pasangan_kernel=int(KER[:, memb].nnz)))
D3b = pd.DataFrame(RS).sort_values("tanggal")
D3b.to_csv(OUT / "q19_2b_sensor_rangkaian.csv", index=False)
log.info("A3 CENSORED SEQUENCES (all post-2011 sequences whose GK window passes the cutoff):\n" + D3b.to_string(index=False))
cq = np.isin(hpos, H6c)
Zc = np.asarray(KER @ ((W - EW6) * cq[:, None]), float)
RC = []
for pk, m in POPS.items():
    p = Pop(m)
    for sn, c in SAMP.items():
        z = p.fe((G[m] - MU[m])[:, c] / p.sd, 2).ravel()
        zc = p.fe(Zc[m][:, c] / p.sd, 2).ravel()
        RC.append(dict(populasi=pk, sampel=sn, rangkaian_tersensor_dipermutasi=len(H6c), pangsa_zz_sendiri=float(zc @ zc) / float(z @ z),
                       pangsa_zz_kontribusi=float(zc @ z) / float(z @ z), n_satuan=p.n))
D3 = pd.DataFrame(RC)
D3.to_csv(OUT / "q19_2_sensor.csv", index=False)
log.info("A3 SHARE OF THE INSTRUMENT FROM CENSORED PERMUTED SEQUENCES (spec-2 FE; own = z_c'z_c/z'z, contribution = z_c'z/z'z):\n"
         + D3.round(4).to_string(index=False))

# ═════ A4 timing: UTC vs local enumeration dates ══════════════════════════════════════════════════════════════
TZ = {**{p_: 7 for p_ in (11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 31, 32, 33, 34, 35, 36, 61, 62)},
      **{p_: 8 for p_ in (51, 52, 53, 63, 64, 65, 71, 72, 73, 74, 75, 76)},
      **{p_: 9 for p_ in (81, 82, 91, 92, 94, 95, 96, 97)}}
provn = PP.prov.astype(int).to_numpy()
miss_tz = sorted(set(provn) - set(TZ))
cek("A4a every population province has a time zone", miss_tz if miss_tz else "all", not miss_tz)
hu = np.array([TZ[p_] for p_ in provn])
KC = KER.tocsc()
RT = []
for j, w in enumerate(B11):
    D = EN[cB[j]]
    for q in np.flatnonzero((tq >= D - 9 / 24) & (tq < D)):
        col = KC[:, q]
        rows, pga = col.indices, col.data
        late = tq[q] >= D - hu[rows] / 24                      # on or after D in the unit's local date
        r_ = dict(gelombang=w, batas=(DAY0 + pd.Timedelta(days=float(D))).strftime("%Y-%m-%d"), gempa=str(EM.id.iloc[q]),
                  waktu_utc=(DAY0 + pd.Timedelta(days=float(tq[q]))).strftime("%Y-%m-%d %H:%M"), M=mag[q], kelas=next(c for c, m_ in CL.items() if m_[q]),
                  satuan_kernel=len(rows), pga_maks=float(pga.max()) if len(pga) else 0.0)
        for pk, m in POPS.items():
            r_[f"satuan_pindah_{pk}"] = int((late & m[rows]).sum())
        RT.append(r_)
D4 = pd.DataFrame(RT)
D4.to_csv(OUT / "q19_3_waktu.csv", index=False)
log.info("A4 QUAKES BEFORE AN ENUMERATION START IN UTC BUT ON OR AFTER IT IN LOCAL DATE (satuan_pindah = units affected):\n"
         + (D4.to_string(index=False) if len(D4) else "none"))
JD = pd.read_csv(CLEAN / "jadwal_pencacahan_v2.csv")
JD.to_csv(OUT / "q19_4_jadwal.csv", index=False)
log.info("A4 SCHEDULE SOURCE STATUS (verified = 1 only where an official document is cited):\n" + JD.to_string(index=False))

# ═════ A5 sample flow and coverage ════════════════════════════════════════════════════════════════════════════
nsat, nbal = len(SAT), int((SAT.balanced == 1).sum())
FL5 = [("satuan 2011", nsat), ("seimbang lima gelombang", nbal), ("seimbang berlokasi (U0)", N),
       ("PU 2010 >= 0,20 g", int(MASK[[k for k in MASK if k.startswith("PU020")][0]].sum())),
       ("PU 2010 >= 0,40 g (U1)", int(MASK[K_MAIN].sum())), ("KRB PVMBG tinggi", int(MASK[K_KRB].sum()))]
pm = mem.merge(pd.read_parquet(PODES_DG, columns=["code", "wave", "pop_m", "pop_f"])
               .query("wave == 2011").assign(pop=lambda d: d.pop_m + d.pop_f)[["code", "pop"]],
               left_on="code2011", right_on="code", how="left").groupby("unit11_id")["pop"].sum(min_count=1)
S5 = SAT[["unit11_id", "prov", "kab", "balanced"]].copy()
S5["masuk"] = S5.unit11_id.isin(POP.unit11_id).astype(float)
S5["lpop"] = np.log(S5.unit11_id.map(pm).where(lambda s: s > 0))
gk = pd.DataFrame({"kab": PP.kab.astype(str).to_numpy(), "dG": (G[:, -1] - G[:, 0]) / G.std(ddof=1)}).groupby("kab").dG.mean()
S5["dG_kab"] = S5.kab.astype(str).map(gk)
R5 = [dict(langkah=a, n=b) for a, b in FL5]
for v in ("lpop", "dG_kab"):
    d_ = S5.dropna(subset=[v])
    X = np.column_stack([np.ones(len(d_)), (d_[v] - d_[v].mean()) / d_[v].std()])
    gi_ = pd.factorize(d_.kab.astype(str))[0]
    bb = np.linalg.lstsq(X, d_.masuk.to_numpy(), rcond=None)[0]
    se_ = cse(X, d_.masuk.to_numpy() - X @ bb, gi_)
    R5.append(dict(langkah=f"LPM masuk U0 pada {v} (per SD; SE klaster kab)", n=len(d_), koef=bb[1], se_kab=se_[1],
                   rata_masuk=float(d_.masuk.mean()), kosong=int(S5[v].isna().sum())))
D5 = pd.DataFrame(R5)
D5.to_csv(OUT / "q19_5_aliran.csv", index=False)
log.info("A5 SAMPLE FLOW AND COVERAGE (dG_kab = district mean of the 2011-2024 change in G among located units; "
         "units without a location have no G of their own):\n" + D5.to_string(index=False))
log.info(f"# done (D137) in {time.time() - T_START:.0f} s")
