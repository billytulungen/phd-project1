"""
q37_butir_semua.py  (v2_fable; deviation D154, logged BEFORE this code; EXPLORATORY)
------------------
Battery of village-level mechanism items from the PODES village questionnaire, waves 2011-2024, mapped from the
layouts and questionnaires (three read-only mapping passes, 30 Nov 2026) and checked against the column names of the
data files. Families: K1 public goods, K2 governance, K3 local economy, K4 information, K5 disaster response,
K6 environment/settlement, K7 first stage and placebo. Items already built elsewhere (q25, q27, q28, q33, q35) are not
repeated. Binary items x100; counts asinh; packed codes (1/2, 3/4, 5/6, 7/8) read as odd = yes, even = no.
Selection rule (D154): an item enters only if it exists in all of 2018, 2021, 2024 and at least 3 waves in total;
an item-wave whose columns are missing is dropped and recorded (never silently repaired).
Output: 4. cleandata/q37_butir_semua.parquet (restricted; wave, code, items); 5. output/tables/q37/q37_{kode,cakupan,
        katalog,cek}.csv; 2. log/q37_butir_semua.log
Run   : /Users/billytulungen/gis-env/bin/python3 -I "1. dofiles/q37_butir_semua.py"
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p73_umum as U  # noqa: E402

K = U.K
V2 = HERE.parent
ROOT = V2.parent
CLEAN, TAB = V2 / "4. cleandata", V2 / "5. output/tables"
OUT = TAB / "q37"
OUT.mkdir(parents=True, exist_ok=True)
log = K.get_log("q37_butir_semua")
log.info("# q37 started (D154)")
spec = importlib.util.spec_from_file_location("bersih02a", ROOT / "1. dofiles/indonesia/02_podes/02a_bersih_podes.py")
A2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A2)
CEK = []
W5 = [2011, 2014, 2018, 2021, 2024]


def cek(nama, nilai, lolos):
    CEK.append(dict(cek=nama, nilai=str(nilai), lolos=bool(lolos)))
    log.info(f"CHECK {nama}: {nilai} -> {'OK' if lolos else 'FAILED'}")
    assert lolos, nama


def num(s):
    return pd.to_numeric(s, errors="coerce")


def yes(s, y, n):
    """100 if code in y, 0 if in n, else missing."""
    s = num(s)
    return pd.Series(np.where(s.isin(y), 100.0, np.where(s.isin(n), 0.0, np.nan)), index=s.index)


def odd(s):
    """Packed binary: odd = yes, even = no (1/2, 3/4, 5/6, 7/8)."""
    return yes(s, [1, 3, 5, 7], [2, 4, 6, 8])


def tot(d, cols):
    """Sum of counts; missing if any column missing."""
    X = d[cols].apply(num)
    return X.sum(axis=1).where(X.notna().all(axis=1))


def ash(d, cols):
    return np.arcsinh(tot(d, cols))


def pos(d, cols):
    t = tot(d, cols)
    return (100.0 * (t > 0)).where(t.notna())


def any_yes(d, cols, y=(1,), n=(2,)):
    X = pd.concat([yes(d[c], list(y), list(n)) for c in cols], axis=1)
    return X.max(axis=1).where(X.notna().all(axis=1))


def ada_k2(d, k2):
    """2011/2014 health/finance existence column (Ada 1 / Tidak 2)."""
    return yes(d[k2], [1], [2])


# ITEM -> (family, prediction note, {wave: (columns, function of d)})
L = {}


def item(name, fam, pred, spec_):
    L[name] = (fam, pred, spec_)


# ── K1 public goods: education (counts of schools, public + private) ──────────────────────────────────────────
def sch(rows11, rows14, rows18, rows21):
    s = {2011: [f"r701{r}k{k}" for r in rows11 for k in (2, 3)], 2014: [f"r701{r}_k{k}" for r in rows14 for k in (2, 3)],
         2018: [f"r701{r}k{k}" for r in rows18 for k in (2, 3)], 2021: [f"r701{r}k{k}" for r in rows21 for k in (2, 3)],
         2024: [f"r701{r}k{k}" for r in rows21 for k in (2, 3)]}
    return {w: (c, (lambda c_: lambda d: ash(d, c_))(c)) for w, c in s.items()}


item("sekolah_sd_n", "K1 pendidikan", "ambigu", sch("b", "b", "c", "de"))
item("sekolah_smp_n", "K1 pendidikan", "ambigu", sch("c", "c", "d", "fg"))
item("sekolah_sma_n", "K1 pendidikan", "ambigu", sch("de", "de", "ef", "hij"))


# ── K1 public goods: health facilities (exists) ────────────────────────────────────────────────────────────────
def fas(r11, r14, r18):
    """r11/r14: rows with Ada(1)/Tidak(2) in K2 (any of the rows = yes); r18: rows whose K2 is a count (sum > 0)."""
    s = {2011: [f"r704{r}k2" for r in r11], 2014: [f"r704{r}_k2" for r in r14]}
    out = {w: (c, (lambda c_: lambda d: any_yes(d, c_))(c)) for w, c in s.items()}
    for w in (2018, 2021, 2024):
        c = [f"r704{r}k2" for r in r18]
        out[w] = (c, (lambda c_: lambda d: pos(d, c_))(c))
    return out


item("kes_puskesmas", "K1 kesehatan", "ambigu", fas("d", "cd", "cd"))
item("kes_pustu", "K1 kesehatan", "ambigu", fas("e", "e", "e"))
item("kes_poliklinik", "K1 kesehatan", "ambigu", fas("c", "f", "f"))
item("kes_praktik_dokter", "K1 kesehatan", "ambigu", fas("f", "g", "g"))
item("kes_praktik_bidan", "K1 kesehatan", "ambigu", fas("g", "h", "i"))
item("kes_poskesdes", "K1 kesehatan", "ambigu", fas("h", "i", "j"))
item("kes_polindes", "K1 kesehatan", "ambigu", fas("i", "j", "k"))
item("kes_apotek", "K1 kesehatan", "ambigu", fas("k", "l", "l"))
item("nakes_dokter_n", "K1 kesehatan", "ambigu",
     {2011: (["r707a1", "r707a2"], lambda d: ash(d, ["r707a1", "r707a2"]))} |
     {w: (["r706a1", "r706a2"], lambda d: ash(d, ["r706a1", "r706a2"])) for w in W5[1:]})
item("nakes_bidan_n", "K1 kesehatan", "ambigu",
     {2011: (["r707c"], lambda d: ash(d, ["r707c"]))} | {w: (["r706c"], lambda d: ash(d, ["r706c"])) for w in W5[1:]})
item("posyandu_bulanan_n", "K1 kesehatan", "ambigu",
     {2011: (["r705b"], lambda d: ash(d, ["r705b"])), 2014: (["r705a"], lambda d: ash(d, ["r705a"])),
      2018: (["r705a"], lambda d: ash(d, ["r705a"])), 2021: (["r705b"], lambda d: ash(d, ["r705b"])),
      2024: (["r705b"], lambda d: ash(d, ["r705b"]))})

# ── K1 public goods: water, sanitation, waste, energy, services ───────────────────────────────────────────────
JAM = {2011: "r504", 2014: "r504", 2018: "r505a", 2021: "r505a", 2024: "r506a"}
item("jamban_sendiri", "K1 sanitasi", "ambigu", {w: ([c], (lambda c_: lambda d: yes(d[c_], [1], [2, 3, 4]))(c)) for w, c in JAM.items()})
item("bab_bukan_jamban", "K1 sanitasi", "ambigu", {w: ([c], (lambda c_: lambda d: yes(d[c_], [4], [1, 2, 3]))(c)) for w, c in JAM.items()})
item("air_minum_ledeng", "K1 sanitasi", "ambigu",
     {2011: (["r713a"], lambda d: yes(d.r713a, [2], [1, 3, 4, 5, 6, 7, 8])),
      2014: (["r507a"], lambda d: yes(d.r507a, [2, 3], [1, 4, 5, 6, 7, 8, 9])),
      2018: (["r507a"], lambda d: yes(d.r507a, [3, 4], [1, 2, 5, 6, 7, 8, 9, 10])),
      2021: (["r507a"], lambda d: yes(d.r507a, [3, 4], [1, 2, 5, 6, 7, 8, 9, 10])),
      2024: (["r508a"], lambda d: yes(d.r508a, [3, 4], [1, 2, 5, 6, 7, 8, 9, 10]))})
item("sampah_diangkut", "K1 sanitasi", "ambigu",
     {2011: (["r505a"], lambda d: yes(d.r505a, [1], [2, 3, 4, 5])), 2014: (["r505a"], lambda d: yes(d.r505a, [1], [2, 3, 4, 5])),
      **{w: (["r504b"], lambda d: yes(d.r504b, [1], [2, 3, 4, 5])) for w in (2018, 2021, 2024)}})
item("tps_ada", "K1 sanitasi", "ambigu",
     {2011: (["r505b"], lambda d: yes(d.r505b, [1], [2])), 2014: (["r505b"], lambda d: yes(d.r505b, [1], [2])),
      **{w: (["r504c"], lambda d: yes(d.r504c, [1, 2], [3])) for w in (2018, 2021, 2024)}})
item("pangsa_kel_pln", "K1 energi", "ambigu",
     {w: (["r501a1", "r501a2", "r501b"],
          lambda d: (100 * num(d.r501a1) / tot(d, ["r501a1", "r501a2", "r501b"]).replace(0, np.nan))) for w in W5[1:]})
item("masak_gas", "K1 energi", "ambigu",
     {2011: (["r503"], lambda d: yes(d.r503, [1, 2], [3, 4, 5])), 2014: (["r503"], lambda d: yes(d.r503, [1, 2], [3, 4, 5])),
      2018: (["r503b"], lambda d: yes(d.r503b, [1, 2, 3], [4, 5, 6])),
      **{w: (["r503b"], lambda d: yes(d.r503b, [2, 3, 4, 5], [1, 6, 7, 8, 9, 10, 11])) for w in (2021, 2024)}})
item("kantor_pos", "K1 layanan", "turun = isolasi",
     {2011: (["r1010a"], lambda d: yes(d.r1010a, [1], [2])), 2014: (["r1008a"], lambda d: yes(d.r1008a, [1], [2])),
      **{w: (["r1007a"], lambda d: yes(d.r1007a, [1, 2, 3], [4])) for w in (2018, 2021, 2024)}})
item("angkutan_trayek", "K1 layanan", "turun = isolasi",
     {w: (["r1001c1"], lambda d: yes(d.r1001c1, [1], [2, 3])) for w in W5[1:]})

# ── K2 governance and state ─────────────────────────────────────────────────────────────────────────────────────
item("kantor_desa_ada", "K2 tata kelola", "naik",
     {2011: (["r302b"], lambda d: yes(d.r302b, [1, 2], [3])), 2014: (["r306a"], lambda d: yes(d.r306a, [1, 2], [3])),
      **{w: (["r306a"], lambda d: yes(d.r306a, [1], [2])) for w in (2018, 2021, 2024)}})
item("bpd_ada", "K2 tata kelola", "naik",
     {2011: (["r303a"], lambda d: yes(d.r303a, [1], [2])), 2014: (["r302"], lambda d: yes(d.r302, [1], [2])),
      2018: (["r302a"], lambda d: yes(d.r302a, [1], [2])), 2021: (["r1603a"], lambda d: yes(d.r1603a, [1], [2])),
      2024: (["r1603a"], lambda d: yes(d.r1603a, [1], [2]))})
KAD = {2011: ("r1501ak2", "r1501ak5"), 2014: ("r1601a_k", "r1601a_2"), 2018: ("r1701ak2", "r1701ak5"),
       2021: ("r1601ak2", "r1601ak5"), 2024: ("r1601a_k2", "r1601a_k5")}
item("kades_sma", "K2 tata kelola", "naik",
     {w: ([a, e], (lambda a_, e_: lambda d: yes(d[e_], [5, 6, 7, 8, 9], [1, 2, 3, 4]).where(num(d[a_]) == 1))(a, e))
      for w, (a, e) in KAD.items()})
item("perangkat_n", "K2 tata kelola", "naik",
     {2018: ([f"r1702{c}" for c in "abcd"], lambda d: ash(d, [f"r1702{c}" for c in "abcd"])),
      **{w: ([f"r1602{c}" for c in "abcd"], lambda d: ash(d, [f"r1602{c}" for c in "abcd"])) for w in (2021, 2024)}})
item("rpjmdes_ada", "K2 tata kelola", "naik",
     {2018: (["r1405a1"], lambda d: yes(d.r1405a1, [1], [2])), 2021: (["r1403a1"], lambda d: yes(d.r1403a1, [1], [2])),
      2024: (["r1404a1"], lambda d: yes(d.r1404a1, [1], [2]))})
item("rkpdes_ada", "K2 tata kelola", "naik",
     {2018: (["r1405b"], lambda d: odd(d.r1405b)), 2021: (["r1403b"], lambda d: odd(d.r1403b)),
      2024: (["r1404b"], lambda d: odd(d.r1404b))})
item("sid_ada", "K2 tata kelola", "naik",
     {2018: (["r1403a"], lambda d: yes(d.r1403a, [1, 2], [3])), 2021: (["r1401a"], lambda d: yes(d.r1401a, [1, 2], [3])),
      2024: (["r1401a"], lambda d: yes(d.r1401a, [1, 2], [3]))})
item("kerjasama_desa", "K2 tata kelola", "naik",
     {2018: (["r1406a"], lambda d: odd(d.r1406a)), 2021: (["r1404a"], lambda d: odd(d.r1404a)),
      2024: (["r1405a"], lambda d: odd(d.r1405a))})
item("pendamping_aktif", "K2 tata kelola", "naik",
     {2018: (["r1407"], lambda d: yes(d.r1407, [1], [2, 3])), 2021: (["r1405"], lambda d: yes(d.r1405, [1], [2, 3])),
      2024: (["r1406"], lambda d: yes(d.r1406, [1], [2, 3]))})


# ── K3 local economy ────────────────────────────────────────────────────────────────────────────────────────────
def cnt(c11, c14, c18, c21, c24):
    s = {2011: c11, 2014: c14, 2018: c18, 2021: c21, 2024: c24}
    return {w: (c, (lambda c_: lambda d: ash(d, c_))(c)) for w, c in s.items()}


item("toko_kelontong_n", "K3 ekonomi", "kontraksi = melawan biaya peluang",
     cnt(["r1208"], ["r1207"], ["r1206f1k2"], ["r1207jk2"], ["r1209jk2"]))
item("warung_makan_n", "K3 ekonomi", "sama", cnt(["r1209"], ["r1208"], ["r1206hk2"], ["r1207gk2"], ["r1209gk2"]))
item("restoran_n", "K3 ekonomi", "sama", cnt(["r1210"], ["r1209"], ["r1206gk2"], ["r1207fk2"], ["r1209fk2"]))
item("minimarket_n", "K3 ekonomi", "sama", cnt(["r1207"], ["r1206"], ["r1206ek2"], ["r1207ek2"], ["r1209ek2"]))
item("hotel_penginapan_n", "K3 ekonomi", "sama",
     cnt(["r1211", "r1212"], ["r1210", "r1211"], ["r1206ik2", "r1206jk2"], ["r1207hk2", "r1207ik2"], ["r1209hk2", "r1209ik2"]))
item("imk_n", "K3 ekonomi", "sama",
     cnt([f"r1202{c}" for c in "abcdefgh"], [f"r1201{c}" for c in "abcdefgh"], [f"r1201{c}" for c in "abcdefgh"],
         [f"r1201{c}" for c in "abcdefghijklmnop"], [f"r1201a{i}" for i in range(1, 17)]))
item("bank_umum_ada", "K3 ekonomi", "sama",
     {2011: (["r1215ak2"], lambda d: ada_k2(d, "r1215ak2")),
      2014: (["r1215a_k", "r1215b_k"], lambda d: any_yes(d, ["r1215a_k", "r1215b_k"])),
      2018: (["r1208ak2", "r1208bk2"], lambda d: pos(d, ["r1208ak2", "r1208bk2"])),
      **{w: (["r1205a1", "r1205a2"], lambda d: pos(d, ["r1205a1", "r1205a2"])) for w in (2021, 2024)}})
item("bpr_ada", "K3 ekonomi", "sama",
     {2011: (["r1215bk2"], lambda d: ada_k2(d, "r1215bk2")), 2014: (["r1215c_k"], lambda d: ada_k2(d, "r1215c_k")),
      2018: (["r1208ck2"], lambda d: pos(d, ["r1208ck2"])),
      **{w: (["r1205a3"], lambda d: pos(d, ["r1205a3"])) for w in (2021, 2024)}})
KRE = {2011: "r1214", 2014: "r1214", 2018: "r1207", 2021: "r1208", 2024: "r1207"}
for nm, let in (("kredit_kur", "a"), ("kredit_kkp", "b"), ("kredit_kuk", "c")):
    item(nm, "K3 ekonomi", "sama", {w: ([p + let], (lambda c_: lambda d: odd(d[c_]))(p + let)) for w, p in KRE.items()})
item("sektor_pertanian", "K3 ekonomi", "sama",
     {2011: (["r403a"], lambda d: yes(d.r403a, [1], list(range(2, 8)))),
      2014: (["r404a"], lambda d: yes(d.r404a, [1], list(range(2, 8)))),
      2018: (["r403a"], lambda d: yes(d.r403a, [1], list(range(2, 8)))),
      2021: (["r403a"], lambda d: yes(d.r403a, [1], list(range(2, 18)))),
      2024: (["r403a"], lambda d: yes(d.r403a, [1], list(range(2, 22))))})
item("gizi_buruk_n", "K3 ekonomi", "naik = kesulitan",
     {2018: (["r710"], lambda d: ash(d, ["r710"])), 2021: (["r710"], lambda d: ash(d, ["r710"])),
      2024: (["r709"], lambda d: ash(d, ["r709"]))})


# ── K4 information and communication ──────────────────────────────────────────────────────────────────────────
def tv(d, k2, k3):
    a, b = num(d[k2]), num(d[k3])
    return pd.Series(np.where((a == 1) & (b == 2), 100.0, np.where(a.isin([1, 2]) & b.isin([1, 2]) | (a == 2), 0.0, np.nan)),
                     index=d.index)


item("tv_swasta_tanpa_parabola", "K4 informasi", "turun = koordinasi; naik = Olken",
     {2011: (["r1012b"], lambda d: odd(d.r1012b)),
      2014: (["r1009c_k", "r1009c_0"], lambda d: tv(d, "r1009c_k", "r1009c_0")),
      **{w: (["r1008ck2", "r1008ck3"], lambda d: tv(d, "r1008ck2", "r1008ck3")) for w in (2018, 2021, 2024)}})
item("radio_diterima", "K4 informasi", "sama",
     {w: ([f"r1008{c}k2" for c in "efg"], lambda d: any_yes(d, [f"r1008{c}k2" for c in "efg"])) for w in (2018, 2021, 2024)})
item("warnet_ada", "K4 informasi", "sama",
     {2011: (["r1009"], lambda d: odd(d.r1009)), 2014: (["r1007b"], lambda d: odd(d.r1007b)),
      **{w: (["r1004"], lambda d: odd(d.r1004)) for w in (2018, 2021, 2024)}})
item("telepon_kabel_n", "K4 informasi", "sama",
     {2011: (["r1005a", "r1005b"], lambda d: np.arcsinh(num(d.r1005b).where(num(d.r1005a) == 1, np.where(num(d.r1005a) == 2, 0.0, np.nan)))),
      2014: (["r1003a", "r1003b"], lambda d: np.arcsinh(num(d.r1003b).where(num(d.r1003a) == 1, np.where(num(d.r1003a) == 2, 0.0, np.nan)))),
      **{w: (["r1003a"], lambda d: ash(d, ["r1003a"])) for w in (2018, 2021, 2024)}})
item("hp_mayoritas", "K4 informasi", "sama",
     {w: (["r1003b"], lambda d: yes(d.r1003b, [1], [2, 3])) for w in (2018, 2021, 2024)})
item("internet_kantor_desa", "K4 informasi", "sama",
     {2014: (["r1007a"], lambda d: yes(d.r1007a, [1], [2])),
      **{w: (["r1006b"], lambda d: yes(d.r1006b, [1, 2], [3, 4])) for w in (2018, 2021, 2024)}})
item("komputer_kantor_desa", "K4 informasi", "sama",
     {w: (["r1006a"], lambda d: yes(d.r1006a, [1, 2], [3, 4])) for w in (2018, 2021, 2024)})

# ── K5 disaster response ────────────────────────────────────────────────────────────────────────────────────────
item("perlengkapan_keselamatan", "K5 respons bencana", "naik",
     {2011: (["r603a2"], lambda d: odd(d.r603a2)), 2014: (["r602c"], lambda d: odd(d.r602c)),
      2018: (["r602c"], lambda d: odd(d.r602c)), 2021: (["r604c"], lambda d: odd(d.r604c)),
      2024: (["r604c"], lambda d: odd(d.r604c))})
item("normalisasi_sungai", "K5 respons bencana", "naik",
     {2018: (["r602e"], lambda d: odd(d.r602e)), 2021: (["r604e"], lambda d: odd(d.r604e)),
      2024: (["r604e"], lambda d: odd(d.r604e))})

# ── K6 environment and settlement ───────────────────────────────────────────────────────────────────────────────
item("kumuh_ada", "K6 lingkungan", "naik = tekanan",
     {2011: (["r510a"], lambda d: odd(d.r510a)), 2014: (["r511a"], lambda d: odd(d.r511a)),
      2018: (["r512a"], lambda d: odd(d.r512a)), 2021: (["r512a"], lambda d: odd(d.r512a)),
      2024: (["r513a"], lambda d: odd(d.r513a))})
for nm, let in (("cemar_air", "a"), ("cemar_tanah", "b"), ("cemar_udara", "c")):
    item(nm, "K6 lingkungan", "naik = tekanan",
         {2011: ([f"r511{let}k2"], (lambda c_: lambda d: odd(d[c_]))(f"r511{let}k2")),
          2014: ([f"r512{let}_k2"], (lambda c_: lambda d: odd(d[c_]))(f"r512{let}_k2")),
          2018: ([f"r513{let}k2"], (lambda c_: lambda d: odd(d[c_]))(f"r513{let}k2")),
          2021: ([f"r513{let}k2"], (lambda c_: lambda d: odd(d[c_]))(f"r513{let}k2")),
          2024: ([f"r514{let}_k2"], (lambda c_: lambda d: odd(d[c_]))(f"r514{let}_k2"))})
item("bakar_lahan", "K6 lingkungan", "naik = tekanan",
     {2011: (["r512a"], lambda d: odd(d.r512a)), 2014: (["r513"], lambda d: odd(d.r513)),
      2018: (["r515"], lambda d: odd(d.r515)), 2021: (["r515"], lambda d: odd(d.r515)), 2024: (["r517"], lambda d: odd(d.r517))})
item("galian_c", "K6 lingkungan", "naik = tekanan",
     {2011: (["r513"], lambda d: odd(d.r513)), 2014: (["r514"], lambda d: odd(d.r514)),
      2018: (["r516"], lambda d: odd(d.r516)), 2021: (["r516"], lambda d: odd(d.r516)), 2024: (["r518"], lambda d: odd(d.r518))})


# ── K7 first stage and placebo (disasters reported by the village; windows differ by wave) ─────────────────────
def bencana(n11, let):
    s = {2011: f"r601{n11}k2", 2014: f"r601{let}_k2", 2018: f"r601{let}k2", 2021: f"r601{let}k2", 2024: f"r601{let}k2"}
    return {w: ([c], (lambda c_: lambda d: yes(d[c_], [1], [2]))(c)) for w, c in s.items()}


item("lapor_gempa", "K7 tahap pertama/plasebo", "naik (tahap pertama)", bencana("04", "d"))
item("lapor_longsor", "K7 tahap pertama/plasebo", "boleh naik (dipicu gempa)", bencana("01", "a"))
item("lapor_banjir", "K7 tahap pertama/plasebo", "nol (plasebo)", bencana("02", "b"))
item("lapor_kekeringan", "K7 tahap pertama/plasebo", "nol (plasebo)", bencana("10", "j"))

# ═════ build ═════════════════════════════════════════════════════════════════════════════════════════════════════
log.info(f"items specified: {len(L)}")
V, KODE, KAT = {}, [], []
for w in W5:
    want = sorted({c for _, _, s in L.values() if w in s for c in s[w][0]})
    d = A2.load(w, want)
    have = set(d.columns)
    for c in want:
        if c in have:
            s = num(d[c])
            top = s.value_counts(dropna=False).head(8).to_dict() if s.nunique() <= 12 else \
                {"n": int(s.notna().sum()), "kosong": int(s.isna().sum()), "p50": float(s.median()), "maks": float(s.max())}
            KODE.append(dict(gelombang=w, kolom=c, ringkas=str(top)))
    o = pd.DataFrame(index=d.index)
    for nm, (fam, pred, s) in L.items():
        if w not in s:
            continue
        cols, fn = s[w]
        miss = [c for c in cols if c not in have]
        if miss:
            KAT.append(dict(butir=nm, gelombang=w, status="dibuang: kolom tidak ada", kolom=" ".join(cols), hilang=" ".join(miss)))
            log.warning(f"{w} {nm}: missing columns {miss} -> item-wave dropped")
            continue
        o[nm] = pd.Series(fn(d), index=d.index).astype(float)
        KAT.append(dict(butir=nm, gelombang=w, status="masuk", kolom=" ".join(cols), hilang=""))
    o["wave"] = w
    V[w] = o.reset_index()
V = pd.concat(V.values(), ignore_index=True)
V["code"] = V.code.astype(str).str.zfill(10)
cek("C1 one row per village-wave", int(V.duplicated(["wave", "code"]).sum()), not V.duplicated(["wave", "code"]).any())
KAT = pd.DataFrame(KAT)

# selection rule: present (coverage >= 0.90) in 2018, 2021, 2024 and >= 3 waves in total
ITEMS = [c for c in V.columns if c not in ("wave", "code")]
cov = V.groupby("wave")[ITEMS].apply(lambda x: x.notna().mean()).T
mean = V.groupby("wave")[ITEMS].mean().T
keep, drop = [], {}
DESA_ONLY = {"rpjmdes_ada", "rkpdes_ada", "sid_ada", "kerjasama_desa", "pendamping_aktif"}   # D154a: kelurahan skipped
for it in ITEMS:
    ok = cov.loc[it][cov.loc[it] >= (0.85 if it in DESA_ONLY else 0.90)].index.tolist()
    if all(w in ok for w in (2018, 2021, 2024)) and len(ok) >= 3:
        keep.append(it)
        for w in cov.columns:                                     # waves below the coverage floor are blanked
            if w not in ok and cov.loc[it, w] > 0:
                V.loc[V.wave == w, it] = np.nan
                drop[(it, w)] = f"cakupan {cov.loc[it, w]:.3f} < 0,90"
    else:
        drop[(it, None)] = f"gelombang dengan cakupan >= 0,90: {ok}"
for (it, w), why in drop.items():
    log.warning(f"selection: {it} {w or 'ALL'}: {why}")
    KAT.loc[(KAT.butir == it) & ((KAT.gelombang == w) if w else True), "status"] = f"dibuang: {why}"
V = V[["wave", "code"] + keep]
log.info("coverage:\n" + cov.round(3).to_string())
log.info("national mean by wave (binary x100; counts asinh):\n" + mean.round(2).to_string())
# plausibility flag: binary items whose national mean jumps > 30 points between adjacent waves (reported, judged below)
for it in keep:
    m = V.groupby("wave")[it].mean().dropna()
    if m.max() > 1.5 and m.max() <= 100:                           # binary x100
        j = m.diff().abs().max()
        if j > 30:
            log.warning(f"PLAUSIBILITY {it}: max jump between adjacent waves {j:.1f} points: {m.round(1).to_dict()}")
cek("C2 items kept", len(keep), len(keep) >= 30)
fam = {k: v[0] for k, v in L.items()}
pred = {k: v[1] for k, v in L.items()}
KAT["keluarga"], KAT["prediksi"] = KAT.butir.map(fam), KAT.butir.map(pred)
V.to_parquet(CLEAN / "q37_butir_semua.parquet", index=False, compression="zstd")
pd.DataFrame(KODE).to_csv(OUT / "q37_kode.csv", index=False)
KAT.to_csv(OUT / "q37_katalog.csv", index=False)
cov.round(3).join(mean.round(3), lsuffix="_cakupan", rsuffix="_rata").to_csv(OUT / "q37_cakupan.csv")
pd.DataFrame(CEK).to_csv(OUT / "q37_cek.csv", index=False)
log.info(f"kept {len(keep)} of {len(ITEMS)} items: {keep}")
log.info(f"written q37_butir_semua.parquet: {len(V):,} village-waves\n# done (D154)")
