# Paper 1 — Overleaf bundle

Self-contained. Nothing here points outside this folder.

## Upload

Zip this whole folder and use Overleaf's **New Project → Upload Project**.
Keep the folder structure: `tables/` and `figures/` must stay as subfolders.

## Two documents, and why the order matters

The project contains two compilable documents:

- `paper1_journal.tex` — the submission manuscript (127 pp)
- `paper1_supplement.tex` — the Supplementary Material (110 pp)

They cross-reference each other through the `xr` package, so each one needs the
other's `.aux` file to resolve its `\ref{}`s. Both `.aux` files are already
included and current, so **the first compile of either document will work**.

If you edit one and its numbering shifts, recompile the *other* one afterwards so
its cross-references catch up. In Overleaf: Menu → Main document → pick the other
file → Recompile → switch back. Doing this once after any structural edit is
enough.

## Settings

- Compiler: **pdfLaTeX** (Menu → Compiler). Not XeLaTeX or LuaLaTeX.
- TeX Live: any recent version.
- Main document: `paper1_journal.tex`.

## Bibliography

`references.bib` with `apacite`. The pre-built `.bbl` files are included, so the
bibliography renders even if Overleaf's bibtex pass is skipped. If you add a
citation, Overleaf will rerun bibtex on its own.

## What was changed from the local copy

One line in each `.tex`:

    \graphicspath{{../5. output/figures/}}   ->   \graphicspath{{figures/}}

Nothing else. No text, no numbers, no table content.

## Files

- `paper1_journal.tex`, `paper1_supplement.tex` — the two documents
- `numbers_auto.tex` — auto-generated macros, do not edit by hand
- `references.bib`, `references_shakemap.bib`
- `tables/` — 73 auto-generated LaTeX tables, do not edit by hand
- `figures/` — 11 PDF figures
- `*.aux`, `*.bbl` — pre-built, needed for cross-references on first compile

The tables and `numbers_auto.tex` are produced by the Stata pipeline. Editing them
in Overleaf will be overwritten the next time the pipeline runs locally.
