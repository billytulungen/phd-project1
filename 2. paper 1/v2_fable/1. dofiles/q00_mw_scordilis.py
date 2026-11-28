"""
q00_mw_scordilis.py  (v2_fable; deviation D122a)
-------------------
Replaces, in the p82 source text at execution time, the magnitude-conversion block (p82 lines `def ke_mw(` .. the
`EL["Mw"] = ke_mw(...)` line) by the Scordilis (2006, J Seismol 10:225-236) global relations, read from the full text:
  (22) Mw = 0.85 mb + 1.03,   3.5 <= mb <= 6.2                       (p. 232)
  (14) Mw = 0.67 Ms + 2.07,   3.0 <= Ms <= 6.1, shallow h < 70 km    (p. 230)
  (15) Mw = 0.99 Ms + 0.08,   6.2 <= Ms <= 8.2                       (p. 230)
Mw-family magnitudes unchanged; mb or Ms outside the ranges, ML and md unchanged (no global ML-Mw relation, p. 233-234).
The p82 file itself is not modified.
"""
OLD_START = "def ke_mw(mag: np.ndarray, mt: np.ndarray) -> np.ndarray:"
OLD_END = 'EL["Mw"] = ke_mw(EL.mag.to_numpy(), EL.mt.to_numpy())'
NEW = '''def ke_mw(mag: np.ndarray, mt: np.ndarray, dep: np.ndarray) -> np.ndarray:
    """Scordilis (2006) eqs 22, 14, 15 (D122a); Mw-family, ML, md and out-of-range values unchanged."""
    mt = pd.Series(mt).astype(str).str.lower().to_numpy()
    mag = np.asarray(mag, float)
    dep = np.asarray(dep, float)
    out = mag.copy()
    b = (mt == "mb") & (mag >= 3.5) & (mag <= 6.2)
    out[b] = 0.85 * mag[b] + 1.03
    s1 = (mt == "ms") & (mag >= 3.0) & (mag < 6.15) & (dep < 70.0)
    out[s1] = 0.67 * mag[s1] + 2.07
    s2 = (mt == "ms") & (mag >= 6.15) & (mag <= 8.2)
    out[s2] = 0.99 * mag[s2] + 0.08
    return out


E_all = U.katalog(K.INPUT / "usgs_comcat_m45_lebar")
E_all["mt"] = E_all.magType.astype(str).str.lower()
E_all["Mw"] = ke_mw(E_all.mag.to_numpy(), E_all.mt.to_numpy(), E_all.depth.to_numpy())
known = {"mb", "ms", "ml", "mw", "mwc", "mww", "mwb", "mwr", "md"}
cek("M0 every magType of the wide catalogue is covered by the D122a mapping", str(sorted(E_all.mt.unique())), set(E_all.mt.unique()) <= known)
cek("M1 Scordilis (2006) spot values (mb 5.0, mb 6.3 unchanged, Ms 5.0 at 10 km, Ms 7.0, ML 5.0 unchanged)",
    np.round(ke_mw(np.array([5.0, 6.3, 5.0, 7.0, 5.0]), np.array(["mb", "mb", "ms", "ms", "ml"]), np.array([10.0, 10.0, 10.0, 10.0, 10.0])), 4).tolist(),
    np.allclose(ke_mw(np.array([5.0, 6.3, 5.0, 7.0, 5.0]), np.array(["mb", "mb", "ms", "ms", "ml"]), np.array([10.0, 10.0, 10.0, 10.0, 10.0])),
                [0.85 * 5 + 1.03, 6.3, 0.67 * 5 + 2.07, 0.99 * 7 + 0.08, 5.0]))
_mt = E_all.mt
_unch = ((_mt == "mb") & ~E_all.mag.between(3.5, 6.2)) | ((_mt == "ms") & (E_all.Mw == E_all.mag)) | _mt.isin(["ml", "md"])
log.info(f"D122a Scordilis: converted mb {int(((_mt == 'mb') & E_all.mag.between(3.5, 6.2)).sum()):,}, Ms {int(((_mt == 'ms') & (E_all.Mw != E_all.mag)).sum()):,}; "
         f"left unchanged (out of range, ML, md) {int(_unch.sum()):,} of {len(E_all):,}")
EL = U.kernel_katalog(E_all.drop(columns=["Mw"]))                          # candidate A: p74 chain as it is
EL["Mw"] = ke_mw(EL.mag.to_numpy(), EL.mt.to_numpy(), EL.depth.to_numpy())'''


RP_OLD = 'RP = pd.concat([EM.assign(Mw=EM.mag), EL[~EL.id.isin(idM)].assign(mag_asli=EL.mag)], ignore_index=True)'
RP_NEW = ('_ELx = EL[~EL.id.isin(idM)]                                       # D122a: safe when every EL quake is in EM\n'
          'RP = pd.concat([EM.assign(Mw=EM.mag), _ELx.assign(mag_asli=_ELx.mag)], ignore_index=True)')


def patch(src: str) -> str:
    i0, i1 = src.index(OLD_START), src.index(OLD_END) + len(OLD_END)
    assert src.count(OLD_START) == 1 and src.count(OLD_END) == 1 and src.count(RP_OLD) == 1
    return (src[:i0] + NEW + src[i1:]).replace(RP_OLD, RP_NEW)
