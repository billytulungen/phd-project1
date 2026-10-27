"""17_fight_cause_a3.py (2026-10-05)
Reported cause of mass fights between villages (row b2) and between resident groups (row b1), PODES 2008-2024, on
the a3 polygon panel. Used in 68_poly_a3_fight_cause.do to ask which kinds of inter-village fight disappear after
strong shaking.

Cause codes, read from the questionnaires (Kuesioner PODES desa 2008 p. R1201 col. 6; 2011 R1301 col. 5; 2014/2018
col. 5 bitmask, more than one cause allowed; 2021/2024 col. 5 letters A-G, more than one allowed; the 2021 data file
  stores the letters as the 2014 bitmask, verified from its values 1, 2, 4, ..., 80):
  harmonised       2008 (one main cause)    2011 (one main cause)     2014-2021 (sum)   2024
  property         1 Harta                  4 Harta                   1                 A
  power            2 Kekuasaan              5 Kekuasaan               2                 B
  romance          3 Perempuan              2 Asmara                  4                 C
  ideology         4 Ideologi/kepercayaan   6 Ideologi/kepercayaan    8                 D
  crowd            5 Olahraga, 6 Keramaian  1 Keramaian, 3 Olahraga   16                E
  policy           (not asked)              8 Ketidakpuasan kebijakan 32                F
  other            7 Lainnya                7 Dendam lama, 9 Lainnya  64                G
Raw columns: 2008 r1201ba3/r1201bb3; 2011 r1301b12/r1301b22; 2014 r1301b12/r1301b22; 2018-2024 r1301b1k5/r1301b2k5;
West Sumatra jorong 2011 R1101BAK5/R1101BBK5 (aggregated to nagari by max).
Indicator {row}_{cause} = 1 if the village reports a fight of that row (the sub-type indicator of 01_raw_outcomes.py)
and lists the cause; 0 if no fight of that row; missing where the fight indicator is missing. Fights with a blank
cause are counted in {row}_nocause. 2008 and 2011 record only the main cause, so levels are not comparable with
2014+; the estimation relies on island x wave fixed effects to absorb the format change.
Mediator of the most frequent fight type (2008 R1202b; 2011-2024 R1302b; more than one allowed):
  harmonised   2008 bits             2011-2021 bits        2024 letters
  security     8 aparat keamanan     1                     A
  govt         4 aparat pemerintah   2                     B
  leaders      1 tokoh masyarakat,   4 tokoh masyarakat,   C, D
               2 tokoh agama         8 tokoh agama
  none         00 tidak ada          0 (2011) / 32         F
med_{x} = 1 if the village reports any mass fight (gate) and lists mediator x; 0 if no fight. resolved = fight and
R1202a/R1302a = 1 (2008, 2011: yes; 2014+: yes, all). The West Sumatra nagari/jorong files carry no mediator item,
so nagari units are missing in 2011 for med_* and resolved.
Unit-wave value = max over member villages; missing if any member is missing (as in 02_build_panel.py).

Input : 00. input/PODES (local copy), 3. temp/trace2005/raw_outcomes.parquet, 4. cleandata/crosswalk_trace2005_a3.csv,
        4. cleandata/panel_poly2005_a3.dta
Output: 4. cleandata/fight_cause_poly2005_a3.dta (id_parent_2005, wave_num, desa_*, warga_*, med_*, resolved)
"""
import glob
import logging
import time
from pathlib import Path

import dbfread
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
B = ROOT / "00. input" / "PODES"
CAUSES = ["property", "power", "romance", "ideology", "crowd", "policy", "other"]
ROWS = {"warga": 0, "desa": 1}
SINGLE = {2008: {1: "property", 2: "power", 3: "romance", 4: "ideology", 5: "crowd", 6: "crowd", 7: "other"},
          2011: {4: "property", 5: "power", 2: "romance", 6: "ideology", 1: "crowd", 3: "crowd", 8: "policy",
                 7: "other", 9: "other"}}
BITS = dict(zip(CAUSES, [1, 2, 4, 8, 16, 32, 64]))
LETTERS = dict(zip(CAUSES, "ABCDEFG"))
W = {2008: ([B / "PODES 2008" / "podes08.dta"], "prop+kab+kec+desa", ("r1201ba3", "r1201bb3")),
     2011: ([B / "PODES 2011" / "podes11.dta"], "iddesa", ("r1301b12", "r1301b22")),
     2014: ([B / "PODES 2014" / "podes14.dta"], "r101+r102+r103+r104", ("r1301b12", "r1301b22")),
     2018: ([B / "PODES 2018" / "podes18.dta"], "r101+r102+r103+r104", ("r1301b1k5", "r1301b2k5")),
     2021: (sorted((B / "PODES 2021").glob("podes21_desa_*.dta")), "r101+r102+r103+r104", ("r1301b1k5", "r1301b2k5")),
     2024: (sorted((B / "PODES 2024").glob("podes2024_desa_*.dta")), "r101+r102+r103+r104", ("r1301b1k5", "r1301b2k5"))}
WAVENUM = {2005: 2, 2008: 3, 2011: 4, 2014: 5, 2018: 6, 2021: 7, 2024: 8}


def retry(f, *a, **k):
    """The external drive occasionally throws a transient I/O error."""
    for i in range(6):
        try:
            return f(*a, **k)
        except OSError:
            if i == 5:
                raise
            time.sleep(10 * (i + 1))


def key(df: pd.DataFrame, spec: str) -> pd.Series:
    """10-digit village code, built as in 01_raw_outcomes.py."""
    clean = lambda s: s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
    if "+" in spec:
        return pd.concat([clean(df[p]).str.zfill(z) for p, z in zip(spec.split("+"), [2, 2, 3, 3])], axis=1).sum(axis=1)
    return clean(df[spec]).str.zfill(10)


def decode(raw: pd.Series, year: int) -> pd.DataFrame:
    """One 0/1 column per harmonised cause; all-NaN where the cause field is blank."""
    s = raw.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).replace({"": np.nan, "nan": np.nan})
    out = pd.DataFrame(index=raw.index, columns=CAUSES, dtype=float)
    if year in SINGLE:
        v = pd.to_numeric(s, errors="coerce")
        for c in CAUSES:
            codes = [k for k, x in SINGLE[year].items() if x == c]
            out[c] = np.where(v.isna(), np.nan, v.isin(codes).astype(float))
    elif year in (2014, 2018, 2021):   # 2021 form prints letters, but the data file stores the 2014 bitmask
        v = pd.to_numeric(s, errors="coerce")
        for c, bit in BITS.items():
            out[c] = np.where(v.isna(), np.nan, ((v.fillna(0).astype(int) & bit) > 0).astype(float))
    else:
        for c, let in LETTERS.items():
            out[c] = np.where(s.isna(), np.nan, s.fillna("").str.upper().str.contains(let).astype(float))
    return out


O = pd.read_parquet(ROOT / "3. temp" / "trace2005" / "raw_outcomes.parquet")
parts = []
for y, (files, kspec, cols) in W.items():
    kc = kspec.split("+")
    dfs = []
    for f in files:
        with retry(pd.io.stata.StataReader, f) as r:
            h = {c.lower(): c for c in r.variable_labels()}
        if not all(c in h for c in cols) or not all(c in h for c in kc):
            continue
        d = retry(pd.read_stata, f, columns=[h[c] for c in kc + list(cols)], convert_categoricals=False)
        d.columns = [c.lower() for c in d.columns]
        d["id"] = key(d, kspec)
        dfs.append(d[["id"] + list(cols)])
    assert dfs, (y, "no file holds the cause columns")
    m = pd.concat(dfs, ignore_index=True).drop_duplicates("id")
    r = pd.DataFrame({"wave": str(y), "id": m.id})
    o = O[O.wave == str(y)].set_index("id")
    for row, j in ROWS.items():
        fight = r.id.map(o[row])
        dc = decode(m[cols[j]].reset_index(drop=True), y)
        dc.index = r.index
        blank = dc.isna().all(axis=1)
        for c in CAUSES:
            r[f"{row}_{c}"] = np.where(fight.isna(), np.nan, ((fight == 1) & (dc[c] == 1)).astype(float))
        r[f"{row}_nocause"] = np.where(fight.isna(), np.nan, ((fight == 1) & blank).astype(float))
        nf = int((fight == 1).sum())
        log.info(f"{y} {row}: fights {nf:,}; blank cause {int(((fight == 1) & blank).sum()):,}; shares "
                 + ", ".join(f"{c} {r.loc[fight == 1, f'{row}_{c}'].mean():.2f}" for c in CAUSES))
    parts.append(r)

# mediator of the most frequent fight type
MED = {"security": ({2008: 8}, 1, "A"), "govt": ({2008: 4}, 2, "B"), "leaders": ({2008: 3}, 12, "CD")}
for k, (y, (files, kspec, _)) in enumerate(W.items()):
    p = "r1202" if y == 2008 else "r1302"
    kc = kspec.split("+")
    dfs = []
    for f in files:
        with retry(pd.io.stata.StataReader, f) as r:
            h = {c.lower(): c for c in r.variable_labels()}
        if p + "b" not in h or not all(c in h for c in kc):
            continue
        d = retry(pd.read_stata, f, columns=[h[c] for c in kc + [p + "a", p + "b"]], convert_categoricals=False)
        d.columns = [c.lower() for c in d.columns]
        d["id"] = key(d, kspec)
        dfs.append(d[["id", p + "a", p + "b"]].rename(columns={p + "a": "ra", p + "b": "rb"}))
    assert dfs, (y, "no file holds the mediator item")
    md = pd.concat(dfs, ignore_index=True).drop_duplicates("id").set_index("id")
    r = parts[k]
    assert r.wave.iloc[0] == str(y)
    gate = r.id.map(O[O.wave == str(y)].set_index("id")["gate"])
    rb = r.id.map(md.rb).astype(str).str.strip().str.replace(r"\.0$", "", regex=True).replace({"nan": ""})
    ra = pd.to_numeric(r.id.map(md.ra), errors="coerce")
    for x, (b08, bit, let) in MED.items():
        if y == 2024:
            has = rb.str.upper().apply(lambda v: any(c in v for c in let))
        else:
            v = pd.to_numeric(rb, errors="coerce").fillna(0).astype(int)
            has = (v & (b08[2008] if y == 2008 else bit)) > 0
        r["med_" + x] = np.where(gate.isna(), np.nan, ((gate == 1) & has).astype(float))
    if y == 2024:
        none = rb.str.upper().str.contains("F")
    else:
        v = pd.to_numeric(rb, errors="coerce")
        none = v.eq(0) if y in (2008, 2011) else v.eq(32)
    r["med_none"] = np.where(gate.isna(), np.nan, ((gate == 1) & none).astype(float))
    r["resolved"] = np.where(gate.isna(), np.nan, ((gate == 1) & ra.eq(1)).astype(float))
    f1 = gate == 1
    log.info(f"{y} mediator among fights ({int(f1.sum()):,}): " + ", ".join(
        f"{x} {r.loc[f1, 'med_' + x].mean():.2f}" for x in list(MED) + ["none"]) + f", resolved {r.loc[f1, 'resolved'].mean():.2f}")

# West Sumatra nagari 2011: jorong file, aggregated to nagari by max (as in 01_raw_outcomes.py)
jo = pd.DataFrame(iter(dbfread.DBF(B / "PODES 2011" / "PODES 2011 Jorong" / "DATA" / "podes_jorong_2011_d2.dbf",
                                   char_decode_errors="ignore")))
jo["id"] = (jo.KODE_PROV.astype(str).str.zfill(2) + jo.KODE_KAB.astype(str).str.zfill(2)
            + jo.KODE_KEC.astype(str).str.zfill(3) + jo.KODE_DESA.astype(str).str.zfill(3))
jg = pd.to_numeric(jo.R1101A, errors="coerce")
jr = pd.DataFrame({"id": jo.id})
for row, (cnt, cause) in {"warga": ("R1101BAK2", "R1101BAK5"), "desa": ("R1101BBK2", "R1101BBK5")}.items():
    fight = pd.Series(np.where(jg.isna(), np.nan, ((jg == 1) & (pd.to_numeric(jo[cnt], errors="coerce").fillna(0) > 0))
                               .astype(float)), index=jo.index)
    dc = decode(jo[cause], 2011)
    blank = dc.isna().all(axis=1)
    for c in CAUSES:
        jr[f"{row}_{c}"] = np.where(fight.isna(), np.nan, ((fight == 1) & (dc[c] == 1)).astype(float))
    jr[f"{row}_nocause"] = np.where(fight.isna(), np.nan, ((fight == 1) & blank).astype(float))
nag = jr.groupby("id").max().reset_index().assign(wave="2011")
parts[[p.wave.iloc[0] for p in parts].index("2011")] = pd.concat(
    [parts[[p.wave.iloc[0] for p in parts].index("2011")].loc[lambda x: ~x.id.isin(nag.id)], nag], ignore_index=True)
log.info(f"nagari 2011 from jorong file: {len(nag):,}")
R = pd.concat(parts, ignore_index=True)

C = pd.read_csv(ROOT / "4. cleandata" / "crosswalk_trace2005_a3.csv", dtype=str)
C["k"] = C.id_raw.str.zfill(10)
C = C[C.wave != "2005"]
m = C.merge(R.rename(columns={"id": "k"}), on=["wave", "k"], how="left")
V = [c for c in R.columns if c.startswith(("warga_", "desa_", "med_")) or c == "resolved"]
g = m.groupby(["unit_id2005", "wave"])
P = g[V].max().mask(m[V].isna().groupby([m.unit_id2005, m.wave]).any()).reset_index()
panel = set(pd.read_stata(ROOT / "4. cleandata" / "panel_poly2005_a3.dta", columns=["id_parent_2005"]).id_parent_2005)
P = P[P.unit_id2005.isin(panel)].rename(columns={"unit_id2005": "id_parent_2005"})
P["wave_num"] = P.wave.astype(int).map(WAVENUM).astype(int)
P = P.drop(columns="wave").sort_values(["id_parent_2005", "wave_num"])
assert not P.duplicated(["id_parent_2005", "wave_num"]).any()
assert P.id_parent_2005.nunique() == len(panel), (P.id_parent_2005.nunique(), len(panel))
for v in ["desa_" + c for c in CAUSES + ["nocause"]] + ["med_security", "med_govt", "med_leaders", "med_none", "resolved"]:
    log.info(f"{v}: mean by wave " + str(P.groupby("wave_num")[v].mean().round(4).to_dict())
             + f" | missing {int(P[v].isna().sum())}")
op = ROOT / "4. cleandata" / "fight_cause_poly2005_a3.dta"
P.to_stata(op, write_index=False, version=118)
log.info(f"saved {op}: {len(P):,} unit-waves, {P.id_parent_2005.nunique():,} units")
