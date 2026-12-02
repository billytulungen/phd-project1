"""
q60_mekanisme_tanpa_prov.py  (v2_fable; deviation D220, logged BEFORE this code; EXPLORATORY)
---------------------------
The PODES outcomes of the focused mechanism table (Table 3, Panel A) without province 72, in the main specification
(unit + province x wave, ln pop 2010 x wave, stock per SD of the full estimation panel as in q48's leave-out tests).
The q46 front (data, sample, engine) is executed verbatim up to its estimation loop; the full-sample rows must equal
q46 F2 exactly (GATE). Susenas rows without the province are read from q50 (uji = tanpa_sulteng, PU040, index 10).
Output: 5. output/tables/q60/q60_{hasil,cek}.csv (aggregates only); 2. log/q60_mekanisme_tanpa_prov.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q60_mekanisme_tanpa_prov.py"
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

src = (HERE / "q46_jenis_kejahatan_v8.py").read_text()
body = src[src.index("import sys"):src.index("R = []")]
body = body.replace('OUT = TAB / "q46"', 'OUT = TAB / "q60"').replace('K.get_log("q46_jenis_kejahatan_v8")', 'K.get_log("q60_mekanisme_tanpa_prov")')
body = body.replace('log.info("# q46 started (D170)")', 'log.info("# q60 started (D220); q46 front follows")').replace("q46_cek.csv", "q60_cek.csv")
ns = {"__name__": "q46_front", "__file__": str(HERE / "q46_jenis_kejahatan_v8.py")}
exec(compile(body, "q46_front", "exec"), ns)
g = ns
np, pd, stats, log, cek, est = g["np"], g["pd"], g["stats"], g["log"], g["cek"], g["est"]
TAB, OUT = g["TAB"], g["TAB"] / "q60"
OUT.mkdir(parents=True, exist_ok=True)

FA = ["konflik_grp", "konflik_vil", "kej_theft", "gotong_umum_mayoritas", "gotong_musibah_ada", "gotong_musibah_mayoritas"]
Q46 = pd.read_csv(TAB / "q46/q46_hasil.csv")
R = []
for pop, fn in g["POPS"].items():
    Q = pd.read_parquet(g["CLEAN"] / fn, columns=["unit11_id", "wave", "y"] + [f"G_{k}" for k in g["IDX"]])
    units = Q.unit11_id.drop_duplicates()
    units = units[g["UP"].reindex(units).lengkap.to_numpy(bool)].to_numpy()
    Q = Q[Q.unit11_id.isin(units)]
    S = g["SAT"].reindex(units).copy()
    S["kec"] = [g["kec_of"](c, k) for c, k in zip(S.codes2011, S.kab)]
    Q = Q.join(S[["prov", "kab", "kec"]], on="unit11_id")
    Q["prov"] = Q.prov.astype(str)
    Q["lnpop"] = np.log(g["UP"].reindex(Q.unit11_id)["pop"].to_numpy(float))
    Q = Q.merge(g["UI"], on=["unit11_id", "wave"], how="left", validate="1:1")
    k = "MMI_SM"
    sd = Q[f"G_{k}"].std(ddof=1)                     # full-sample SD, kept for the leave-out rows (as q48)
    Q[f"Gs_{k}"] = Q[f"G_{k}"] / sd
    for oc in FA:
        for uji, m in (("penuh", np.ones(len(Q), bool)), ("tanpa_prov72", (Q.prov != "72").to_numpy())):
            d = Q[m & Q[oc].notna().to_numpy()]
            o = est(d, oc, [f"Gs_{k}"], "prov")
            b = float(o["kec"][0][0])
            row = dict(populasi=pop, luaran=oc, indeks=k, uji=uji, n_obs=len(d), n_satuan=d.unit11_id.nunique(),
                       rata=float(d[oc].mean()), b=b)
            for cl in ("kec", "kab"):
                _, se, p, G_ = o[cl]
                t = stats.t.ppf(0.975, G_ - 1)
                row.update({f"se_{cl}": float(se[0]), f"p_{cl}": float(p[0]), f"G_{cl}": int(G_),
                            f"ci_lo_{cl}": b - t * float(se[0]), f"ci_hi_{cl}": b + t * float(se[0])})
            R.append(row)
            if uji == "penuh":
                r = Q46[(Q46.populasi == pop) & (Q46.luaran == oc) & (Q46.indeks == k) & (Q46.spek == "F2")].iloc[0]
                cek(f"G1 {pop} {oc} full sample = q46 F2", f"{b:.8f} vs {r.b:.8f}",
                    abs(b - r.b) < 1e-8 and abs(row["se_kab"] - r.se_kab) < 1e-8)

D = pd.DataFrame(R)
SU = pd.read_csv(TAB / "q50/q50_hasil.csv")
SU = SU[(SU.populasi == "PU040") & (SU.indeks == "MMI_SM") & SU.luaran.isin(["lexp", "kerja_share", "korban_any"])]
cek("G2 Susenas leave-out rows present", f"{len(SU[SU.uji == 'tanpa_sulteng'])} of 3", (SU.uji == "tanpa_sulteng").sum() == 3)
SU = SU.assign(uji=SU.uji.replace({"utama": "penuh", "tanpa_sulteng": "tanpa_prov72"}))[
    ["populasi", "luaran", "indeks", "uji", "n_obs", "n_satuan", "rata", "b", "se_kec", "p_kec", "se_kab", "p_kab", "ci_lo_kab", "ci_hi_kab"]]
D = pd.concat([D, SU], ignore_index=True)
D.to_csv(OUT / "q60_hasil.csv", index=False)
with pd.option_context("display.width", 220):
    log.info("results:\n" + D[["populasi", "luaran", "uji", "n_satuan", "rata", "b", "se_kab", "p_kab", "ci_lo_kab", "ci_hi_kab"]]
             .round(4).to_string(index=False))
log.info(f"checks: {len(g['CEK'])} passed\n# done (D220)")
