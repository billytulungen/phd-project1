# Paper 1: "Motive Without Mobilization? Earthquakes and Communal Conflict in Indonesia"

> Judul lama "Crack Beneath and Between: Earthquakes and Communal Conflict in
> Indonesia's Seismic Zone" sudah tidak dipakai (diganti 2026-07-07). Judul di
> atas disalin dari `6. paper/main.tex` baris 64-65, sumber kebenaran.

Konteks spesifik Paper 1. Standar umum (econometrics, do-file rules, stack, output) ada di root CLAUDE.md.

---

## Lokasi Folder

| Folder | Path |
|--------|------|
| Root | `/Users/billytulungen/PhD Project/2. paper 1` |
| Literature | `0. literature/` |
| Raw Data | `00. rawdata/` |
| Do Files | `1. dofiles/` |
| Log Files | `2. log/` |
| Temporary | `3. temp/` |
| Clean Data | `4. cleandata/` |
| Stata Output | `5. output/` → `tables/`, `figures/`, `drafts/` |
| LaTeX Paper | `6. paper/` → `main.tex`, `sections/`, `tables/`, `figures/`, `references.bib` |
| Map Desa BPS | `00. rawdata/Map Indonesia (village)/Admin_Desa_Indonesia_BPS_2011` |
| Earthquake Exposure | `/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/gempa bumi exposure` |
| KRB Raster | `/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/kawasan rawan gempa/raster` |
| KRB Vector | `/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/kawasan rawan gempa/vector` |

### Entry Point Kanonik

**Satu-satunya master:** `1. dofiles/00_master_paper1_nb2005.do`

Baseline primer nb2005/p2005. Vintage **b2003 pensiun** (pre-trend gagal; `main.tex`
tidak menyebutnya). Konsolidasi 2026-07-30 menyisakan **134 script live** dari 422;
254 do-file pensiun pindah ke `1. dofiles/_archive/` (lihat `_archive/README.md`),
dan 34 script `stage1`–`stage8` laporan promotor pindah ke `1. dofiles/promoter_report/`.
Detail struktur: `PIPELINE.md`.

Jebakan: `auxiliary/standardize_nm*.do` dan `def_id2000_agg.do` dipanggil
`clean_podes_0024.do` **tanpa ekstensi** (`do "\`dodir'/standardize_nm1993"`), jadi
pencarian berbasis nama+ekstensi tidak menemukannya. Jangan pindahkan file-file itu.

---

## 1. Research Design

### Identification Strategy
- **Design:** Two-Way Fixed Effects (TWFE), Linear Probability Model (LPM) as primary
- **Complementary model:** Logistic fixed-effects (non-linear robustness)
- **Unit of Analysis:** Village–year (desa × tahun); robustness at kecamatan/kabupaten
- **Time Dimension:**
  - PODES (conflict primary + covariates): 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024
  - Susenas (mechanisms): match to PODES waves where available
  - ACLED (conflict robustness): 2015–2024, annual
- **Estimand:** Intent-to-Treat (ITT) effect of strong shaking on conflict probability

### Main Estimating Equation
$$y_{v,t} = \beta \, MMI_{v,t-1} + \gamma' X_{v,t-1} + \mu_v + \lambda_t + \varepsilon_{v,t}$$

- $y_{v,t}$: binary conflict indicator, village $v$ year $t$
- $MMI_{v,t-1}$: lagged MMI (continuous or dummy ≥ VI) — **always lag by one period**
- $X_{v,t-1}$: lagged village covariates (infrastructure, markets, state capacity)
- $\mu_v$: village fixed effects; $\lambda_t$: year/wave fixed effects

### Treatment Variable: MMI
- **Source:** USGS ShakeMap raster (`mmi_mean.flt`) — via `download_shakemap.py`
- **Aggregation (ALWAYS follow this order):**
  1. Within each earthquake event: compute **MEAN** MMI across pixels intersecting village
  2. Within each year: take **MAXIMUM** across all events → village-year MMI
- **Continuous treatment:** village-year MMI (mean-then-max)
- **Dummy treatment:** `D_mmi6 = 1` if MMI ≥ VI ("Strong"), 0 otherwise
- **Always report both** side by side in main tables
- **Sample restriction:** villages in KRB Medium/High seismic hazard zones (`in_sample == 1`)
- **Treatment must be lagged:** use `L1_mmi_mean`, `L2_mmi_mean`, `L3_mmi_mean` — never `mmi_mean` directly

### Outcome Variables
- **Primary:** PODES — binary "any intergroup conflict or mass brawl" in past 12 months
  - Variable names differ per wave — always crosswalk before merge
  - Self-reported at village level by kepala desa
- **Robustness:** ACLED — binary indicator (any communal event in village × year)
  - Available: 2015–2024 (covers PODES waves 2018, 2021, 2024 only)
  - Always cross-validate PODES and ACLED; discuss discrepancies explicitly

### Economic Mechanisms (Susenas + PODES)
Primary channel: **Economic Opportunity-Cost** (Becker 1968; Dube & Vargas 2013)
1. Asset destruction → reduced household income → lower opportunity cost of violence
2. Labor market disruption → unemployment → increased conflict participation
3. Reconstruction activity → employment recovery → mitigates conflict risk
- Channels NOT tested (data limitation, acknowledge in paper):
  - Institutional disruption (De Juan et al., 2020)
  - Distributional grievances (Ray & Esteban, 2017)

### Key Identification Assumptions
1. **Parallel Trends:** test with pre-period event study (no pre-trend required)
2. **Physical Exogeneity:** MMI determined by tectonic parameters — uncorrelated with social factors
3. **No Anticipation:** villages do not adjust behavior before earthquake
4. **SUTVA:** validate with volcanic hazard zone placebo (KRB Map)

### Mandatory Robustness Checks (Paper 1 specific)
1. Pre-trend test: event study ± 3 periods
2. Oster (2019) coefficient stability: report implied δ
3. Kinky Least Squares (KLS): Kripfganz & Kiviet (2021)
4. Alternative MMI thresholds: MMI ≥ V and MMI ≥ VII
5. PGA conversion: re-estimate using PGA converted to MMI (Wald et al. 1999)
6. SUTVA placebo: re-estimate on volcanic hazard zone sample
7. Alternative outcome: replace PODES with ACLED (2018–2024 only)
8. Conley SEs: spatial HAC
9. Alternative clustering: kabupaten and province level

---

## 2. Data Sources

| Dataset | Provider | Coverage | Role |
|---------|----------|----------|------|
| PODES | BPS | 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024 | **Primary** conflict outcome + covariates |
| Susenas | BPS | Annual | Mechanism: income, employment |
| ACLED | ACLED Project | 2015–2024, event-level | **Robustness** conflict outcome |
| USGS ShakeMap (MMI) | USGS | Per-earthquake, raster | Treatment variable |
| KRB Map | PVMBG/ESDM | 2010 | Sample restriction |
| Peta Desa | BPS | 2014 shapefile dissolved onto 2005 parent IDs (primary, 96.1% cumulative coverage); 2011 shapefile dissolved onto 2003 IDs (legacy crosswalk check) | Village spatial boundary. Verified 2026-07-21: neither map is contemporaneous with its label year; see main.tex Appendix `app:boundary`, "Boundary geometry vintage." |

### PODES Wave & Field Month (CRITICAL)

| Wave Label | Bulan Pencacahan | Tahun Field |
|------------|-----------------|-------------|
| PODES 2000 | Sep–Okt | **1999** |
| PODES 2003 | Agustus | **2002** |
| PODES 2005 | Mei | **2005** |
| PODES 2008 | Mei | **2008** |
| PODES 2011 | Mei | **2011** |
| PODES 2014 | Mei | **2014** |
| PODES 2018 | Mei | **2018** |
| PODES 2021 | Mei | **2021** |
| PODES 2024 | Mei | **2024** |

- PODES 2003 adalah survei **2002** — label BPS adalah tahun rilis, bukan tahun pencacahan
- PODES 2000 dicacah tahun **1999** — sesuaikan window MMI jika dipakai sebagai baseline
- MMI treatment di-assign berdasarkan **tanggal pencacahan aktual**, bukan label wave

### PODES-Specific Warnings (CRITICAL)
- Variable definitions and names **change across waves** — build crosswalk before any merge
- Village codes change due to **pemekaran daerah** — never assume 1-to-1 ID match
- Apply **fuzzy string matching** on village + subdistrict names, then manual verify
- Use BPS **Master File Desa** as ground truth for harmonization
- Missing values: document explicitly (`.` vs `.a`, `.b`) — do NOT silently drop
- 2011 peta desa is the spatial base; aggregate to earlier waves using concordance table

### Structured Data Engineering Rules
- Treat structured databases and metadata tables as reusable research assets, not just temporary engineering output.
- For document-heavy source audits, use: source documents -> MarkItDown cache -> queryable audit database -> QA report -> variable catalog/PDF.
- For large tabular microdata that may not fit in RAM, prefer efficient storage/query layers such as Parquet + DuckDB when available; SQLite is acceptable for smaller audit catalogs.
- Every database must include metadata documenting tables, columns, source files, units, years/waves, value labels/coding notes, and confidentiality status.
- Never store confidential raw SUSENAS/PODES/IFLS microdata or confidential BPS village-ID files in non-restricted audit databases.
- Before constructing complex classifications or mechanism variables, first document feasibility: required source files, identifiers, coverage years, format breaks, and unverifiable pieces.

### Permissions, Sandboxing, and Restricted Data Rules
- Treat folder access and tool access as separate permissions. Broad tool access is only acceptable when visible folders and data exposure are constrained.
- Sandboxing prevents filesystem damage but does **not** make confidential data safe to send to a remote model. Data governance is separate from sandboxing.
- Do not use YOLO/skip-permissions workflows on the live PhD project, raw BPS data, SUSENAS/PODES/IFLS confidential files, BPS ID-desa files, or precise confidential geocodes.
- For autonomous or long-running agents, use a restricted scratch/container/sandbox with narrow mounts, no secrets, no raw confidential data, and a clearly defined output folder.
- Keep confidential raw-data work local/restricted. Only aggregate, anonymized, or analysis-ready outputs should enter general project outputs.
- Before broad automated edits or long agent runs, inspect `git status`; keep source code and paper text recoverable through git.

### ACLED-Specific Notes (Robustness Only)
- Filter to Indonesia only, event types: "Riots", "Violence against civilians", "Battles" where actor involves civilian groups
- Geo-match to village using BPS boundary shapefile (spatial join in QGIS/Python)
- Used only for PODES waves 2018, 2021, 2024 where temporal overlap exists

---

## 3. Analytical Mindset (Paper 1 Specific)

1. **Identifying variation:** Quasi-random within-village MMI variation from earthquake location/magnitude
2. **Estimand:** ITT effect of strong shaking (MMI ≥ VI) on conflict probability
3. **Parallel trends:** Check pre-period event study — no pre-trend required
4. **Threats:** Spatial spillovers (SUTVA), omitted time-varying confounders, measurement error in MMI (attenuates toward zero)
5. **Mechanism:** Employment/income loss → lower opportunity cost of peace
6. **Skeptical AER referee:**
   - SUTVA violation → address with volcanic hazard placebo
   - Reverse causality → address with lag
   - Selection on observables → address with Oster (2019)
   - Measurement error → address with PGA alternative

---

## 4. Key References (Paper 1)

Becker (1968), Dube & Vargas (2013), Ray & Esteban (2017), Gignoux & Menéndez (2016),
Kirchberger (2017), Oster (2019), Kripfganz & Kiviet (2021), Callaway & Sant'Anna (2021),
Abadie et al. (2023), Wald et al. (1999), De Juan et al. (2020)

---

## 5. Writing Standard for International Top Journals

Use Marc F. Bellemare's *Doing Economics* (2022), especially the chapter on writing papers, as the Paper 1 writing standard. This is a **paper-level rule** for `6. paper/main.tex`, all sections, tables, captions, and presentation narrative.

Complement it with Booth, Colomb, Williams, Bizup & FitzGerald, *The Craft of Research* (4th ed., 2016), converted in full at `5. output/drafts/markitdown_literature_broad/181_booth_et_al_2016_the_craft_of_research.md`. Apply it to the argument logic of Paper 1: the research-question statement and its "so what" (topic → question → significance), and the claim–reasons–evidence–acknowledgment–warrant structure that the introduction, mechanism, and conclusion sections must satisfy. Bellemare = economics-paper form and conventions; The Craft of Research = argument construction and reader-centered drafting. Both are standing references, not one-off.

### Bellemare-Calibrated Paper Structure
Paper 1 should follow the standard applied-economics structure unless a specific journal format requires otherwise:

1. Title
2. Abstract
3. Introduction
4. Background and Theory of Change
5. Data and Descriptive Statistics
6. Empirical Framework
7. Results and Discussion
8. Mechanisms
9. Robustness
10. Conclusion
11. References
12. Appendix

### One-Question Rule
- The paper's central question is: **Do strong earthquakes affect communal conflict in Indonesia, and through what mechanisms?**
- Keep the paper tightly focused on earthquake exposure, communal conflict, and mechanisms that can be tested with PODES/Susenas.
- Do not let the paper become a general paper on disasters, social capital, Indonesian decentralization, or conflict unless that material directly supports identification, mechanism, or interpretation.

### Theory of Change Rule
- The conceptual framework must generate a clear prediction of the form: `MMI -> mechanism m -> conflict`.
- Because the current reduced-form result is negative, the mechanism section must explicitly distinguish:
  - conflict-reducing channels: disruption of contact opportunities; emergency coordination/monitoring; social order;
  - conflict-increasing countervailing channels: resource stress, welfare loss, lower opportunity cost of violence.
- Do not claim that the opportunity-cost channel dominates if the mechanism estimates do not support it. If the reduced-form effect is negative, explain whether opportunity-cost stress is absent, delayed, or offset by stronger disruption/coordination channels.

### Data Section Rule
- The data section must answer, in the text and table notes, all questions a skeptical reader will ask:
  - why PODES conflict is a credible proxy for mass fighting;
  - how PODES 2003 maps to the 2002 field year;
  - how village boundary changes and pemekaran are handled;
  - how MMI is assigned using actual field timing, not only wave labels;
  - why KRB Medium/High is the main sample;
  - how PODES, MMI, KRB, ACLED, and Susenas are merged or aligned;
  - what is missing or unavailable, especially for Susenas mechanisms.
- Every variable used in regressions must be defined once clearly and then used consistently.

### Introduction Rule
- The introduction must state the main result and magnitude early, not only at the end.
- It must explain why a negative effect of earthquakes on conflict is economically interesting rather than awkward: the shock can reduce realized mass fighting by reducing interaction opportunities or increasing monitoring even if it raises stress.
- Literature positioning should be a contribution story:
  1. conflict and economic opportunity cost;
  2. natural disasters and welfare/labor-market disruption;
  3. local conflict and Indonesian village data;
  4. causal inference with physical shocks.

### Results and Mechanisms Rule
- Report signs, magnitudes, baseline means, and economic interpretation.
- Mechanism outcomes must be time-varying under village fixed effects. Avoid treating near-invariant variables as primary mechanism outcomes.
- Mechanism claims are always conditional on both **data evidence** and **literature support**. A variable becomes a tested mechanism only if it is traceable to questionnaire/layout/raw metadata, comparable over the relevant years, correctly timed relative to conflict, and supported by a credible mechanism literature.
- Mechanism tables must separate:
  - primary mechanisms: contact opportunity, state capacity/social order, opportunity-cost/service access;
  - countervailing mechanisms: resource stress and deprivation;
  - diagnostics: component counts and coverage.
- Mechanism regressions should not be oversold as mediation unless timing and assumptions justify it. Phrase as "evidence consistent with channels."
- Variables that fail any mechanism requirement must be downgraded to appendix, moderator/context, validation outcome, or literature-only. Do not promote a concept to "main mechanism" simply because it is theoretically interesting.

### AI-Assisted Writing Rule
- Use AI primarily as an editor, referee, and organizer of revision tasks, not as a substitute for the author's thinking.
- For important prose in `6. paper/`, prefer **comments-first editing**: identify unclear logic, weak causal language, missing evidence, bad transitions, or buried results before rewriting.
- Direct rewrites are allowed only after the author has a clear argument, table/result, or paragraph-level target. Preserve the author's intended voice and contribution.
- Maintain a living writing/style guide for Paper 1 if enough author-written text exists. A style guide is a constraint list, not a perfect voice clone; it must be curated by the author.
- Separate banal writing from intellectual writing:
  - OK to automate first-pass table notes, replication notes, log summaries, meeting memos, and routine documentation.
  - Do not outsource the core contribution, identification argument, interpretation of mechanisms, or response to major referee concerns.
- For referee reports or promotor feedback, convert comments into a structured revision plan with priorities, dependencies, conflicts, and collateral risks before editing the paper.
- Every revision plan should distinguish: empirical work, data construction, identification/robustness, writing/clarification, citation/literature, and editorial polish.

---

## 6. Agentic Workflow Protocol

For large Paper 1 tasks, use a **fan-out -> adversarial verification -> synthesis** workflow. This is especially important for work that is long-running, parallel, source-heavy, or easy to bias, such as questionnaire/layout audits, mechanism validation, literature claim checks, Stata log review, and referee-style paper review.

### When to Use Sub-Agents
Use sub-agents for:

0. **Document ingestion / source-text extraction**
   - Use `markitdown` before source-heavy questionnaire/layout/literature audits when documents are PDF/DOCX/PPTX/XLS/XLSX and need searchable Markdown.
   - Run `1. dofiles/00_ingest_source_documents_markitdown.py` to create Markdown cache files under `3. temp/markitdown/` and a manifest at `5. output/tables/markitdown_source_manifest.csv`.
   - Run `1. dofiles/00_build_research_catalog_database.py` after ingestion to create a queryable source/variable catalog database at `3. temp/research_database/paper1_research_catalog.sqlite`.
   - Treat Markdown outputs as extraction aids only. The authoritative source remains the original questionnaire/layout/codebook/raw metadata.
   - Treat the catalog database as the reusable audit asset for source documents, extracted text, keyword counts, and variable-catalog CSVs. It is not an econometric dataset.
   - Do **not** run this on confidential raw SUSENAS/PODES/IFLS microdata or BPS ID-desa files.

1. **PODES layout audit by wave**
   - Audit PODES 2003, 2005, 2008, 2011, 2014, 2018, 2021, 2024.
   - Record raw variable names, labels, coding, and whether each item is village-level, kecamatan-level, or conditional.
   - Priority domains: conflict, gotong royong, social capital, local order/security, health, electricity, connectivity, aid, disaster preparedness, village programs.

2. **Susenas mechanism audit by module**
   - Audit Kor and KP/consumption modules for welfare, labor, health, aid, social/religious spending, local public-good fees, and service use.
   - Use village identifiers when available, aggregate household/individual outcomes to village-year with weights, then merge to PODES/MMI.

3. **IFLS coordinate/social-capital audit**
   - Use only after local IFLS files/layouts are available.
   - Audit coordinates, community participation, meetings, volunteering, arisan, trust/help measures, health-information networks, and other direct social-capital outcomes.
   - Treat IFLS as validation/appendix unless it can be harmonized cleanly to the main design.

4. **Literature claim verification**
   - Verify every mechanism claim against the closest literature.
   - Core anchors: Becker (1968), Dube & Vargas (2013), Gignoux & Menéndez (2016), Kirchberger (2017), De Juan et al. (2020), Bai & Li (2021), Civelli et al. (2023), Wald et al. (1999), Worden et al. (2012).

5. **Stata do-file review**
   - Review do-files for wrong lags, wave-label vs field-year mistakes, merge losses, duplicate IDs, unbalanced panels, sample restrictions, and variable-definition drift.
   - Always check whether `mmi_mean` is lagged before regression.

6. **Results interpretation and referee-style critique**
   - Read regression logs and tables.
   - Interpret signs, magnitudes, baseline means, and mechanism consistency.
   - Have a separate verifier challenge whether the interpretation is too strong.

### Available Paper 1 Agents

Permanent agent definitions are stored in:

- `/Users/billytulungen/PhD Project/.claude/agents/` — **all** Paper 1 agents, including editorial (`the-editor`) and literature (`literature-reviewer`) agents.

| Agent | Role |
|-------|------|
| `paper1-orchestrator` | Coordinates fan-out, verification, and synthesis for large Paper 1 workflows |
| `podes-layout-auditor` | Audits PODES layouts/questionnaires by wave and constructs variable feasibility maps |
| `susenas-mechanism-auditor` | Audits Susenas Kor/KP mechanism variables and village-year aggregation rules |
| `ifls-social-capital-auditor` | Audits IFLS coordinate-linked social-capital outcomes when local IFLS files are available |
| `earthquake-exposure-auditor` | Audits MMI/PGA/PGV construction, field timing, thresholds, and measurement error |
| `village-crosswalk-auditor` | Audits PODES village IDs, pemekaran, parent crosswalks, match rates, and attrition |
| `acled-conflict-auditor` | Audits ACLED robustness outcome, event filters, spatial joins, and PODES comparability |
| `falsification-placebo-auditor` | Audits pre-trends, placebo tests, SUTVA, alternative exposure windows, and sensitivity checks |
| `results-table-auditor` | Audits tables, figures, captions, baseline means, and text-output consistency |
| `replication-package-auditor` | Audits one-command reproducibility, logs, data lineage, and restricted-data documentation |
| `mechanism-literature-verifier` | Checks whether each mechanism variable has credible literature support |
| `mechanism-synthesis-verifier` | Adversarially challenges mechanism classification, source traceability, and overclaims |
| `stata-reviewer` | Reviews and verifies Stata do-files using Stata MCP where available |
| `econometrics-reviewer` | Reviews identification, estimands, robustness, and mechanism logic |
| `proofreader` | Reviews paper text, causal language, notation, citations, and grammar |
| `literature-reviewer` | Critically reads literature papers and extracts question, design, findings, mechanisms, threats, and contribution |
| `the-editor` | Senior editorial/referee-style review of paper structure, contribution, identification, prose, and journal readiness |

### Required Output from Mechanism Agents
Every proposed mechanism variable must report:

- `dataset`: PODES, Susenas, IFLS, ACLED, MMI, or KRB
- `raw_source_variable`: exact raw variable name(s)
- `wave_or_year`: survey wave/year and field year where relevant
- `generated_variable`: harmonized/generated variable name
- `construction_rule`: explicit formula or recoding rule
- `unit`: village-year, household-year, individual-year, kecamatan-year, or cross-section
- `time_variation`: whether it varies within village under village fixed effects
- `empirical_feasibility`: main, appendix, cross-sectional validation, or literature-only
- `citation_logic`: why the variable is theoretically credible
- `risk_or_limitation`: comparability, endogeneity, conditional sample, missing waves, or weak proxy concerns

### Mechanism Classification Rule
Classify all mechanism variables as:

| Class | Rule |
|-------|------|
| **Main mechanism** | Repeated over enough PODES/Susenas waves, conceptually stable, mergeable to village-year MMI, and time-varying under village fixed effects |
| **Appendix mechanism** | Valid concept but limited to selected waves, selected modules, later years, or conditional samples |
| **Cross-sectional validation** | Direct mechanism measure exists but only one wave/cross-section; use to validate proxy logic |
| **Literature-only** | Theoretically important but no repeated direct variable exists in audited PODES/Susenas/IFLS |

### Preferred Workflow Shapes

1. **Variable audit workflow**
   - Pre-step: run MarkItDown document ingestion if searchable source text is missing or stale.
   - Fan out: PODES agent, Susenas agent, IFLS agent, literature agent.
   - Verify: separate adversarial agent checks each proposed variable.
   - Synthesize: produce one crosswalk table with construction rules and feasibility status.

2. **Mechanism validation workflow**
   - Generate candidate variables.
   - Filter by data availability, time variation, conceptual fit, and citation logic.
   - Keep only variables that survive verifier challenge.

3. **Do-file/log review workflow**
   - Fan out by do-file or table.
   - Verify lags, merges, sample restrictions, and interpretation.
   - Synthesize a prioritized bug/risk list before editing code.

4. **Paper/referee workflow**
   - Fan out: identification referee, data referee, mechanisms referee, writing referee, robustness referee.
   - Synthesize into a top-journal style revision plan.

### Guardrails

- Do not use sub-agents for small edits or one-file changes.
- Always set a token budget for large workflows.
- Use a separate verifier for factual claims, mechanism classifications, and interpretation of negative earthquake-conflict effects.
- Do not let unverified generated variables enter the main mechanism table.
- Keep Paper 1 focused: earthquake exposure -> tested mechanism -> communal conflict.

---

## 7. Installed Skills, Commands, and Agents (Paper 1)

This is the short operational list. The full installed-tool reference is
`.claude/rules/skills-reference.md`; keep that file synchronized when adding or
removing skills, commands, or agents.

| Tool | Kapan dipakai |
|---------|---------------|
| `/run-analysis "2. paper 1"` | Jalankan do-files 00→11 berurutan, cek log |
| `/make-tables "2. paper 1"` | Pipeline esttab → LaTeX → Word |
| `/check-id "2. paper 1"` | Audit pre-trend, Oster δ, robustness checklist |
| `/commit` | Stage + commit + push |
| `/review-paper` | Full multi-agent referee report: data, exposure, crosswalk, ACLED, identification, robustness, replication, writing |
| `/paper-summary` | Ringkas paper/literatur ekonomi dengan fokus data, desain, hasil, mekanisme, limitasi, dan relevansi untuk Paper 1 |
| `/demanding-adviser` | Stress-test ide riset, TOC, mekanisme, identification, dan framing seperti promotor/discussant yang ketat |
| `/strategic-revision` | Ubah komentar promotor/referee/seminar menjadi revision plan dengan prioritas, dependency, konflik, dan collateral risks |
| `paper1-orchestrator` | Koordinasi sub-agent untuk tugas besar Paper 1 |
| `econometrics-reviewer` | Audit identification, estimand, robustness, dan mechanism logic |
| `stata-reviewer` | Review dan verifikasi do-file Stata dengan MCP/log |
| `replication-package-auditor` | Audit reproducibility, data lineage, logs, dan restricted-data documentation |
| `the-editor` | Editorial/referee-style review sebelum dikirim ke promotor/jurnal |
| `proofreader` | Cek grammar, notation, causal language, dan citation accuracy |

**GIS pipeline:** Lihat `1. dofiles/gis/GIS_MMI_KRB_PIPELINE.md` untuk detail langkah-langkah.
Aturan GIS: lihat `.claude/rules/gis-pipeline-paper1.md` (path-scoped untuk file Python/GIS Paper 1).

---

## 8. Current Status

*Diperbarui 2026-07-27 malam. Semua angka dari eksekusi Stata MCP langsung.*

| Component | Status | Notes |
|-----------|--------|-------|
| PODES cleaning | Done | `clean_podes_0024.do`; perbaikan nagari West Sumatra 2026-07-27 |
| MMI spatial join | Done | `mmi_event_native_b2005.csv` (vintage 12 Jul, terverifikasi mutakhir) |
| KRB spatial join | Done | `krb_flag_native_b2005.csv` |
| Panel construction | Done | `podes_mmi_native_b2005.dta` — **435.981 baris, 62.283 desa**, `in_sample`=299.201 |
| Main regressions | Done, sedang di-run ulang | Primer `D_treat` = **−0.01857\*\*\*** (0.00326), N=245.657 |
| Staggered DiD | Done, sedang di-run ulang | CS(2021) `long2` penuh = **−0.0259** (0.0112), p=0.021 |
| Robustness checks | Sedang di-run ulang | master B3/B4 pasca-perbaikan panel |
| Paper draft | Draf lengkap, angka sedang direkonsiliasi | `6. paper/main.tex`, 127 hlm, ±18.031 kata badan utama |

### Catatan penting yang mudah menjebak

- **`D_treat` (absorbing) adalah spesifikasi primer, bukan `d6_w1` (episodik).**
  Pasca-perbaikan West Sumatra, `D_treat` bertahan (−0.0186\*\*\*) sementara `d6_w1`
  jatuh ke nol (−0.0032, p=0.325). Jangan simpulkan "headline runtuh" dari `d6_w1`.
- **`$ctrl_base` seluruhnya kovariat ter-lag dan kosong di gelombang 2.**
  Mengondisikan pada kontrol menghapus gelombang pertama, dan bersamanya setiap
  observasi `rel = −2`. Uji pre-trend berkontrol lebih lemah dari tampilannya.
- **Unit nagari (`type==3`, 457 desa)** membawa seluruh anomali West Sumatra pada
  spesifikasi episodik, tetapi tidak signifikan pada `D_treat` (p=0.126). Sampel
  primer tetap penuh; tidak ada unit dibuang. Detail:
  `quality_reports/2026-07-27_nagari_decision_REPORT.md`.
- **11,78% baris in-sample tidak punya catatan exposure dan di-set 0.** Akarnya
  ketersediaan ShakeMap USGS, bukan bug. Perlu disclosure + baris robustness.
  ⚠️ Angka 11,78% ini belum berhasil direproduksi pada audit 2026-07-31. Yang
  terukur langsung: **44,05% baris `in_sample==1` adalah zero-fill di lag L1**
  (167.402/299.201 = 55,95% punya catatan ShakeMap nyata). Sejak 2026-07-31
  panel membawa flag `has_geometry` dan `L1/L2/L3_has_mmi_record`, jadi baris
  robustness measured-vs-imputed sudah bisa dijalankan. Sumber angka:
  `quality_reports/2026-07-31_match_rate_audit_REPORT.md`.
- **"Match rate" pipeline ini ada EMPAT, jangan kutip satu saja:** crosswalk
  97,80%; retensi panel balanced 87,79% (desa 90,84%); geometri/KRB 99,40%;
  catatan exposure L1 50,94%. Atrisi bersifat selektif: desa yang ada di
  crosswalk bertahan 93,92%, yang tidak ada hanya 18,87%.
- **Cakupan ShakeMap USGS punya patahan di 2013.** Untuk gempa M≥5,5: 41–68%
  per tahun sebelum 2013, **100% sejak 2013**. Bukan bug pipeline (dicek ke API
  ComCat), tapi berarti exposure gelombang 2005/2008/2011 under-measured.

*Update this table as you progress.*
