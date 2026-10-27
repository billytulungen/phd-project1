"""18_pilkada_schedule.py (2026-10-05)
Direct district-head elections (pilkada bupati / wali kota) 2005-2024 for every district (kabupaten/kota), for the
election-timing test of the district mobilisation channel.

Sources (all in 00. input/pilkada/, copied or downloaded 2026-10-05):
  M  pilkada_2005_2008.dta              Martinez-Bravo, first-generation pilkada, exact dates
  K  kpu_opendata/ds13,14,17,15_*        KPU Open Data (opendata.kpu.go.id) results 2006, 2007, 2008, 2010, exact dates
  K  pilkada_2010.xlsx                   KPU 2010 compilation (text statements with the voting date)
  K  pilkada_2011_2012_2013.xlsx         KPU 2011-2013 results, dates
  K  missing_elections.xlsx              hand-collected additions (earlier project)
  S  pilkada_2015_results.csv            KPU 2015 (simultaneous, 9 Dec 2015)
  S  kpu_opendata/ds16 (2017), ds12 (2018)  KPU Open Data, simultaneous waves 15 Feb 2017, 27 Jun 2018
  W  wiki/d{year}.wiki                   id.wikipedia "Daftar pemilihan umum kepala daerah di Indonesia {year}"
                                         (2005/2006 with dates; 2020 and 2024 lists for the 9 Dec 2020, 27 Nov 2024 waves)
  W  wiki/allpages.json                  titles of every "Pemilihan umum Bupati/Wali Kota X YYYY" article (year only)
  A  kpu_archive/*.pdf                  KPU lists of heads whose term ends (AMJ) with the planned voting date, retrieved
                                         from the Wayback Machine copies of kpu.go.id/dmdocuments: jadwal_pilkada.pdf
                                         (2010), Pemilukada_2011ok.pdf (2011), AMJ_dan_Pemungutan_Suara_2012_(2).pdf
                                         (2012), (19.2.2013)_AMJ_PEMILUKADA_2013.pdf (2013-2014)
  A  kpu_archive/amj_city.csv            KPU term ends and simultaneous-wave assignment (Gelombang I/II/III = Dec 2015,
                                         Feb 2017, Jun 2018) for all 508 districts (KPU API data, pemilu-data archive)
Benchmarks: rekap_pilkada_2005_2014.pdf (Kemendagri counts per year), bappenas_2005_2008.pdf (not parsed).

Districts = the 514 kabupaten/kota of 00. input/district_crosswalk.dta (2024 codes, names in every year since 1970,
2005 parent code, date established). Names are matched on (type, normalised name) over all name vintages; leftovers
by close match (difflib ratio >= 0.9) within type. Records of one district within 300 days are one election (two
rounds, or the same election in several sources); its date is the best available (exact > fixed simultaneous date >
year only). Gaps: under UU 8/2015 art. 201 a district elected in year Y votes next in the simultaneous wave set by
its term end (elections 2010-Feb 2011 -> Dec 2015; Mar 2011-2012 -> Feb 2017; 2013-2014 -> Jun 2018; 2015 -> Dec 2020;
2017-2018 -> Nov 2024); Aceh follows its own law (2006 -> 2012 -> 2017 -> 2024). Missing elections between observed
ones are filled from that rule (flag inferred = 1). The rule is checked against the observed 2015-2024 waves.

Output: 4. cleandata/pilkada_district_schedule.csv
        (did = 2014 code or 2024 code if formed later, bps_2024, district, type, bps_2005, established, election_date, year, precision, sources, inferred, revote)
        3. temp/pilkada_schedule_qa.txt
"""
import json
import logging
import re
import subprocess
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
IN = ROOT / "00. input" / "pilkada"
WAVES = {2015: date(2015, 12, 9), 2017: date(2017, 2, 15), 2018: date(2018, 6, 27), 2020: date(2020, 12, 9),
         2024: date(2024, 11, 27)}
MONTHS = {"januari": 1, "january": 1, "jan": 1, "februari": 2, "february": 2, "pebruari": 2, "feb": 2, "febr": 2,
          "maret": 3, "march": 3, "mar": 3, "april": 4, "apr": 4, "mei": 5, "may": 5, "juni": 6, "june": 6, "jun": 6,
          "juli": 7, "july": 7, "jul": 7, "agustus": 8, "august": 8, "agu": 8, "aug": 8, "agt": 8, "september": 9,
          "sept": 9, "sep": 9, "oktober": 10, "october": 10, "ocober": 10, "okt": 10, "oct": 10, "nopember": 11,
          "november": 11, "nov": 11, "desember": 12, "december": 12, "des": 12, "dec": 12}
import sys  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from district_match import ALIAS, PROVINCES, X, match, norm  # noqa: E402  (shared name matching)
DATE_RE = re.compile(r"(?:\b\d{1,2}/\d{1,2}/\d{4}\b|\b[0-9I]{1,2}\s+[A-Za-z]{3,10}\s+\d{4}\b|"
                     r"\bBulan\s+[A-Za-z]{3,10}\s+\d{4}\b)")


def amj_pdf(path: Path, list_year: int, dmy: bool = True) -> list[tuple[str, date | None, date | None]]:
    """(district name, term end, planned voting date) from a KPU AMJ list. A line with one date is assigned to the
    term-end or the voting column by its position, using the columns of lines that carry both dates."""
    txt = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout
    lines = [l for l in txt.splitlines() if DATE_RE.search(l)]
    two = [[m.start() for m in DATE_RE.finditer(l)] for l in lines]
    c1 = np.median([t[0] for t in two if len(t) >= 2]) if any(len(t) >= 2 for t in two) else 40
    c2 = np.median([t[1] for t in two if len(t) >= 2]) if any(len(t) >= 2 for t in two) else 70

    def one(sv: str) -> date | None:
        sv = re.sub(r"^I\s", "1 ", sv.strip())
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", sv)
        if m:
            a, b, y = int(m[1]), int(m[2]), int(m[3])
            try:
                return date(y, b, a) if dmy else date(y, a, b)
            except ValueError:
                return None
        m = re.fullmatch(r"Bulan\s+([A-Za-z]+)\s+(\d{4})", sv)
        if m and m[1].lower() in MONTHS:
            return date(int(m[2]), MONTHS[m[1].lower()], 15)
        return pdate(sv)

    out = []
    for l in lines:
        ms = list(DATE_RE.finditer(l))
        head = l[:ms[0].start()]
        nm = re.split(r"\b\d{1,3}\s+", head)[-1].strip()
        if not nm or re.match(r"(?i)provinsi\b", nm):
            continue
        amj, vote = None, None
        if len(ms) >= 2:
            amj, vote = one(ms[0].group()), one(ms[1].group())
        elif abs(ms[0].start() - c2) < abs(ms[0].start() - c1):
            vote = one(ms[0].group())
        else:
            amj = one(ms[0].group())
        if vote and abs(vote.year - list_year) > 1:      # typos such as "19 Juni 2010" in the 2011 list
            vote = None
        out.append((nm, amj, vote))
    return out


def pdate(v, year_hint: int | None = None) -> date | None:
    """Parse the first date in a cell: datetime, '16 Januari 2006', 'Ocober 10 2013', '2008-06-14'."""
    if isinstance(v, (pd.Timestamp,)) and not pd.isna(v):
        return v.date()
    if hasattr(v, "year") and hasattr(v, "month") and not pd.isna(v):
        return date(v.year, v.month, v.day)
    s = str(v).lower().replace(",", " ")
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return date(int(m[1]), int(m[2]), int(m[3]))
    m = re.search(r"(\d{1,2})\s*[-/ ]\s*([a-z]+)\.?\s*[-/ ]?\s*(\d{2,4})", s)
    if m and (m[2] in MONTHS or m[2][:3] in MONTHS):
        mo = MONTHS.get(m[2], MONTHS.get(m[2][:3]))
        y = int(m[3]) + (2000 if len(m[3]) == 2 else 0)
        try:
            return date(y, mo, int(m[1]))
        except ValueError:
            return None
    m = re.search(r"([a-z]+)\s+(\d{1,2})\s+(\d{4})", s)
    if m and m[1] in MONTHS:
        return date(int(m[3]), MONTHS[m[1]], int(m[2]))
    m = re.search(r"(\d{1,2})\s+([a-z]+)$", s.strip())
    if m and m[2] in MONTHS and year_hint:
        return date(year_hint, MONTHS[m[2]], int(m[1]))
    return None



rec = []          # (raw name, type hint, date, year, precision, source)
unmatched = []


def add(name, typ, d, y, prec, src):
    b = match(name, typ)
    if b is None:
        t, k = norm(name)
        if (typ or t) != "prov" and k and k not in PROVINCES:
            unmatched.append((src, str(name), y))
        return
    rec.append((b, d, y if y else (d.year if d else None), prec, src))


# M: Martinez-Bravo
mb = pd.read_stata(IN / "pilkada_2005_2008.dta")
for _, r in mb.iterrows():
    d = pdate(r.election_date)
    typ = "kota" if str(r.distr_pilk).lower().startswith("kota") else "kab"
    add(r.district, typ, d, d.year if d else None, "exact" if d else "year", "MB")

# K: KPU Open Data 2006, 2007, 2008, 2010
for f, cn, cd, y in [("ds13_pilkada 2006.xlsx", 1, 3, 2006), ("ds14_pilkada 2007.xlsx", 2, 3, 2007),
                     ("ds17_pilkada 2008.xlsx", 2, 5, 2008), ("ds15_pilkada 2010.xls", 1, 4, 2010)]:
    x = pd.read_excel(IN / "kpu_opendata" / f, header=None)
    for _, r in x.iterrows():
        nm, dv = r[cn], r[cd]
        if pd.isna(nm) or not re.search(r"[A-Za-z]", str(nm)) or str(nm).strip().upper() in {"PROVINSI", "KABUPATEN",
                                                                                              "KOTA", "KEPALA DAERAH"}:
            continue
        d = pdate(dv, y)
        if d is None or not (y - 1 <= d.year <= y + 1):
            continue
        add(nm, None, d, d.year, "exact", f"KPU{y}")

# K: KPU 2010 compilation (text)
x = pd.read_excel(IN / "pilkada_2010.xlsx", header=None).fillna("")
for t in x.apply(lambda r: " ".join(str(v) for v in r if str(v) != ""), axis=1):
    m = re.match(r"\s*((?:Kabupaten|Kota)\s+.+?),\s+Provinsi.*?tanggal\s+(\d{1,2}\s+\w+\s+\d{4})", t, re.I | re.S)
    if m:
        d = pdate(m[2])
        add(m[1], None, d, 2010, "exact" if d else "year", "KPU2010txt")

# K: KPU 2011-2013
for sh, df in pd.read_excel(IN / "pilkada_2011_2012_2013.xlsx", sheet_name=None, header=2).items():
    df = df.dropna(subset=["District"])
    for nm, g in df.groupby("District"):
        ds = [pdate(v, int(sh)) for v in g["Date Election"].dropna()]
        ds = [d for d in ds if d and abs(d.year - int(sh)) <= 1]
        d = min(ds) if ds else None
        add(nm, None, d, d.year if d else int(sh), "exact" if d else "year", f"KPU{sh}")

# K: hand-collected additions
me = pd.read_excel(IN / "missing_elections.xlsx")
for _, r in me.iterrows():
    if "drop" in str(r.Note).lower():
        continue
    d = pdate(r.date_election_round1) or pdate(r.date_election, int(r.year_election))
    d = d if d and d.year == int(r.year_election) else None
    add(r.region_2014, None, d, int(r.year_election), "exact" if d else "year", "missing_xlsx")

# A: KPU AMJ lists 2010-2013 (planned voting dates; actual dates elsewhere take precedence)
for fn, ly, dmy in [("jadwal_pilkada.pdf", 2010, True), ("Pemilukada_2011ok.pdf", 2011, True),
                    ("AMJ_dan_Pemungutan_Suara_2012_(2).pdf", 2012, True), ("(19.2.2013)_AMJ_PEMILUKADA_2013.pdf", 2013, True)]:
    rows_ = amj_pdf(IN / "kpu_archive" / fn, ly, dmy)
    log.info(f"KPU AMJ list {ly}: {len(rows_)} lines with a date, {sum(v is not None for _, _, v in rows_)} with a "
             "planned voting date")
    for nm, amj, vote in rows_:
        if vote:
            add(nm, None, vote, vote.year, "planned", f"KPUamj{ly}")
        elif amj:
            add(nm, None, None, amj.year, "year", f"KPUamj{ly}")

# A: KPU wave assignment for the 2015-2018 simultaneous elections
GEL = {"Gelombang I": 2015, "Gelombang II": 2017, "Gelombang III": 2018}
amjc = pd.read_csv(IN / "kpu_archive" / "amj_city.csv")
for _, r in amjc.iterrows():
    if str(r.date).strip().upper() == "DOB":
        continue                                           # new districts: KPU lists a wave they did not vote in
    w = GEL[r.status]
    nm = re.sub(r"^KAB\.?\s", "Kabupaten ", str(r.city))
    add(nm, "kota" if nm.upper().startswith("KOTA") else "kab", WAVES[w], w, "wave", "KPUamjwave")

# S: 2015 KPU
k15 = pd.read_csv(IN / "pilkada_2015_results.csv").dropna(subset=["DAERAH PEMILIHAN"])
for _, r in k15[k15.PMLHAN.isin(["BUP.", "WAL."])].drop_duplicates("DAERAH PEMILIHAN").iterrows():
    add(r["DAERAH PEMILIHAN"], "kab" if r.PMLHAN == "BUP." else "kota", WAVES[2015], 2015, "wave", "KPU2015")

# S: 2017 and 2018 KPU Open Data
x = pd.read_excel(IN / "kpu_opendata" / "ds16_pilkada 2017.xlsx", header=None)
for _, r in x.iterrows():
    if str(r[2]) in ("Pemilihan Bupati", "Pemilihan Walikota"):
        add(r[1], "kab" if r[2] == "Pemilihan Bupati" else "kota", WAVES[2017], 2017, "wave", "KPU2017")
x = pd.read_excel(IN / "kpu_opendata" / "ds12_pilkada 2018.xlsx", sheet_name="Pemilihan Bupati atau Walikota",
                  header=None)
for _, r in x.iterrows():
    if re.fullmatch(r"\d{4}", str(r[3]).strip()):
        nm = str(r[4])
        add(nm, "kota" if nm.upper().startswith("KOTA") else "kab", WAVES[2018], 2018, "wave", "KPU2018")

# W: Wikipedia year lists and article titles
for f in sorted((IN / "wiki").glob("d*.wiki")):
    y = int(f.stem[1:])
    s = f.read_text()
    for kind, nm, yy, dtxt in re.findall(r"Pemilihan umum (Bupati|Wali ?[Kk]ota) ([^\]\|\n]+?) (\d{4})\]\]"
                                         r"(?:\s*\(\[\[(\d{1,2} \w+)\]\])?", s):
        if int(yy) != y:
            continue
        d = WAVES.get(y) or (pdate(dtxt, y) if dtxt else None)
        prec = "wave" if y in WAVES else ("exact" if d else "year")
        add(nm, "kab" if kind == "Bupati" else "kota", d, y, prec, f"wiki{y}")
    for dtxt, kind, nm, yy in re.findall(r"\[\[(\d{1,2} \w+)\]\]\s*-\s*\[\[Pemilihan umum (Bupati|Wali ?[Kk]ota) "
                                         r"([^\]\|\n]+?) (\d{4})\]\]", s):
        if int(yy) == y and y not in WAVES:
            add(nm, "kab" if kind == "Bupati" else "kota", pdate(dtxt, y), y, "exact", f"wiki{y}")
for t in json.loads((IN / "wiki" / "allpages.json").read_text()):
    m = re.match(r"Pemilihan umum (Bupati|Wali ?[Kk]ota) (.+) (\d{4})$", t)
    if m and 2005 <= int(m[3]) <= 2024:
        y = int(m[3])
        add(m[2], "kab" if m[1] == "Bupati" else "kota", WAVES.get(y), y, "wave" if y in WAVES else "year", "wikiart")

R = pd.DataFrame(rec, columns=["did", "d", "year", "precision", "source"]).dropna(subset=["year"])
R["year"] = R.year.astype(int)
log.info(f"records {len(R):,}; unmatched names {len(unmatched)}")

# ── one row per election ───────────────────────────────────────────────────
RANK = {"exact": 0, "planned": 1, "wave": 2, "year": 3}
R["d"] = pd.to_datetime(R.d)
R["dd"] = R.d.fillna(pd.to_datetime(R.year.astype(str) + "-07-01"))
R["rk"] = R.precision.map(RANK)
rows = []
for b, g in R.sort_values(["did", "dd"]).groupby("did"):
    cl, last = [], None
    for _, r in g.iterrows():
        if last is not None and (r.dd - last).days <= 300:
            cl[-1].append(r)
        else:
            cl.append([r])
        last = r.dd
    for c in cl:
        c = pd.DataFrame(c)
        best = c.sort_values(["rk", "dd"]).iloc[0]
        # with several exact dates (two rounds) keep the first round
        ex = c[c.precision == "exact"]
        d = ex.d.min() if len(ex) else best.d
        if not len(ex) and best.precision == "planned" and (c.precision == "wave").any():
            best = c[c.precision == "wave"].iloc[0]       # a simultaneous-wave date beats a planned one
            d = best.d
        rows.append(dict(did=b, election_date=d, year=int(best.year if pd.isna(d) else d.year),
                         precision=best.precision, sources=",".join(sorted(set(c.source))), inferred=0))
E = pd.DataFrame(rows)
# conflicts: an election seen only on Wikipedia (lists before 2015 or article titles) within 3 years of an election in
# an official source (MB, KPU, hand-collected) is dropped; 2020/2024 Wikipedia lists are the only source for those waves
# source tiers: 1 = actual results (MB, KPU result files), the KPU wave assignment, and the Wikipedia lists of the
# 2020 and 2024 waves (the only list for those waves; they include re-runs such as Makassar 2020 after the 2018 vote
# was won by the empty box); 2 = KPU AMJ lists (planned), hand-collected additions; 3 = other Wikipedia lists and
# article titles.
# An election seen only in a lower tier within 3 years of an election in a higher tier is dropped (the planned date of
# a postponed election, a mis-dated list entry); the KPU wave assignment is not used for districts formed in 2013-2014
# (Muna Barat, Buton Tengah, Buton Selatan), whose first election came in 2017, not in the wave KPU lists.
T1 = re.compile(r"MB|KPU20\d\d|KPU2010txt|KPUamjwave|wiki2020|wiki2024")
T2 = re.compile(r"KPUamj20\d\d|missing_xlsx")
E["tier"] = np.where(E.sources.str.contains(T1), 1, np.where(E.sources.str.contains(T2), 2, 3))
drop = []
for b, g in E.groupby("did"):
    for i, r in g.iterrows():
        hi = g[g.tier < r.tier]
        if (hi.year.sub(r.year).abs() < 3).any():
            drop.append(i)
log.info(f"dropped lower-tier elections that conflict with a higher-tier source: {len(drop)}")
E = E.drop(index=drop)
# two year-only records of one district within 2 years are one election seen in two lists: keep the later
E = E.sort_values(["did", "year"])
yo = (E.precision == "year") & (E.groupby("did").year.shift(-1).sub(E.year) < 2) & (E.groupby("did").precision.shift(-1) == "year")
log.info(f"merged year-only duplicates: {int(yo.sum())}")
E = E[~yo]
# re-runs (pemungutan suara ulang, usually ordered by the Constitutional Court): a result-file election < 2 years after
# the previous one
E = E.sort_values(["did", "year", "election_date"])
E["revote"] = ((E.groupby("did").year.diff() < 2) & (E.tier == 1)).astype(int)


# ── fill gaps from the term rule ────────────────────────────────────────────
def next_wave(d: pd.Timestamp, y: int, aceh: bool) -> int | None:
    """Simultaneous wave in which a head elected at d (year y) is replaced."""
    if aceh:
        return {2006: 2012, 2007: 2012, 2012: 2017, 2017: 2024}.get(y)
    if y == 2010 or (y == 2011 and pd.notna(d) and d.month <= 2):
        return 2015
    if y in (2011, 2012):
        return 2017
    if y in (2013, 2014):
        return 2018
    if y in (2015, 2016):
        return 2020
    if y in (2017, 2018, 2020):
        return 2024
    return None


X2 = X.set_index("did")
pred_ok, pred_n, add_rows = 0, 0, []
for b, g in E.sort_values("election_date").groupby("did"):
    aceh = str(b).startswith("11")
    ys = list(g.year)
    for _, r in g[g.revote == 0].iterrows():
        w = next_wave(r.election_date, r.year, aceh)
        if w is None:
            continue
        later = [y for y in ys if y > r.year]
        if later:
            pred_n += 1
            pred_ok += later[0] == w
        elif w <= 2024:
            add_rows.append(dict(did=b, election_date=pd.Timestamp(WAVES.get(w, date(w, 7, 1))), year=w,
                                 precision="wave" if w in WAVES else "year", sources="rule", inferred=1, revote=0))
    # first-generation gap: elected 2005-2008, next seen only in a wave year -> a 2010-2013 election is missing
    g05 = [y for y in ys if 2005 <= y <= 2009]
    if g05 and not [y for y in ys if 2010 <= y <= 2014] and [y for y in ys if y >= 2015]:
        y1 = g05[-1] + 5
        add_rows.append(dict(did=b, election_date=pd.NaT, year=y1, precision="year", sources="rule5y",
                             inferred=1, revote=0))
log.info(f"term rule vs observed next election: {pred_ok}/{pred_n} ({100 * pred_ok / max(pred_n, 1):.1f}%) agree")
E = pd.concat([E, pd.DataFrame(add_rows)], ignore_index=True).sort_values(["did", "year"])
E = E.drop_duplicates(["did", "year"])
E = E.merge(X2[["name_2024", "type", "bps_2005", "bps_2024", "Established_Date"]].rename(
    columns={"name_2024": "district", "Established_Date": "established"}), left_on="did", right_index=True)
E["bps_2005"] = E.bps_2005.astype(int)

# ── QA ──────────────────────────────────────────────────────────────────────
qa = []
kw = R[R.source == "KPUamjwave"].groupby("did").year.first()
ow = E[E.year.isin([2015, 2016, 2017, 2018]) & ~E.sources.fillna("").str.fullmatch("KPUamjwave")].groupby("did").year.first()
both = kw.index.intersection(ow.index)
qa.append(f"KPU wave assignment (Gelombang I/II/III) vs other sources: {int((kw[both] == ow[both]).sum())} of {len(both)} "
          f"districts agree; KPU-only wave elections: {len(kw.index.difference(ow.index))}")
dis = [(X2.loc[b, "name_2024"], int(kw[b]), int(ow[b])) for b in both if kw[b] != ow[b]]
qa.append("disagreements (district, KPU wave, other source year): " + "; ".join(f"{a}:{b}:{c}" for a, b, c in dis))
obs = E[E.inferred == 0]
bench = {2005: 206, 2006: 71, 2007: 35, 2008: 142, 2010: 217, 2011: 82, 2012: 74, 2013: 136}
yc = obs.groupby("year").size()
qa.append("observed elections per year (Kemendagri kab+kota benchmark; 2008 benchmark = 2008+2009):")
for y in range(2005, 2025):
    if y in yc or y in bench:
        qa.append(f"  {y}: {int(yc.get(y, 0)) + (int(yc.get(2009, 0)) if y == 2008 else 0)}"
                  + (f" / {bench[y]}" if y in bench else ""))
qa.append(f"inferred elections added: {int(E.inferred.sum())} ({E[E.inferred == 1].sources.value_counts().to_dict()})")
qa.append(f"precision: {E.precision.value_counts().to_dict()}")
ex = E.sort_values(["did", "year"]).groupby("did").year.apply(list)
qa.append(f"districts with any election: {len(ex)} of {len(X)}; without: "
          + ", ".join(X[~X.did.isin(ex.index)].name_2024.tolist()))
qa.append(f"re-runs flagged: {int(E.revote.sum())}")
gaps = E[E.revote == 0].sort_values(["did", "year"]).groupby("did").year.diff()
qa.append(f"gap between consecutive elections (years): {gaps.value_counts().sort_index().to_dict()}")
qa.append(f"unmatched source names ({len(unmatched)}): " + "; ".join(f"{s}:{n}:{y}" for s, n, y in unmatched[:120]))
for l in qa:
    log.info(l)
(ROOT / "3. temp" / "pilkada_schedule_qa.txt").write_text("\n".join(qa) + "\n")
op = ROOT / "4. cleandata" / "pilkada_district_schedule.csv"
E["election_date"] = pd.to_datetime(E.election_date).dt.strftime("%Y-%m-%d")
E[["did", "bps_2024", "district", "type", "bps_2005", "established", "election_date", "year", "precision", "sources",
   "inferred", "revote"]].to_csv(op, index=False)
log.info(f"saved {op}: {len(E):,} elections, {E.did.nunique()} districts")
