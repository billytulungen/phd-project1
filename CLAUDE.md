# PANDUAN UTAMA: DISERTASI & ANALISIS DATA

Standar ini berlaku untuk semua paper dalam disertasi.
Untuk konteks spesifik per paper, lihat CLAUDE.md di folder masing-masing paper.

---

## 1. Core Principles

1. **Plan-first** — masuk plan mode sebelum task non-trivial (> 1 do-file, > 30 mnt)
2. **Real output only** — semua angka (N, koefisien, SE) harus dari tool execution aktual (Stata MCP, Python, R). Tidak boleh asumsi atau estimasi dari membaca kode.
3. **Verify-after** — baca log Stata MCP sebelum melaporkan "done" — jangan pernah lapor "selesai" tanpa membaca log
4. **Quality gates** — 85 untuk commit, 92 untuk submission-ready
4. **LEARN tags** — setiap koreksi penting → simpan di MEMORY.md sebagai `[LEARN:category]`
5. **LaTeX = sumber kebenaran** — tabel/figur selalu di-generate dari Stata, jangan edit manual

---

## 2. Research Stack

| Tool | Peran |
|------|-------|
| **Stata 19** | PRIMARY: ekonometri, cleaning, tabel, figur |
| **QGIS** | GIS: spatial join, zonal statistics, peta |
| **LaTeX** | Paper final, persamaan, tabel dari esttab |
| **Word (.docx)** | Draft advisor only |
| **R** | Staggered DiD plots, Conley SEs (opsional) |
| **Python** | Fuzzy matching, GIS prep |

**Stata packages (pre-installed, jangan minta install):**
`reghdfe`, `ftools`, `estout`, `esttab`, `csdid`, `acreg`, `coefplot`,
`xtlogit`, `grstyle`, `palettes`, `colrspace`

---

## 3. Estimator Defaults (NEVER deviate without instruction)

- **Main:** `reghdfe` (LPM) `absorb(village_code year_podes)` `vce(cluster village_code)`
- **Non-linear robustness:** `xtlogit` atau `clogit`
- **Staggered DiD:** `csdid` + TWFE side by side — selalu keduanya
- **Significance:** `* p<0.1 ** p<0.05 *** p<0.01`
- **Detail specs & esttab format:** lihat `.claude/rules/stata-conventions.md`

---

## 4. Do-File Naming Convention

```
00_master.do              ← jalankan semua; satu-satunya file yang diedit untuk full run
01_clean_podes_[year].do  ← satu per gelombang PODES
02_harmonize_podes.do
03_clean_acled.do
04_mmi_merge.do
05_susenas_merge.do
06_analysis_main.do
07_analysis_staggered.do
08_robustness.do
09_mechanisms.do
10_figures.do
11_export_tables.do
```

---

## 5. Output Pipeline

```
Stata → esttab  → 5. output/tables/tab_*.tex  → copy → 6. paper/tables/
Stata → export  → 5. output/figures/fig_*.pdf → copy → 6. paper/figures/
Stata → putdocx → 5. output/drafts/*.docx      (advisor review only)
```

---

## 6. Slash Commands (Terinstall)

### Commands (di `~/.claude/commands/`)
| Command | Fungsi |
|---------|--------|
| `/review-paper` | 6-agent pre-submission referee report — specify target journal |
| `/review-paper-light` | Fast 2-agent check: contribution + identification (~1 menit) |
| `/review-paper-code` | Reproducibility audit: kode vs klaim paper |
| `/review-grant` | 6-agent review untuk grant proposal |
| `/review-pap` | 6-agent review untuk pre-analysis plan |

### Global Skills (di `~/.claude/skills/` — user-level, bukan project-specific)

| Skill | Fungsi |
|-------|--------|
| `/paper-review` | Structured paper summary — question, ID, findings, magnitudes |
| `/paper-editor` | 7-audit editorial review (finance-calibrated) |
| `/econ-write` | Economics writing assistant — semua section |
| `/code-audit` | Two-phase code review (Stata/Python/R) |
| `/data-profiler` | Dataset profiling sebelum analisis |
| `/r-empirical-finance` | R conventions: fixest, ggplot2, panel data |
| `/avoid-ai-writing` | Remove AI writing patterns dari prose |

### Project Skills (di `.claude/skills/` — dikustomisasi untuk proyek ini)

| Skill | Fungsi |
|-------|--------|
| `/top-journal-paper` | Draft & elevasi paper ke standar top journal: rubrik per-section, verified numbers, referee sim, quality score |
| `/run-analysis` | Jalankan do-files berurutan, baca log, lapor hasil terverifikasi |
| `/make-tables` | Pipeline esttab → LaTeX → Word |
| `/check-id` | Audit pre-trend, Oster δ, robustness inventory |
| `/commit` | Stage + commit + push dengan structured commit message |
| `/paper-summary` | Ringkas paper akademik ekonomi |
| `/demanding-adviser` | Stress-test ide riset dan identification |
| `/strategic-revision` | Ubah feedback menjadi revision plan terstruktur |

---

## 7. Current Project State

| Paper | Status | Do-files location |
|-------|--------|-------------------|
| Paper 1 | Data cleaning | `2. paper 1/1. dofiles/` |
| Paper 2 | Analysis | `3. paper 2/1. do/` |
| Replication Podes | In progress | `Replication Podes/` |

---

## 8. Academic Writing Standards

- **Bahasa:** Formal academic English untuk semua output. Indonesian untuk planning only.
- **Causal language:** Hindari "proves", "shows causality". Gunakan "consistent with", "suggests", "provides evidence that"
- **Math:** LaTeX always.
- **Detail rules:** `.claude/rules/` (stata-conventions, quality-gates, verification-protocol, replication-protocol)

---

## 9. High-Prestige Journal Writing Standard

Use Marc F. Bellemare's *Doing Economics* (2022), especially chapter 2 on writing papers, as a standing writing standard together with `/econ-write`.

Complement Bellemare with Booth, Colomb, Williams, Bizup & FitzGerald, *The Craft of Research* (4th ed., 2016), full text at `2. paper 1/5. output/drafts/markitdown_literature_broad/181_booth_et_al_2016_the_craft_of_research.md`. Use it especially for: framing the research question and its significance ("I am studying X because I want to find out Y so that Z"); the argument core (claim → reasons → evidence → acknowledgment/response → warrants); and structuring introductions and drafts. Bellemare governs economics-paper conventions; The Craft of Research governs the underlying argument logic and reader-focused writing.

### Core Rules
- Write the paper around **one central research question** and one central contribution. Anything not serving that contribution should be cut, moved to appendix, or framed as robustness.
- Use the standard applied-economics structure unless there is a strong reason not to: title, abstract, introduction, conceptual/theoretical framework, data and descriptive statistics, empirical framework, results and discussion, conclusion, references, appendix.
- The paper must tell a story: what question is asked, why it matters, how it is answered, how the answer is checked, and what economics learns from it.
- The theory/conceptual framework must generate the testable prediction actually estimated in the empirical section. Do not include mechanisms or predictions that are not tested or explicitly acknowledged as untested.
- Prefer a clear verbal conceptual framework over a weak formal model. A formal model is included only if it clarifies the mechanism and disciplines the empirical tests.

### Introduction Standard
- State the research question, identification strategy, data, and main result early. Do not bury the lead.
- The introduction must include magnitudes, not only signs or statistical significance.
- Literature discussion should be a contribution story, not an annotated bibliography: what prior work answers, what remains unknown, and what this paper adds.
- For top journals, the contribution must be framed in terms of economics: identification, mechanism, external validity, or theory, not merely "new data" or "new context."

### Data Section Standard
- The data section must answer the reader's questions before they ask: source, provider, coverage, unit, sampling/coverage, merge procedure, sample restrictions, missing data, attrition, variable construction, and limitations.
- Introduce only variables that are used in the paper or appendix. Do not list unused data features.
- Every key proxy must be justified: what concept it measures, why it is credible, what it misses, and whether measurement error likely attenuates or biases estimates.

### Results Standard
- Results sections must interpret economic magnitudes and baseline means, not only coefficients.
- Every robustness table must answer a threat to identification or interpretation. Avoid decorative robustness.
- Mechanism results must be tied back to the theory of change and timing. If mechanisms are ambiguous or countervailing, say so explicitly.

### Conclusion Standard
- The conclusion should restate the finding in fresh language, discuss implications within the design's limits, and identify one or two concrete next steps. Do not overclaim policy relevance beyond the evidence.
