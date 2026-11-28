"""
p80a_d111.py  (v2_fable; deviations D111 and D111a, logged BEFORE this code; EXPLORATORY; main estimation unchanged)
------------
After D110 (balance failed for the 2021 wave). Wide catalogue, candidate A, 17,505 KRB 4 units, schedule v2,
y = 100 x mass fight, province code corrected (D109). mu: S3, 2,000 catalogues (seed 20261210, mu_loop of p76),
K new added in the same stream. RI: one S3 stream (seed 20261212), 5,000 draws for the reference, part 1 and part 2;
part 3 uses the first 1,000 draws of the same stream. Method A, sets rounded outwards, stars from the RI p-value.
  REF  M1 (G), M2 (N, L), M4a (K), M4b (G, K), specs 1 and 2, no additions: must equal p78_utama.csv (asserted).
  (1)  balance of the pre-panel outcomes (y2008, y2005, dy = y2008 - y2005) on K~_t (frequency stock) and on
       K~new_t (decayed count of sequences new in window t; k_baru of p77c), alone and jointly; per wave 2011..2024,
       pooled, with and without province effects; joint test over waves = sum of per-wave partial R2 (stat1 of p79b).
  (2)  baseline-conflict category x wave effects (neither / 2005 only / 2008 only / both / y2008 missing), added by
       FWL projection (p77_umum.SampelFE) on top of specs 1 and 2; M1, M2, M4a, M4b on 2011-2024; M2 and M4a also
       without the 2021 wave.
  (3)  units of Sulawesi Tengah, of NTB, and of both dropped (same catalogue, mu and scales); M1, M2, M4a.
Missing y2008 is never filled: it is its own category in (2) and those units leave y2008 and dy in (1) (D110b).
Output: 5. output/tables/p80_{0_acuan,1_keseimbangan_K,2_konflik_awal,3_tanpa_palu_lombok,catatan,cek}.csv (aggregates
        only, no unit identifiers); 2. log/p80a_d111.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/p80a_d111.py"   (smoke: P80_SMOKE=1 P80_OUT=dir)
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p76_umum as E  # noqa: E402
import p77_umum as E7  # noqa: E402

K, U, N, NW5, B11, SPECS, EN, cB, cP, HALF, T_MULAI = E.K, E.U, E.N, E.NW5, E.B11, E.SPECS, E.EN, E.cB, E.cP, E.HALF, E.T_MULAI
SMOKE = os.environ.get("P80_SMOKE", "0") == "1"
log = K.get_log("p80a_d111" + ("_smoke" if SMOKE else ""))
NMU, NRI, NRI3 = (2000, 30, 20) if SMOKE else (2000, 5000, 1000)   # smoke keeps the full mu so that the reference checks run
SEED_MU, SEED_RI = 20261210, 20261212
OUT = Path(os.environ["P80_OUT"]) if SMOKE else K.TAB
CEK, NOTE = [], []


def cek(nama, nilai, lolos, ket=""):
    CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan=ket))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'} {ket}")
    pd.DataFrame(CEK).to_csv(OUT / "p80_cek.csv", index=False)
    assert lolos, nama


def note(butir, nilai, ket=""):
    NOTE.append(dict(butir=butir, nilai=nilai, keterangan=ket))
    log.info(f"NOTE {butir}: {nilai} {ket}")


log.info(f"EXPLORATORY (D111/D111a): {E.NQ:,} quakes, {N:,} units; mu {NMU}, RI {NRI} (part 3: first {NRI3}); smoke={SMOKE}")
KOR = E7.koreksi_provinsi()
cek("C0 province correction of D109", str(KOR), KOR["n_dikoreksi"] == 9 and (E.PROV != 0).all())

# ── exposures: G, N, L, K (p74 chain) and K new (k_baru of p77c, executed from its source) ──────────────────
P77C = (HERE / "p77c_bagian2b_5_6.py").read_text()
kern = E.kern
GST0 = np.flatnonzero(np.r_[True, np.diff(kern.gid) > 0])          # as buat_frek of p77c
assert np.array_equal(GST0, E.GST)
nk = dict(np=np, kern=kern, GST0=GST0, T_MULAI=T_MULAI, N=N, NW5=NW5, EN=EN, cP=cP, cB=cB, HALF=HALF)
exec(compile(P77C[P77C.index("def k_baru(t"):P77C.index('cek("X2 K from first')], "p77c_k_baru", "exec"), nk)
k_baru, k_semua = nk["k_baru"], nk["k_semua"]
PAP = E.Paparan(E.KA, lengkap=True)
KEEP = ("G", "N", "L", "K")


class PapKB:
    """G, N, L, K of the main configuration plus K new (KB), for one catalogue."""

    def ukur(self, t: np.ndarray) -> dict:
        d = PAP.ukur(t)
        d = {k: d[k] for k in KEEP}
        d["KB"] = k_baru(t)
        return d


PK = PapKB()
OBS = PK.ukur(E.tq)
P74 = pd.read_parquet(K.CLEAN / "p74_indeks_lebar.parquet", columns=["uid", "wave", "G", "N", "L", "K", "mu_G", "mu_N", "mu_L", "mu_NL", "mu_K"])
piv = lambda c: P74.pivot(index="uid", columns="wave", values=c).reindex(index=E.S["uid"], columns=B11).to_numpy()   # noqa: E731
e_ = max(np.abs(OBS[k] - piv(k)).max() for k in KEEP)
cek("C1 observed G, N, L, K = p74 (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
e_ = float(np.abs(k_semua(E.tq) - OBS["K"]).max())
cek("C2 K from first-qualifying dates (k_semua of p77c) = K (max |diff|)", f"{e_:.1e}", e_ < 1e-10)
note("K baru: jendela gelombang pertama", f"[{str((U.T0 + pd.Timedelta(days=float(EN[cP[0]]))).date())}, {str((U.T0 + pd.Timedelta(days=float(EN[cB[0]]))).date())})",
     "selang [E_{t-1}, E_t) untuk 2011")
MU = E.mu_loop(PK, E.DRAW["S3"], SEED_MU, NMU, log, "S3 (G, N, L, K, K baru)")
e_ = max(np.abs(MU[k] - piv("mu_" + k)).max() for k in ("G", "N", "L", "NL", "K"))
cek("C3 mu G, N, L, NL, K in this stream = p74 (max |diff|)", f"{e_:.1e}", e_ < 1e-9)
SD = E.skala(OBS)
note("skala dan rata-rata (teramati / mu)", "; ".join(f"{k}: SD {SD[k]:.4f}, rata {OBS[k].mean():.4f} / {MU[k].mean():.4f}" for k in ("G", "N", "L", "K", "KB")),
     f"korelasi K dengan K baru (teramati, semua satuan-gelombang) {np.corrcoef(OBS['K'].ravel(), OBS['KB'].ravel())[0, 1]:.3f}")
To, Eo = E.suku(OBS, MU, SD), E.harap(MU, SD)

# ── outcomes of 2005 and 2008 (as p79b) and the baseline-conflict category ───────────────────────────────────
B05 = pd.read_stata(K.CLEAN / "p04_ide3_krb_B05.dta", columns=["uid", "wave", "y"])
Y05 = B05.pivot(index="uid", columns="wave", values="y").reindex(index=E.S["uid"], columns=[2005, 2008] + B11).to_numpy(float)
y05, y08 = Y05[:, 0], Y05[:, 1]
OK8 = ~np.isnan(y08)
cek("C4 B05 outcome on 2011-2024 = main outcome; missing only in 2008 (97 units); y2005 complete and 0/100",
    f"missing 2008 {int((~OK8).sum())}, missing 2005 {int(np.isnan(y05).sum())}",
    np.abs(Y05[:, 2:] - E.Y).max() == 0 and int((~OK8).sum()) == 97 and not np.isnan(y05).any() and set(np.unique(y05)) <= {0.0, 100.0}
    and set(np.unique(y08[OK8])) <= {0.0, 100.0})
KAT = np.full(N, -1)
KAT[OK8 & (y05 == 0) & (y08 == 0)] = 0
KAT[OK8 & (y05 == 100) & (y08 == 0)] = 1
KAT[OK8 & (y05 == 0) & (y08 == 100)] = 2
KAT[OK8 & (y05 == 100) & (y08 == 100)] = 3
KAT[~OK8] = 4
assert (KAT >= 0).all()
KATN = ["tidak melapor 2005 dan 2008", "2005 saja", "2008 saja", "keduanya", "y2008 kosong"]
for j, nm in enumerate(KATN):
    m = KAT == j
    note(f"kategori konflik awal: {nm}", int(m.sum()), f"rata-rata y 2011-2024 {E.Y[m].mean():.3f}; per gelombang {E.Y[m].mean(0).round(2).tolist()}")

# ── provinces of part 3 (cells of the corrected province vector) ─────────────────────────────────────────────
adm1 = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "adm1"]).drop_duplicates("uid").set_index("uid").adm1.reindex(E.S["uid"]).to_numpy()
cw = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "unit_id"])
cw = cw[cw.wave == 2011]
PROVSEL = {}
for nm, a1, kode in (("Sulawesi Tengah", "ID72", "72"), ("NTB", "ID52", "52")):
    pc = np.unique(E.PROV[adm1 == a1])
    assert len(pc) == 1, (nm, pc)
    m = E.PROV == pc[0]
    k2 = cw[cw.unit_id.isin(set(E.ID[m]))].code.astype(str).str.zfill(10).str[:2]
    k2b = cw[cw.unit_id.isin(set(E.ID[~m]))].code.astype(str).str.zfill(10).str[:2]
    cek(f"C5 province cell of {nm}: adm1 {a1} = PODES 2011 code {kode} (all member villages; none outside)", f"cell {int(pc[0])}, units {int(m.sum())}",
        (k2 == kode).all() and not (k2b == kode).any() and (adm1[m] == a1).all())
    PROVSEL[nm] = m
    note(f"bagian 3 satuan {nm}", int(m.sum()), f"kabupaten {len(np.unique(E.KAB[m]))}; rata-rata y {E.Y[m].mean():.3f}; per gelombang {E.Y[m].mean(0).round(2).tolist()}")

# ═══ PART 1: balance of the pre-panel outcomes on K~ and K~new ═════════════════════════════════════════════
CHR = {"y2008": (y08, OK8), "y2005": (y05, np.ones(N, bool)), "dy = y2008 - y2005": (y08 - y05, OK8)}
B1 = []
for cn, (v, m) in CHR.items():
    for fe in ("provinsi", "tanpa FE"):
        g = np.unique(E.PROV[m], return_inverse=True)[1] if fe == "provinsi" else np.zeros(int(m.sum()), int)
        gn = np.bincount(g).astype(float)
        c = v[m] - (np.bincount(g, v[m]) / gn)[g]
        B1.append(dict(ciri=cn, fe=fe, m=m, g=g, gn=gn, c=c, tss=float(c @ c)))


def stat1(T: dict, Ex: dict, satu: tuple, pasang: tuple) -> dict:
    """stat1 of p79b for any single regressors and one pair (a, b); arrays are N x 5 (waves 2011..2024)."""
    a_, b_ = pasang
    out = {}
    for B_ in B1:
        X = {}
        for k in sorted(set(satu) | set(pasang)):
            x = (T[k] - Ex[k])[B_["m"]]
            X[k] = x - np.column_stack([(np.bincount(B_["g"], x[:, j]) / B_["gn"])[B_["g"]] for j in range(NW5)])
        xc = {k: X[k].T @ B_["c"] for k in X}
        xx = {k: (X[k] ** 2).sum(0) for k in X}
        key = (B_["ciri"], B_["fe"])
        for k in satu:
            out[key, k, "wave"] = xc[k] / xx[k]
            out[key, k, "pool"] = xc[k].sum() / xx[k].sum()
            out[key, k, "R2"] = float(((xc[k] ** 2) / xx[k]).sum() / (NW5 * B_["tss"]))
        ab = (X[a_] * X[b_]).sum(0)
        det = xx[a_] * xx[b_] - ab ** 2
        ba, bb = (xx[b_] * xc[a_] - ab * xc[b_]) / det, (xx[a_] * xc[b_] - ab * xc[a_]) / det
        out[key, f"{a_}|{b_}", "wave"], out[key, f"{b_}|{a_}", "wave"] = ba, bb
        a11, a22, a12, s1, s2 = xx[a_].sum(), xx[b_].sum(), ab.sum(), xc[a_].sum(), xc[b_].sum()
        dt = a11 * a22 - a12 ** 2
        out[key, f"{a_}|{b_}", "pool"], out[key, f"{b_}|{a_}", "pool"] = (a22 * s1 - a12 * s2) / dt, (a11 * s2 - a12 * s1) / dt
        out[key, a_ + b_, "R2"] = float((ba * xc[a_] + bb * xc[b_]).sum() / (NW5 * B_["tss"]))
    return out


# check: the same function on G~, N~, L~ reproduces the observed coefficients of p79b (whose mu came from its own stream)
if (K.TAB / "p79_1_keseimbangan.csv").exists():
    P79 = pd.read_csv(K.TAB / "p79_1_keseimbangan.csv")
    O79 = stat1(To, Eo, ("G", "N", "L"), ("N", "L"))
    RL79 = {"G": "G~ (sendiri)", "N": "N~ (sendiri)", "L": "L~ (sendiri)", "N|L": "N~ (bersama L~)", "L|N": "L~ (bersama N~)"}
    JL79 = {"G": "G~", "N": "N~", "L": "L~", "NL": "(N~, L~)"}
    dmax, nrow = 0.0, 0
    for B_ in B1:
        key = (B_["ciri"], B_["fe"])
        q = P79[(P79.ciri == B_["ciri"]) & (P79.fe == B_["fe"])]
        for k, lab_ in RL79.items():
            r = q[q.regresor == lab_].set_index("lingkup").koef_pp_per_sd
            dmax = max(dmax, abs(r["gabungan 2011-2024"] - O79[key, k, "pool"]), *np.abs(r[[f"gelombang {w}" for w in B11]].to_numpy() - O79[key, k, "wave"]))
            nrow += 6
        for k, lab_ in JL79.items():
            r = q[q.regresor == f"UJI GABUNGAN atas gelombang: jumlah R2 parsial pada {lab_}"].koef_pp_per_sd
            dmax, nrow = max(dmax, abs(float(r.iloc[0]) - O79[key, k, "R2"])), nrow + 1
    cek("C6 stat1 here, applied to G~, N~, L~, reproduces the observed coefficients and joint statistics of p79_1_keseimbangan.csv (max |diff|)",
        f"{dmax:.1e} over {nrow} values", dmax < 1e-8)
SATU1, PAS1 = ("K", "KB"), ("K", "KB")
O1 = stat1(To, Eo, SATU1, PAS1)

# ═══ samples and models: reference, part 2, part 3 ══════════════════════════════════════════════════════════
kode = lambda c: c[:, None] * NW5 + np.arange(NW5)[None, :]        # noqa: E731
M_ALL = {"M1 G": ["G"], "M2 N, L": ["N", "L"], "M4a K": ["K"], "M4b G, K": ["G", "K"]}
M_21 = {"M2 N, L": ["N", "L"], "M4a K": ["K"]}
M_3 = {"M1 G": ["G"], "M2 N, L": ["N", "L"], "M4a K": ["K"]}
TANPA = {"tanpa Sulawesi Tengah": ~PROVSEL["Sulawesi Tengah"], "tanpa NTB": ~PROVSEL["NTB"], "tanpa Sulawesi Tengah dan NTB": ~(PROVSEL["Sulawesi Tengah"] | PROVSEL["NTB"])}
SMP = {("0 acuan", "tanpa tambahan (= p78)"): (E.Sampel("semua"), M_ALL, NRI),
       ("2 konflik awal", "FE kategori konflik awal x gelombang, 2011-2024"): (E7.SampelFE("konflik awal", kode(KAT)), M_ALL, NRI),
       ("2 konflik awal", "FE kategori konflik awal x gelombang, tanpa gelombang 2021"): (E7.SampelFE("konflik awal tanpa 2021", kode(KAT), cols=[0, 1, 2, 4]), M_21, NRI)}
for nm, rows in TANPA.items():
    SMP["3 tanpa wilayah Palu/Lombok", nm] = (E.Sampel(nm, rows=rows), M_3, NRI3)
for (bag, var), (s_, mods, nr) in SMP.items():
    note(f"sampel {bag} / {var}", s_.nobs, f"satuan {s_.n:,}, gelombang {[B11[c] for c in s_.cols]}, kabupaten {s_.NG}, rata-rata y {s_.ybar:.4f}, tarikan RI {nr}")
KEYS = {sk: sorted({k for ks in v[1].values() for k in ks}) for sk, v in SMP.items()}
EST = {}
for sk, (s_, mods, nr) in SMP.items():
    for sp, fe in SPECS.items():
        t_, e_ = s_.dms(To, fe, KEYS[sk]), s_.dms(Eo, fe, KEYS[sk])
        for mn, ks in mods.items():
            EST[sk + (sp, mn)] = s_.Est(mn, sp, ks, t_, e_, s_.yt[fe])

# reference gate before RI: b and district-clustered SE = p78
P78 = pd.read_csv(K.TAB / "p78_utama.csv")
P78 = P78[(P78.skema == "S3") & P78.model.isin(list(M_ALL))]
dmax = 0.0
for (bag, var, sp, mn), est in EST.items():
    if bag == "0 acuan":
        for j, k in enumerate(est.keys):
            r = P78[(P78.model == mn) & (P78.spek == sp) & (P78.koef == E.LAB[k])]
            assert len(r) == 1, (mn, sp, k)
            dmax = max(dmax, abs(est.bh[j] - r.b.iloc[0]), abs(np.sqrt(est.V[j, j]) - r.se_kab.iloc[0]))
cek("C7 reference M1, M2, M4a, M4b (specs 1, 2) = p78_utama.csv before RI: b and SE (max |diff|)", f"{dmax:.1e} over {2 * len(P78)} values", dmax < 1e-10)


# ═══ RI ═══════════════════════════════════════════════════════════════════════════════════════════════════
def tabel(bagian: str) -> pd.DataFrame:
    R = []
    for (bag, var, sp, mn), est in EST.items():
        if bag == bagian:
            s_ = SMP[bag, var][0]
            for r in E.rapikan(est.rows(E.LAB, E.UNI), "A"):
                R.append(dict(bagian=bag, varian=var, **r, rata_y=s_.ybar))
    return pd.DataFrame(R)[["bagian", "varian", "model", "spek", "koef", "satuan", "b", "bintang", "pct_rata", "p_ri", "lo_ri_A", "hi_ri_A", "p_ri_B", "lo_ri_B", "hi_ri_B",
                            "se_kab", "lo_kab", "hi_kab", "p_t_kab", "mde_pct", "ri_tepi_grid_A", "rata_y", "n_satuan", "n_kab", "n_tarikan"]]


def simpan(df: pd.DataFrame, nama: str) -> None:
    df.to_csv(OUT / f"p80_{nama}.csv", index=False)
    with pd.option_context("display.width", 330, "display.max_columns", 40, "display.max_rows", 600, "display.max_colwidth", 60):
        cols = [c for c in ("bagian", "varian", "model", "spek", "koef", "b", "bintang", "p_ri", "lo_ri_A", "hi_ri_A", "se_kab", "n_satuan", "n_tarikan") if c in df]
        log.info(f"table p80_{nama}.csv:\n" + df[cols].round(4).to_string(index=False))


rng, R1 = np.random.default_rng(SEED_RI), []
for b in range(NRI):
    T = E.suku(PK.ukur(E.DRAW["S3"](rng)), MU, SD)
    R1.append(stat1(T, Eo, SATU1, PAS1))
    for sk, (s_, mods, nr) in SMP.items():
        if b < nr:
            for sp, fe in SPECS.items():
                t_ = s_.dms(T, fe, KEYS[sk])
                for mn in mods:
                    EST[sk + (sp, mn)].add(t_)
    if b + 1 == NRI3:
        simpan(tabel("3 tanpa wilayah Palu/Lombok"), "3_tanpa_palu_lombok")
    if (b + 1) % 250 == 0 or b + 1 == NRI:
        log.info(f"  RI: {b + 1}/{NRI} draws")

# ── part 1 table ────────────────────────────────────────────────────────────────────────────────────────────
T1 = []
RLAB = {"K": "K~ (sendiri)", "KB": "Kbaru~ (sendiri)", "K|KB": "K~ (bersama Kbaru~)", "KB|K": "Kbaru~ (bersama K~)"}
for B_ in B1:
    key = (B_["ciri"], B_["fe"])
    base = dict(ciri=B_["ciri"], fe=B_["fe"])
    for k, lab_ in RLAB.items():
        ob, dr = O1[key, k, "pool"], np.array([r[key, k, "pool"] for r in R1])
        p = float((np.abs(dr) >= abs(ob) - 1e-15).mean())
        T1.append(dict(**base, regresor=lab_, lingkup="gabungan 2011-2024", koef_pp_per_sd=ob, bintang=E.bintang(p), p_ri=p, sd_nol=dr.std(ddof=1),
                       q025_nol=np.quantile(dr, .025), q975_nol=np.quantile(dr, .975), n_satuan=int(B_["m"].sum()), n_tarikan=NRI))
        obw, drw = O1[key, k, "wave"], np.array([r[key, k, "wave"] for r in R1])
        for j, w in enumerate(B11):
            p = float((np.abs(drw[:, j]) >= abs(obw[j]) - 1e-15).mean())
            T1.append(dict(**base, regresor=lab_, lingkup=f"gelombang {w}", koef_pp_per_sd=obw[j], bintang=E.bintang(p), p_ri=p, sd_nol=drw[:, j].std(ddof=1),
                           q025_nol=np.quantile(drw[:, j], .025), q975_nol=np.quantile(drw[:, j], .975), n_satuan=int(B_["m"].sum()), n_tarikan=NRI))
    for k, lab_ in (("K", "K~"), ("KB", "Kbaru~"), ("KKB", "(K~, Kbaru~)")):
        ob, dr = O1[key, k, "R2"], np.array([r[key, k, "R2"] for r in R1])
        p = float((dr >= ob - 1e-15).mean())
        T1.append(dict(**base, regresor=f"UJI GABUNGAN atas gelombang: jumlah R2 parsial pada {lab_}", lingkup="lima gelombang", koef_pp_per_sd=ob, bintang=E.bintang(p),
                       p_ri=p, sd_nol=dr.std(ddof=1), q025_nol=np.quantile(dr, .025), q975_nol=np.quantile(dr, .975), n_satuan=int(B_["m"].sum()), n_tarikan=NRI))
T1 = pd.DataFrame(T1)
T1.to_csv(OUT / "p80_1_keseimbangan_K.csv", index=False)
with pd.option_context("display.width", 330, "display.max_columns", 40, "display.max_rows", 600, "display.max_colwidth", 70):
    log.info("PART 1, pooled rows and joint tests (pp per SD of the recentred exposure; RI p):\n"
             + T1[~T1.lingkup.str.startswith("gelombang")].drop(columns=["n_tarikan"]).round(4).to_string(index=False))
    pw = T1[T1.lingkup.str.startswith("gelombang")]
    log.info(f"PART 1, per-wave rows: {len(pw)} tests; share RI p < 0.05: {float((pw.p_ri < .05).mean()):.3f}, p < 0.10: {float((pw.p_ri < .10).mean()):.3f}\n"
             + pw.drop(columns=["n_tarikan"]).round(4).to_string(index=False))

# ── part 2 and the reference ────────────────────────────────────────────────────────────────────────────────
simpan(tabel("2 konflik awal"), "2_konflik_awal")
A0 = tabel("0 acuan")
simpan(A0, "0_acuan")
if not SMOKE:
    M = A0.merge(P78, left_on=["model", "spek", "koef"], right_on=["model", "spek", "koef"], suffixes=("", "_p78"), validate="1:1")
    assert len(M) == len(A0) == len(P78)
    d_ = {c: float(np.abs(M[c] - M[c + "_p78"]).max()) for c in ("b", "se_kab")}
    d_["p_ri_A"] = float(np.abs(M["p_ri"] - M["p_ri_A"]).max())     # p_ri here is the method-A p (rapikan); p78 keeps it as p_ri_A
    d_.update({c: float(np.abs(M[c] - M[c + "_p78"]).max()) for c in ("lo_ri_A", "hi_ri_A")})
    sama_bintang = bool((M.bintang.fillna("") == M.bintang_p78.fillna("")).all())
    cek("C8 reference after RI = p78_utama.csv: b, SE, RI p (A), RI set bounds (max |diff| each), stars identical", str({k: f"{v:.1e}" for k, v in d_.items()}) + f"; stars {sama_bintang}",
        d_["b"] < 1e-10 and d_["se_kab"] < 1e-10 and max(d_["p_ri_A"], d_["lo_ri_A"], d_["hi_ri_A"]) < 1e-9 and sama_bintang)
pd.DataFrame(NOTE).to_csv(OUT / "p80_catatan.csv", index=False)
pd.DataFrame(CEK).to_csv(OUT / "p80_cek.csv", index=False)
for f in ("0_acuan", "1_keseimbangan_K", "2_konflik_awal", "3_tanpa_palu_lombok", "catatan", "cek"):
    log.info(f"output p80_{f}.csv  sha256 {K.sha256(OUT / f'p80_{f}.csv')}")
log.info("# done (D111)")
