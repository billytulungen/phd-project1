# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/02_podes/02a_bersih_podes.py, diubah: path saja
"""
02a_bersih_podes.py
-------------------
Stage 2a: harmonise the PODES village items Paper 1 needs, wave by wave, from the raw data files.

Every item was checked against the wave's questionnaire (3. temp/kuesioner/q<wave>.txt, pdftotext of the BPS form) and
against the value distribution of the raw column (truncated 8-character names in 2008/2011/2014 were identified from
their ranges: count, death yes/no, injury yes/no, cause). The ITEMS table below is the single source of the mapping and
is printed into the QA report.

Concepts (village, reference period = the wave's "setahun terakhir" for conflict, "3 tahun terakhir" for disasters):
  conf_any            mass fight (perkelahian massal) in the past year; 2003 asks "konflik", 2000 "perkelahian masal"
  conf_n_<type>       number of mass fights by type (2008+): grp antar kelompok warga, vil antar desa, sec vs aparat
                      keamanan, gov vs aparat pemerintah, stu pelajar/mahasiswa, eth antar suku, oth lainnya
  conf_n_total        sum over types (2008+); one-digit boxes, so each type is right-censored at 9 (2014+) / 8 (2008, 2011)
  conf_main_type      most frequent type (2003, 2005 only): 1 grp, 2 vs aparat (keamanan), 3 pelajar, 4 suku, 5 lainnya
  conf_death_any      any fatality from mass fights (2003/2005/2008 from counts; 2011+ yes/no per type)
  conf_injury_any     any injury from mass fights
  conf_resolved       most frequent fight resolved: 1 fully, 2 partly, 3 no (2005/2008/2011 have only yes/no -> 1/3)
  conf_cause_<c>      any fight with cause c (2008+): prop harta, power kekuasaan, love asmara/perempuan, ideo
                      ideologi/kepercayaan, crowd keramaian/olahraga, policy ketidakpuasan kebijakan (2011+), oth lainnya
                      (2011 "dendam lama" -> oth)
  eq_rep_any          village reports an earthquake causing loss in the past 3 years (2003: 3 years, no loss clause)
  eq_rep_n            number of reported earthquake events (2003, 2008, 2011, 2014+ summed over the year columns)
  eq_rep_deaths       reported earthquake deaths (2008+)
  eq_rep_n_y<yyyy>    events by calendar year where the form splits by year (2014+); 2008 gives the peak year only
  gr_*                gotong royong, NOT comparable across waves (different wording); kept per wave for within-wave use
  pop_m, pop_f, fam   population and families (2003-2011; item 401 is not in the public files from 2014 on)

2011 West Sumatra nagari (648, kabupaten 1302-1312) are not in podes11.dta; they come from the separate nagari and
jorong forms (build_nagari11, podes2011_nagari.py), with type counts missing (see build_nagari11).

Special codes: values outside the questionnaire codes (e.g. 2003 v1703 = 4, 2011 r60104k2 = 9) become missing. Inside a
"yes" gate, a missing type count means 0 (2008 stores only positive counts); with gate "no", counts and flags are 0.

Input:  2. paper 1/00. input/PODES/PODES <wave>/... (read in place, never copied), 4. cleandata/podes_keys.parquet
Output: 4. cleandata/podes_desa_gelombang.parquet, quality_reports/qa/02a_bersih_podes_qa.md, 2. log/02a_bersih_podes.log
"""

import glob
import logging
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
P = Path("/Users/billytulungen/PhD Project/2. paper 1/00. input/PODES")
OUT = PROJECT_ROOT / "4. cleandata" / "podes_desa_gelombang.parquet"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "02a_bersih_podes_qa.md"
LOG = PROJECT_ROOT / "2. log" / "02a_bersih_podes.log"
log = logging.getLogger(__name__)

TYPES = ["grp", "vil", "sec", "gov", "stu", "eth", "oth"]          # questionnaire rows 1..7 (2008: a..g)
CAUSES = ["prop", "power", "love", "ideo", "crowd", "policy", "oth"]
CAUSE_2008 = {1: "prop", 2: "power", 3: "love", 4: "ideo", 5: "crowd", 6: "crowd", 7: "oth"}
CAUSE_2011 = {1: "crowd", 2: "love", 3: "crowd", 4: "prop", 5: "power", 6: "ideo", 7: "oth", 8: "policy", 9: "oth"}
CAUSE_BITS = {1: "prop", 2: "power", 4: "love", 8: "ideo", 16: "crowd", 32: "policy", 64: "oth"}   # 2014+
LETTER_BIT = {"A": 1, "B": 2, "C": 4, "D": 8, "E": 16, "F": 32, "G": 64}                          # 2021, 2024 forms

# 2005: podes05_gab.dta since 6 Nov 2026 (podes05.dta + 1,320 SILASTIK villages, order 52400; PAP_v4_deviations
# entry 2026-11-06). Registered run (28 Oct) read podes05.dta; archived outputs in 4. cleandata/arsip_terdaftar_v4_2026-10-28.
FILES = {2000: ["PODES 2000/podes99.dta"], 2003: ["PODES 2003/podes03.dta"], 2005: ["PODES 2005/podes05_gab.dta"],
         2008: ["PODES 2008/podes08.dta"], 2011: ["PODES 2011/podes11.dta"], 2014: ["PODES 2014/podes14.dta"],
         2018: ["PODES 2018/podes18.dta"], 2021: ["PODES 2021/podes21_desa_*.dta"],
         2024: ["PODES 2024/podes2024_desa_*.dta"]}

# Item map: concept -> (wave -> raw columns / rule). Documented here, printed in QA. Questionnaire item numbers in "q".
ITEMS = {
    "conf_any": {2000: "b12r1f2 (1 ya, 2 tidak)", 2003: "v1703 (1/2; konflik)", 2005: "r1202a", 2008: "r1201a",
                 2011: "r1301a", 2014: "r1301a", 2018: "r1301a", 2021: "r1301a", 2024: "r1301a"},
    "conf_n_<type>": {2008: "r1201b{a..g}_", 2011: "r1301b{1..7}k", 2014: "r1301b{1..7}_",
                      2018: "r1301b{1..7}k2", 2021: "r1301b{1..7}k2", 2024: "r1301b{1..7}k2"},
    "conf_main_type": {2003: "v1704a (q1704a)", 2005: "r1203a (q1203a)"},
    "conf_death_any": {2003: "v1704c1 > 0", 2005: "r1202b1 > 0", 2008: "any r1201b?0 > 0", 2011: "any r1301b?0 = 1",
                       2014: "any r1301b?0 = 1", 2018: "any r1301b?k3 = 1", 2021: "any k3 = 1", 2024: "any k3 = 1"},
    "conf_injury_any": {2003: "v1704c2 > 0", 2005: "r1202b2 > 0", 2008: "any r1201b?1 > 0", 2011: "any r1301b?1 = 1",
                        2014: "any r1301b?1 = 1", 2018: "any r1301b?k4 = 1", 2021: "any k4 = 1", 2024: "any k4 = 1"},
    "conf_resolved": {2003: "v1704d (1/2)", 2005: "r1203c (1/2)", 2008: "r1202a (1/2)", 2011: "r1302a (1/2)",
                      2014: "r1302a (1/2/3)", 2018: "r1302a", 2021: "r1302a", 2024: "r1302a"},
    "conf_cause_<c>": {2008: "r1201b?3 (single code 1-7)", 2011: "r1301b?2 (single code 1-9)",
                       2014: "r1301b?2 (bitmask)", 2018: "r1301b?k5 (bitmask)", 2021: "k5 (bitmask/letters)",
                       2024: "k5 (bitmask/letters)"},
    "eq_rep_any": {2003: "v514a2 (q514a, 1/2)", 2005: "r513d (7 ada, 8 tidak)", 2008: "r513d_2", 2011: "r60104k2",
                   2014: "r601d_k2", 2018: "r601dk2", 2021: "r601dk2", 2024: "r601dk2"},
    "eq_rep_n": {2003: "v514a3", 2008: "r513d_3", 2011: "r60104k3", 2014: "k3+k5+k7 (2011, 2012, 2013)",
                 2018: "k3+k5+k7 (2015-2017)", 2021: "k3+k5 (2020, Jan-May 2021)", 2024: "k3+k6 (2023, Jan-Apr 2024)"},
    "eq_rep_deaths": {2008: "r513d_5", 2011: "r60104k4", 2014: "k4+k6+k8", 2018: "k4+k6+k8", 2021: "k4+k6",
                      2024: "k4+k7"},
    "eq_rep_peak_year": {2008: "r513d_4 (5..8 = 2005..2008)"},
    "gr_* (per wave)": {2005: "r707 tradisi gotong royong kuat (1/2)", 2011: "r808 kerja bakti sejak Jan 2011 (1/2)",
                        2014: "r807a kebiasaan (1/2), r807b kegiatan sejak Jan 2014 (3/4)",
                        2018: "r809a umum, r809b musibah (1 sebagian besar, 2 sebagian kecil, 3 tidak)",
                        2021: "r808a, r808b (idem)", 2024: "r808a, r808b (idem)"},
    "2011 nagari (Sumbar)": {2011: "nagari form r1101a gate, r1101b resolved, r705 kerja bakti; jorong form r1101b<t>k3-5 "
                                   "(any jorong), r50104k2 any, k3 max, k4 sum, r301a-c sum; type counts missing"},
    "pop_m, pop_f, fam": {2003: "v402a, v402b, v402c", 2005: "r401a, r401b, r401c", 2008: "r401a, r401b, r401c",
                          2011: "r401a, r401b, r401c"},
}


def z(s: pd.Series, n: int) -> pd.Series:
    """Zero-padded string code."""
    return s.astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(n)


def load(w: int, want: list[str]) -> pd.DataFrame:
    """Read the wanted columns (those that exist) from all data files of a wave, merged on the village code."""
    parts = []
    for pat in FILES[w]:
        for f in sorted(glob.glob(str(P / pat))):
            with pd.io.stata.StataReader(f) as r:
                have = list(r.variable_labels())
            low = {c.lower(): c for c in have}
            keys = (["prop", "kab", "kec", "desa"] if w in (2000, 2003, 2008) else ["id"] if w == 2005
                    else ["iddesa"] if w == 2011 else ["r101", "r102", "r103", "r104"])
            cols = [low[c] for c in dict.fromkeys(keys + [c.lower() for c in want]) if c in low]
            d = pd.read_stata(f, columns=cols, convert_categoricals=False)
            d.columns = [c.lower() for c in d.columns]
            if w in (2000, 2003, 2008):
                d["code"] = z(d.prop, 2) + z(d.kab, 2) + z(d.kec, 3) + z(d.desa, 3)
            elif w == 2005:
                d["code"] = z(d["id"], 10)
            elif w == 2011:
                d["code"] = z(d.iddesa, 10)
            else:
                d["code"] = z(d.r101, 2) + z(d.r102, 2) + z(d.r103, 3) + z(d.r104, 3)
            parts.append(d.drop(columns=[k for k in keys if k in d.columns]).set_index("code"))
    out = parts[0]
    for q in parts[1:]:
        out = out.join(q[[c for c in q.columns if c not in out.columns]], how="outer")
    missing = sorted({c.lower() for c in want} - set(out.columns))
    if missing:
        log.warning(f"{w}: columns not found: {missing}")
    return out


def num(d: pd.DataFrame, c: str) -> pd.Series:
    """Numeric column, NaN if absent."""
    return pd.to_numeric(d[c], errors="coerce") if c in d.columns else pd.Series(np.nan, index=d.index)


def yesno(s: pd.Series, yes=1, no=2) -> pd.Series:
    """1/0 indicator from a two-code item; other values missing."""
    return pd.Series(np.select([s == yes, s == no], [1.0, 0.0], np.nan), index=s.index)


def bitmask(s: pd.Series) -> pd.Series:
    """Bitmask cause items; 2021/2024 may store letters A-G."""
    if not pd.api.types.is_numeric_dtype(s):
        return s.fillna("").astype(str).map(lambda t: sum(LETTER_BIT.get(ch, 0) for ch in t.upper()) or
                                            (int(t) if t.strip().isdigit() else np.nan))
    return pd.to_numeric(s, errors="coerce")


def known_pos(x: pd.Series) -> pd.Series:
    """1 if a count is positive, 0 if zero, missing if blank (blank is not zero)."""
    return (x > 0).astype(float).where(x.notna())


def any_yes(yes: list, unknown: list) -> pd.Series:
    """Village item over types: 1 if any yes, missing if no yes but some reported type unknown, else 0."""
    y = pd.concat(yes, axis=1).any(axis=1)
    u = pd.concat(unknown, axis=1).any(axis=1)
    return y.astype(float).where(y | ~u)


def build(w: int) -> pd.DataFrame:
    """Harmonised frame for one wave, indexed by village code."""
    if w == 2000:
        d = load(w, ["b12r1f2"])
        return pd.DataFrame({"conf_any": yesno(num(d, "b12r1f2"))})
    if w == 2003:
        d = load(w, ["v1703", "v1704a", "v1704c1", "v1704c2", "v1704d", "v514a2", "v514a3", "v402a", "v402b", "v402c"])
        o = pd.DataFrame({"conf_any": yesno(num(d, "v1703"))})
        g = o.conf_any
        o["conf_main_type"] = num(d, "v1704a").where(g == 1).where(lambda x: x.between(1, 5))
        o["conf_death_any"] = known_pos(num(d, "v1704c1")).where(g == 1, 0).where(g.notna())
        o["conf_injury_any"] = known_pos(num(d, "v1704c2")).where(g == 1, 0).where(g.notna())
        o["conf_resolved"] = num(d, "v1704d").map({1: 1, 2: 3}).where(g == 1)
        o["eq_rep_any"] = yesno(num(d, "v514a2"))
        o["eq_rep_n"] = num(d, "v514a3").where(o.eq_rep_any == 1, 0).where(o.eq_rep_any.notna())   # order fixed 28 Oct (audit)
        o["pop_m"], o["pop_f"], o["fam"] = num(d, "v402a"), num(d, "v402b"), num(d, "v402c")
        return o
    if w == 2005:
        d = load(w, ["r1202a", "r1202b1", "r1202b2", "r1203a", "r1203c", "r513d", "r707", "r401a", "r401b", "r401c"])
        o = pd.DataFrame({"conf_any": yesno(num(d, "r1202a"))})
        g = o.conf_any
        o["conf_main_type"] = num(d, "r1203a").where(g == 1).where(lambda x: x.between(1, 5))
        o["conf_death_any"] = known_pos(num(d, "r1202b1")).where(g == 1, 0).where(g.notna())
        o["conf_injury_any"] = known_pos(num(d, "r1202b2")).where(g == 1, 0).where(g.notna())
        o["conf_resolved"] = num(d, "r1203c").map({1: 1, 2: 3}).where(g == 1)
        o["eq_rep_any"] = yesno(num(d, "r513d"), 7, 8)
        o["gr_tradition"] = yesno(num(d, "r707"))
        o["pop_m"], o["pop_f"], o["fam"] = num(d, "r401a"), num(d, "r401b"), num(d, "r401c")
        return o
    # 2008 onward: type table
    if w == 2008:
        L = "abcdefg"
        cn = {t: f"r1201b{L[i]}_" for i, t in enumerate(TYPES)}
        dead = {t: f"r1201b{L[i]}0" for i, t in enumerate(TYPES)}
        inj = {t: f"r1201b{L[i]}1" for i, t in enumerate(TYPES)}
        cause = {t: f"r1201b{L[i]}3" for i, t in enumerate(TYPES)}
        extra = ["r1201a", "r1202a", "r513d_2", "r513d_3", "r513d_4", "r513d_5", "r401a", "r401b", "r401c"]
    else:
        sfx = {2011: ("k", "0", "1", "2"), 2014: ("_", "0", "1", "2")}.get(w, ("k2", "k3", "k4", "k5"))
        cn, dead, inj, cause = ({t: f"r1301b{i + 1}{s}" for i, t in enumerate(TYPES)} for s in sfx)
        extra = ["r1301a", "r1302a"]
        extra += {2011: ["r60104k2", "r60104k3", "r60104k4", "r808", "r401a", "r401b", "r401c"],
                  2014: [f"r601d_k{k}" for k in range(2, 9)] + ["r807a", "r807b"],
                  2018: [f"r601dk{k}" for k in range(2, 9)] + ["r809a", "r809b"],
                  2021: [f"r601dk{k}" for k in range(2, 7)] + ["r808a", "r808b"],
                  2024: [f"r601dk{k}" for k in range(2, 9)] + ["r808a", "r808b"]}[w]
    d = load(w, [*cn.values(), *dead.values(), *inj.values(), *cause.values(), *extra])
    gate = num(d, "r1201a" if w == 2008 else "r1301a")
    o = pd.DataFrame({"conf_any": yesno(gate)})
    g = o.conf_any
    for t in TYPES:
        x = num(d, cn[t])
        o[f"conf_n_{t}"] = x.where(g == 1).fillna(0).where(g.notna())
    o["conf_n_total"] = o[[f"conf_n_{t}" for t in TYPES]].sum(axis=1, min_count=1)
    # casualty and cause items are asked per reported type; a blank (or out-of-range) answer in a type with a
    # positive count is unknown, not "no": the village item is 1 if any type says yes, missing if none says yes but
    # some reported type is unknown, else 0 (2005 and 2008 have such blanks; 27 Oct check, qa/02d)
    pos = {t: num(d, cn[t]) > 0 for t in TYPES}
    if w == 2008:                                     # 2008 stores counts; a type reported with deaths has > 0
        dv, iv = ({t: num(d, m[t]) for t in TYPES} for m in (dead, inj))
        da = any_yes([dv[t] > 0 for t in TYPES], [dv[t].isna() & pos[t] for t in TYPES])
        ia = any_yes([iv[t] > 0 for t in TYPES], [iv[t].isna() & pos[t] for t in TYPES])
    else:                                             # 1 = yes, 2 = no
        dv, iv = ({t: num(d, m[t]) for t in TYPES} for m in (dead, inj))
        da = any_yes([dv[t] == 1 for t in TYPES], [~dv[t].isin([1, 2]) & pos[t] for t in TYPES])
        ia = any_yes([iv[t] == 1 for t in TYPES], [~iv[t].isin([1, 2]) & pos[t] for t in TYPES])
    o["conf_death_any"] = da.where(g == 1, 0).where(g.notna())
    o["conf_injury_any"] = ia.where(g == 1, 0).where(g.notna())
    r = num(d, "r1202a" if w == 2008 else "r1302a")
    o["conf_resolved"] = (r.map({1: 1, 2: 3}) if w in (2008, 2011) else r.where(r.between(1, 3))).where(g == 1)
    flags = {c: pd.Series(False, index=d.index) for c in CAUSES}
    unk = pd.Series(False, index=d.index)             # a reported type whose cause is blank
    for t in TYPES:
        if w in (2008, 2011):
            code = num(d, cause[t])
            unk |= code.isna() & pos[t]
            for k, c in (CAUSE_2008 if w == 2008 else CAUSE_2011).items():
                flags[c] |= code == k
        else:
            bm = bitmask(d[cause[t]]) if cause[t] in d.columns else pd.Series(np.nan, index=d.index)
            unk |= bm.isna() & pos[t]
            for bit, c in CAUSE_BITS.items():
                flags[c] |= (bm.fillna(0).astype(int) & bit) > 0
    for c in CAUSES:
        o[f"conf_cause_{c}"] = any_yes([flags[c]], [unk]).where(g == 1, 0).where(g.notna())
    if w < 2011:
        o.loc[:, "conf_cause_policy"] = np.nan        # category not on the 2008 form
    # earthquakes reported by the village
    if w == 2008:
        o["eq_rep_any"] = yesno(num(d, "r513d_2"))
        e = o.eq_rep_any
        o["eq_rep_n"] = num(d, "r513d_3").where(e == 1, 0).where(e.notna())
        o["eq_rep_deaths"] = num(d, "r513d_5").where(e == 1, 0).where(e.notna())
        o["eq_rep_peak_year"] = (2000 + num(d, "r513d_4")).where(e == 1)
        o["pop_m"], o["pop_f"], o["fam"] = num(d, "r401a"), num(d, "r401b"), num(d, "r401c")
    elif w == 2011:
        o["eq_rep_any"] = yesno(num(d, "r60104k2"))
        e = o.eq_rep_any
        o["eq_rep_n"] = num(d, "r60104k3").where(e == 1, 0).where(e.notna())
        o["eq_rep_deaths"] = num(d, "r60104k4").where(e == 1, 0).where(e.notna())
        o["gr_kerjabakti"] = yesno(num(d, "r808"))
        o["pop_m"], o["pop_f"], o["fam"] = num(d, "r401a"), num(d, "r401b"), num(d, "r401c")
    else:
        pre = "r601d_k" if w == 2014 else "r601dk"
        o["eq_rep_any"] = yesno(num(d, f"{pre}2"))
        e = o.eq_rep_any
        yrs = {2014: [(2011, 3, 4), (2012, 5, 6), (2013, 7, 8)], 2018: [(2015, 3, 4), (2016, 5, 6), (2017, 7, 8)],
               2021: [(2020, 3, 4), (2021, 5, 6)], 2024: [(2023, 3, 4), (2024, 6, 7)]}[w]
        for y, kn, _ in yrs:
            o[f"eq_rep_n_y{y}"] = num(d, f"{pre}{kn}").where(e == 1, 0).where(e.notna())
        # a blank year is unknown, not zero (2014: 341-706 blank years among villages reporting earthquakes, next to
        # explicit zeros; 27 Oct): the total is missing if any year is blank; *_lb sums the known years (lower bound)
        yn = o[[f"eq_rep_n_y{y}" for y, _, _ in yrs]]
        o["eq_rep_n"] = yn.sum(axis=1, min_count=len(yrs))
        o["eq_rep_n_lb"] = yn.sum(axis=1, min_count=1)
        yd = pd.concat([num(d, f"{pre}{kd}") for _, _, kd in yrs], axis=1)
        o["eq_rep_deaths"] = yd.sum(axis=1, min_count=len(yrs)).where(e == 1, 0).where(e.notna())
        o["eq_rep_deaths_lb"] = yd.sum(axis=1, min_count=1).where(e == 1, 0).where(e.notna())
        if w == 2014:
            o["gr_habit"] = yesno(num(d, "r807a"))
            o["gr_activity"] = yesno(num(d, "r807b"), 3, 4)
        else:
            a, b = ("r809a", "r809b") if w == 2018 else ("r808a", "r808b")
            o["gr_public"] = num(d, a).where(num(d, a).between(1, 3))
            o["gr_help"] = num(d, b).where(num(d, b).between(1, 3))
    return o


def build_nagari11() -> pd.DataFrame:
    """2011 West Sumatra nagari (separate nagari and jorong forms, podes2011_nagari.py), same concepts as 2011.

    Nagari-level items come from the nagari form: gate r1101a, resolution r1101b (1 yes, 2 no -> 1/3 as in 2011),
    kerja bakti r705. Jorong-level items are aggregated to the nagari: death, injury and cause flags = any jorong
    (type table r1101b<t>k3/k4/k5, causes coded as CAUSE_2011); earthquake reported = any jorong (r50104k2), deaths =
    sum over jorong (r50104k4), number of events = MAXIMUM over jorong (r50104k3; one earthquake is reported by every
    jorong it hits, so the BPS sum rule would count it several times); population and families = sum (r301a-c).
    Type counts are left missing: they are counted per jorong (a fight between two jorong may be counted twice) and
    type b is "antar jorong" (inside the nagari), not "antar desa".
    """
    sys.path.insert(0, str(Path(__file__).parent))
    import podes2011_nagari as n11
    N, J = n11.nagari(), n11.jorong()
    o = pd.DataFrame({"conf_any": yesno(N.r1101a)})
    g = o.conf_any
    jg = (J.r1101a == 1).groupby(level="code").any().reindex(o.index)
    assert (jg == (g == 1)).all(), "nagari gate disagrees with its jorong"
    L = "abcdefg"
    jf = lambda cols, f: pd.concat([f(J[c]) for c in cols], axis=1).any(axis=1).groupby(level="code").max()
    da = jf([f"r1101b{L[i]}k3" for i in range(7)], lambda s: s == 1)
    ia = jf([f"r1101b{L[i]}k4" for i in range(7)], lambda s: s == 1)
    o["conf_death_any"] = da.reindex(o.index).astype(float).where(g == 1, 0).where(g.notna())
    o["conf_injury_any"] = ia.reindex(o.index).astype(float).where(g == 1, 0).where(g.notna())
    o["conf_resolved"] = N.r1101b.map({1: 1, 2: 3}).where(g == 1)
    for c in CAUSES:
        ks = [k for k, v in CAUSE_2011.items() if v == c]
        f = jf([f"r1101b{L[i]}k5" for i in range(7)], lambda s, ks=ks: s.isin(ks))
        o[f"conf_cause_{c}"] = f.reindex(o.index).astype(float).where(g == 1, 0).where(g.notna())
    e = J.r50104k2.groupby(level="code").agg(lambda s: np.nan if s.isna().any() else float((s == 1).any()))
    o["eq_rep_any"] = e.reindex(o.index)
    jn = J.r50104k3.where(J.r50104k2 == 1, 0).where(J.r50104k2.notna())
    jd = J.r50104k4.where(J.r50104k2 == 1, 0).where(J.r50104k2.notna())
    o["eq_rep_n"] = jn.groupby(level="code").agg(lambda s: np.nan if s.isna().any() else s.max()) \
        .reindex(o.index).where(o.eq_rep_any.notna())          # a blank jorong count is unknown (audit 28 Oct)
    o["eq_rep_deaths"] = jd.groupby(level="code").sum(min_count=1).where(
        jd.isna().groupby(level="code").sum() == 0).reindex(o.index)
    o["gr_kerjabakti"] = yesno(N.r705)
    for c, s in (("pop_m", "r301a"), ("pop_f", "r301b"), ("fam", "r301c")):
        o[c] = J[s].groupby(level="code").sum(min_count=1).where(
            J[s].isna().groupby(level="code").sum() == 0).reindex(o.index)
    return o


def main() -> None:
    """Build all waves, attach to the stage-1 keys, check, write, report."""
    K = pd.read_parquet(PROJECT_ROOT / "4. cleandata" / "podes_keys.parquet")
    frames, qa = [], []
    for w in FILES:
        o = build(w)
        if w == 2011:
            ng = build_nagari11()
            assert not ng.index.isin(o.index).any(), "nagari codes already in podes11.dta"
            o = pd.concat([o, ng])
            log.info(f"2011: {len(ng)} West Sumatra nagari added from the nagari/jorong forms")
        dup = o.index.duplicated(keep=False)
        if dup.any():
            log.warning(f"{w}: {int(dup.sum())} rows with duplicated codes dropped (all copies)")
            o = o[~dup]
        k = K[(K.wave == w) & (K.no_data == 0)].code
        miss_key = int((~o.index.isin(k)).sum())
        log.info(f"{w}: {len(o):,} villages harmonised; not in stage-1 keys: {miss_key}; "
                 f"keys without data: {int((~k.isin(o.index)).sum())}")
        o = o.reset_index().rename(columns={"index": "code"}).assign(wave=w)
        frames.append(o)
        s = {"wave": w, "n": len(o)}
        for c in ["conf_any", "conf_death_any", "conf_injury_any", "eq_rep_any"]:
            if c in o:
                s[c] = f"{o[c].mean():.3f} (miss {o[c].isna().mean():.1%})"
        if "conf_n_total" in o:
            s["conf_n_total|any"] = f"{o.loc[o.conf_any == 1, 'conf_n_total'].mean():.2f}"
            s["any & total=0"] = int(((o.conf_any == 1) & (o.conf_n_total == 0)).sum())
        qa.append(s)
    A = pd.concat(frames, ignore_index=True)
    # integrity checks
    assert A.code.str.fullmatch(r"\d{10}").all(), "non 10-digit code"
    assert not A.duplicated(["wave", "code"]).any(), "duplicate wave-code rows"
    for c in [c for c in A if c.startswith(("conf_any", "conf_death", "conf_injury", "conf_cause", "eq_rep_any", "gr_kerja",
                                             "gr_trad", "gr_habit", "gr_activ"))]:
        assert A[c].dropna().isin([0, 1]).all(), f"{c} not binary"
    assert ((A.conf_any != 0) | A.conf_n_total.isna() | (A.conf_n_total == 0)).all(), "counts with gate = no"
    A.to_parquet(OUT, index=False)
    log.info(f"saved {OUT.name}: {len(A):,} rows x {A.shape[1]} cols")
    S = pd.DataFrame(qa)
    lines = ["# QA Tahap 2a: harmonisasi butir PODES", "", f"Dibuat {date.today()}. Skrip `1. code/02_podes/02a_bersih_podes.py`.",
             "", "## Peta butir (dicek ke kuesioner dan sebaran nilai)", "", "| Konsep | Gelombang: kolom mentah |", "|---|---|"]
    for k, v in ITEMS.items():
        lines.append(f"| {k} | " + "; ".join(f"{w}: {c}" for w, c in v.items()) + " |")
    lines += ["", "## Rata-rata per gelombang (desa)", "", "| " + " | ".join(S.columns) + " |",
              "|" + "---|" * len(S.columns)]
    lines += ["| " + " | ".join("" if pd.isna(x) else str(x) for x in r) + " |" for r in S.values]
    lines += ["", "Catatan: kolom `any & total=0` menghitung desa yang menjawab ada perkelahian tetapi semua jumlah jenisnya nol "
              "atau kosong (2008 hanya menyimpan jumlah positif)."]
    QA.write_text("\n".join(lines))
    log.info(f"QA: {QA}")


if __name__ == "__main__":
    # configured here, not at import: 02c imports this module for load() and the helpers
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.FileHandler(LOG, mode="w"), logging.StreamHandler(sys.stdout)])
    main()
