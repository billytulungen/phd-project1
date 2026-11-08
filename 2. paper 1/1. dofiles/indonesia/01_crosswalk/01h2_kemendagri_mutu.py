# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/01_crosswalk/01h2_kemendagri_mutu.py, diubah: path saja (masukan hulu proyek 13, 14, a3 dibaca dari arsip, lihat konstanta ARS; cw_util dari salinan lokal)
"""
01h2_kemendagri_mutu.py
-----------------------
Second refinement of the units after the gap fill (01h), 6 Nov 2026. Two steps, ids/names/locations only.

K  Kepmendagri 2025 origin. A 2024 village v whose Kepmendagri 2025 remark (via the BPS-Kemendagri relation
   2024_1.2025) says it was split from, or merged out of, village X ("Pemekaran (sebagian) Desa X ...") is checked
   against X, resolved as the unique 2024 village of v's kabupaten with name ratio >= ORIGIN_NAME and at least ORIGIN_MARGIN above the next village
   (85 and 10 since the first run: 90 missed spelling variants such as Mentewe/Mantewe, audit row 96). Only villages
   that did not exist in 2005 (no PODES 2005 parent of v's unit with v's name) and remarks without a year before
   2005 are used. When X lies in another unit B than v's unit A:
     move  v's chain (rows of A with v's code, or v's name in 2008-2024) to B, when the parent of A that v
           continues is far (> FAR_KM from v's 2024 office) or in another kabupaten, and X is near (<= NEAR_KM);
     merge A and B otherwise, when X is near (<= NEAR_KM) or, without office points, in v's kecamatan.
   Rationale (diagnostic 6 Nov): among 221 such conflicts, the Kemendagri origin and the BPS parent were equally
   often the nearer village (79 vs 80 of 159 with both distances), i.e. both are neighbours and a partial split
   ("pemekaran sebagian") draws on both; merging keeps the unit's territory consistent. A far BPS parent with a near
   legal origin is the code-reuse error seen in audit row 96 (Emil Baru).
   A merge is held back when the merged unit would hold more than MAX_MERGE_PARENTS PODES 2005 parents (first run:
   one conflicting child joined units of 24 and 13 villages); such children keep the BPS unit with quality "sedang".
   Also: a 2024 village without a unit whose origin X resolves gets X's unit (with its same-code rows of earlier
   waves that have no unit).
W  Weak fallback links. A row linked by a 01c fallback rule (name_kec, name_kab, kabmap, code_only) is unlinked
   when its name is not close to any PODES 2005 parent of its unit (ratio < WEAK_NAME), at most one of the six other
   crosswalks (01k_sumber) puts it with those parents, and no Kemendagri remark names a parent. In the audit sample
   (01k) these rows were the bulk of the "tidak pasti" readings.
Every row keeps a quality label `mutu`: kuat (code or name of a parent, or >= 4 other crosswalks agree), sedang,
lemah (kept fallback/fill with <= 1 agreeing crosswalk and no name support); downstream can drop `lemah` as a check.

Input:  3. temp/cw/crosswalk_unit_isi.parquet, unit_map_isi.parquet (01h); 4. cleandata/podes_keys.parquet;
        PODES 2005 gab ids; 14. gempa konflik/3. temp/03_crosswalk/{relasi, kepmendagri2025_desa, village_locations}
Output: 3. temp/cw/crosswalk_unit_isi2.parquet (same columns + mutu, isi2), unit_map_isi2.parquet (01c id -> id),
        quality_reports/qa/01h2_kemendagri_mutu_qa.md, 2. log/01h2_kemendagri_mutu.log
"""
import importlib.util
import logging
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from rapidfuzz import fuzz

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
PP = PROJECT_ROOT.parent
ARS = Path("/Users/billytulungen/PhD Project/2. paper 1/00. input/hulu_crosswalk_beku")  # 8 Nov 2026: salinan beku (SHA-256 identik) masukan hulu proyek 13, 14, Cassidy, a3; dulu dibaca dari arsip Drive
P14 = ARS / "14. gempa konflik"
CD = PROJECT_ROOT / "4. cleandata"
TMP = PROJECT_ROOT / "3. temp" / "cw"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "01h2_kemendagri_mutu_qa.md"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(PROJECT_ROOT / "2. log" / "01h2_kemendagri_mutu.log", mode="w"),
                              logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)
sys.path.insert(0, str(PROJECT_ROOT / "1. dofiles/indonesia/01_crosswalk"))
from cw_util import norm_name  # noqa: E402

WAVES = [2005, 2008, 2011, 2014, 2018, 2021, 2024]
ORIGIN_NAME, ORIGIN_MARGIN, NEAR_KM, FAR_KM, WEAK_NAME = 85, 10, 15.0, 30.0, 60
MAX_MERGE_PARENTS = 4   # a merge may not build a unit with more PODES 2005 parents (precision)
FALLBACK = r"^(name_kec|name_kab|kabmap|code_only)"
ORIG = re.compile(r"(?:pemekaran|penggabungan|pecahan)[^,;]*?(?:desa|kel\.?|kelurahan|nagari|kampung|gampong|negeri|"
                  r"kampong)\s+([a-z' ]{3,40}?)(?=,|\s+perda|\s+qanun|\s+dan|\s+no|\s+sesuai|\s+kec|\s*\(|$)", re.I)

cu = pd.read_parquet(TMP / "crosswalk_unit_isi.parquet")
keys = pd.read_parquet(CD / "podes_keys.parquet", columns=["wave", "code", "no_data"])
gab = set(pd.read_stata(PP / "2. paper 1/00. input/PODES/PODES 2005/podes05_gab.dta", columns=["id"],
                        convert_categoricals=False).id)
DATA = {w: set(keys[(keys.wave == w) & (keys.no_data == 0)].code) for w in WAVES}
DATA[2005] &= gab
cu["has_data"] = [c in DATA[w] for w, c in zip(cu.wave, cu.code)]
cu["nn"] = cu.name.map(norm_name)
cu["isi2"] = ""


def parents():
    p = cu[(cu.wave == 2005) & cu.has_data & cu.unit_id.notna()]
    return p.groupby("unit_id").apply(lambda d: list(zip(d["code"], d["nn"])), include_groups=False)


PAR = parents()
loc = pd.read_parquet(P14 / "3. temp/03_crosswalk/village_locations.parquet")
off = loc[(loc.wave == 2024) & (loc.loc_precision == "office_point_2024")].drop_duplicates("vid").set_index("vid")


def km(a: str, b: str) -> float:
    """great-circle km between two 2024 office points (nan if one is missing)."""
    if a not in off.index or b not in off.index:
        return np.nan
    lo1, la1, lo2, la2 = map(np.radians, (off.at[a, "lon"], off.at[a, "lat"], off.at[b, "lon"], off.at[b, "lat"]))
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return float(6371 * 2 * np.arcsin(np.sqrt(h)))


# ---------------- K: Kepmendagri origin
rel = pd.read_parquet(P14 / "3. temp/03_crosswalk/relasi.parquet")
rel = rel[rel.periode_merge == "2024_1.2025"].drop_duplicates("kode_bps").set_index("kode_bps").kdagri
kep = pd.read_parquet(P14 / "3. temp/03_crosswalk/kepmendagri2025_desa.parquet").drop_duplicates("kdagri25").set_index(
    "kdagri25")
w24 = cu[cu.wave == 2024].copy()
bykab = {k: g for k, g in w24.groupby(w24.code.str[:4])}
K = []
for r in w24.itertuples():
    k = rel.get(r.code)
    if k is None or k not in kep.index:
        continue
    rm = str(kep.at[k, "remark"])
    org = [norm_name(m) for m in ORIG.findall(rm)]
    pn = kep.at[k, "parent_name"]
    if isinstance(pn, str) and pn:
        org.insert(0, norm_name(pn))
    org = [o for o in org if o and o != r.nn]
    if not org:
        continue
    yrs = [int(y) for y in re.findall(r"(?:19|20)\d\d", rm)]
    g = bykab[r.code[:4]]
    g = g[g.code != r.code]
    sc = g.nn.map(lambda x: fuzz.ratio(org[0], x))
    top2 = sc.nlargest(2).tolist() + [0, 0]
    if sc.empty or top2[0] < ORIGIN_NAME or (sc == top2[0]).sum() != 1 or top2[1] > top2[0] - ORIGIN_MARGIN:
        K.append(dict(code=r.code, res="asal_tak_terurai"))
        continue
    x = g.loc[sc.idxmax()]
    K.append(dict(code=r.code, name=r.name, nn=r.nn, unit=r.unit_id, o_code=x.code, o_unit=x.unit_id,
                  yr_min=min(yrs) if yrs else np.nan, res=""))
K = pd.DataFrame(K)
K.loc[(K.res == "") & (K.unit == K.o_unit), "res"] = "sama_satuan"
cand = K[K.res == ""].copy()
cand["self05"] = [pd.notna(u) and any(fuzz.ratio(n, p[1]) >= 85 for p in PAR.get(u, [])) for n, u in
                  zip(cand.nn, cand.unit)]
cand.loc[cand.self05 | (cand.yr_min < 2005), "res"] = "ada_sejak_2005"
cand.loc[cand.o_unit.isna(), "res"] = "asal_tanpa_satuan"
c24 = cu[(cu.wave == 2024) & cu.unit_id.notna()]


def bps_parent24(u: str, excl: str):
    """2024 member of unit u that continues one of its PODES 2005 parents (best name), excluding the child."""
    m = c24[(c24.unit_id == u) & (c24.code != excl)]
    ps = PAR.get(u, [])
    if m.empty or not ps:
        return None
    s = m.nn.map(lambda x: max(fuzz.ratio(x, p[1]) for p in ps))
    return m.code[s.idxmax()] if s.max() >= 80 else None


K = K.set_index("code")
K.loc[cand.code.values, "res"] = cand.res.values
K = K.reset_index()
act = []
for r in cand[cand.res == ""].itertuples():
    d_o = km(r.code, r.o_code)
    near = (d_o <= NEAR_KM) if not np.isnan(d_o) else (r.code[:7] == r.o_code[:7])
    if pd.isna(r.unit):
        act.append((r.code, "lampir" if near else "jauh", r.unit, r.o_unit, d_o, np.nan))
        continue
    bp = bps_parent24(r.unit, r.code)
    d_b = km(r.code, bp) if bp else np.nan
    far_bps = (not np.isnan(d_b) and d_b > FAR_KM) or (bp is not None and bp[:4] != r.code[:4])
    act.append((r.code, ("pindah" if far_bps else "gabung") if near else "jauh", r.unit, r.o_unit, d_o, d_b))
A = pd.DataFrame(act, columns=["code", "aksi", "unit", "o_unit", "d_asal", "d_bps"])
K = K.merge(A[["code", "aksi", "d_asal", "d_bps"]], on="code", how="left")
K.loc[K.aksi.notna(), "res"] = K.aksi
log.info("Kemendagri origin check, 2024 villages with an origin in the remark: " + str(K.res.value_counts().to_dict()))

# apply: chains first (move / attach), then merges by union-find
moved = 0
for r in A[A.aksi.isin(["pindah", "lampir"])].itertuples():
    v = w24[w24.code == r.code].iloc[0]
    if r.aksi == "pindah":
        # v's chain: its own code, or v's name inside v's kabupaten (a namesake elsewhere in the unit stays; first
        # run moved a Sulawesi namesake of Mekar Kencana, Jambi, together with it)
        m = (cu.unit_id == r.unit) & ((cu.code == r.code) | ((cu.wave >= 2008) & (cu.code.str[:4] == r.code[:4])
                                                              & (cu.nn.map(lambda x: fuzz.ratio(x, v.nn)) >= 90)))
        m &= cu.wave >= 2008                       # a 2005 village is a parent: it stays where BPS put it
    else:
        m = cu.unit_id.isna() & (cu.code == r.code) & (cu.wave >= 2008)
    cu.loc[m, "unit_id"] = r.o_unit
    cu.loc[m, "isi2"] = f"kemendagri_{r.aksi}"
    moved += int(m.sum())
par_ = {}


def find(x):
    par_.setdefault(x, x)
    while par_[x] != x:
        par_[x] = par_[par_[x]]
        x = par_[x]
    return x


npar = {u: len(v) for u, v in PAR.items()}
blocked = []
for r in A[A.aksi == "gabung"].itertuples():
    a, b = find(r.unit), find(r.o_unit)
    if a == b:
        continue
    if npar.get(a, 0) + npar.get(b, 0) > MAX_MERGE_PARENTS:
        blocked.append(r.code)                    # kept apart; the child's rows are flagged below
        continue
    keep, gone = min(a, b), max(a, b)             # keep the smaller id (an original 01c id when one exists)
    par_[gone] = keep
    npar[keep] = npar.get(a, 0) + npar.get(b, 0)
K.loc[K.code.isin(blocked), "res"] = "gabung_ditahan"
log.info(f"merges held back (would exceed {MAX_MERGE_PARENTS} PODES 2005 parents): {len(blocked):,}")
mmap = {u: find(u) for u in list(par_)}
mg = cu.unit_id.isin(set(u for u, v in mmap.items() if u != v))
cu.loc[mg & (cu.isi2 == ""), "isi2"] = "kemendagri_gabung"
cu["unit_id"] = cu.unit_id.map(lambda u: mmap.get(u, u) if isinstance(u, str) else u)
log.info(f"rows moved/attached {moved:,}; units merged away {sum(u != v for u, v in mmap.items()):,}")

# ---------------- W: weak fallback links
spec = importlib.util.spec_from_file_location("sumber", PROJECT_ROOT / "1. dofiles/indonesia/01_crosswalk/01k_sumber.py")
src = importlib.util.module_from_spec(spec)
spec.loader.exec_module(src)
X, MEM = src.load_sources(P14, ARS, WAVES)
PAR = parents()
pset = {u: {p[0] for p in ps} for u, ps in PAR.items()}


def agree(w: int, code: str, u: str) -> int:
    """number of other crosswalks whose lineage of (w, code) holds a PODES 2005 parent of unit u."""
    n = 0
    for k in X:
        lin = X[k][w].get(code)
        if lin is not None and {c for (w2, c) in MEM[k][lin] if w2 == 2005} & pset.get(u, set()):
            n += 1
    return n


lk = cu[(cu.wave > 2005) & cu.has_data & cu.unit_id.isin(set(PAR.index))].copy()
lk["name_ok"] = [any(fuzz.ratio(n, p[1]) >= WEAK_NAME for p in PAR[u]) or any(c == p[0] for p in PAR[u])
                 for n, c, u in zip(lk.nn, lk.code, lk.unit_id)]
lk["code_eq"] = [any(c == p[0] for p in PAR[u]) for c, u in zip(lk.code, lk.unit_id)]
how = lk.how.fillna("")
check = ~lk.name_ok | how.str.match(FALLBACK) | lk.isi2.ne("") | cu.loc[lk.index, "isi"].ne("")
lk["n_agree"] = np.nan
lk.loc[check, "n_agree"] = [agree(w, c, u) for w, c, u in zip(lk.wave[check], lk.code[check], lk.unit_id[check])]
kep_named = set(K[K.res == "sama_satuan"].code)
weak = how.str.match(FALLBACK) & ~lk.name_ok & (lk.n_agree <= 1) & ~lk.code.isin(kep_named)
log.info(f"weak fallback links unlinked: {int(weak.sum()):,} (fallback rows {int(how.str.match(FALLBACK).sum()):,})")
cu.loc[weak[weak].index, ["unit_id", "isi2"]] = [None, "lepas_lemah"]
mutu = pd.Series("kuat", index=lk.index)
strong = lk.code_eq | (lk.nn.ne("") & np.array([any(fuzz.ratio(n, p[1]) >= 85 for p in PAR[u])
                                                  for n, u in zip(lk.nn, lk.unit_id)]))
strong |= lk.n_agree.fillna(6) >= 4
mutu[~strong] = "sedang"
mutu[~strong & (lk.n_agree <= 1)] = "lemah"
mutu[weak] = "lepas"
mutu[lk.code.isin(set(blocked)) & mutu.eq("kuat")] = "sedang"     # Kemendagri names an origin in another unit
cu["mutu"] = ""
cu.loc[mutu.index, "mutu"] = mutu
log.info("quality of linked data rows 2008-2024: " + str(mutu.value_counts().to_dict()))

# ---------------- composed unit map and output
um = pd.read_parquet(TMP / "unit_map_isi.parquet")
um["unit_id"] = um.unit_id.map(lambda u: mmap.get(u, u))
um.to_parquet(TMP / "unit_map_isi2.parquet", index=False)
out = cu.drop(columns=["has_data", "nn"])
out["how"] = np.where(out.isi2.str.startswith("kemendagri_pindah") | out.isi2.str.startswith("kemendagri_lampir"),
                      out.isi2, np.where(out.isi2 == "lepas_lemah", "lepas_lemah", out.how))
assert not out.duplicated(["wave", "code"]).any()
out.to_parquet(TMP / "crosswalk_unit_isi2.parquet", index=False)
K.to_parquet(TMP / "kemendagri_asal_2024.parquet", index=False)

cov = []
for lab, d in (("sesudah 01h", pd.read_parquet(TMP / "crosswalk_unit_isi.parquet")), ("sesudah 01h2", out)):
    p5 = set(d[(d.wave == 2005) & d.code.isin(DATA[2005]) & d.unit_id.notna()].unit_id)
    for w in WAVES[1:]:
        q = d[(d.wave == w) & d.code.isin(DATA[w])]
        cov.append(dict(versi=lab, wave=w, punya_induk05=q.unit_id.isin(p5).mean(), satuan=d.unit_id.nunique()))
C = pd.DataFrame(cov)
log.info("\n" + C.pivot_table(index="wave", columns="versi", values="punya_induk05").round(4).to_string())
vc = K.res.value_counts()
L = [f"# QA 01h2: asal Kepmendagri dan tautan lemah ({date.today()})", "",
     f"Desa 2024 dengan catatan asal di Kepmendagri 2025: {len(K):,}. Hasil: "
     + ", ".join(f"{k} {v:,}" for k, v in vc.items()) + ".", "",
     f"Aturan: asal diurai bila nama unik di kabupaten (ratio ≥ {ORIGIN_NAME}, selisih ≥ {ORIGIN_MARGIN} dari calon kedua); hanya desa yang belum ada pada 2005. "
     f"pindah = induk BPS > {FAR_KM:.0f} km atau beda kabupaten dan asal ≤ {NEAR_KM:.0f} km; gabung = asal ≤ "
     f"{NEAR_KM:.0f} km (atau sekecamatan tanpa titik); lampir = desa tanpa satuan ke satuan asal.", "",
     f"Baris dipindah/dilampirkan: {moved:,}; satuan digabung: {sum(u != v for u, v in mmap.items()):,}; tautan cadangan "
     f"lemah dilepas: {int(weak.sum()):,}.", "",
     "Mutu tautan baris berdata 2008–2024: " + ", ".join(f"{k} {v:,}" for k, v in mutu.value_counts().items()) + ".", "",
     "| Gelombang | Punya induk 2005, sesudah 01h | sesudah 01h2 |", "|---|---|---|"]
pv = C.pivot_table(index="wave", columns="versi", values="punya_induk05")
L += [f"| {w} | {r['sesudah 01h']:.2%} | {r['sesudah 01h2']:.2%} |" for w, r in pv.iterrows()]
L += ["", f"Satuan: sesudah 01h {C[C.versi == 'sesudah 01h'].satuan.iat[0]:,}; sesudah 01h2 "
      f"{C[C.versi == 'sesudah 01h2'].satuan.iat[0]:,}."]
QA.write_text("\n".join(L) + "\n")
log.info(f"QA: {QA}")
