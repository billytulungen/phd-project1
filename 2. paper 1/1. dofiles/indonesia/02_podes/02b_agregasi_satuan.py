# Asal: /Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/12. paper 1 baru/1. code/02_podes/02b_agregasi_satuan.py, diubah: path saja (berkas pembanding lama OLD dibaca dari arsip a3, hanya untuk QA)
"""
02b_agregasi_satuan.py
----------------------
Stage 2b: aggregate the harmonised PODES village items (02a, 02c) to the stable 2005-based units of the crosswalk (01c).

Rules (plan, Stage 2):
  - binary items (conf_any, conf_*_any, conf_cause_*, eq_rep_any, gr_ binary): maximum over member villages;
  - counts (conf_n_*, eq_rep_n*, eq_rep_deaths, pop_m, pop_f, fam, fac_sd_n, adat_n, musy_n): sum over members;
  - status and covariate flags (st_kel, st_nagari, urban, coastal, agri_main, ...) follow the binary rule: st_kel = 1
    means at least one member village is a kelurahan; n_vil gives the number of members;
  - an item is missing for the unit-wave if ANY member village has it missing (no partial sums);
  - ordinal or single-choice items that do not aggregate (conf_resolved, conf_main_type, eq_rep_peak_year, gr_public,
    gr_help) are kept only for single-member unit-waves; multi-member unit-waves get missing;
  - n_vil = member villages in the wave; units without any village with data in a wave (e.g. Nias 2005) are absent.
Only villages that belong to a 2005-based unit (in_2005_unit) enter.

Input:  4. cleandata/podes_desa_gelombang.parquet (02a), podes_desa_tambahan.parquet (02c), crosswalk_unit_induk2005.parquet (01c)
Output: 4. cleandata/podes_satuan_gelombang.parquet, quality_reports/qa/02b_agregasi_qa.md, 2. log/02b_agregasi.log
"""

import logging
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
CD = PROJECT_ROOT / "4. cleandata"
OLD = Path("/Users/billytulungen/GDrive/01. Arsip/PhD Project/15. gempa konflik (gabungan)/2. paper 1/4. cleandata/podes_panel_unbalanced.dta")
QA = PROJECT_ROOT / "quality_reports" / "qa" / "02b_agregasi_qa.md"
LOG = PROJECT_ROOT / "2. log" / "02b_agregasi.log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s", datefmt="%H:%M:%S",
                    handlers=[logging.FileHandler(LOG, mode="w"), logging.StreamHandler(sys.stdout)])
log = logging.getLogger(__name__)

SINGLE = ["conf_resolved", "conf_main_type", "eq_rep_peak_year", "gr_public", "gr_help"]


def kind(c: str) -> str:
    """Aggregation rule of a column."""
    if c in SINGLE:
        return "single"
    if c.startswith(("conf_n_", "eq_rep_n", "eq_rep_deaths", "pop_", "fam", "fac_sd_n", "adat_n", "musy_n")):
        return "sum"
    return "max"


def main() -> None:
    """Aggregate, check, compare with the old unit panel, report."""
    A = pd.read_parquet(CD / "podes_desa_gelombang.parquet")
    B = pd.read_parquet(CD / "podes_desa_tambahan.parquet")
    assert len(A) == len(B) and set(A.columns) & set(B.columns) == {"wave", "code"}
    A = A.merge(B, on=["wave", "code"], how="outer", validate="1:1", indicator=True)
    assert (A._merge == "both").all(), "02a and 02c village sets differ"
    A = A.drop(columns="_merge")
    X = pd.read_parquet(CD / "crosswalk_unit_induk2005.parquet", columns=["wave", "code", "unit_id", "in_2005_unit"])
    X = X[X.in_2005_unit]
    M = A.merge(X[["wave", "code", "unit_id"]], on=["wave", "code"], how="left")
    cov = M.groupby("wave").unit_id.apply(lambda s: s.notna().mean())
    log.info("villages with data that sit in a 2005-based unit:\n" + cov.round(4).to_string())
    M = M.dropna(subset=["unit_id"])
    items = [c for c in A.columns if c not in ("code", "wave")]
    g = M.groupby(["wave", "unit_id"])
    out = g.size().rename("n_vil").to_frame()
    for c in items:
        k = kind(c)
        anymiss = g[c].count() < out.n_vil
        if k == "sum":
            v = g[c].sum(min_count=1)
        elif k == "max":
            v = g[c].max()
        else:
            v = g[c].first().where(out.n_vil == 1)
        out[c] = v.where(~anymiss)
    out = out.reset_index()
    assert not out.duplicated(["wave", "unit_id"]).any()
    out.to_parquet(CD / "podes_satuan_gelombang.parquet", index=False)
    log.info(f"saved podes_satuan_gelombang.parquet: {len(out):,} unit-waves, {out.unit_id.nunique():,} units")

    # comparison with the old unit panel (id_parent / unit_id2005 based), gate and type shares
    O = pd.read_stata(OLD, columns=["year_podes", "conflict_gate", "conflict_warga", "conflict_desa", "conflict_suku"],
                      convert_categoricals=False)
    O["wave"] = O.year_podes.replace({2002: 2003})
    o = O.groupby("wave").agg(n_lama=("conflict_gate", "size"), gate_lama=("conflict_gate", "mean"),
                              grp_lama=("conflict_warga", "mean"), vil_lama=("conflict_desa", "mean"),
                              eth_lama=("conflict_suku", "mean"))
    n = out.groupby("wave").agg(n_baru=("conf_any", "size"), gate_baru=("conf_any", "mean"),
                                grp_baru=("conf_n_grp", lambda x: (x > 0).mean()),
                                vil_baru=("conf_n_vil", lambda x: (x > 0).mean()),
                                eth_baru=("conf_n_eth", lambda x: (x > 0).mean()))
    C = n.join(o, how="left")
    log.info("new vs old unit panel:\n" + C.round(4).to_string())
    s = out.groupby("wave").agg(units=("unit_id", "size"), multi=("n_vil", lambda x: (x > 1).mean()),
                                conf_miss=("conf_any", lambda x: x.isna().mean()),
                                eq_any=("eq_rep_any", "mean"))
    lines = ["# QA Tahap 2b: agregasi PODES ke satuan stabil 2005", "", f"Dibuat {date.today()}.", "",
             "Aturan: biner = maksimum, hitungan = jumlah, missing bila ada anggota yang missing; butir ordinal/pilihan "
             "tunggal hanya untuk satuan beranggota satu desa.", "",
             "Cakupan desa berdata yang masuk satuan 2005: " + ", ".join(f"{w} {v:.2%}" for w, v in cov.items()), "",
             "| Gelombang | Satuan | Beranggota >1 desa | Gate missing | Lapor gempa |", "|---|---|---|---|---|"]
    lines += [f"| {w} | {r.units:,} | {r.multi:.2%} | {r.conf_miss:.2%} | {r.eq_any:.3f} |" for w, r in s.iterrows()]
    lines += ["", "Pembanding dengan panel satuan lama (`podes_panel_unbalanced.dta`; 2002 lama = PODES 2003):", "",
              "| Gelombang | n baru | n lama | gate baru | gate lama | antar kelompok baru | lama | antar desa baru | lama "
              "| antar suku baru | lama |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for w, r in C.iterrows():
        f = lambda x: "" if pd.isna(x) else f"{x:.4f}"
        lines.append(f"| {w} | {r.n_baru:,} | {'' if pd.isna(r.n_lama) else f'{int(r.n_lama):,}'} | {f(r.gate_baru)} | "
                     f"{f(r.gate_lama)} | {f(r.grp_baru)} | {f(r.grp_lama)} | {f(r.vil_baru)} | {f(r.vil_lama)} | "
                     f"{f(r.eth_baru)} | {f(r.eth_lama)} |")
    QA.write_text("\n".join(lines))
    log.info(f"QA: {QA}")


if __name__ == "__main__":
    main()
