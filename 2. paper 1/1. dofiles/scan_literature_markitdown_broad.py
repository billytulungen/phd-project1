#!/usr/bin/env python3
"""
Broad MarkItDown literature scan for Paper 1.

This script is intentionally selective. The literature folders contain many
PDFs, so it first scores titles/paths for relevance to the earthquake-conflict
mechanism question, then converts the top candidates to Markdown and writes a
compact audit.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

from markitdown import MarkItDown


ROOT = Path("/Users/billytulungen/PhD Project")
SOURCE_DIRS = [
    ROOT / "2. paper 1/0. literature",
    ROOT / "5. main literature",
]
OUT = ROOT / "2. paper 1/5. output/drafts/markitdown_literature_broad"
OUT.mkdir(parents=True, exist_ok=True)

MAX_CONVERT = 55

WEIGHTS = {
    "earthquake": 8,
    "earthquakes": 8,
    "seismic": 7,
    "disaster": 7,
    "disasters": 7,
    "natural disaster": 9,
    "conflict": 9,
    "violence": 8,
    "communal": 9,
    "crime": 6,
    "riots": 6,
    "civil conflict": 10,
    "aid": 7,
    "relief": 6,
    "reconstruction": 9,
    "rebuilding": 8,
    "recovery": 7,
    "social capital": 10,
    "trust": 7,
    "collective action": 8,
    "community resilience": 8,
    "labor": 7,
    "labour": 7,
    "employment": 7,
    "wage": 7,
    "workfare": 9,
    "livelihood": 6,
    "welfare": 6,
    "income": 5,
    "institution": 5,
    "institutions": 5,
    "governance": 5,
    "government": 4,
    "local": 3,
    "village": 5,
    "indonesia": 6,
    "rural": 3,
    "accessibility": 6,
    "road": 5,
    "water infrastructure": 6,
    "migration": 5,
    "well-being": 5,
    "wellbeing": 5,
    "aspiration": 5,
    "mental health": 5,
    "political": 4,
    "participation": 4,
    "polarization": 5,
    "inequality": 4,
    "elite capture": 7,
    "corruption": 5,
}

TEXT_KEYWORDS = {
    "earthquake_exposure": [
        "earthquake", "seismic", "modified mercalli", "mmi", "peak ground acceleration", "pga",
    ],
    "conflict": [
        "conflict", "violence", "communal", "riot", "crime", "civil war", "intrastate",
    ],
    "opportunity_cost": [
        "opportunity cost", "wage", "employment", "labor", "labour", "workfare",
        "income shock", "livelihood", "construction",
    ],
    "reconstruction_aid": [
        "reconstruction", "rebuilding", "aid", "relief", "assistance", "elite capture",
        "distribution", "post-disaster",
    ],
    "social_capital": [
        "social capital", "trust", "collective action", "cooperation", "community",
        "resilience", "bridging", "bonding", "linking",
    ],
    "institutions_state": [
        "institution", "governance", "government", "public goods", "policing",
        "local state", "village government",
    ],
    "mobility_access": [
        "migration", "displacement", "road", "accessibility", "transport",
        "infrastructure",
    ],
}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower().replace("_", " ").replace("-", " "))


def slug(path: Path) -> str:
    s = norm(path.stem)
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s[:130] or "paper"


def score_pdf(path: Path) -> tuple[int, list[str]]:
    text = norm(str(path.relative_to(ROOT)))
    score = 0
    matches: list[str] = []
    for term, weight in WEIGHTS.items():
        if term in text:
            score += weight
            matches.append(term)
    # Favor Paper 1 folder and conflict/natural-disaster subfolders.
    rel = norm(str(path.relative_to(ROOT)))
    if rel.startswith("2. paper 1/0. literature"):
        score += 5
        matches.append("paper1_folder")
    if "/6. konflik/" in rel or "/1. natural disaster/" in rel:
        score += 4
        matches.append("topic_folder")
    return score, matches


def extract_snippets(text: str, keywords: list[str], max_snippets: int = 4) -> list[str]:
    clean = re.sub(r"\s+", " ", text)
    snippets: list[str] = []
    lower = clean.lower()
    for kw in keywords:
        start = 0
        while len(snippets) < max_snippets:
            i = lower.find(kw.lower(), start)
            if i < 0:
                break
            left = max(0, i - 220)
            right = min(len(clean), i + 420)
            snippet = clean[left:right].strip()
            if snippet not in snippets:
                snippets.append(snippet)
            start = i + len(kw)
        if len(snippets) >= max_snippets:
            break
    return snippets


def main() -> None:
    pdfs = []
    for source in SOURCE_DIRS:
        pdfs.extend(source.rglob("*.pdf"))
    pdfs = sorted(set(pdfs))

    ranked = []
    for pdf in pdfs:
        score, matches = score_pdf(pdf)
        ranked.append((score, matches, pdf))
    ranked.sort(key=lambda row: (-row[0], str(row[2]).lower()))

    selected = [row for row in ranked if row[0] > 0][:MAX_CONVERT]
    md = MarkItDown()

    inventory_rows = []
    audit_lines = [
        "# Broad MarkItDown Literature Audit",
        "",
        f"Total PDFs found: {len(pdfs)}",
        f"Converted top candidates: {len(selected)}",
        "",
        "Selection is based on filename/path relevance, not a claim that excluded files are irrelevant.",
        "",
    ]

    for rank, (score, matches, pdf) in enumerate(selected, start=1):
        out_md = OUT / f"{rank:02d}_{slug(pdf)}.md"
        ok = False
        error = ""
        text = ""
        try:
            if out_md.exists() and out_md.stat().st_size > 0:
                text = out_md.read_text(encoding="utf-8", errors="replace")
            else:
                result = md.convert(str(pdf))
                text = result.text_content or ""
                out_md.write_text(text, encoding="utf-8")
            ok = bool(text.strip())
        except Exception as exc:  # noqa: BLE001 - audit should continue on bad PDFs
            error = repr(exc)

        inventory_rows.append(
            {
                "rank": rank,
                "score": score,
                "matched_terms": "; ".join(matches),
                "source_pdf": str(pdf.relative_to(ROOT)),
                "converted": int(ok),
                "markdown_file": str(out_md.relative_to(ROOT)) if ok else "",
                "error": error,
            }
        )

        audit_lines.extend(
            [
                f"## {rank}. {pdf.stem}",
                "",
                f"- Source: `{pdf.relative_to(ROOT)}`",
                f"- Relevance score: {score}",
                f"- Matched terms: {', '.join(matches)}",
                "",
            ]
        )
        if not ok:
            audit_lines.extend([f"- Conversion failed: `{error}`", ""])
            continue
        for category, keywords in TEXT_KEYWORDS.items():
            snippets = extract_snippets(text, keywords)
            if not snippets:
                continue
            audit_lines.append(f"### {category}")
            for snippet in snippets:
                audit_lines.append(f"- {snippet}")
            audit_lines.append("")

    with (OUT / "broad_literature_inventory.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "rank",
                "score",
                "matched_terms",
                "source_pdf",
                "converted",
                "markdown_file",
                "error",
            ],
        )
        writer.writeheader()
        writer.writerows(inventory_rows)

    (OUT / "broad_mechanism_audit.md").write_text("\n".join(audit_lines), encoding="utf-8")

    converted = sum(row["converted"] for row in inventory_rows)
    summary = [
        "# Broad Literature Scan Summary",
        "",
        f"- Total PDFs scanned by filename/path: {len(pdfs)}",
        f"- Relevant candidates selected: {len(selected)}",
        f"- Successfully converted to Markdown: {converted}",
        f"- Failed conversions: {len(selected) - converted}",
        "",
        "## Output Files",
        "",
        "- `broad_literature_inventory.csv`: selected PDFs, scores, conversion status.",
        "- `broad_mechanism_audit.md`: keyword snippets by mechanism category.",
        "",
        "## How to Use",
        "",
        "Use this as a triage layer before citing papers. Any citation in the paper should still be checked against the original PDF.",
    ]
    (OUT / "broad_literature_scan_summary.md").write_text("\n".join(summary), encoding="utf-8")

    print(f"PDFs scanned: {len(pdfs)}")
    print(f"Selected: {len(selected)}")
    print(f"Converted: {converted}")
    print(f"Output: {OUT}")


if __name__ == "__main__":
    main()
