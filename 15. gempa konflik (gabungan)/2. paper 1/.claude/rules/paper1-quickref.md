---
paths:
  - "**/*.do"
  - "**/*.py"
  - "**/*.tex"
  - "**/*.dta"
---

# Paper 1: Quick Reference

Fast lookup for Paper 1-specific facts. For full conventions, see project-level rules.
**All numbers confirmed from actual Stata MCP runs unless marked TBC.**

---

## Paper Identity

- **Title:** "Earthquakes and Communal Conflict: Evidence from Indonesia's Seismic Zones"
  (diubah 2026-09-22 atas keputusan penulis, dari anak judul yang menyatakan temuan
  ke anak judul konteks. Sebelumnya, 2026-09-21, anak judulnya "Collective Violence
  Falls, Ordinary Crime Does Not"; sebelum itu, 2026-09-14, "Theft Rises, Collective
  Violence Falls", yang dicabut karena menegaskan dua fakta yang spesifikasi preferensi
  paper sendiri tidak dukung: di desa + provinsi x gelombang, koefisien pencurian TIDAK
  signifikan (+0,0123, se 0,0093). Divergensinya dibawa oleh konflik komunal yang TURUN,
  bukan pencurian yang naik.
  Judul pensiun: "Collective Violence Falls, Ordinary Crime Does Not",
  "Theft Rises, Collective Violence Falls in Indonesian Villages",
  "Do Earthquakes Suppress Communal Conflict?", "Earthquakes and the Composition of
  Village Disorder", "Earthquakes and the Two Margins of Communal Conflict",
  "Motive Without Mobilization".)
- **Outcome primer (diubah 2026-09-21):** `conflict_gate` -- item gate survei
  "ada perkelahian massal atau tidak", kata-katanya identik 2005-2024. BUKAN
  `conflict_any` (= union sub-tipe komunal), yang sama persis dengan gate di 2005
  lalu 33,7% lebih sempit pada 2024. Gate menahan 94,3% efeknya di bawah
  provinsi x gelombang (komposit 68,1%, warga 33,4%) dan pre-trend-nya bersih
  (p=0,68). Baterai: master B1.0 dan B1.0b.
- **Format naskah (2026-09-14):** gaya lama untuk pengiriman jurnal. 12pt, `\doublespacing`,
  seluruh tabel dan figur dikumpulkan di belakang lewat `\usepackage[tablesfirst,nolists]{endfloat}`
  dengan penanda "[Table N about here.]" di tempat asalnya, dan penempatan float diseragamkan
  ke `[htbp]` (jangan pakai `[H]`: endfloat mengabaikannya dan pesannya jadi menyesatkan).
  Rujukan silang ke supplement lewat `xr` + `\externaldocument{paper1_supplement}`, jadi
  **supplement harus dikompilasi lebih dulu** supaya `.aux`-nya ada. Urutan hasil: badan teks
  (hlm. 42), References (43), Appendix (sampai 81), 19 tabel, lalu 3 figur. Cadangan versi
  pra-konversi: `quality_reports/paper1_journal_pre_oldschool_20260914.tex`.
- **Design:** dipilih menurut pertanyaan dan struktur perlakuan (root `CLAUDE.md` §3); per 2026-10-06 rantai a3 memakai TWFE event study pada panel poligon 2005, diperiksa dengan SA, CS, BJS
- **Unit:** Village (desa) × PODES wave
- **Estimand:** ITT effect of strong ground shaking (MMI ≥ VI) on conflict probability

---

## Key Identifiers

| Variable | Type | In analysis file? | Value / Note |
|----------|------|------------------|-------------|
| `village_code` | long | ✓ | Numeric BPS village code — panel ID |
| `year_podes` | int | ✓ | Actual field year: **2002** 2005 2008 2011 2014 2018 2021 2024 |
| `id_parent_2003` | str10 | ✓ | 2003 BPS boundary crosswalk key |
| `in_sample` | byte | ✓ (podes_mmi_b2003 only) | 1 = KRB Medium/High seismic hazard zone |
| `n_raw_villages` | int | ✓ | Raw PODES villages collapsed into this parent-wave cell |
| `had_pemekaran` | byte | ✓ | 1 = ≥2 raw villages collapsed (pemekaran occurred) |
| `match_method` | str20 | ✓ | Crosswalk method: `chain_bps`, `self_2003`, `direct_stable`, `exact_match`, `manual_corrections` |
| `field_year` | int | **NOT in podes_mmi_b2003.dta** | = year_podes (alias, available in podes_panel_harmonized.dta only) |

---

## Dataset Sizes

Baseline aktif: **nb2005 / p2005** saja. b2003 pensiun; b2008/b2011 dibuang.

⚠️ Angka di tabel ini berasal dari run 2026-06-22, **sebelum** perbaikan nagari West
Sumatra (2026-07-27) yang mengubah ukuran panel. Jangan kutip dari sini. Sumber angka
yang berlaku, urut prioritas:

1. log dari run master terakhir di `2. log/`;
2. `quality_reports/2026-07-30_reconciliation_REPORT.md` dan laporan bertanggal
   setelahnya;
3. `2. paper 1/CLAUDE.md` §8 (tabel status, diperbarui 2026-07-27).

Kalau butuh angka pasti, jalankan lagi dan baca log — jangan pakai tabel ini.

| File | All obs | in\_sample==1 | Status |
|------|---------|--------------|--------|
| `podes_mmi_native_b2005.dta` | — | — | panel primer; ambil dari log run terakhir |
| `podes_mmi_p2005_b2005.dta` | — | — | anchor `id_parent_2005`; ambil dari log run terakhir |
| `podes_mmi_b2003.dta` | 489,824 | 298,704 | PENSIUN (b2003), angka per 2026-06-22 |
| `podes_panel_harmonized.dta` | 489,824 | — | angka per 2026-06-22, pra-perbaikan nagari |
| `podes_panel_unbalanced.dta` | 547,370 | — | angka per 2026-06-22, pra-perbaikan nagari |

---

## PODES Wave Calendar (CRITICAL)

| Wave Label | Field Month | `field_year` | MMI window |
|------------|------------|-------------|-----------|
| PODES 2003 (BPS label) | August | **2002** → `year_podes=2002` | Aug 2001 – Aug 2002 |
| PODES 2005 | May | 2005 | May 2004 – May 2005 |
| PODES 2008 | May | 2008 | May 2007 – May 2008 |
| PODES 2011 | May | 2011 | May 2010 – May 2011 |
| PODES 2014 | May | 2014 | May 2013 – May 2014 |
| PODES 2018 | May | 2018 | May 2017 – May 2018 |
| PODES 2021 | May | 2021 | May 2020 – May 2021 |
| PODES 2024 | May | 2024 | May 2023 – May 2024 |

Treatment (MMI) is always assigned to the 12-month window before enumeration.
MMI window dates are encoded in `clean_podes_0024.do` via `conflict_start`/`conflict_end` variables
and matched against USGS ShakeMap event dates.

---

## PODES Conflict Variable Crosswalk (CRITICAL — comparability issue)

`conflict_intergroup` definition **changes at 2008** — acknowledge in paper and robustness.

| Wave | `year_podes` | Gate var | Source var(s) | Construction |
|------|-------------|----------|---------------|--------------|
| 2003 | 2002 | `v1703` | `v1703` | `= 1` if v1703==1 (mass brawl question, direct) |
| 2005 | 2005 | `r1202a` | `r1202a` | `= 1` if r1202a==1 (mass brawl question, direct) |
| 2008 | 2008 | `r1201a` | `r1201ba_`, `r1201bb_`, `r1201bf_` | `max(warga, desa, suku)` — count-based subtypes |
| 2011 (desa) | 2011 | `r1301a` | `r1301a` series | `max(warga, desa, suku)` |
| 2011 (nagari) | 2011 | PLACEHOLDER | `r1101` series | **`= .`** — layout audit PENDING for West Sumatra nagari |
| 2014–2024 | 2014–2024 | `r1301a` | `r1301a` series | `max(warga, desa, suku)` |

**Comparability warning — CORRECTED 2026-07-31, the old wording here was wrong.**
This block used to say 2003/2005 were "mass brawl only (narrower)" than the 2008+
composite. That is misleading: the two definitions do **not nest**.

Verified against raw microdata (`diagnostics/zz_verify_fable_m1.do`,
log `2. log/zz_verify_fable_m1.log`):

- 2005 `conflict_intergroup` is the **bare gate** `r1202a==1` (production code
  `clean_podes_0024.do:7780`), so it keeps every mass brawl regardless of type.
  Of the 1,588 gate-positive villages, **294 have a non-communal primary type**
  (`r1203a` ∈ {2, 3, 5}) and 69 are unclassified,
  so **22.86% of the 2005 outcome would be excluded under the 2008+ rule**.
- 2008+ `conflict_intergroup` is `max(warga, desa, suku)` from subtype counts, so
  a gate-positive village with no communal subtype is coded **0**: 258 of 2,278
  (**11.3%**) in 2008, rising to 31.1% by 2024.
- The pre-aggregate confirms it: 2005 `conflict_intergroup==1` is exactly 1,588,
  identical to the raw gate, while `conflict_warga==1` is exactly 1,167 (`r1203a==1`).

**Subtype coding, verified from `Kuesioner Podes 2003.pdf` p.19** (the 2003
`v1704a` scheme; 2005 `r1203a` is assumed to follow the same BPS series, which is
BELUM TERVERIFIKASI): **1 = antar warga, 2 = warga vs aparat, 3 = pelajar,
4 = antar suku, 5 = keamanan lainnya**. Note code 5 is "lainnya", NOT "pelajar" —
an earlier note here had that backwards. Communal = codes 1 and 4 only. In the
2003 wave, category 5 is 1,662 of 4,872 gate-positives (34.1%) while pelajar is
only 122 (2.5%).

So the 2005 question is narrower in *framing* ("perkelahian massal") but the coded
indicator is broader in *content*. Since 2005 is the baseline wave of the primary
p2005 panel, wave FE absorb the level shift but not any treatment-correlated
composition change. Paper must disclose this and carry a 2008+-only robustness row.
`conflict_warga` remains the closest-to-consistent outcome, but the 2005
single-choice construction ("most frequent type") mechanically undercounts it
relative to the 2008+ any-count version when several types co-occur.

**`conflict_warga` rates (verified MCP 2026-06-26):** 2002=3.75%, 2005=1.71%, 2008-2024=1.1–2.0%.
The 2002–2005 drop likely reflects post-Reformasi conflict decline AND the gate-variable change.
Paper should present `conflict_warga` trends with caution — do not attribute entirely to one factor.

**PODES 2011 nagari:** West Sumatra nagari use questionnaire r1101 (different from desa r1301).
Layout audit pending → `conflict_intergroup = .` for nagari obs. After crosswalk collapse
to `id_parent_2003`, this results in **1 missing** in the final balanced panel (verified MCP 2026-06-22).

---

## Contoh Spesifikasi (riwayat nb2005, bukan patokan)

```stata
* Main: continuous treatment
reghdfe conflict_intergroup L_mmi_mean $controls, ///
    absorb(village_code year_podes) vce(cluster village_code)

* Main: dummy treatment (≥ VI)
reghdfe conflict_intergroup L_D_mmi6 $controls, ///
    absorb(village_code year_podes) vce(cluster village_code)

* Staggered DiD (always alongside TWFE)
csdid conflict_intergroup $controls, ///
    ivar(village_code) time(year_podes) gvar(g_year) ///
    method(dripw) reps(500) rseed(42)
```

Spesifikasi tidak dipatok (root `CLAUDE.md` §3). Pilih yang menjawab pertanyaan dan kredibel; periksa desain bertahap dengan estimator yang tahan heterogenitas.

---

## Treatment Variable Rules

- Base variable: `mmi_mean` (mean MMI across pixels per earthquake event, then max across events per year — aggregated in Python)
- **Never use `mmi_mean` directly in regression** — always lagged
- **Primary treatment (use in main tables):**
  - `L_mmi_mean` = alias for `L1_mmi_mean` (1 calendar-year lag = short-term)
  - `L_D_mmi6` = alias for `L1_D_mmi6` (primary dummy: =1 if `L_mmi_mean` ≥ 6)
- **Distributed-lag robustness (use L1/L2/L3 directly):**
  - `L1_mmi_mean`, `L2_mmi_mean`, `L3_mmi_mean` (1-, 2-, 3-year calendar lags)
  - `L1_D_mmi6`, `L2_D_mmi6`, `L3_D_mmi6` (corresponding dummies)
- Lags constructed via **merge against annual MMI frame** (never `L.varname` — PODES waves are unequally spaced AND the calendar-year lag is correct here)
- `L3_mmi_mean` is missing for PODES 2003 wave (lookup year 1999, before coverage window)

---

## Key Controls ($controls global)

All lagged one PODES wave:
`L_pop` `L_n_hh` `L_any_hh_elec` `L_rd_asph` `L_internet` `L_police`
`L_n_puskesmas` `L_n_schl_prm` `L_mblphn` `L_dist_district_cap`

**Structural missing values in controls (verified MCP 2026-06-26, in_sample==1 = 298,704):**

| Variable | Missing | Reason |
|----------|---------|--------|
| All controls except L_mblphn | 37,338 (12.5%) | Wave 2002 has no lag (first wave) |
| `L_rd_asph` | 38,868 | Wave 2002 + some additional |
| `L_mblphn` | **74,676 (25%)** | **Waves 2002 + 2005** — mobile phone not in PODES 2003/2005 questionnaire |
| `L_dist_district_cap` | 40,276 | Wave 2002 + some additional |

⚠️ **`L_mblphn` drops 2 waves (2002+2005) = 25% of in_sample if included in regression.**
Recommendation: exclude `L_mblphn` from baseline `$controls` or include only as robustness column.
Decision pending — document in footnote when finalized.

---

## Outcome Variables

| Variable | Definition | Missing | Source |
|----------|-----------|---------|--------|
| `conflict_intergroup` | Binary: any intergroup/mass brawl conflict (see crosswalk below) | 1 (nagari 2011) | PODES (primary) |
| `conflict_warga` | Binary: civilian-vs-civilian conflict | 1 | PODES |
| `conflict_desa` | Binary: inter-village conflict | **122,456** (waves 2002+2005 — not in questionnaire) | PODES |
| `conflict_suku` | Binary: ethnic/tribal conflict | 1 | PODES |
| `conflict_any` | Binary: any communal conflict composite | 1 | PODES |
| ACLED indicator | Binary: any communal event in village-year | — | ACLED (robustness only, 2018–2024) |

`in_sample` distribution (verified MCP 2026-06-26): 1=298,704 / 0=139,400 / .=51,720 (no KRB record)

---

## Pipeline Step Reference

**Satu master kanonik: `1. dofiles/00_master_paper1_nb2005.do`.**

Baseline b2003 sudah PENSIUN (pre-trend gagal; `main.tex` tidak menyebutnya sama sekali).
Semua do-file `*_b2003.do` ada di `1. dofiles/_archive/b2003_retired/` sejak konsolidasi
2026-07-30. Jangan pakai sebagai referensi spesifikasi.

Master itu mendokumentasikan dirinya sendiri: setiap step punya tag (`A.1`…`A.11`,
`B0`…`B6`, `Z.1`) plus komentar inline berisi output yang dihasilkan. Baca master
langsung untuk urutan step; jangan duplikasi tabelnya di sini, karena salinan itulah
yang dulu jadi stale.

| Tier | Tag | Isi |
|------|-----|-----|
| A | `A.1`–`A.11` | PODES mentah + GIS → panel analisis (`podes_mmi_native_b2005.dta`, `podes_mmi_p2005_b2005.dta`) |
| B0 | `B0.0`–`B0.3` | drop-in input + panel analisis + anchor core (TWFE/CS) |
| B1–B2 | `B1.1`–`B2b.6` | spesifikasi utama, staggered DiD, stacked/local event |
| B3–B4 | `B3.1`–`B4.15` | robustness, inference spasial, placebo, bad-control |
| B5 | `B5.0`–`B5.9` | mekanisme + heterogenitas |
| B6 | `B6.1`–`B6.3` | figur, HonestDiD, pre-trend power, peta |
| Z | `Z.1` | de-escape math di tabel LaTeX |

Struktur folder pasca-konsolidasi ada di `PIPELINE.md`. Jebakan yang harus diingat:
`auxiliary/standardize_nm*.do` dipanggil `clean_podes_0024.do` **tanpa ekstensi**
(`do "\`dodir'/standardize_nm1993"`), jadi pencarian nama berbasis ekstensi tidak
akan menemukannya.

---

## Identification Assumptions (always verify, never assume)

1. **Parallel trends:** Event study pre-period estimates must cluster near zero — verify from log
2. **Exogeneity of MMI:** Tectonic parameters quasi-random; check: no correlation with pre-treatment conflict trends
3. **No anticipation:** Villages do not adjust behavior before earthquake — standard DiD assumption
4. **SUTVA:** Validate with volcanic hazard placebo; spatial spillovers discussed in robustness

---

## Key References (cite correctly)

| Concept | Citation |
|---------|---------|
| Clustering standard | Abadie et al. (2023) |
| Staggered DiD | Callaway & Sant'Anna (2021) |
| Coefficient stability | Oster (2019) |
| Kinky Least Squares | Kripfganz & Kiviet (2021) |
| Spatial HAC SEs | Conley (1999) |
| MMI-PGA conversion | Wald et al. (1999) |
| Opportunity cost channel | Dube & Vargas (2013), Becker (1968) |
| DiD review | Roth et al. (2023) |

---

## Output Naming Convention

All outputs use `_b2003` or `_nb2005` suffix. No suffix = old/deprecated.

| Output | File pattern | Location |
|--------|-------------|---------|
| Main regression table | `tab_main_b2003.tex` | `5. output/tables/` |
| Staggered DiD (dCdH) | `tab_dcdh_b2003.tex` | `5. output/tables/` |
| CS(2021) aggregates | `tab_csdid_agg_b2003.csv` | `5. output/tables/` |
| Robustness tables | `tab_robust_[name]_b2003.tex` | `5. output/tables/` |
| ACLED robustness | `tab_robust_acled_b2003.tex` | `5. output/tables/` |
| HonestDiD figures | `fig_honestdid_[rm\|sd]_[cs\|dcdh]_b2003.pdf` | `5. output/figures/` |
| Event study figure | `fig_eventstudy_b2003.pdf` | `5. output/figures/` |
| Event study (year) | `fig_eventstudy_year_b2003.pdf` | `5. output/figures/` |
| Paper figures | `6. paper/figures/` | Copy of above after verification |
