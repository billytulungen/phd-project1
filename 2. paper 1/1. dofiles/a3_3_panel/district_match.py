"""district_match.py (2026-10-06)
Match district (kabupaten/kota) names from outside sources to the district list of 00. input/district_crosswalk.dta.
Used by 18_pilkada_schedule.py, 20_district_panel_a3.py.

norm(name) -> (type, key): type 'kab', 'kota', 'prov' or None (from the name prefix), key = lower-case letters and
digits after the prefix, with common abbreviations expanded and spelling variants aliased.
match(name, type=None) -> did: the district id (2014 BPS code; 2024 code for districts formed after 2014), matching
on every name a district has carried since 1970. A name shared by a parent and its later child goes to the district
carrying it in 2024, otherwise to the earliest-established (the parent). Unmatched names try the other type (sources
mislabel kota/kab), then a close match (difflib ratio >= 0.9) within type.
X: the district list (did, bps_2024, bps_2005, type, name_*, Established_Date); DKI administrative cities excluded.
"""
import difflib
import logging
import re
from pathlib import Path

import numpy as np
import pandas as pd

log = logging.getLogger(__name__)
ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")

ALIAS = {"simeuleu": "simeulue", "bireun": "bireuen", "bierenu": "bireuen", "bieureun": "bireuen",
         "padangsidimpuan": "padangsidempuan", "tolitoli": "tolitoli", "pangkalpinang": "pangkalpinang",
         "pekanbaru": "pekanbaru", "palangkaraya": "palangkaraya", "baubau": "baubau", "parepare": "parepare",
         "tanjungbalai": "tanjungbalai", "banjarbaru": "banjarbaru", "lubuklinggau": "lubuklinggau",
         "fakfak": "fakfak", "pakpakbharat": "pakpakbharat", "tobasamosir": "toba", "tobasa": "toba",
         "kepulauansiau tagulandangbiaro": "siautagulandangbiaro", "kepulauansiautagulandangbiaro": "siautagulandangbiaro",
         "sitaro": "siautagulandangbiaro", "kepulauantalaud": "talaud",
         "sangihetalaud": "kepulauansangihe", "kepulauanselayar": "selayar", "selayar": "selayar",
         "bolaangmongondowtimur": "bolaangmongondowtimur", "kotabaru": "kotabaru", "tanatidung": "tanatidung",
         "batubara": "batubara", "labuhanbatu": "labuhanbatu", "labuanbatu": "labuhanbatu",
         "mukomuko": "mukomuko", "tulangbawang": "tulangbawang", "tanggamus": "tanggamus",
         "kutaikartanegara": "kutaikartanegara", "kutaikertanegara": "kutaikartanegara", "pasirpaser": "paser",
         "pasir": "paser", "pasangkayu": "mamujuutara", "mamujuutarapasangkayu": "mamujuutara",
         "kotawaringinbarat": "kotawaringinbarat", "baritokuala": "baritokuala", "ogankomeringulu": "ogankomeringulu",
         "muaraenim": "muaraenim", "pagaralam": "pagaralam", "sorongselatan": "sorongselatan",
         "irianjayabarat": "papuabarat", "jayapura": "jayapura", "tojounauna": "tojounauna", "tojo": "tojounauna",
         "tidore": "tidorekepulauan", "tidorekepulauan": "tidorekepulauan", "kepulauanmeranti": "kepulauanmeranti",
         "meranti": "kepulauanmeranti", "gunungsitoli": "gunungsitoli", "labuhanbatuutara": "labuhanbatuutara",
         "labuhanbatuselatan": "labuhanbatuselatan", "humbanghasundutan": "humbanghasundutan",
         "tapanulitengah": "tapanulitengah", "siak": "siak", "dharmasraya": "dharmasraya",
         "limapuluhkota": "limapuluhkota", "50kota": "limapuluhkota", "limapuluhkoto": "limapuluhkota",
         "pesisirselatan": "pesisirselatan", "tanjungjabungtimur": "tanjungjabungtimur",
         "tanjabtimur": "tanjungjabungtimur", "tanjabbarat": "tanjungjabungbarat", "bangkaselatan": "bangkaselatan",
         "kepulauananambas": "kepulauananambas", "anambas": "kepulauananambas", "sumbawabarat": "sumbawabarat",
         "manggaraibarat": "manggaraibarat", "toraja": "tanatoraja", "tanahtoraja": "tanatoraja",
         "sangatta": "kutaitimur", "gowa": "gowa", "maluku tenggara barat": "kepulauantanimbar",
         "malukutenggarabarat": "kepulauantanimbar", "kepulauantanimbar": "kepulauantanimbar",
         "toraja utara": "torajautara", "pohuwato": "pohuwato", "boalemo": "boalemo", "bonebolango": "bonebolango",
         "padanglawasutara": "padanglawasutara", "paluta": "padanglawasutara", "palas": "padanglawas",
         "mempawah": "pontianak", "sijunjung": "sawahluntosijunjung", "kepulauanyapen": "yapenwaropen",
         "yapen": "yapenwaropen", "pulaumorotai": "morotai", "baru": "kotabaru", "pangkep": "pangkajenekepulauan",
         "pangkajene": "pangkajenekepulauan", "sidrap": "sidenrengrappang", "tator": "tanatoraja",
         "torut": "torajautara", "lutim": "luwutimur", "lutra": "luwuutara", "okuselatan": "ogankomeringuluselatan",
         "okutimur": "ogankomeringulutimur", "janeponto": "jeneponto", "panajampasut": "penajampaserutara",
         "pahuwato": "pohuwato", "membramotengah": "mamberamotengah", "bolmongutara": "bolaangmongondowutara",
         "pdgpanjang": "padangpanjang", "tengerang": "tangerang", "solo": "surakarta",
         "kepmentawai": "kepulauanmentawai", "kepsangihe": "kepulauansangihe", "pelelawan": "pelalawan",
         "kepulauansangihetalaud": "kepulauansangihe", "acehpidie": "pidie", "kepulauantidore": "tidorekepulauan", "sangihe": "kepulauansangihe", "kotasabang": "sabang", "bovendigul": "bovendigoel", "penukalabablematangilirutara": "penukalabablematangilir",
         "kepulauanaru": "kepulauanaru", "kepulauanmeranti": "kepulauanmeranti"}
PROVINCES = {"aceh", "nanggroeacehdarussalam", "nad", "sumaterautara", "sumaterabarat", "riau", "jambi",
             "sumateraselatan", "bengkulu", "lampung", "kepulauanbangkabelitung", "bangkabelitung", "kepulauanriau",
             "dkijakarta", "jakarta", "jawabarat", "jawatengah", "diyogyakarta", "daerahistimewayogyakarta",
             "jawatimur", "banten", "bali", "nusatenggarabarat", "nusatenggaratimur", "kalimantanbarat",
             "kalimantantengah", "kalimantanselatan", "kalimantantimur", "kalimantanutara", "sulawesiutara",
             "sulawesitengah", "sulawesiselatan", "sulawesitenggara", "gorontalo", "sulawesibarat", "maluku",
             "malukuutara", "papua", "papuabarat", "irianjayabarat"}


def norm(s: str) -> tuple[str | None, str]:
    """(type, key): type 'kab', 'kota', 'prov' or None; key lower-case letters and digits only."""
    s = str(s).lower()
    for a, b in [(r"\bkep\.?\s", "kepulauan "), (r"\bsltn\b", "selatan"), (r"\btnj\.?\s", "tanjung "),
                 (r"\bpd\.\s", "padang "), (r"\bbolmong\b", "bolaang mongondow"), (r"\bwarofen\b", "waropen"),
                 (r"\bmembramo\b", "mamberamo"), (r"\bbegadai\b", "bedagai"), (r"\bpenungkal\b", "penukal"),
                 (r"\bkab\.?\s+kep\.?\s", "kab. kepulauan "), (r"\s+kep\.?\s*$", " kepulauan")]:
        s = re.sub(a, b, s)
    s = re.sub(r"\(.*?\)|\*.*|putaran.*|akan dilakukan.*|^\s*dan wakil (bupati|wali ?kota)\s*", " ", s)
    if re.match(r"^\s*dan wakil", str(s)):
        s = ""
    t = None
    if re.match(r"^\s*(provinsi|prov\.|gubernur)", s):
        t = "prov"
    elif re.match(r"^\s*(kota|kotamadya|wali ?kota|walikota|pemilihan walikota)\b", s):
        t = "kota"
    elif re.match(r"^\s*(kabupaten|kab\b|kab\.|bupati|pemilihan bupati)", s):
        t = "kab"
    s = re.sub(r"^\s*(provinsi|prov\.|gubernur|kota administrasi|kotamadya|kota|wali ?kota|walikota|kabupaten|kab\.?"
               r"|bupati|pemilihan (bupati|walikota|wali kota))\b\.?", " ", s)
    k = re.sub(r"[^a-z0-9]", "", s)
    k = ALIAS.get(k, k)
    if t is None and k in PROVINCES:
        t = "prov"
    return t, k




# ── district master ─────────────────────────────────────────────────────────
X = pd.read_stata(ROOT / "00. input" / "district_crosswalk.dta")
X = X[~X.name_2024.astype(str).str.startswith("Prov")].copy()
X["type"] = np.where(X.name_2024.str.lower().str.startswith("kota"), "kota", "kab")
X = X[~X.name_2024.str.contains(r"Adm\.|Jakarta", regex=True)].copy()   # DKI administrative cities: heads appointed
# district id: the 2014 code. bps_2024 is not unique (after the 2022 Papua split the crosswalk gives Papua districts
# 91xx codes that Papua Barat districts also carry), districts formed after 2014 keep their 2024 code
X["did"] = np.where(X.bps_2014.notna(), X.bps_2014, X.bps_2024).astype(int)
assert X.did.is_unique, X[X.did.duplicated(keep=False)][["name_2024", "did"]]
X["bps_2024"] = X.bps_2024.astype(int)
keys = {}
for _, r in X.iterrows():
    for c in [c for c in X.columns if c.startswith("name_")]:
        if pd.isna(r[c]) or str(r[c]).startswith("Prov"):
            continue
        t, k = norm(r[c])
        t = t or r.type
        if t == r.type:
            keys.setdefault((t, k), set()).add(r.did)
amb = {k: v for k, v in keys.items() if len(v) > 1}
log.info(f"districts {len(X)}; name keys {len(keys)}; ambiguous keys (parent and child shared a name) {len(amb)}")
# a key shared by a parent and its later child belongs to the district that carries the name in 2024
for k, v in amb.items():
    own = [b for b in v if norm(X.loc[X.did == b, "name_2024"].iloc[0])[1] == k[1]]
    if not own:   # an old name shared by a parent and its children: the earliest-established district is the parent
        est = X[X.did.isin(v)].sort_values("Established_Date")
        own = est.did.tolist()
    keys[k] = set(own[:1])
KEYS = {k: next(iter(v)) for k, v in keys.items() if len(v) == 1}
CHOICES = {t: [k for (tt, k) in KEYS if tt == t] for t in ("kab", "kota")}


def match(name: str, typ: str | None = None) -> int | None:
    t, k = norm(name)
    t = typ or t
    if t == "prov" or not k:
        return None
    order = [t, {"kab": "kota", "kota": "kab"}[t]] if t else ["kab", "kota"]   # sources sometimes mislabel the type
    for tt in order:
        if (tt, k) in KEYS:
            return KEYS[(tt, k)]
    for tt in order[:1]:
        hit = difflib.get_close_matches(k, CHOICES[tt], n=1, cutoff=0.9)
        if hit:
            return KEYS[(tt, hit[0])]
    return None

