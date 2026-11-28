"""
p77_umum.py  (v2_fable; deviation D108/D108a; EXPLORATORY)
-----------
Addition to the p76 engine (which is imported unchanged): a sample object with one extra set of fixed effects
(cells given as integer codes per unit-wave, e.g. member-count class x wave). The extra effects are partialled out
exactly by Frisch-Waugh: every vector is first demeaned by the unit and wave (or province x wave) effects of the
balanced panel (the p63 demean of E.Sampel), then projected off the demeaned cell dummies. This is the limit of the
alternating projections named in D108a, computed in closed form.
"""
import numpy as np

import p76_umum as E


class SampelFE(E.Sampel):
    """E.Sampel plus an extra fixed effect: codes[i, t] identifies the extra cell of unit i in wave t."""

    def __init__(self, nama: str, codes: np.ndarray, rows=None, cols=None, y=None):
        r = np.ones(E.N, bool) if rows is None else rows
        c = list(range(E.NW5)) if cols is None else cols
        self._codes = np.unique(codes[np.ix_(r, c)], return_inverse=True)[1].reshape(int(r.sum()), len(c))
        self._proj = {}
        super().__init__(nama, rows=rows, cols=cols, y=y)

    def _basis(self, fe: str) -> tuple:
        if fe not in self._proj:
            k = int(self._codes.max()) + 1
            MD = np.column_stack([self._dm((self._codes == j).astype(float), fe) for j in range(k)])
            self._proj[fe] = (MD, np.linalg.pinv(MD))
        return self._proj[fe]

    def dm(self, A: np.ndarray, fe: str) -> np.ndarray:
        v = self._dm(A[np.ix_(self.rows, self.cols)], fe)
        MD, P = self._basis(fe)
        return v - MD @ (P @ v)


def koreksi_provinsi() -> dict:
    """D109: the units with province code 0 (adm1 missing in d10, pooled into a pseudo-province) are put into the HDX
    Papua cell, on the evidence of the PODES 2011 province code (94) of their member villages. d10 is not edited; the
    corrected vector replaces E.PROV in memory only, so every E.Sampel built afterwards uses it. Call once, before any
    sample object is built."""
    import pandas as pd

    K = E.K
    nol = E.PROV == 0
    d10 = pd.read_stata(K.CLEAN / "d10_panel_paparan_v3_vi.dta", columns=["uid", "adm1"]).drop_duplicates("uid").set_index("uid").adm1.reindex(E.S["uid"])
    papua = np.unique(E.PROV[(d10 == "ID94").to_numpy()])
    assert len(papua) == 1 and papua[0] != 0, papua
    cw = pd.read_parquet(K.CLEAN / "crosswalk_cassidy_v3.parquet", columns=["wave", "code", "unit_id"])
    cw = cw[(cw.wave == 2011) & cw.unit_id.isin(set(E.ID[nol]))]
    kode = cw.code.astype(str).str.zfill(10).str[:2]
    assert cw.unit_id.nunique() == int(nol.sum()) and (kode == "94").all(), "province-0 units are not all PODES 2011 code 94"
    asli = E.PROV.copy()
    baru = np.where(nol, papua[0], asli)
    assert (baru != 0).all() and len(np.unique(baru)) == len(np.unique(asli)) - 1
    E.PROV_ASLI, E.PROV = asli, baru
    return dict(n_dikoreksi=int(nol.sum()), kode_papua=int(papua[0]), n_sel_lama=int(len(np.unique(asli))), n_sel_baru=int(len(np.unique(baru))),
                n_papua_baru=int((baru == papua[0]).sum()))
