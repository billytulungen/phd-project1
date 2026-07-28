#!/usr/bin/env python3
"""
verif_H_swap_ctrlbase.py
------------------------
Ganti $ctrl_base yang cacat dengan kontrol BASELINE di seluruh do-file yang
dipanggil master.

Cacat yang diperbaiki (lihat quality_reports/2026-07-28_primary_spec_RESOLUTION.md):
  (a) $ctrl_base seluruhnya kovariat ter-lag -> mensyaratkannya menghapus
      gelombang pertama (17,9% panel) dan menggelembungkan estimasi;
  (b) tiga dari tujuh digerakkan gempa (sekolah, jalan, polisi) -> bad control.

Penggantian:
  reghdfe -> baseline x gelombang (bxw_*), 42 variabel
  csdid   -> level baseline (b0_*), 7 variabel; csdid menangani dimensi waktu
             sendiri sehingga interaksi gelombang tidak perlu.
Sumber data juga dialihkan ke analysis_panel_nb2005.dta, yang drop-in
(menyimpan id_parent_2003 sebagai alias identik).

Menulis cadangan ke Other/archive/pre_baseline_swap_20260728/.
"""

import re
import shutil
from pathlib import Path

ROOT = Path("/Users/billytulungen/PhD Project/2. paper 1")
DO = ROOT / "1. dofiles"
BAK = ROOT / "Other" / "archive" / "pre_baseline_swap_20260728"

CTRL = ["any_hh_elec", "rd_asph", "internet", "police",
        "pusk_avail", "n_schl_prm", "dist_district_cap"]

BXW = " ".join(f"bxw_{c}_{w}" for c in CTRL for w in range(3, 9))
B0 = " ".join(f"b0_{c}" for c in CTRL)

OLD_GLOBAL = re.compile(
    r'global\s+ctrl_base\s+"L_any_hh_elec L_rd_asph L_internet L_police '
    r'L_pusk_avail L_n_schl_prm L_dist_district_cap"')
OLD_USE = re.compile(
    r'use\s+"4\. cleandata/podes_mmi_native_b2005\.dta",\s*clear')

TARGETS = [
    "06_analysis_main_windowed_nb2005.do", "08_analysis_csdid_nb2005.do",
    "08_badcontrol_baseline_nb2005.do", "08_balance_boottest_nb2005.do",
    "08_composite_decomp_nb2005.do", "08_conley_fwl_export_nb2005.do",
    "08_doseresponse_nb2005.do", "08_notyet_only_nb2005.do",
    "08_oster_absorbing_nb2005.do", "08_robust_extra_absorbing_nb2005.do",
    "08_robustness_dcdh_dinterval_nb2005.do", "08_sutva_estimate_nb2005.do",
    "09_mech_polarization_het_nb2005.do", "10_eventstudy_estcomp_figs_nb2005.do",
    "11_export_dcdh_table_nb2005.do", "11_export_mechanism_windowed_nb2005.do",
    "11_export_staggered_windowed_nb2005.do",
    "12_reanchor2005/12e_battery_p2005.do", "12_reanchor2005/12f_csdid_p2005.do",
    "12_reanchor2005/M2b_intensity_gradient_p2005.do",
    "33_pga_windowed_robust_nb2005.do", "34_pretrends_power_nb2005.do",
    "35_honestdid_csdid_nb2005.do",
]

BAK.mkdir(parents=True, exist_ok=True)
print(f"cadangan -> {BAK}\n")
print(f"{'file':<48} {'estimator':<9} {'global':<8} {'use':<8}")
print("-" * 76)

n_g = n_u = 0
for rel in TARGETS:
    p = DO / rel
    if not p.exists():
        print(f"{rel:<48} {'-':<9} TIDAK ADA")
        continue
    txt = p.read_text(encoding="utf-8", errors="replace")

    bak = BAK / rel.replace("/", "__")
    shutil.copy2(p, bak)

    is_cs = re.search(r"\bcsdid\b", txt) is not None
    repl = B0 if is_cs else BXW
    tag = "csdid" if is_cs else "reghdfe"

    new, ng = OLD_GLOBAL.subn(f'global ctrl_base "{repl}"', txt)
    new, nu = OLD_USE.subn(
        'use "4. cleandata/analysis_panel_nb2005.dta", clear', new)

    if ng or nu:
        # jejak audit di kepala berkas
        note = ("* [2026-07-28] $ctrl_base diganti kontrol BASELINE (bad-control fix);\n"
                "* sumber data -> analysis_panel_nb2005.dta. Lihat\n"
                "* quality_reports/2026-07-28_primary_spec_RESOLUTION.md\n")
        new = note + new
        p.write_text(new, encoding="utf-8")

    n_g += ng
    n_u += nu
    print(f"{rel:<48} {tag:<9} {ng:<8} {nu:<8}")

print("-" * 76)
print(f"global diganti: {n_g}   use diganti: {n_u}")
print(f"\nreghdfe -> {len(BXW.split())} variabel bxw_*")
print(f"csdid   -> {len(B0.split())} variabel b0_*")
