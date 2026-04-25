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

### Skills (di `~/.claude/skills/`)
| Skill | Fungsi |
|-------|--------|
| `/paper-review` | Structured paper summary — question, ID, findings, magnitudes |
| `/paper-editor` | 7-audit editorial review (finance-calibrated) |
| `/econ-write` | Economics writing assistant — semua section |
| `/code-audit` | Two-phase code review (Stata/Python/R) |
| `/data-profiler` | Dataset profiling sebelum analisis |
| `/r-empirical-finance` | R conventions: fixest, ggplot2, panel data |
| `/deslop` | Remove AI writing patterns dari prose |

**Tidak terinstall:** `/run-analysis`, `/make-tables`, `/check-id` — gunakan agent `stata-reviewer` dan orchestrator protocol sebagai gantinya.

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
