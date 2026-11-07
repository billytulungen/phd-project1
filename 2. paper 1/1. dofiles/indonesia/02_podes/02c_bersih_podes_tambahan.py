# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/02_podes/02c_bersih_podes_tambahan.py, diubah: path saja
"""
02c_bersih_podes_tambahan.py
----------------------------
Stage 2c: harmonise the remaining PODES village items of the plan (crime, disaster aid and preparedness, cohesion,
government status, facilities and baseline covariates), wave by wave, from the raw data files.

Every item was checked against the wave's questionnaire (3. temp/kuesioner/q<wave>.txt; 2000 has no form, only the
layout labels) and against the value distribution of the raw column (scratchpad profiles, 27 Oct). Truncated 2008 and
2014 crime columns are positional (type k: "ada" in column 2(k-1), trend in 2k-1; type 1 in a01/a00); the pairing
was verified: in 2008, 2011 and 2014 the trend column is filled if and only if "ada" = 1, for every type. The 2008
label of r1203a20 says "pencurian"; by position and prevalence it is type 11 "lainnya". ITEMS below is the single
source of the mapping and is printed into the QA report.

Concepts (village; reference period "setahun terakhir" for crime, "3 tahun terakhir" for disasters):
  crime_<t>        at least one case of crime type t in the past year (1/0). Types: theft pencurian; robbery
                   perampokan (2000-2008) / pencurian dengan kekerasan (2011+, wording change); loot penjarahan
                   (2000-2008); assault penganiayaan(/kekerasan); arson pembakaran; rape perkosaan(/asusila) (2003+);
                   drugs narkoba (2003; 2005/2008 = use or trafficking; 2011+ one row); murder pembunuhan; fraud
                   penipuan/penggelapan (2011+); gambling perjudian (2011+); traffick perdagangan orang (2008+);
                   corrupt korupsi (2018+); other lainnya (2000-2008)
  crime_core_any   any of theft, robbery, assault, arson, murder: the five types asked in every wave 2000-2024
  dis_any          any natural disaster with loss in the past 3 years (gate of the aid table; 2008, 2011)
  aid_<src>        disaster relief received from source src (2008: all disasters of the past 3 years; 2011: the
                   worst disaster); comm warga, vgov pemerintah desa, kab, prov, center pusat, nongov = sources on
                   both forms (party, domestic NGO, community/religious groups, foreign, other); 2008 media massa and
                   2011 dompet bencana, perusahaan swasta and TNI/Polri (a state source) are left out. 0 when no
                   disaster.
  aid_worst_eq     the worst disaster of the past 3 years was an earthquake (2011 only)
  mit_ews          early warning system for natural disasters (2014+)
  mit_ews_tsu      tsunami early warning system (2008+); villages answering "not a tsunami area" get 0
  (no tsunami-area flag: in 2008 only coastal villages were asked, code 9 = all 64,695 non-coastal villages, and from
  2011 many inland villages answer "tidak ada" instead of "bukan wilayah potensi tsunami" (non-coastal "tidak ada"
  31% in 2011, 11% in 2024, where the option also moved to the last code); the self-report is not comparable)
  mit_equip        safety equipment (perahu karet, tenda, masker) (2008+)
  mit_evac         evacuation route (2014; 2018+ "rambu-rambu dan jalur evakuasi")
  adat_inst        a lembaga adat exists (2003 yes/no; 2018+ number > 0); adat_n number of lembaga adat (2018+)
  bpd              Badan Perwakilan/Permusyawaratan Desa or Dewan/Lembaga Musyawarah Kelurahan exists
  musy_n           number of village deliberations (musyawarah desa/kelurahan) in the previous calendar year
                   (2018, 2021, 2024); missing when there is no BPD/LMK (skip pattern of 2018 and 2021, applied
                   to 2024 too); two-digit box, right-censored at 99
  multi_ethnic     residents come from more than one suku/etnis
  st_kel           government status kelurahan (1) vs desa, nagari, UPT/SPT or other (0)
  st_nagari        status nagari (2005, 2008, 2011 nagari form, 2014+); 2000/2003 do not separate nagari (missing)
  st_other         UPT/SPT/PMT or "lainnya" (not desa, nagari or kelurahan)
  urban            perkotaan (2000, 2003 drh; 2005 r105a = status Dec 2004; 2021, 2024 r105); not in the public
                   files of 2008, 2011, 2014, 2018 (2011: BPS note "variabel yang tidak tersedia", item 105)
  coastal          on the coast: 2003-2008 "letak geografis pesisir/tepi laut"; 2011+ "wilayah berbatasan langsung
                   dengan laut"
  agri_main        main income source of most residents is agriculture (code 1 in every wave)
  fac_sd_n         number of primary schools SD/MI (negeri + swasta; 2021/2024 SD and MI rows added)
  fac_pusk         at least one puskesmas (2014+: with or without inpatient care; puskesmas pembantu excluded)
  fac_market       market with a permanent or semi-permanent building

Special codes and blanks: values outside the questionnaire codes become missing (e.g. 2000 b12r1e2 = 3, 2003 v170592
= 3). Blank 2008 SD counts are 0 (2008 stores mostly positive counts): of villages with a blank SD negeri count,
89.2% have no SD negeri in 2011, the same as villages with an explicit 0 in 2008 (89.1%; positive counts 2.1%);
1,602 of them report an SD swasta (independent audit, 27 Oct).

West Sumatra nagari 2011 (648): items from the nagari form (crime r1102<kk>k2, ethnicity r703, BPD r302a, coastal
r304d, income r401a, SD r601bk2/k3, puskesmas r604dk2, market r1005a); aid and preparedness from the jorong form,
"any jorong" (r501<kk>k2, r502a, r502b<kk>k2, r503a1, r503a2).

Input:  2. paper 1/00. input/PODES/PODES <wave>/... (read in place), 4. cleandata/podes_keys.parquet
Output: 4. cleandata/podes_desa_tambahan.parquet, quality_reports/qa/02c_bersih_tambahan_qa.md,
        2. log/02c_bersih_tambahan.log
"""

import importlib.util
import logging
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
HERE = PROJECT_ROOT / "1. dofiles" / "indonesia" / "02_podes"
OUT = PROJECT_ROOT / "4. cleandata" / "podes_desa_tambahan.parquet"
QA = PROJECT_ROOT / "quality_reports" / "qa" / "02c_bersih_tambahan_qa.md"
LOG = PROJECT_ROOT / "2. log" / "02c_bersih_tambahan.log"
log = logging.getLogger(__name__)

# 02a's file list, loader and helpers are reused so that both stages read the raw files the same way
_spec = importlib.util.spec_from_file_location("bersih02a", HERE / "02a_bersih_podes.py")
_a = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_a)
load, num, yesno = _a.load, _a.num, _a.yesno
sys.path.insert(0, str(HERE))
import podes2011_nagari as n11  # noqa: E402

CRIME = ["theft", "robbery", "loot", "assault", "arson", "rape", "drugs", "murder", "fraud", "gambling", "traffick",
         "corrupt", "other"]
CORE = ["theft", "robbery", "assault", "arson", "murder"]
AID = ["comm", "vgov", "kab", "prov", "center", "nongov"]
# crime rows per wave: type -> raw "ada" column(s); several columns = any of them (drug use or trafficking)
POS08 = lambda k: "r1203a01" if k == 1 else f"r1203a{2 * (k - 1):02d}"
POS14 = lambda k: "r1303a01" if k == 1 else f"r1303a{2 * (k - 1):02d}"
ROWS11 = {"theft": 1, "robbery": 2, "fraud": 3, "assault": 4, "arson": 5, "rape": 6, "drugs": 7, "gambling": 8,
          "murder": 9, "traffick": 10}
CRIME_COLS = {
    2000: {"theft": ["b12r1a2"], "robbery": ["b12r1b2"], "loot": ["b12r1c2"], "murder": ["b12r1d2"],
           "assault": ["b12r1e2"], "arson": ["b12r1g2"], "other": ["b12r1i2"]},
    2003: {t: [f"v1705{k}2"] for k, t in enumerate(["theft", "robbery", "loot", "assault", "arson", "rape", "drugs",
                                                     "murder", "other"], 1)},
    2005: {"theft": ["r1204ak2"], "robbery": ["r1204bk2"], "loot": ["r1204ck2"], "assault": ["r1204dk2"],
           "arson": ["r1204ek2"], "rape": ["r1204fk2"], "drugs": ["r1204gk2", "r1204hk2"], "murder": ["r1204ik2"],
           "other": ["r1204kk2"]},
    2008: {"theft": [POS08(1)], "robbery": [POS08(2)], "loot": [POS08(3)], "assault": [POS08(4)],
           "arson": [POS08(5)], "rape": [POS08(6)], "drugs": [POS08(7), POS08(8)], "murder": [POS08(9)],
           "traffick": [POS08(10)], "other": [POS08(11)]},
    2011: {t: [f"r1303{k:02d}k"] for t, k in ROWS11.items()},
    2014: {t: [POS14(k)] for t, k in ROWS11.items()},
    2018: {**{t: [f"r1303a{k:02d}k3"] for t, k in ROWS11.items()}, "corrupt": ["r1303a11k3"]},
    2021: {**{t: [f"r1303a{k:02d}k3"] for t, k in ROWS11.items()}, "corrupt": ["r1303a11k3"]},
    2024: {**{t: [f"r1303a{k}k3"] for t, k in ROWS11.items()}, "corrupt": ["r1303a11k3"]},
}
# 2005 r1204jk2 "penjualan anak" is not mapped: narrower than 2008+ "perdagangan orang"

ITEMS = {
    "crime_<t>": {w: "; ".join(f"{t} {'+'.join(c)}" for t, c in m.items()) for w, m in CRIME_COLS.items()},
    "dis_any": {2008: "any r513{a..i}_2 = 1", 2011: "any r601{01..10}k2 = 1"},
    "aid_<src>": {2008: "r514{01..11}_2: 01 comm, 02 vgov, 03 kab, 04 prov, 05 center, 06/07/09/10/11 nongov",
                  2011: "r602b{01..13}k: 01 comm, 02 vgov, 03 kab, 04 prov, 05 center, 06/07/10/11/13 nongov"},
    "aid_worst_eq": {2011: "r602a = 4"},
    "mit_ews": {2014: "r602a (1/2)", 2018: "r602a (1/2)", 2021: "r604a (1/2)", 2024: "r604a (1/2)"},
    "mit_ews_tsu": {2008: "r515a1 (1/2; 9 = not coastal, not asked -> 0)", 2011: "r603a1 (0 not, 1/2)",
                                    2014: "r602b (0 not, 3/4)", 2018: "r602b (0, 3/4)", 2021: "r604b (0, 3/4)",
                                    2024: "r604b (1/2, 3 not)"},
    "mit_equip": {2008: "r515a2 (3/4)", 2011: "r603a2 (3/4)", 2014: "r602c (5/6)", 2018: "r602c (5/6)",
                  2021: "r604c (5/6)", 2024: "r604c (1/2)"},
    "mit_evac": {2014: "r602d (7/8)", 2018: "r602d (7/8)", 2021: "r604d (7/8)", 2024: "r604d (1/2)"},
    "adat_inst / adat_n": {2003: "v812 (1/2)", 2018: "r811c (count)", 2021: "r809c", 2024: "r809c"},
    "bpd": {2003: "v304 (1/2; 0 UPT/PMT)", 2005: "r302", 2008: "r302", 2011: "r303a; nagari r302a", 2014: "r302", 2018: "r302a",
            2021: "r1603a", 2024: "r1603a"},
    "musy_n": {2018: "r302c (if r302a = 1)", 2021: "r1603c (if r1603a = 1)", 2024: "r1603c (if r1603a = 1)"},
    "multi_ethnic": {2003: "v809", 2005: "r710", 2008: "r707", 2011: "r806", 2014: "r804a1", 2018: "r804a1",
                     2021: "r804a1", 2024: "r804a1"},
    "st_kel / st_nagari / st_other": {2000: "b3r3 (1 desa, 2 kel, 0 UPT/PMT)", 2003: "v303 (1, 2; 0 UPT/PMT)",
                                      2005: "r301 (1 desa, 2 kel, 3 nagari, 4 lainnya)", 2008: "r301 (idem)",
                                      2011: "r301 (1, 2, 3 lainnya); nagari form",
                                      2014: "r301 (1, 2, 3 UPT/SPT, 4 lainnya, 5 nagari)",
                                      2018: "r301 (1, 2, 3 UPT/SPT, 4 nagari)", 2021: "r301 (idem)",
                                      2024: "r301 (idem)"},
    "urban": {2000: "drh (1 kota)", 2003: "drh", 2005: "r105a", 2021: "r105", 2024: "r105"},
    "coastal": {2003: "v308a", 2005: "r304a", 2008: "r304a", 2011: "r305d", 2014: "r307a", 2018: "r308a",
                2021: "r308a", 2024: "r308a"},
    "agri_main": {2003: "v407a = 1", 2005: "r402 = 1", 2008: "r402 = 1", 2011: "r403a = 1", 2014: "r404a = 1",
                  2018: "r403a = 1", 2021: "r403a = 1", 2024: "r403a = 1"},
    "fac_sd_n": {2003: "v601b2 + v601b3", 2005: "r601bk2 + r601bk3", 2008: "r601b_2 + r601b_3",
                 2011: "r701bk2 + r701bk3", 2014: "r701b_k2 + r701b_k3", 2018: "r701ck2 + r701ck3",
                 2021: "r701dk2 + dk3 + ek2 + ek3", 2024: "r701dk2 + dk3 + ek2 + ek3"},
    "fac_pusk": {2003: "v701d2 > 0", 2005: "r603dk2 > 0", 2008: "r604d_2 = 1", 2011: "r704dk2 = 1",
                 2014: "r704c_k2 = 1 or r704d_k2 = 1", 2018: "r704ck2 + r704dk2 > 0", 2021: "idem",
                 2024: "idem"},
    "fac_market": {2003: "v1503a = 1", 2005: "r1111a = 1", 2008: "r1104a = 1", 2011: "r1205a = 1",
                   2014: "r1204a + r1204b > 0", 2018: "r1206bk2 + r1206ck2 > 0", 2021: "r1207bk2 + r1207ck2 > 0",
                   2024: "r1209bk2 + r1209ck2 > 0"},
}


def anyof(d: pd.DataFrame, cols: list[str], yes=1, no=2) -> pd.Series:
    """1 if any column = yes, 0 if all are no, missing otherwise."""
    x = pd.concat([num(d, c) for c in cols], axis=1)
    return pd.Series(np.select([(x == yes).any(axis=1), (x == no).all(axis=1)], [1.0, 0.0], np.nan), index=d.index)


def binary(s: pd.Series, yes, no) -> pd.Series:
    """1/0 from given code sets; other values missing."""
    yes, no = np.atleast_1d(yes), np.atleast_1d(no)
    return pd.Series(np.select([s.isin(yes), s.isin(no)], [1.0, 0.0], np.nan), index=s.index)


def tot(d: pd.DataFrame, cols: list[str]) -> pd.Series:
    """Sum of count columns, missing if any is missing."""
    return pd.concat([num(d, c) for c in cols], axis=1).sum(axis=1, min_count=len(cols))


def status(o: pd.DataFrame, s: pd.Series, kel, nag, oth, desa) -> None:
    """Government status flags from the status code (code lists per category; nag None = not separable)."""
    known = s.isin(list(np.atleast_1d(kel)) + list(np.atleast_1d(oth)) + list(np.atleast_1d(desa)) +
                   ([] if nag is None else list(np.atleast_1d(nag))))
    o["st_kel"] = s.isin(np.atleast_1d(kel)).astype(float).where(known)
    o["st_other"] = s.isin(np.atleast_1d(oth)).astype(float).where(known)
    o["st_nagari"] = np.nan if nag is None else s.isin(np.atleast_1d(nag)).astype(float).where(known)


def crime(o: pd.DataFrame, d: pd.DataFrame, w: int) -> None:
    """Crime type flags and the five-type core flag."""
    for t in CRIME:
        o[f"crime_{t}"] = anyof(d, CRIME_COLS[w][t]) if t in CRIME_COLS[w] else np.nan
    o["crime_core_any"] = o[[f"crime_{t}" for t in CORE]].max(axis=1, skipna=False)


def aid(o: pd.DataFrame, gate: pd.Series, cols: list[str]) -> None:
    """Aid by source; 0 when no disaster, missing when a disaster village leaves the row blank."""
    grp = {"comm": cols[:1], "vgov": cols[1:2], "kab": cols[2:3], "prov": cols[3:4], "center": cols[4:5],
           "nongov": cols[5:]}
    for k, cs in grp.items():
        x = pd.concat([c for c in cs], axis=1)
        v = pd.Series(np.select([(x == 1).any(axis=1), (x == 2).all(axis=1)], [1.0, 0.0], np.nan), index=x.index)
        o[f"aid_{k}"] = v.where(gate == 1, 0).where(gate.notna())


def build(w: int) -> pd.DataFrame:
    """Harmonised frame of the additional items for one wave, indexed by village code."""
    want = sum(CRIME_COLS[w].values(), [])
    if w == 2000:
        d = load(w, want + ["b3r3", "drh"])
        o = pd.DataFrame(index=d.index)
        crime(o, d, w)
        status(o, num(d, "b3r3"), 2, None, 0, 1)
        o["urban"] = yesno(num(d, "drh"))
        return o
    if w == 2003:
        d = load(w, want + ["drh", "v303", "v304", "v308a", "v407a", "v601b2", "v601b3", "v701d2", "v1503a", "v809",
                            "v812"])
        o = pd.DataFrame(index=d.index)
        crime(o, d, w)
        o["adat_inst"] = yesno(num(d, "v812"))
        o["bpd"] = yesno(num(d, "v304"))
        o["multi_ethnic"] = yesno(num(d, "v809"))
        status(o, num(d, "v303"), 2, None, 0, 1)
        o["urban"] = yesno(num(d, "drh"))
        o["coastal"] = yesno(num(d, "v308a"))
        o["agri_main"] = binary(num(d, "v407a"), 1, range(2, 7))
        o["fac_sd_n"] = tot(d, ["v601b2", "v601b3"])
        o["fac_pusk"] = (num(d, "v701d2") > 0).astype(float).where(num(d, "v701d2").notna())
        o["fac_market"] = yesno(num(d, "v1503a"))
        return o
    if w == 2005:
        d = load(w, want + ["r105a", "r301", "r302", "r304a", "r402", "r601bk2", "r601bk3", "r603dk2", "r1111a",
                            "r710"])
        o = pd.DataFrame(index=d.index)
        crime(o, d, w)
        o["bpd"] = yesno(num(d, "r302"))
        o["multi_ethnic"] = yesno(num(d, "r710"))
        status(o, num(d, "r301"), 2, 3, 4, 1)
        o["urban"] = yesno(num(d, "r105a"))
        o["coastal"] = yesno(num(d, "r304a"))
        o["agri_main"] = binary(num(d, "r402"), 1, range(2, 7))
        o["fac_sd_n"] = tot(d, ["r601bk2", "r601bk3"])
        o["fac_pusk"] = (num(d, "r603dk2") > 0).astype(float).where(num(d, "r603dk2").notna())
        o["fac_market"] = yesno(num(d, "r1111a"))
        return o
    if w == 2008:
        dis = [f"r513{x}_2" for x in "abcdefghi"]
        aidc = [f"r514{k:02d}_2" for k in range(1, 12)]
        d = load(w, want + dis + aidc + ["r301", "r302", "r304a", "r402", "r601b_2", "r601b_3", "r604d_2", "r1104a",
                                         "r707", "r515a1", "r515a2"])
        o = pd.DataFrame(index=d.index)
        crime(o, d, w)
        o["dis_any"] = anyof(d, dis)
        aid(o, o.dis_any, [num(d, aidc[i - 1]) for i in (1, 2, 3, 4, 5, 6, 7, 9, 10, 11)])
        a1 = num(d, "r515a1")
        o["mit_ews_tsu"] = binary(a1, 1, [2, 9])
        o["mit_equip"] = binary(num(d, "r515a2"), 3, 4)
        o["bpd"] = yesno(num(d, "r302"))
        o["multi_ethnic"] = yesno(num(d, "r707"))
        status(o, num(d, "r301"), 2, 3, 4, 1)
        o["coastal"] = yesno(num(d, "r304a"))
        o["agri_main"] = binary(num(d, "r402"), 1, range(2, 8))
        neg, swa = num(d, "r601b_2"), num(d, "r601b_3")
        o["fac_sd_n"] = neg.fillna(0) + swa.fillna(0)
        o["fac_pusk"] = yesno(num(d, "r604d_2"))
        o["fac_market"] = yesno(num(d, "r1104a"))
        return o
    if w == 2011:
        dis = [f"r601{k:02d}k2" for k in range(1, 11)]
        aidc = [f"r602b{k:02d}k" for k in range(1, 14)]
        d = load(w, want + dis + aidc + ["r602a", "r603a1", "r603a2", "r301", "r305d", "r403a", "r701bk2", "r701bk3",
                                         "r704dk2", "r1205a", "r806", "r303a"])
        o = pd.DataFrame(index=d.index)
        crime(o, d, w)
        o["dis_any"] = anyof(d, dis)
        aid(o, o.dis_any, [num(d, aidc[i - 1]) for i in (1, 2, 3, 4, 5, 6, 7, 10, 11, 13)])
        o["aid_worst_eq"] = (num(d, "r602a") == 4).astype(float).where(num(d, "r602a").notna()) \
            .where(o.dis_any == 1, 0).where(o.dis_any.notna())
        a1 = num(d, "r603a1")
        o["mit_ews_tsu"] = binary(a1, 1, [0, 2])
        o["mit_equip"] = binary(num(d, "r603a2"), 3, 4)
        o["multi_ethnic"] = yesno(num(d, "r806"))
        o["bpd"] = yesno(num(d, "r303a"))
        status(o, num(d, "r301"), 2, [], 3, 1)
        o["coastal"] = yesno(num(d, "r305d"))
        o["agri_main"] = binary(num(d, "r403a"), 1, range(2, 8))
        o["fac_sd_n"] = tot(d, ["r701bk2", "r701bk3"])
        o["fac_pusk"] = yesno(num(d, "r704dk2"))
        o["fac_market"] = yesno(num(d, "r1205a"))
        return pd.concat([o, build_nagari11()])
    if w == 2014:
        d = load(w, want + ["r301", "r302", "r307a", "r404a", "r701b_k2", "r701b_k3", "r704c_k2", "r704d_k2",
                            "r1204a", "r1204b", "r804a1", "r602a", "r602b", "r602c", "r602d"])
        o = pd.DataFrame(index=d.index)
        crime(o, d, w)
        o["mit_ews"] = yesno(num(d, "r602a"))
        o["mit_ews_tsu"] = binary(num(d, "r602b"), 3, [0, 4])
        o["mit_equip"] = binary(num(d, "r602c"), 5, 6)
        o["mit_evac"] = binary(num(d, "r602d"), 7, 8)
        o["bpd"] = yesno(num(d, "r302"))
        o["multi_ethnic"] = yesno(num(d, "r804a1"))
        status(o, num(d, "r301"), 2, 5, [3, 4], 1)
        o["coastal"] = yesno(num(d, "r307a"))
        o["agri_main"] = binary(num(d, "r404a"), 1, range(2, 8))
        o["fac_sd_n"] = tot(d, ["r701b_k2", "r701b_k3"])
        pc, pd_ = num(d, "r704c_k2"), num(d, "r704d_k2")
        o["fac_pusk"] = pd.Series(np.select([(pc == 1) | (pd_ == 1), (pc == 2) & (pd_ == 2)], [1.0, 0.0], np.nan),
                                  index=d.index)
        o["fac_market"] = (tot(d, ["r1204a", "r1204b"]) > 0).astype(float).where(tot(d, ["r1204a", "r1204b"]).notna())
        return o
    # 2018, 2021, 2024
    mk = {2018: ["r1206bk2", "r1206ck2"], 2021: ["r1207bk2", "r1207ck2"], 2024: ["r1209bk2", "r1209ck2"]}[w]
    sd = ["r701ck2", "r701ck3"] if w == 2018 else ["r701dk2", "r701dk3", "r701ek2", "r701ek3"]
    mit = ["r602a", "r602b", "r602c", "r602d"] if w == 2018 else ["r604a", "r604b", "r604c", "r604d"]
    bpd, musy, adat = ("r302a", "r302c", "r811c") if w == 2018 else ("r1603a", "r1603c", "r809c")
    d = load(w, want + mk + sd + mit + [bpd, musy, adat, "r301", "r308a", "r403a", "r704ck2", "r704dk2", "r804a1",
                                        "r105"])
    o = pd.DataFrame(index=d.index)
    crime(o, d, w)
    m = [num(d, c) for c in mit]
    o["mit_ews"] = yesno(m[0])
    if w == 2024:
        o["mit_ews_tsu"] = binary(m[1], 1, [2, 3])
        o["mit_equip"], o["mit_evac"] = yesno(m[2]), yesno(m[3])
    else:
        o["mit_ews_tsu"] = binary(m[1], 3, [0, 4])
        o["mit_equip"], o["mit_evac"] = binary(m[2], 5, 6), binary(m[3], 7, 8)
    a = num(d, adat)
    o["adat_n"] = a
    o["adat_inst"] = (a > 0).astype(float).where(a.notna())
    o["bpd"] = yesno(num(d, bpd))
    o["musy_n"] = num(d, musy).where(o.bpd == 1)
    o["multi_ethnic"] = yesno(num(d, "r804a1"))
    status(o, num(d, "r301"), 2, 4, 3, 1)
    if w != 2018:
        o["urban"] = yesno(num(d, "r105"))
    o["coastal"] = yesno(num(d, "r308a"))
    o["agri_main"] = binary(num(d, "r403a"), 1, range(2, 21))
    o["fac_sd_n"] = tot(d, sd)
    p = tot(d, ["r704ck2", "r704dk2"])
    o["fac_pusk"] = (p > 0).astype(float).where(p.notna())
    mt = tot(d, mk)
    o["fac_market"] = (mt > 0).astype(float).where(mt.notna())
    return o


def build_nagari11() -> pd.DataFrame:
    """2011 West Sumatra nagari: nagari form, plus jorong form aggregated as 'any jorong' for aid and preparedness."""
    N, J = n11.nagari(), n11.jorong()
    o = pd.DataFrame(index=N.index)
    for t, k in ROWS11.items():
        o[f"crime_{t}"] = yesno(N[f"r1102{k:02d}k2"])
    for t in CRIME:
        if f"crime_{t}" not in o:
            o[f"crime_{t}"] = np.nan
    o["crime_core_any"] = o[[f"crime_{t}" for t in CORE]].max(axis=1, skipna=False)

    def anyj(ok: pd.Series, known: pd.Series) -> pd.Series:
        """Nagari value from jorong: 1 if any jorong ok, 0 if all jorong known and none ok, else missing."""
        g = pd.DataFrame({"ok": ok, "kn": known}).groupby(level="code")
        r = pd.Series(np.select([g.ok.max(), g.kn.min()], [1.0, 0.0], np.nan), index=g.ok.max().index)
        return r.reindex(o.index)

    dis = J[[f"r501{k:02d}k2" for k in range(1, 11)]]
    jd = pd.Series(np.select([(dis == 1).any(axis=1), (dis == 2).all(axis=1)], [1.0, 0.0], np.nan), index=J.index)
    o["dis_any"] = anyj(jd == 1, jd.notna())
    grp = {"comm": [1], "vgov": [2], "kab": [3], "prov": [4], "center": [5], "nongov": [6, 7, 10, 11, 13]}
    for k, ks in grp.items():
        x = J[[f"r502b{i:02d}k2" for i in ks]]
        v = pd.Series(np.select([(x == 1).any(axis=1), (x == 2).all(axis=1)], [1.0, 0.0], np.nan), index=J.index)
        v = v.where(jd == 1, 0).where(jd.notna())
        o[f"aid_{k}"] = anyj(v == 1, v.notna())
    # aid_worst_eq is left missing: "worst disaster" is answered per jorong, and "any jorong's worst was an
    # earthquake" (0.38) is not the desa concept (0.04); presence items (aid sources, EWS, equipment) keep "any jorong"
    o["aid_worst_eq"] = np.nan
    o["mit_ews_tsu"] = anyj(J.r503a1 == 1, J.r503a1.isin([0, 1, 2]))
    o["mit_equip"] = anyj(J.r503a2 == 3, J.r503a2.isin([3, 4]))
    o["bpd"] = yesno(N.r302a)
    o["multi_ethnic"] = yesno(N.r703)
    o["st_kel"], o["st_other"], o["st_nagari"] = 0.0, 0.0, 1.0
    o["coastal"] = yesno(N.r304d)
    o["agri_main"] = binary(N.r401a, 1, range(2, 8))
    o["fac_sd_n"] = tot(N, ["r601bk2", "r601bk3"])
    o["fac_pusk"] = yesno(N.r604dk2)
    o["fac_market"] = yesno(N.r1005a)
    return o


def main() -> None:
    """Build all waves, attach to the stage-1 keys, check, write, report."""
    K = pd.read_parquet(PROJECT_ROOT / "4. cleandata" / "podes_keys.parquet")
    frames = []
    for w in _a.FILES:
        o = build(w)
        dup = o.index.duplicated(keep=False)
        if dup.any():
            log.warning(f"{w}: {int(dup.sum())} rows with duplicated codes dropped (all copies)")
            o = o[~dup]
        k = K[(K.wave == w) & (K.no_data == 0)].code
        log.info(f"{w}: {len(o):,} villages; not in stage-1 keys: {int((~o.index.isin(k)).sum())}; "
                 f"keys without data: {int((~k.isin(o.index)).sum())}")
        frames.append(o.rename_axis("code").reset_index().assign(wave=w))
    A = pd.concat(frames, ignore_index=True)
    cols = [c for c in A.columns if c not in ("code", "wave")]
    A = A[["code", "wave"] + cols]
    assert A.code.str.fullmatch(r"\d{10}").all(), "non 10-digit code"
    assert not A.duplicated(["wave", "code"]).any(), "duplicate wave-code rows"
    counts = ["adat_n", "musy_n", "fac_sd_n"]
    for c in cols:
        if c not in counts:
            assert A[c].dropna().isin([0, 1]).all(), f"{c} not binary"
        else:
            assert (A[c].dropna() >= 0).all(), f"{c} negative"
    assert ((A.crime_core_any != 0) | (A[[f"crime_{t}" for t in CORE]].fillna(0).sum(axis=1) == 0)).all()
    for c in ["aid_" + k for k in AID]:
        assert ((A.dis_any != 0) | (A[c] == 0) | A[c].isna()).all(), f"{c} without disaster"
    A.to_parquet(OUT, index=False)
    log.info(f"saved {OUT.name}: {len(A):,} rows x {A.shape[1]} cols")

    M = A.groupby("wave")[cols].mean()
    Ms = A.groupby("wave")[cols].apply(lambda g: g.isna().mean())
    lines = ["# QA Tahap 2c: harmonisasi butir PODES tambahan", "", f"Dibuat {date.today()}. Skrip "
             "`1. code/02_podes/02c_bersih_podes_tambahan.py`; peta butir dan aturan ada di header skrip.", "",
             "## Peta butir", "", "| Konsep | Gelombang: kolom mentah |", "|---|---|"]
    for k, v in ITEMS.items():
        lines.append(f"| {k} | " + "; ".join(f"{w}: {c}" for w, c in v.items()) + " |")
    lines += ["", "## Rata-rata per gelombang (desa); sel kosong = butir tidak ada di gelombang itu", "",
              "| Butir | " + " | ".join(str(w) for w in M.index) + " |", "|---|" + "---|" * len(M.index)]
    for c in cols:
        cell = lambda w: "" if pd.isna(M.loc[w, c]) else (f"{M.loc[w, c]:.3f}" if c not in counts else
                                                          f"{M.loc[w, c]:.2f}") + \
            (f" (miss {Ms.loc[w, c]:.1%})" if 0.001 < Ms.loc[w, c] < 0.999 else "")
        lines.append(f"| {c} | " + " | ".join(cell(w) for w in M.index) + " |")
    QA.write_text("\n".join(lines))
    log.info(f"QA: {QA}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                        handlers=[logging.FileHandler(LOG, mode="w"), logging.StreamHandler(sys.stdout)])
    main()
