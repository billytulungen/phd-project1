"""10_bnpb_kab_year.py (2026-10-05)
District-year disaster impact panel from BNPB "Statistik Bencana Menurut Wilayah" (one sheet per province and year,
downloaded by gis/07b_bnpb_download.py). All hazards are summed in these tables (no split by type), so in a
district hit by a strong earthquake the figures for that year are a proxy for earthquake damage and relief needs.

Columns per district (questionnaire numbering in the sheet): (3) events, (4) dead, (5) missing, (6) injured,
(7) affected, (8) displaced, (9)-(12) houses heavily / moderately / lightly damaged / flooded, (13)-(16) damaged
education, health, worship and public facilities. District code = first 4 digits of the "kode. NAMA" label (BNPB
uses BPS codes of the year of the table).

Input : 00. input/bnpb/datakejadian2000/*.csv (datastore copies), 00. input/bnpb/jumlah-kejadian-dan-dampak-
        bencana-tahun-YYYY/stat_by_wil_PP_YYYY.xlsx
Output: 4. cleandata/bnpb_kab_year.csv (kab4, kab_name, year, events, dead, missing, injured, affected, displaced,
        house_heavy, house_moderate, house_light, house_flooded, fac_edu, fac_health, fac_worship, fac_public)
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
IN = ROOT / "00. input" / "bnpb"
COLS = ["events", "dead", "missing", "injured", "affected", "displaced", "house_heavy", "house_moderate",
        "house_light", "house_flooded", "fac_edu", "fac_health", "fac_worship", "fac_public"]


def parse(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Rows whose second cell looks like '3201. BOGOR' are districts; the rest are headers and totals."""
    out = []
    for r in df.itertuples(index=False):
        lab = str(r[1]).strip()
        m = re.match(r"^(\d{4})\.?\s*(.+)$", lab)
        if not m:
            continue
        # counts are written with thousands separators ("4,143"); a plain to_numeric turns them into missing
        raw = pd.Series([str(v).replace(",", "").strip() for v in r[2:16]])
        vals = pd.to_numeric(raw, errors="coerce").fillna(0).tolist()
        out.append([m.group(1), m.group(2).strip(), year] + vals)
    return pd.DataFrame(out, columns=["kab4", "kab_name", "year"] + COLS)


frames = []
for d in sorted(IN.glob("jumlah-kejadian-dan-dampak-bencana-tahun-*")) + [IN / "datakejadian2000"]:
    year = 2000 if d.name == "datakejadian2000" else int(d.name[-4:])
    for f in sorted(d.glob("stat_by_wil_*")):
        if f.suffix == ".xlsx":
            df = pd.read_excel(f, header=None, dtype=str)
        else:                                # datastore copy: header row is (1)..(16), data start at row 1
            df = pd.read_csv(f, dtype=str)
            df = pd.concat([df.columns.to_frame().T, df], ignore_index=True)
        frames.append(parse(df, year))
P = pd.concat(frames, ignore_index=True)
dup = P.duplicated(["kab4", "year"]).sum()
P = P.groupby(["kab4", "year"], as_index=False).agg({"kab_name": "first", **{c: "sum" for c in COLS}})
op = ROOT / "4. cleandata" / "bnpb_kab_year.csv"
P.to_csv(op, index=False)
print(f"duplicate district-years summed: {dup}")
print(P.groupby("year").agg(districts=("kab4", "nunique"), events=("events", "sum"), dead=("dead", "sum"),
                            house_heavy=("house_heavy", "sum")).to_string())
print(f"saved {op}: {len(P):,} district-years")
