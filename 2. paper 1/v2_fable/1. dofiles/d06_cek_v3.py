"""
d06_cek_v3.py  (v2_fable, PAP v3)
-------------
Verification of the v3 code against the audit's independent implementation (z_audit_00_inti.py, which imports nothing
from the pipeline), on PLACEBO cells only. No actual pair is read: the audit object is asked for non-actual cells.
  1. tau and tau_A of the 30 eligible placebo cells: d02_sel_plasebo_v3_PLASEBO.csv vs z_audit_02_sel_plasebo_CAS26.csv
     and vs a fresh call of the audit class;
  2. placebo lead cells under the lead rule of PAP section 7: d02_sel_plasebo_lead_v3_PLASEBO.csv vs the audit's
     Desain.lead(strict_between=True);
  3. exact placebo distribution of tau (mean, sd, number of assignments) vs z_audit_02_ri_eksak_CAS26.csv;
  4. coverage of the Fisher and CV3 intervals on the placebo cells vs z_audit_02_cakupan_data_CAS26.csv;
  5. pre-period contrast of the Callaway-Sant'Anna-type estimator (pseudo timing) vs z_audit_05_kohort_CAS26.csv.

Input:  5. output/tables/d02_*_v3_PLASEBO.csv, z_audit_*_CAS26.csv; z_audit_00_inti (lowest-level inputs)
Output: 5. output/tables/d06_cek_v3.csv; log 2. log/d06_cek_v3.log
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/Users/billytulungen/PhD Project/2. paper 1/v2_fable/1. dofiles")
import z_audit_00_inti as Z  # noqa: E402

log = Z.get_log("d06_cek_v3")
TAB = Z.TAB
TOL = 1e-6          # pp
OUT = []


def catat(cek: str, n: int, selisih: float, lulus: bool) -> None:
    OUT.append(dict(cek=cek, n=n, selisih_maks=selisih, lulus=bool(lulus)))
    log.info(f"{'OK  ' if lulus else 'GAGAL'}  {cek}: n = {n}, max |diff| = {selisih:.3g}")


# 1. placebo cells of tau and tau_A
mine = pd.read_csv(TAB / "d02_sel_plasebo_v3_PLASEBO.csv")
aud = pd.read_csv(TAB / "z_audit_02_sel_plasebo_CAS26.csv")
m = mine.merge(aud, on=["label", "pra", "sesudah"], how="outer", indicator=True, suffixes=("", "_audit"))
ok = (m._merge == "both").all() and len(m) == len(aud)
catat("same set of eligible placebo cells as the audit csv", len(m), float((m._merge != "both").sum()), ok)
catat("tau of placebo cells vs audit csv (pp)", len(m), float((m.tau_pp - m.tau).abs().max()), (m.tau_pp - m.tau).abs().max() < TOL)
catat("tau_A of placebo cells vs audit csv (pp)", len(m), float((m.tauA_pp - m.tauA).abs().max()), (m.tauA_pp - m.tauA).abs().max() < TOL)
catat("clean T and C counts of placebo cells vs audit csv", len(m), float(max((m.nT - m.nT_audit).abs().max(), (m.nC - m.nC_audit).abs().max())),
      (m.nT == m.nT_audit).all() and (m.nC == m.nC_audit).all())

# fresh call of the audit class (placebo cells only; the class is never asked for an actual pair here)
D = Z.Desain("CAS26", log)
lab2ep = {v: k for k, v in Z.MAIN_LABEL.items()}
w2j = {w: i for i, w in enumerate(D.waves)}
d = []
for r in mine.itertuples():
    ep, j = lab2ep[r.label], w2j[r.pra]
    assert j != D.E.j_act[ep], "actual pair requested"
    c = D.cell(ep, j)
    d.append(abs(100 * c["tau"] - r.tau_pp))
catat("tau of placebo cells vs a fresh run of the audit class (pp)", len(d), float(max(d)), max(d) < TOL)

# 2. placebo lead cells under the strict lead rule
L = pd.read_csv(TAB / "d02_sel_plasebo_lead_v3_PLASEBO.csv")
dl, n_nan = [], 0
for r in L.itertuples():
    ep, j = lab2ep[r.label], w2j[r.pra]
    assert j != D.E.j_act[ep], "actual pair requested"
    a = D.lead(ep, j, int(r.k), strict_between=True)["lead"]
    if np.isnan(a):
        n_nan += 1
    else:
        dl.append(abs(100 * a - r.lead_pp))
catat("placebo lead cells (section 7 rule) vs audit Desain.lead(strict_between=True) (pp)", len(dl), float(max(dl)),
      max(dl) < TOL and n_nan == 0)
# and the reverse: every lead the audit can form on an eligible placebo cell is in the v3 file
have = set(zip(L.label, L.pra, L.k))
miss = 0
for r in mine.itertuples():
    ep, j = lab2ep[r.label], w2j[r.pra]
    for k in (-5, -4, -3, -2):
        a = D.lead(ep, j, k, strict_between=True)["lead"]
        if not np.isnan(a) and (r.label, r.pra, k) not in have:
            miss += 1
catat("placebo lead cells the audit forms but v3 does not", len(have), float(miss), miss == 0)

# 3. exact placebo distribution of tau
E = pd.read_csv(TAB / "d02_mde_v3_PLASEBO.csv").set_index("estimand")
X = pd.read_csv(TAB / "z_audit_02_ri_eksak_CAS26.csv")
x = X[(X.estimand == "tau") & X.varian.str.startswith("PAP")].iloc[0]
dd = max(abs(E.loc["tau", "sd_plasebo_pp"] - x.sd_pp), abs(E.loc["tau", "rata_plasebo_pp"] - x.rata_plasebo_pp))
catat("exact placebo distribution of tau: mean and sd vs audit (pp)", int(E.loc["tau", "n_penugasan"]), float(dd),
      dd < TOL and E.loc["tau", "n_penugasan"] == x.n_kombinasi)
xa = X[(X.estimand == "tauA") & X.varian.str.startswith("PAP")].iloc[0]
dd = max(abs(E.loc["tau_A", "sd_plasebo_pp"] - xa.sd_pp), abs(E.loc["tau_A", "rata_plasebo_pp"] - xa.rata_plasebo_pp))
catat("exact placebo distribution of tau_A: mean and sd vs audit (pp)", int(E.loc["tau_A", "n_penugasan"]), float(dd), dd < TOL)

# 4. coverage on the placebo cells
C = pd.read_csv(TAB / "d02_cakupan_v3_PLASEBO.csv")
A = pd.read_csv(TAB / "z_audit_02_cakupan_data_CAS26.csv")
for ex in (True, False):
    c = C[(C.estimand == "tau") & (C.buang_sel_berikutnya == ex)].iloc[0]
    a = A[A.buang_sel_berikutnya == ex].iloc[0]
    dd = max(abs(c.cakupan_fisher - a.cakupan_fisher), abs(c.cakupan_cv3_t - a.cakupan_cv3), abs(c.cakupan_normal - a.cakupan_normal))
    catat(f"coverage of Fisher, normal and CV3 intervals for tau (next cell dropped: {ex}) vs audit", int(c.n_pseudo), float(dd), dd < 1e-9)

# 5. Callaway-Sant'Anna-type estimator on the pseudo timing = minus the audit's pre-period long difference
K_ = pd.read_csv(TAB / "d02_alternatif_kohort_v3_PLASEBO.csv")
A5 = pd.read_csv(TAB / "z_audit_05_kohort_CAS26.csv")
mm = K_.merge(A5, on="g", suffixes=("", "_audit"))
for nm in ("nyt", "unshaken"):
    dd = (100 * (mm[f"att_{nm}"] + mm[f"pre_{nm}_audit"])).abs().max()
    catat(f"CS-type cohort contrast one wave early ({nm}) vs minus the audit's pre-period contrast (pp)", len(mm), float(dd), dd < TOL)

O = pd.DataFrame(OUT)
O.to_csv(TAB / "d06_cek_v3.csv", index=False)
log.info(f"checks passed: {int(O.lulus.sum())} of {len(O)}")
sys.exit(0 if O.lulus.all() else 1)
