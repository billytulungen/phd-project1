"""
p70_jadwal_v2_inj.py  (v2_fable; deviation D101)
--------------------
Shared piece of p70_cek_pra_pap_v2.py and p70_twfe_f_s_v2.py: the code block that is inserted into the executed
source of p66 / p68 right after the p62 head has run. It overwrites, IN PLACE, the array of enumeration start days
(the same object that w_gmpe of p56 holds as its default argument), so every later use sees schedule v2; it lists the
quakes that change side of a boundary; and it makes the checks that compare with old-schedule files non-binding.
Nothing is read or written here; the block is a string.
"""
JADWAL_V2 = {2005: "2005-05-01", 2008: "2008-04-24", 2011: "2011-04-01", 2014: "2014-04-01", 2018: "2018-05-02",
             2021: "2021-06-02", 2024: "2024-05-02"}
AKHIR_V2 = {2018: "2018-05-31", 2021: "2021-06-30", 2024: "2024-05-31"}      # recorded; not used by F, S or the stock


def block(nsvar: str, loose: tuple) -> str:
    return f'''
import pandas as _pd
_J = {JADWAL_V2!r}
_T0 = _pd.Timestamp("1990-01-01")
_jf = K.CLEAN / "jadwal_pencacahan_v2.csv"
if _jf.exists():
    _jd = _pd.read_csv(_jf)
    assert dict(zip(_jd.wave.astype(int), _jd.enum_start)) == _J, "jadwal_pencacahan_v2.csv differs from D101"
    assert all(str((_pd.Timestamp(_J[int(w)]) - _pd.DateOffset(months=12)).date()) == s for w, s in zip(_jd.wave, _jd.win_start))
    log.info(f"schedule v2 = {{_jf.name}} (sha256 {{K.sha256(_jf)}}), enum_start and win_start match")
else:
    log.info("jadwal_pencacahan_v2.csv not found; dates of D101 used directly")
EN_LAMA = EN.copy()
EN[:] = [float((_pd.Timestamp(_J[int(w)]) - _T0).days) for w in WAVES]
assert {nsvar}["EN"] is EN and {nsvar}["w_gmpe"].__defaults__[0] is EN
log.info("SCHEDULE v2 (D101): enumeration starts " + str({{int(w): _J[int(w)] for w in WAVES}}) + "; shift in days against the old "
         "schedule " + str({{int(w): int(EN[c] - EN_LAMA[c]) for c, w in enumerate(WAVES)}}) + "; end dates {AKHIR_V2!r} are not used")
for _c, _w in enumerate(WAVES):
    if EN[_c] != EN_LAMA[_c]:
        _m = (tq >= min(EN[_c], EN_LAMA[_c])) & (tq < max(EN[_c], EN_LAMA[_c])) & (tq >= T_MULAI)
        log.info(f"  wave {{_w}}: boundary {{_T0 + _pd.Timedelta(days=float(EN_LAMA[_c])):%Y-%m-%d}} -> "
                 f"{{_T0 + _pd.Timedelta(days=float(EN[_c])):%Y-%m-%d}}; M >= 5 quakes of the kernel catalogue that change side: "
                 f"{{int(_m.sum())}} " + str([f"M{{mag[j]:.1f}} {{_T0 + _pd.Timedelta(days=float(tq[j])):%Y-%m-%d %H:%M}} {{{nsvar}['zones'][j]}}, "
                                              f"KRB 3-4 units with MMI_hat > 5: {{int(({nsvar}['aq'] == j).sum())}}"
                                              for j in np.flatnonzero(_m)]))
_cek0, _LOOSE = cek, {loose!r}


def cek(nama, nilai, lolos, ket=""):
    if nama.split()[0] in _LOOSE:
        CEK.append(dict(cek=nama, nilai=nilai, lolos=bool(lolos), keterangan="not binding under schedule v2 (compares with an old-schedule file) " + ket))
        log.info(f"CHECK (not binding under schedule v2; old-schedule file) {{nama}}: {{nilai}} -> {{'same' if lolos else 'DIFFERS, as expected'}} {{ket}}")
        return
    _cek0(nama, nilai, lolos, ket)

'''
