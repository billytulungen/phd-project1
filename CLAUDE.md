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

## 3. Memilih Spesifikasi Estimasi (diputuskan 2026-10-06)

**Tujuannya mencari kebenaran dan validitas internal, bukan hasil yang signifikan.** Spesifikasi, sampel, dan ukuran ditetapkan karena alasan desain sebelum melihat hasil; tidak ada pencarian spesifikasi sampai hasilnya "bagus". Hasil yang melemahkan klaim (tren sebelum perlakuan gagal, efek bergantung pada satu gempa atau kohort, uji yang nol) dilaporkan dan klaimnya disesuaikan, bukan disembunyikan.

Tidak ada estimator atau spesifikasi yang dipatok. Spesifikasi dipilih karena **menjawab pertanyaan penelitian dan kredibel**, bukan karena kebiasaan atau daftar wajib. Yang dituntut:

- **Desain sesuai struktur perlakuan:** bertahap atau tidak, menyerap atau berulang, biner atau kontinu, dan tingkat variasinya (desa, kabupaten, gempa). Pilih estimator yang asumsinya cocok dengan struktur itu (misalnya TWFE event study, stacked event study, Callaway–Sant'Anna, Sun–Abraham, BJS, dCdH, LP-DiD).
- **Asumsi identifikasi dinyatakan dan diuji:** tren sebelum perlakuan, plasebo, atau uji lain yang relevan.
- **Inferensi sesuai tingkat variasi perlakuan:** klaster pada tingkat penugasan perlakuan; bila jumlah unit perlakuan efektif sedikit (misalnya sedikit gempa), pakai inferensi yang sesuai (wild bootstrap, randomization inference, buang-satu).
- **Ketahanan menjawab ancaman tertentu, bukan dekorasi:** untuk desain bertahap, periksa apakah kesimpulan berubah dengan estimator yang tahan heterogenitas; laporkan di teks utama bila berbeda, cukup di lampiran bila sama.
- **Pilihan dan alasannya dicatat** di header do-file dan log sesi.
- **Paper ekonomi, bukan ekonometrika:** metode dijelaskan singkat; pemeriksaan teknis ke lampiran.
- **Significance:** tanpa bintang (pedoman AEA, diputuskan 2026-09-25). Laporkan SE dalam kurung; untuk hasil utama tambahkan CI 95%
- **Detail specs & esttab format:** lihat `.claude/rules/stata-conventions.md`

---

## 4. Output Pipeline

```
Stata → esttab  → 5. output/tables/tab_*.tex  → copy → 6. paper/tables/
Stata → export  → 5. output/figures/fig_*.pdf → copy → 6. paper/figures/
Stata → putdocx → 5. output/drafts/*.docx      (advisor review only)
```

---

## 5. Current Project State

| Paper | Status | Do-files location |
|-------|--------|-------------------|
| Paper 1 (earthquakes & conflict) | First full draft (8 Nov 2026; PAP v1 frozen) | `2. paper 1/1. dofiles/` |
| Paper 2 (Faith after the Shock) | Design | `3. paper 2/1. do/` |
| Paper 3 (managed retreat, Palu) | First full draft | `8. paper 3 - managed retreat/1. do/` (data build: `1. do/data_build/`) |
| Paper 4 (disaster memory & settlement in hazard zones) | Design + data build | `9. paper 4 - hazard settlement/1. do/` (data build: `1. do/data_build/`) |
| Paper 5 (toll roads & market access) | First full draft (needs author review) | `10. paper 5 - toll market access/1. do/` (data build: `1. do/data_build/`) |
| Replication Podes | In progress | `Replication Podes/` |

---

## 6. Academic Writing Standards

- **Bahasa:** Formal academic English untuk semua output. Indonesian untuk planning only.
- **Causal language:** Hindari "proves", "shows causality". Gunakan "consistent with", "suggests", "provides evidence that"
- **Math:** LaTeX always.
- **Detail rules:** `.claude/rules/` (stata-conventions, quality-gates, verification-protocol, replication-protocol)

---

## 7. High-Prestige Journal Writing Standard

**Target publikasi:** semua agen dan sub-agen bekerja dengan standar `.claude/rules/publication-bar.md`: Tier A (top 5), Tier B (top field, default), atau Tier C (Q1 Scopus). Untuk menilai kesiapan dan jurnal sasaran pakai agen `journal-referee`; untuk mengecek pesaing dan kebaruan pakai `contribution-scout`.

Use Marc F. Bellemare's *Doing Economics* (2022), especially chapter 2 on writing papers, as a standing writing standard together with `/econ-write`.

Complement Bellemare with Booth, Colomb, Williams, Bizup & FitzGerald, *The Craft of Research* (4th ed., 2016), full text at `5. main literature/_teks_markdown/markitdown_literature_broad/181_booth_et_al_2016_the_craft_of_research.md`. Use it especially for: framing the research question and its significance ("I am studying X because I want to find out Y so that Z"); the argument core (claim → reasons → evidence → acknowledgment/response → warrants); and structuring introductions and drafts. Bellemare governs economics-paper conventions; The Craft of Research governs the underlying argument logic and reader-focused writing.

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
