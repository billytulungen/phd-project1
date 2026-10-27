"""09_raw_mech_extra_a3.py (2026-10-04)
Additional PODES mechanism candidates from the item-by-item questionnaire scan of 4 Oct 2026, built from a
specification table rather than hand-written per variable, and tested in one battery by 60_poly_a3_mech_extra.do.

Specification: 00. input/mechspec_extra_a3.csv, one row per (variable, wave) with columns
  name, channel, wave, raw_vars (';'-separated lowercase column names), rule, na_codes, agg, conditional, wording_short.
  rule: eq:K | isin:K1,K2 | notin:K1,K2 | count | sum | pos (sum > 0) | ratio:num/den | hm (60 * hours + minutes) | count:K (raw x K)
  na_codes: raw codes set to missing before the rule (e.g. 99;999); agg: max | sum | mean over member villages.
A unit-wave is missing if any member village is missing. West Sumatra nagari 2011 are not in podes11.dta and are
left missing in 2011 for these candidates (the core mechanisms in 03_raw_mech_cov.py do include them).

Input : 00. input/mechspec_extra_a3.csv; raw PODES on drive BILLY; 4. cleandata/crosswalk_trace2005_a3.csv,
        panel_poly2005_a3.dta
Output: 4. cleandata/mech_extra_poly2005_a3.dta (id_parent_2005, wave_num, one column per candidate),
        4. cleandata/mech_extra_vars_a3.csv (name, channel, waves, wording)
"""
import os as _os, sys as _sys
if _os.environ.get('PYTHONHASHSEED') != '0':  # deterministic set/dict order
    _os.environ['PYTHONHASHSEED'] = '0'; _os.execv(_sys.executable, [_sys.executable] + _sys.argv)
import glob
import time
import numpy as np
import pandas as pd

R0 = "/Users/billytulungen/PhD Project/2. paper 1"
CD = f"{R0}/4. cleandata"
B = "/Users/billytulungen/PhD Project/2. paper 1/00. input/PODES"
FILES = {2005: [f"{B}/PODES 2005/podes05.dta"], 2008: [f"{B}/PODES 2008/podes08.dta"], 2011: [f"{B}/PODES 2011/podes11.dta"],
         2014: [f"{B}/PODES 2014/podes14.dta"], 2018: [f"{B}/PODES 2018/podes18.dta"],
         2021: sorted(glob.glob(f"{B}/PODES 2021/podes21_desa_*.dta")),
         2024: sorted(glob.glob(f"{B}/PODES 2024/podes2024_desa_*.dta"))}
KEYS = {2005: "id", 2008: "prop+kab+kec+desa", 2011: "iddesa"}
WAVES = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']


def num(s):
    return pd.to_numeric(s, errors="coerce")


def retry(f, *a, **k):
    """The external drive occasionally throws a transient I/O error."""
    for i in range(5):
        try:
            return f(*a, **k)
        except OSError:
            time.sleep(5 * (i + 1))
    return f(*a, **k)


def cols_of(p):
    def _c():
        with pd.io.stata.StataReader(p) as r:
            return {c.lower(): c for c in r.variable_labels().keys()}
    return retry(_c)


def key(df, spec):
    if "+" in spec:
        k = ""
        for p, z in zip(spec.split("+"), [2, 2, 3, 3]):
            k = k + df[p].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(z)
        return k
    return df[spec].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(10)


def apply_rule(m, raw, rule, na):
    X = m[raw].apply(num)
    if na:
        X = X.mask(X.isin(na))
    kind, _, arg = rule.partition(":")
    if kind == "eq":
        x = X.iloc[:, 0]; return np.where(x.isna(), np.nan, (x == float(arg)).astype(float))
    if kind in ("isin", "notin"):
        x = X.iloc[:, 0]; v = [float(a) for a in arg.split(",")]
        hit = x.isin(v) if kind == "isin" else ~x.isin(v)
        return np.where(x.isna(), np.nan, hit.astype(float))
    if kind == "count":                    # raw value; count:K multiplies by K (e.g. hours -> minutes)
        return (X.iloc[:, 0] * (float(arg) if arg else 1.0)).values
    if kind == "sum":
        return X.sum(axis=1, min_count=X.shape[1]).values
    if kind == "pos":
        return np.where(X.isna().all(axis=1), np.nan, (X.fillna(0).sum(axis=1) > 0).astype(float))
    if kind == "hm":                       # travel time stored as hours and minutes fields: 60 * h + m
        return (60 * X.iloc[:, 0] + X.iloc[:, 1]).values
    if kind == "ratio":
        a, b = arg.split("/")
        n_, d_ = num(m[a]), num(m[b])
        return np.where(d_ > 0, n_ / d_, np.nan)
    raise ValueError(f"unknown rule {rule}")


S = pd.read_csv(f"{R0}/00. input/mechspec_extra_a3.csv", dtype=str).fillna("")
S["wave"] = S.wave.astype(int)
print(f"spec: {S.name.nunique()} candidates, {len(S)} variable-wave rows")
out = []
for y in sorted(S.wave.unique()):
    sw = S[S.wave == y]
    need = sorted({c for rv in sw.raw_vars for c in rv.split(";") if c} |
                  {c for r in sw.rule if r.startswith("ratio:") for c in r.split(":")[1].split("/")})
    kspec = KEYS.get(y, "r101+r102+r103+r104"); kc = kspec.split("+")
    dfs = []
    for f in FILES[y]:
        h = cols_of(f); tv = [h[c] for c in need if c in h]; tk = [h[c] for c in kc if c in h]
        if not tv or len(tk) < len(kc):
            continue
        d = retry(pd.read_stata, f, columns=tk + tv, convert_categoricals=False); d.columns = [c.lower() for c in d.columns]
        d["id"] = key(d, kspec); dfs.append(d.drop(columns=[c for c in kc if c != "id"]))
    m = dfs[0]
    for d in dfs[1:]:
        m = m.merge(d, on="id", how="outer", suffixes=("", "_dup")); m = m[[c for c in m.columns if not c.endswith("_dup")]]
    m = m.drop_duplicates("id")
    r = pd.DataFrame({"wave": str(y), "id": m.id.values})
    for row in sw.itertuples():
        raw = [c for c in row.raw_vars.split(";") if c]
        miss = [c for c in raw if c not in m]
        if miss:
            print(f"  WARNING {y} {row.name}: missing columns {miss} -> skipped"); continue
        na = [float(v) for v in row.na_codes.split(";") if v.strip()]
        r[row.name] = apply_rule(m, raw, row.rule, na)
    out.append(r)
    print(y, len(r), {c: round(float(np.nanmean(r[c])), 3) for c in r.columns if c not in ("wave", "id")}, flush=True)

R = pd.concat(out, ignore_index=True)
V = [c for c in R.columns if c not in ("wave", "id")]
C = pd.read_csv(f"{CD}/crosswalk_trace2005_a3.csv", dtype=str); C["k"] = C.id_raw.str.zfill(10)
P = pd.read_stata(f"{CD}/panel_poly2005_a3.dta", columns=["id_parent_2005", "wave_num"])
C = C[C.unit_id2005.isin(set(P.id_parent_2005))]
m = C.merge(R.rename(columns={"id": "k"}), on=["wave", "k"], how="left")
g = m.groupby(["unit_id2005", "wave"])
agg = S.drop_duplicates("name").set_index("name")["agg"].to_dict()
parts = []
for v in V:
    a = agg.get(v, "max")
    s = g[v].sum(min_count=1) if a == "sum" else (g[v].mean() if a == "mean" else g[v].max())
    parts.append(s.rename(v))
A = pd.concat(parts, axis=1)
missm = m[V].isna().groupby([m.unit_id2005, m.wave]).any()
A = A.mask(missm[A.columns]).reset_index()
A["wave_num"] = A.wave.map({w: i + 2 for i, w in enumerate(WAVES)})
A = A.rename(columns={"unit_id2005": "id_parent_2005"}).drop(columns="wave")
A = P.merge(A, on=["id_parent_2005", "wave_num"], how="left")
assert len(A) == len(P)
print("unit means per wave:"); print(A.groupby("wave_num")[V].mean().round(3).T.to_string())
A.to_stata(f"{CD}/mech_extra_poly2005_a3.dta", write_index=False, version=118)
info = S.groupby("name").agg(channel=("channel", "first"), waves=("wave", lambda w: ";".join(map(str, sorted(w)))),
                             wording=("wording_short", "first")).reset_index()
info = info[info.name.isin(V)]
info.to_csv(f"{CD}/mech_extra_vars_a3.csv", index=False)
print(f"saved mech_extra_poly2005_a3.dta ({len(V)} candidates) and mech_extra_vars_a3.csv")
