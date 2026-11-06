"""01_raw_outcomes.py (2026-09-30)
PODES outcomes at the raw village level per wave (2005-2024), to be aggregated to 2005 village units
via crosswalk_trace2005_a3. Definitions copied from 2. paper 1/1. dofiles/clean_raw/clean_podes_0024.do
(conflict_gate, conflict_warga/desa/suku -> conflict_any) and 1. dofiles/mechanism/09_build_mech_fresh_p2005.py
(ID keys and verified crime items). Items checked against the questionnaires on 2026-10-04 (all gate and crime
questions use "selama setahun terakhir" in every wave).
conflict_any = mass fight between resident groups, villages or ethnic groups. 2008-2024: gate = 1 and a positive count
  for sub-type warga, desa or suku. 2005 asks only the most frequent type (r1203a: 1 warga, 2 aparat keamanan,
  3 pelajar, 4 suku, 5 lainnya; no inter-village category), so 2005 any = gate & r1203a in {1, 4}, a lower bound.
  (Until 2026-10-04 2005 any was the gate itself, which also counted fights with security forces, student and other
  fights: 0.0231 vs 0.0178.)
2008: 14 villages with a missing gate but a positive sub-type count are set to gate = 1.
Crime: theft, robbery (pencurian dengan kekerasan / perampokan), assault. 2005-2008 record looting (penjarahan, incl.
  looting during disasters) separately; from 2011 it is no longer a category, so theft_broad = theft | looting for
  2005-2008 and = theft from 2011 (robustness for the category break).
West Sumatra nagari 2011: gate and crime from the nagari file (R1101A; R110201K2 theft, R110202K2 robbery,
  R110204K2 assault); any from the jorong file (R1101A and counts R1101BAK2 warga, R1101BBK2 nagari, R1101BFK2 suku),
  aggregated to the nagari by max.
Sub-types (2026-10-05): warga, desa (inter-village; 2008+ only), suku; 2005 warga/suku = most frequent type only.
Other opponents, 2008+ only: vs_security (security forces), vs_govt (government officials), students, other.
Output: 3. temp/trace2005/raw_outcomes.parquet (wave, id, gate, any, warga, desa, suku, theft, theft_broad, robbery, assault)
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order -> reproducible assignment
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import glob, numpy as np, pandas as pd, dbfread
B = "/Users/billytulungen/PhD Project/2. paper 1/00. input/PODES"
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
def num(s): return pd.to_numeric(s, errors="coerce")
W = {
 2005: dict(files=[f"{B}/PODES 2005/podes05.dta"], key="id", gate="r1202a", sub=None, sub05=("r1203a",),
            crime=("r1204ak2", "r1204bk2", "r1204dk2"), loot="r1204ck2"),
 2008: dict(files=[f"{B}/PODES 2008/podes08.dta"], key="prop+kab+kec+desa", gate="r1201a",
            sub=("r1201ba_", "r1201bb_", "r1201bf_"), crime=("r1203a01", "r1203a02", "r1203a06"), sub4=('r1201bc_', 'r1201bd_', 'r1201be_', 'r1201bg_'), loot="r1203a04"),
 2011: dict(files=[f"{B}/PODES 2011/podes11.dta"], key="iddesa", gate="r1301a",
            sub=("r1301b1k", "r1301b2k", "r1301b6k"), crime=("r130301k", "r130302k", "r130304k"), sub4=('r1301b3k', 'r1301b4k', 'r1301b5k', 'r1301b7k')),
 2014: dict(files=[f"{B}/PODES 2014/podes14.dta"], key="r101+r102+r103+r104", gate="r1301a",
            sub=("r1301b1_", "r1301b2_", "r1301b6_"), crime=("r1303a01", "r1303a02", "r1303a06"), sub4=('r1301b3_', 'r1301b4_', 'r1301b5_', 'r1301b7_')),
 2018: dict(files=[f"{B}/PODES 2018/podes18.dta"], key="r101+r102+r103+r104", gate="r1301a",
            sub=("r1301b1k2", "r1301b2k2", "r1301b6k2"), crime=("r1303a01k3", "r1303a02k3", "r1303a04k3"), sub4=('r1301b3k2', 'r1301b4k2', 'r1301b5k2', 'r1301b7k2')),
 2021: dict(files=sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")), key="r101+r102+r103+r104", gate="r1301a",
            sub=("r1301b1k2", "r1301b2k2", "r1301b6k2"), crime=("r1303a01k3", "r1303a02k3", "r1303a04k3"), sub4=('r1301b3k2', 'r1301b4k2', 'r1301b5k2', 'r1301b7k2')),
 2024: dict(files=sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")), key="r101+r102+r103+r104", gate="r1301a",
            sub=("r1301b1k2", "r1301b2k2", "r1301b6k2"), crime=("r1303a1k3", "r1303a2k3", "r1303a4k3"), sub4=('r1301b3k2', 'r1301b4k2', 'r1301b5k2', 'r1301b7k2')),
}
def retry(f, *a, **k):
    """The external drive occasionally throws a transient I/O error."""
    import time
    for i in range(6):
        try:
            return f(*a, **k)
        except OSError:
            time.sleep(10 * (i + 1))
    return f(*a, **k)
def cols_of(p):
    def _c():
        with pd.io.stata.StataReader(p) as r: return {c.lower(): c for c in r.variable_labels().keys()}
    return retry(_c)
def key(df, spec):
    if "+" in spec:
        k = ""
        for p, z in zip(spec.split("+"), [2, 2, 3, 3]):
            k = k + df[p].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(z)
        return k
    return df[spec].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
out = []
for y, w in W.items():
    need = ([w["gate"]] + list(w["sub"] or ()) + list(w.get("sub05", ())) + list(w["crime"]) + ([w["loot"]] if "loot" in w else [])
            + list(w.get("sub4", ())))
    kc = w["key"].split("+")
    dfs = []
    for f in w["files"]:
        h = cols_of(f)
        tv = [h[c] for c in need if c in h]; tk = [h[c] for c in kc if c in h]
        if not tv or len(tk) < len(kc): continue
        d = retry(pd.read_stata, f, columns=tk + tv, convert_categoricals=False); d.columns = [c.lower() for c in d.columns]
        d["id"] = key(d, w["key"]); dfs.append(d.drop(columns=[c for c in kc if c != "id"]))
    m = dfs[0]
    for d in dfs[1:]:
        m = m.merge(d, on="id", how="outer", suffixes=("", "_dup")); m = m[[c for c in m.columns if not c.endswith("_dup")]]
    g = num(m[w["gate"]])
    if y != 2005:
        pos = (m[list(w["sub"])].apply(num).fillna(0) > 0).any(axis=1)
        fix = g.isna() & pos
        print(y, 'missing gate with a positive sub-type count -> gate = 1:', int(fix.sum()))
        g = g.mask(fix, 1)
    r = pd.DataFrame({"wave": str(y), "id": m["id"]})
    r["gate"] = np.where(g.isna(), np.nan, (g == 1).astype(float))
    if y == 2005:
        st = num(m["r1203a"])
        r["any"] = np.where(g.isna(), np.nan, ((g == 1) & st.isin([1, 4])).astype(float))
        r["warga"] = np.where(g.isna(), np.nan, ((g == 1) & (st == 1)).astype(float))   # most frequent type only
        r["suku"] = np.where(g.isna(), np.nan, ((g == 1) & (st == 4)).astype(float))
        r["desa"] = np.nan                                                             # no inter-village category in 2005
        for nm_ in ["vs_security", "vs_govt", "students", "other"]:                    # 2005 single-choice codes differ
            r[nm_] = np.nan
    else:
        subs = [(g == 1) & (num(m[c]) > 0) for c in w["sub"] if c in m]
        assert len(subs) == 3, (y, w["sub"])
        r["any"] = np.where(g.isna(), np.nan, np.maximum.reduce([s.astype(float) for s in subs]))
        for nm_, s_ in zip(["warga", "desa", "suku"], subs):     # sub-types: between resident groups, villages, ethnic groups
            r[nm_] = np.where(g.isna(), np.nan, s_.astype(float))
        # other opponents (2008+): security forces, government officials, students, other
        for nm_, c_ in zip(["vs_security", "vs_govt", "students", "other"], w["sub4"]):
            assert c_ in m, (y, c_)
            r[nm_] = np.where(g.isna(), np.nan, ((g == 1) & (num(m[c_]) > 0)).astype(float))
    for nm, c in zip(["theft", "robbery", "assault"], w["crime"]):
        v = num(m[c])
        r[nm] = np.where(v.isna(), np.nan, (v == 1).astype(float))
    if "loot" in w:
        lt = num(m[w["loot"]])
        r["theft_broad"] = np.where(r.theft.isna() | lt.isna(), np.nan, np.maximum(r.theft, (lt == 1).astype(float)))
    else:
        r["theft_broad"] = r["theft"]
    out.append(r)
    print(y, 'rows', len(r), 'unique id', r.id.nunique(), 'gate', round(r.gate.mean(), 4), 'any', round(r["any"].mean(), 4), 'theft', round(r.theft.mean(), 4), 'theft_broad', round(r.theft_broad.mean(), 4), flush=True)
# nagari 2011
ng = pd.DataFrame(iter(dbfread.DBF(f"{B}/PODES 2011/PODES 2011 Nagari/DATA/podes_nagari_2011_d2.dbf", char_decode_errors='ignore')))
ng["id"] = ng.KODE_PROV.astype(str).str.zfill(2) + ng.KODE_KAB.astype(str).str.zfill(2) + ng.KODE_KEC.astype(str).str.zfill(3) + ng.KODE_DESA.astype(str).str.zfill(3)
gg = num(ng.R1101A)
def yes(c): v = num(ng[c]); return np.where(v.isna(), np.nan, (v == 1).astype(float))
nr = pd.DataFrame({"wave": "2011", "id": ng.id, "gate": np.where(gg.isna(), np.nan, (gg == 1).astype(float)),
                   "theft": yes("R110201K2"), "robbery": yes("R110202K2"), "assault": yes("R110204K2")})
nr["theft_broad"] = nr["theft"]
jo = pd.DataFrame(iter(dbfread.DBF(f"{B}/PODES 2011/PODES 2011 Jorong/DATA/podes_jorong_2011_d2.dbf", char_decode_errors='ignore')))
jo["id"] = jo.KODE_PROV.astype(str).str.zfill(2) + jo.KODE_KAB.astype(str).str.zfill(2) + jo.KODE_KEC.astype(str).str.zfill(3) + jo.KODE_DESA.astype(str).str.zfill(3)
jg = num(jo.R1101A)
jo["any_j"] = np.where(jg.isna(), np.nan, ((jg == 1) & (jo[["R1101BAK2", "R1101BBK2", "R1101BFK2"]].apply(num).fillna(0) > 0).any(axis=1)).astype(float))
jo["gate_j"] = np.where(jg.isna(), np.nan, (jg == 1).astype(float))
ja = jo.groupby("id")[["any_j", "gate_j"]].max()
nr = nr.merge(ja, left_on="id", right_index=True, how="left")
print('nagari 2011 with jorong rows:', int(nr.any_j.notna().sum()), 'of', len(nr), '| jorong gate (max) = nagari gate:',
      int((nr.gate_j == nr.gate).sum()), 'of', int(nr.gate_j.notna().sum()))
nr["any"] = nr.any_j
for nm_, c_ in [("warga", "R1101BAK2"), ("desa", "R1101BBK2"), ("suku", "R1101BFK2"), ("vs_security", "R1101BCK2"),
                ("vs_govt", "R1101BDK2"), ("students", "R1101BEK2"), ("other", "R1101BGK2")]:
    jo[nm_] = np.where(jg.isna(), np.nan, ((jg == 1) & (num(jo[c_]).fillna(0) > 0)).astype(float))
nr = nr.merge(jo.groupby("id")[["warga", "desa", "suku", "vs_security", "vs_govt", "students", "other"]].max(),
              left_on="id", right_index=True, how="left")
nr = nr.drop(columns=["any_j", "gate_j"])
print('nagari 2011', len(nr), 'gate', round(nr.gate.mean(), 4), 'any', round(nr["any"].mean(), 4), 'theft', round(nr.theft.mean(), 4))
R = pd.concat(out + [nr], ignore_index=True)
dup = R.duplicated(["wave", "id"]).sum(); print('duplicate wave-id', dup)
R = R.drop_duplicates(["wave", "id"])
R.to_parquet(f"{T}/raw_outcomes.parquet")
N = pd.read_parquet(f"{T}/names_raw.parquet")
mm = N.merge(R, on=["wave", "id"], how="left", indicator=True)
print('match with village list (names_raw) per wave (% with outcome):')
print(mm.groupby("wave")["_merge"].apply(lambda s: round(100 * (s == "both").mean(), 2)).to_dict())
