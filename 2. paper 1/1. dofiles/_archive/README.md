# `_archive/` — do-file yang dipensiunkan

Dibuat 2026-07-30 saat konsolidasi pipeline Paper 1.

**254 script** dipindah ke sini dengan `git mv`, jadi seluruh riwayat
git-nya utuh dan pemindahan ini bisa dibalik penuh. Tidak ada file yang dihapus.

## Kenapa ada folder ini

`1. dofiles/` menampung 422 script hasil akumulasi tiga vintage (`b2003` retired,
`nb2005` primary, `12_reanchor2005/` native) plus ratusan file scratch dari sesi
debugging. Empat master do-file bersaing di folder yang sama. Akibatnya tidak jelas
file mana yang benar-benar menghasilkan angka di paper.

Sekarang: **134 script live**, satu master kanonik.

## Kriteria yang dipakai

Sebuah script tetap live jika salah satu benar:

1. terjangkau secara transitif dari `00_master_paper1_nb2005.do` — termasuk call
   tanpa ekstensi seperti `do "`dodir'/standardize_nm1993"`;
2. **menulis** exhibit yang di-`\input`/`\includegraphics` oleh `main.tex`
   (nama exhibit pada baris yang juga memuat `using`/`export`/`write` — sekadar
   menyebut nama exhibit tidak cukup);
3. dipanggil oleh script yang live.

Dua gerbang diperiksa sebelum satu file pun dipindah, keduanya lolos:

| Gerbang | Hasil |
|---|---|
| Exhibit `main.tex` tanpa producer | **0 dari 33** |
| Producer exhibit yang jatuh ke arsip | **0** |
| Path yang dirujuk master masih ada setelah pindah | **92 dari 92** |

## Cara membalikkan

```bash
# satu file
git mv "2. paper 1/1. dofiles/_archive/<bucket>/<file>" \
       "2. paper 1/1. dofiles/<file>"

# seluruh konsolidasi
git reset --hard pre-consolidation-20260730
```

## Isi per kategori

### `b2003_retired/` — 15 file

Vintage baseline 2003 (`id_parent_2003`). Dipensiunkan karena uji pre-trend b2003 GAGAL dan primary pipeline pindah ke nb2005/p2005. `main.tex` tidak menyebut "b2003" satu kali pun (grep, 2026-07-30), jadi tidak ada exhibit yang bergantung pada file-file ini.

- `b2003_retired/03_clean_podes_b2003.do`
- `b2003_retired/05_mmi_join_b2003.do`
- `b2003_retired/05b_pga_join_b2003.do`
- `b2003_retired/06_krb_join_b2003.do`
- `b2003_retired/06b_krb_convert_b2003.do`
- `b2003_retired/07_merge_b2003.do`
- `b2003_retired/08_analysis_main_b2003.do`
- `b2003_retired/08_analysis_staggered_b2003.do`
- `b2003_retired/08_robustness_acled_b2003.do`
- `b2003_retired/08_robustness_honestdid_b2003.do`
- `b2003_retired/08_robustness_placebo_b2003.do`
- `b2003_retired/10_figures_b2003.do`
- `b2003_retired/10b_figures_year_b2003.do`
- `b2003_retired/_run_crosswalk_b2003.do`
- `b2003_retired/diag_csdid_wald_b2003.do`

### `diagnostics/` — 49 file

Do-file diagnostik sekali-pakai dari sesi debugging (`diag_*`). Menjawab pertanyaan spesifik saat itu, bukan bagian pipeline. Temuannya sudah terserap ke `quality_reports/` dan MEMORY.md.

- `diagnostics/diag_3d_descriptives.do`
- `diagnostics/diag_allctrl_audit.do`
- `diagnostics/diag_block0_anchors.do`
- `diagnostics/diag_block0_capcheck.do`
- `diagnostics/diag_block0_final.do`
- `diagnostics/diag_block0_ladder.do`
- `diagnostics/diag_block0_pop648.do`
- `diagnostics/diag_block0_post.do`
- `diagnostics/diag_block0_pre.do`
- `diagnostics/diag_block0_schools.do`
- `diagnostics/diag_block0_step1_check.do`
- `diagnostics/diag_block0_vars.do`
- `diagnostics/diag_block0_vintage.do`
- `diagnostics/diag_block0_yearmiss.do`
- `diagnostics/diag_cleanctrl_impact.do`
- `diagnostics/diag_control_invariance.do`
- `diagnostics/diag_control_timing.do`
- `diagnostics/diag_control_validity.do`
- `diagnostics/diag_covar_cs_pretrend.do`
- `diagnostics/diag_covtrends_refresh.do`
- `diagnostics/diag_crosswalk_audit.do`
- `diagnostics/diag_crosswalk_seam.do`
- `diagnostics/diag_csdid_ctrlsets.do`
- `diagnostics/diag_csdid_wald_nb2005.do`
- `diagnostics/diag_f4f6_scope_check_nb2005.do`
- `diagnostics/diag_g6_count_verify.do`
- `diagnostics/diag_lowint_extras_nb2005.do`
- `diagnostics/diag_lowint_nocontrols_nb2005.do`
- `diagnostics/diag_lowint_pretrend_nb2005.do`
- `diagnostics/diag_matchrate_raw.do`
- `diagnostics/diag_nias_health2005.do`
- `diagnostics/diag_nias_podes2005.do`
- `diagnostics/diag_nias_podes2005b.do`
- `diagnostics/diag_nias_provenance.do`
- `diagnostics/diag_panel_equiv_2003_2005.do`
- `diagnostics/diag_podes2000_idmatch.do`
- `diagnostics/diag_podes2000_placebo.do`
- `diagnostics/diag_podes_vars.do`
- `diagnostics/diag_pop_nhh_quality.do`
- `diagnostics/diag_pretrend_cohort_restricted.do`
- `diagnostics/diag_puskesmas_2008.do`
- `diagnostics/diag_puskesmas_impact.do`
- `diagnostics/diag_quickref_verify.do`
- `diagnostics/diag_rawpop_layout.do`
- `diagnostics/diag_roth2023_impl_nb2005.do`
- `diagnostics/diag_roth2023_probe_nb2005.do`
- `diagnostics/diag_treatedbase_theft_nb2005.do`
- `diagnostics/diag_treatment_by_wave.do`
- `diagnostics/diag_treatment_krb.do`

### `exploratory/` — 4 file

Eksplorasi awal yang tidak masuk paper (`exploratory_*`).

- `exploratory/exploratory_kab_welfare.do`
- `exploratory/exploratory_kab_welfare_thr.do`
- `exploratory/exploratory_polar_het.do`
- `exploratory/exploratory_relig_het.do`

### `helpers_unused/` — 85 file

Helper di subfolder (`auxiliary/`, `gis/`, `clean_raw/`, `build_master/`, `r/`, `12_reanchor2005/`) yang tidak terjangkau dari master kanonik. Struktur subfolder asli dipertahankan di dalam arsip. PENTING: helper `auxiliary/standardize_nm*.do` dan `def_id2000_agg.do` TIDAK diarsipkan, karena `clean_podes_0024.do` memanggilnya lewat `do "`dodir'/standardize_nm1993"` tanpa ekstensi `.do`.

- `helpers_unused/build_master/build_master_village_00b.do`
- `helpers_unused/build_master/build_master_village_93b.do`
- `helpers_unused/build_master/build_master_village_96b.do`
- `helpers_unused/r/01r_csdid.R`
- `helpers_unused/12_reanchor2005/06_build_exposure_windowed_p2005.py`
- `helpers_unused/12_reanchor2005/09_build_mech_fresh_p2005.py`
- `helpers_unused/12_reanchor2005/12c2_parent05_cs_any.do`
- `helpers_unused/12_reanchor2005/12c_audit_core_p2005.do`
- `helpers_unused/12_reanchor2005/12g_mech_theft_p2005.do`
- `helpers_unused/12_reanchor2005/M2a_batch_fast.do`
- `helpers_unused/gis/04a_mmi_overlay.do`
- `helpers_unused/gis/04b_krb_overlay.do`
- `helpers_unused/gis/05_merge_panel_mmi_krb.do`
- `helpers_unused/gis/06b_build_pga_windowed.py`
- `helpers_unused/gis/08_acled_event_notes.py`
- `helpers_unused/gis/08_build_altmmi_zonal.py`
- `helpers_unused/gis/08_build_placebo_admin.py`
- `helpers_unused/gis/08_snpk_build.py`
- `helpers_unused/gis/11b_build_spatial_randomization_b2000.py`
- `helpers_unused/gis/12_match_rate_krb_nb2005.py`
- `helpers_unused/gis/13c_seismic_episodes.py`
- `helpers_unused/gis/_fix_krb_id_crosswalk.py`
- `helpers_unused/gis/create_baseline_maps.py`
- `helpers_unused/clean_raw/Create ID Desa Gabungan.do`
- `helpers_unused/clean_raw/clean_district_crosswalk.do`
- `helpers_unused/clean_raw/generate_kode_wilayah_2025_3.do`
- `helpers_unused/clean_raw/merge_map2011_to_panel2003.do`
- `helpers_unused/auxiliary/_check_balance_krb.do`
- `helpers_unused/auxiliary/_check_balance_postclean.do`
- `helpers_unused/auxiliary/_check_crosswalk_compare.do`
- `helpers_unused/auxiliary/_check_drop_nias.do`
- `helpers_unused/auxiliary/_check_matchrate_postclean.do`
- `helpers_unused/auxiliary/_check_missing_by_region.do`
- `helpers_unused/auxiliary/_check_vs_raw2003.do`
- `helpers_unused/auxiliary/_test_log.do`
- `helpers_unused/auxiliary/_tmp_check_xwalk_vars.do`
- `helpers_unused/auxiliary/aggregate_village_vars_00b.do`
- `helpers_unused/auxiliary/aggregate_village_vars_93b.do`
- `helpers_unused/auxiliary/aggregate_village_vars_96b.do`
- `helpers_unused/auxiliary/balance_krb.do`
- `helpers_unused/auxiliary/balance_krb_native.do`
- `helpers_unused/auxiliary/build_chain_crosswalk_2005.do`
- `helpers_unused/auxiliary/build_manual_review.do`
- `helpers_unused/auxiliary/build_podes_variable_inventory.py`
- `helpers_unused/auxiliary/check_anomali_2011.do`
- `helpers_unused/auxiliary/check_balanced_coverage.do`
- `helpers_unused/auxiliary/check_balanced_parent.do`
- `helpers_unused/auxiliary/check_baseline_coverage.do`
- `helpers_unused/auxiliary/check_coverage_by_base.do`
- `helpers_unused/auxiliary/check_crosswalk_matchrate.do`
- `helpers_unused/auxiliary/check_drop_unbalanced.do`
- `helpers_unused/auxiliary/check_dropout_timing.do`
- `helpers_unused/auxiliary/check_ghost_has_children.do`
- `helpers_unused/auxiliary/check_matchrate_panel.do`
- `helpers_unused/auxiliary/check_missing_waves.do`
- `helpers_unused/auxiliary/check_orphan_presence.do`
- `helpers_unused/auxiliary/check_pemekaran_panel.do`
- `helpers_unused/auxiliary/clean_fiscal_dau2000.do`
- `helpers_unused/auxiliary/clean_fiscal_sikd_names.do`
- `helpers_unused/auxiliary/clean_social_pop.do`
- `helpers_unused/auxiliary/conley_se_nb2008.do`
- `helpers_unused/auxiliary/crosscheck_manual_review.py`
- `helpers_unused/auxiliary/export_ghost_parents.do`
- `helpers_unused/auxiliary/export_untracked_desa.do`
- `helpers_unused/auxiliary/fill_id_parent_manual.py`
- `helpers_unused/auxiliary/inspect_vars_csdid.do`
- `helpers_unused/auxiliary/labels_long.do`
- `helpers_unused/auxiliary/labels_long_village_00b.do`
- `helpers_unused/auxiliary/labels_long_village_93b.do`
- `helpers_unused/auxiliary/labels_long_village_96b.do`
- `helpers_unused/auxiliary/labels_short.do`
- `helpers_unused/auxiliary/labels_short_village_00b.do`
- `helpers_unused/auxiliary/labels_short_village_93b.do`
- `helpers_unused/auxiliary/labels_short_village_96b.do`
- `helpers_unused/auxiliary/select_sample.do`
- `helpers_unused/auxiliary/select_sample_pilkada.do`
- `helpers_unused/auxiliary/select_sample_village_00b.do`
- `helpers_unused/auxiliary/select_sample_village_93b.do`
- `helpers_unused/auxiliary/select_sample_village_96b.do`
- `helpers_unused/auxiliary/spatial_join_gps_to_2003.py`
- `helpers_unused/auxiliary/standardize_nm2011_1.do`
- `helpers_unused/auxiliary/standardize_nm2018.do`
- `helpers_unused/auxiliary/standardize_nm2021.do`
- `helpers_unused/auxiliary/standardize_nm2024.do`
- `helpers_unused/auxiliary/validate_gps_crosswalk.py`

### `old_masters/` — 2 file

Master do-file lawas yang bersaing. Master kanonik satu-satunya sekarang `00_master_paper1_nb2005.do` (header file itu sendiri menyebut "CANONICAL", 2026-07-29).

- `old_masters/00_master_b2003.do`
- `old_masters/00_master_nb2005.do`

### `scratch_runners/` — 10 file

Driver batch dan probe sementara (`_run_*`, `_rerun_*`, `_probe_*`, `99_*`, `run_*`). Dibuat untuk menjalankan ulang sebagian pipeline pada satu tanggal tertentu; master kanonik sekarang menangani seluruh urutan.

- `scratch_runners/99_acreg_test.do`
- `scratch_runners/99_inspect_acled.do`
- `scratch_runners/99_inspect_vars.do`
- `scratch_runners/_probe_estcomp.do`
- `scratch_runners/_rerun_failed_20260728.do`
- `scratch_runners/_run_migrated_batch.do`
- `scratch_runners/_run_newexporters_20260728.do`
- `scratch_runners/_run_nocontrol_batch.do`
- `scratch_runners/_run_stale_robust.do`
- `scratch_runners/run_reclink_stage1.do`

### `superseded_specs/` — 63 file

Spesifikasi yang sudah digantikan sibling-nya. Tidak dipanggil `00_master_paper1_nb2005.do` dan tidak menulis exhibit apa pun yang di-`\input` `main.tex`. Beberapa pasangan pengganti yang sudah dikonfirmasi tercatat di bawah.

- `superseded_specs/08_acled_windowed_nb2005.do`
- `superseded_specs/08_altmmi_ctrl_nb2005.do`
- `superseded_specs/08_altmmi_nb2005.do`
- `superseded_specs/08_analysis_main_nb2005.do` — digantikan 06_analysis_main_windowed_nb2005.do (menulis tab_main_windowed_nb2005)
- `superseded_specs/08_analysis_staggered_nb2005.do` — digantikan 08_analysis_csdid_nb2005.do + 11_export_staggered_windowed_nb2005.do
- `superseded_specs/08_conley_absorbing_nb2005.do` — digantikan 08_conley_fwl_export_nb2005.do
- `superseded_specs/08_covariate_pretrends_nb2005.do`
- `superseded_specs/08_csdid_sensitivity_nb2005.do`
- `superseded_specs/08_displacement_nb2005.do`
- `superseded_specs/08_dropaceh_g6_nb2005.do`
- `superseded_specs/08_fwdlag_placebo_audit_nb2005.do`
- `superseded_specs/08_g6_geographic_check_nb2005.do`
- `superseded_specs/08_minctrl_pretrend_nb2005.do`
- `superseded_specs/08_monitoring_check_nb2005.do`
- `superseded_specs/08_nonlinear_clogit_nb2005.do`
- `superseded_specs/08_pga_robust_nb2005.do` — digantikan 33_pga_windowed_robust_nb2005.do (menulis tab_pga_robust_nb2005)
- `superseded_specs/08_placebo_lowint_nb2005.do`
- `superseded_specs/08_placebo_reporting_nb2005.do`
- `superseded_specs/08_robustness_acled_nb2005.do` — digantikan 08_acled_mobviolence_nb2005.do (menulis tab_robust_acled_nb2005)
- `superseded_specs/08_robustness_alt_cluster_nb2005.do` — digantikan 08_robust_extra_absorbing_nb2005.do (menulis tab_robust_cluster_nb2005)
- `superseded_specs/08_robustness_conley_nb2005.do` — digantikan 08_conley_fwl_export_nb2005.do
- `superseded_specs/08_robustness_dcdh_nb2005.do` — digantikan 08_dcdh_absorbing_nb2005.do + 11_export_dcdh_table_nb2005.do
- `superseded_specs/08_robustness_honestdid_cs_nb2005.do` — digantikan 35_honestdid_csdid_nb2005.do
- `superseded_specs/08_robustness_honestdid_nb2005.do` — digantikan 08_honestdid_sa_nb2005.do / 35_honestdid_csdid_nb2005.do
- `superseded_specs/08_robustness_oster_nb2005.do` — digantikan 08_oster_absorbing_nb2005.do
- `superseded_specs/08_robustness_placebo_nb2005.do`
- `superseded_specs/08_slopebalance_nb2005.do`
- `superseded_specs/08_spatialclustering_absorbing_nb2005.do`
- `superseded_specs/09_check_vars_nb2005.do`
- `superseded_specs/09_generate_mechanism_variables.do`
- `superseded_specs/09_mech_direct_nb2005.do`
- `superseded_specs/09_mech_displacement_nb2005.do`
- `superseded_specs/09_mech_feasibility_audit.do`
- `superseded_specs/09_oster_conley_nb2005.do`
- `superseded_specs/10_figures_nb2005.do` — digantikan 10_eventstudy_estcomp_figs_nb2005.do + 10_maps_timeline_nb2005.py
- `superseded_specs/10b_figures_year_nb2005.do`
- `superseded_specs/11_descriptive_nb2005.do`
- `superseded_specs/14b_spatial_randomization_b2000_nb2005.do`
- `superseded_specs/17_local_intensity_nb2005.do`
- `superseded_specs/18_global_meanrev_diag_nb2005.do`
- `superseded_specs/19_total_spatial_effect_nb2005.do`
- `superseded_specs/24_preconflict_het_nb2005.do`
- `superseded_specs/26_onset_recurrence_nb2005.do`
- `superseded_specs/26_pretrend_joint_nb2005.do`
- `superseded_specs/27_equal_event_nb2005.do`
- `superseded_specs/27_region_check_nb2005.do` — digantikan 30_region_trends_clean_nb2005.do (menulis tab_region_check_nb2005)
- `superseded_specs/28_repeated_shocks_nb2005.do`
- `superseded_specs/29_design_2008_2024_nb2005.do`
- `superseded_specs/29_hazard_frozen_nb2005.do`
- `superseded_specs/30_twfe_defcheck_nb2005.do`
- `superseded_specs/31_mht_mechanism_nb2005.do` — digantikan 31b_wyoung_mechanism_nb2005.do (wyoung, bukan rwolf)
- `superseded_specs/31_region_province_shares_nb2005.do`
- `superseded_specs/31b_wyoung_mechanism_nb2005.do`
- `superseded_specs/32_fullsample_noKRB_nb2005.do`
- `superseded_specs/32_moderator_mht_nb2005.do`
- `superseded_specs/33_fullsample_twfe_nb2005.do`
- `superseded_specs/34_policy_scale_nb2005.do`
- `superseded_specs/34_shakemap_paired_nb2005.do`
- `superseded_specs/35_policy_mmi_gradient_nb2005.do`
- `superseded_specs/40_earthquake_inference_nb2005.do`
- `superseded_specs/41_honestdid_sd_nb2005.do`
- `superseded_specs/gen_codebook_nb2005.do`
- `superseded_specs/write_tab_staggered_nb2005.do`

### `verification/` — 26 file

Verifikasi/audit sekali-pakai (`verif_*`, `audit_*`, `zz_*`, `aux_*`). Catatan: `audit_r1101_nagari.do` masih disebut dalam KOMENTAR di `clean_raw/clean_podes_0024.do:11069`, tetapi hanya merujuk file LOG-nya, bukan memanggil do-file-nya. Diverifikasi 2026-07-30 sebelum diarsipkan.

- `verification/audit_clean2005_A.do`
- `verification/audit_clean2005_B.do`
- `verification/audit_clean2005_C.do`
- `verification/audit_clean2005_D.do`
- `verification/audit_clean2005_E.do`
- `verification/audit_clean2005_F.do`
- `verification/audit_clean2005_G.do`
- `verification/audit_clean2005_H.do`
- `verification/audit_r1101_nagari.do`
- `verification/aux_attrition_check.do`
- `verification/aux_describe_raw2003.do`
- `verification/aux_krb_attrition_raw.do`
- `verification/verif_A_exposure_coverage.do`
- `verification/verif_B3_pretrend_nagari.do`
- `verification/verif_B_nagari.do`
- `verification/verif_C_csdid_postfix.do`
- `verification/verif_D2_build_value_index.py`
- `verification/verif_D3_match_claims.py`
- `verification/verif_D_extract_claims.py`
- `verification/verif_E_primary_spec.do`
- `verification/verif_F_podes2003_lagdonor.do`
- `verification/verif_G_badcontrol.do`
- `verification/verif_H_swap_ctrlbase.py`
- `verification/zz_audit_block0.do`
- `verification/zz_crosswalk_2005_matchrate.do`
- `verification/zz_verify_pretreatment_rate.do`

---

Bukan di folder ini: `promoter_report/` (34 script pipeline `stage1`–`stage8`).
Itu deliverable laporan promotor yang menghasilkan `6. paper/sections/*.tex` dan
`stage7_promoter_report_*.tex`, terpisah dari pipeline analisis paper, jadi
dipindah ke folder sendiri alih-alih diarsipkan.
