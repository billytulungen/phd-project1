"""01_raw_outcomes.py (2026-09-30)
Outcome PODES di tingkat DESA MENTAH per gelombang (2005-2024), untuk diagregasi ke satuan desa 2005
lewat crosswalk_trace2005_a3. Definisi disalin dari 2. paper 1/1. dofiles/clean_raw/clean_podes_0024.do
(conflict_gate, conflict_warga/desa/suku -> conflict_any) dan 1. dofiles/mechanism/09_build_mech_fresh_p2005.py
(kunci ID dan butir kriminalitas terverifikasi). conflict_any 2005 = gate (sama seperti panel lama).
Nagari Sumbar 2011 (berkas kuesioner nagari, tanpa jumlah per sub-tipe): hanya gate; any/theft kosong.
Output: 3. temp/trace2005/raw_outcomes.parquet (wave, id, gate, any, theft, robbery, assault)
"""
import glob, numpy as np, pandas as pd, dbfread
B = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/PODES"
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
def num(s): return pd.to_numeric(s, errors="coerce")
W = {
 2005: dict(files=[f"{B}/PODES 2005/podes05.dta"], key="id", gate="r1202a", sub=None, sub05=("r1203a",),
            crime=("r1204ak2", "r1204bk2", "r1204dk2")),
 2008: dict(files=[f"{B}/PODES 2008/podes08.dta"], key="prop+kab+kec+desa", gate="r1201a",
            sub=("r1201ba_", "r1201bb_", "r1201bf_"), crime=("r1203a01", "r1203a02", "r1203a06")),
 2011: dict(files=[f"{B}/PODES 2011/podes11.dta"], key="iddesa", gate="r1301a",
            sub=("r1301b1k", "r1301b2k", "r1301b6k"), crime=("r130301k", "r130302k", "r130304k")),
 2014: dict(files=[f"{B}/PODES 2014/podes14.dta"], key="r101+r102+r103+r104", gate="r1301a",
            sub=("r1301b1_", "r1301b2_", "r1301b6_"), crime=("r1303a01", "r1303a02", "r1303a06")),
 2018: dict(files=[f"{B}/PODES 2018/podes18.dta"], key="r101+r102+r103+r104", gate="r1301a",
            sub=("r1301b1k2", "r1301b2k2", "r1301b6k2"), crime=("r1303a01k3", "r1303a02k3", "r1303a04k3")),
 2021: dict(files=sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")), key="r101+r102+r103+r104", gate="r1301a",
            sub=("r1301b1k2", "r1301b2k2", "r1301b6k2"), crime=("r1303a01k3", "r1303a02k3", "r1303a04k3")),
 2024: dict(files=sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta")), key="r101+r102+r103+r104", gate="r1301a",
            sub=("r1301b1k2", "r1301b2k2", "r1301b6k2"), crime=("r1303a1k3", "r1303a2k3", "r1303a4k3")),
}
def cols_of(p):
    with pd.io.stata.StataReader(p) as r: return {c.lower(): c for c in r.variable_labels().keys()}
def key(df, spec):
    if "+" in spec:
        k = ""
        for p, z in zip(spec.split("+"), [2, 2, 3, 3]):
            k = k + df[p].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(z)
        return k
    return df[spec].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)
out = []
for y, w in W.items():
    need = [w["gate"]] + list(w["sub"] or ()) + list(w.get("sub05", ())) + list(w["crime"])
    kc = w["key"].split("+")
    dfs = []
    for f in w["files"]:
        h = cols_of(f)
        tv = [h[c] for c in need if c in h]; tk = [h[c] for c in kc if c in h]
        if not tv or len(tk) < len(kc): continue
        d = pd.read_stata(f, columns=tk + tv, convert_categoricals=False); d.columns = [c.lower() for c in d.columns]
        d["id"] = key(d, w["key"]); dfs.append(d.drop(columns=[c for c in kc if c != "id"]))
    m = dfs[0]
    for d in dfs[1:]:
        m = m.merge(d, on="id", how="outer", suffixes=("", "_dup")); m = m[[c for c in m.columns if not c.endswith("_dup")]]
    g = num(m[w["gate"]])
    r = pd.DataFrame({"wave": str(y), "id": m["id"]})
    r["gate"] = np.where(g.isna(), np.nan, (g == 1).astype(float))
    if y == 2005:
        r["any"] = r["gate"]
    else:
        subs = [(g == 1) & (num(m[c]) > 0) for c in w["sub"] if c in m]
        assert len(subs) == 3, (y, w["sub"])
        r["any"] = np.where(g.isna(), np.nan, np.maximum.reduce([s.astype(float) for s in subs]))
    for nm, c in zip(["theft", "robbery", "assault"], w["crime"]):
        r[nm] = (num(m[c]) == 1).astype(float) if c in m else np.nan
    out.append(r)
    print(y, 'baris', len(r), 'unik id', r.id.nunique(), 'gate', round(r.gate.mean(), 4), 'any', round(r["any"].mean(), 4), 'theft', round(r.theft.mean(), 4), flush=True)
# nagari 2011
ng = pd.DataFrame(iter(dbfread.DBF(f"{B}/PODES 2011/PODES 2011 Nagari/DATA/podes_nagari_2011_d2.dbf", char_decode_errors='ignore')))
ng["id"] = ng.KODE_PROV.astype(str).str.zfill(2) + ng.KODE_KAB.astype(str).str.zfill(2) + ng.KODE_KEC.astype(str).str.zfill(3) + ng.KODE_DESA.astype(str).str.zfill(3)
gg = num(ng.R1101A)
nr = pd.DataFrame({"wave": "2011", "id": ng.id, "gate": np.where(gg.isna(), np.nan, (gg == 1).astype(float)), "any": np.nan, "theft": np.nan, "robbery": np.nan, "assault": np.nan})
print('nagari 2011', len(nr), 'gate', round(nr.gate.mean(), 4))
R = pd.concat(out + [nr], ignore_index=True)
dup = R.duplicated(["wave", "id"]).sum(); print('duplikat wave-id', dup)
R = R.drop_duplicates(["wave", "id"])
R.to_parquet(f"{T}/raw_outcomes.parquet")
N = pd.read_parquet(f"{T}/names_raw.parquet")
mm = N.merge(R, on=["wave", "id"], how="left", indicator=True)
print('kecocokan dgn daftar desa (names_raw) per gelombang (% punya outcome):')
print(mm.groupby("wave")["_merge"].apply(lambda s: round(100 * (s == "both").mean(), 2)).to_dict())
