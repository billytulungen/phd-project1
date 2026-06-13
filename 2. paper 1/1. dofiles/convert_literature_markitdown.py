#!/usr/bin/env python3
"""Convert core Paper 1 literature PDFs to Markdown using MarkItDown.

Outputs are used to audit mechanism interpretation in the earthquake-conflict
Theory of Change.
"""

from __future__ import annotations

import re
from pathlib import Path

from markitdown import MarkItDown


ROOT = Path("/Users/billytulungen/PhD Project")
OUT = ROOT / "2. paper 1/5. output/drafts/markitdown_literature"

PDFS = [
    ROOT / "2. paper 1/0. literature/Becker (1968) Crime and Punishment: an economic approach.pdf",
    ROOT / "2. paper 1/0. literature/Dube et al. (2013) Commodity price shocks and civil conflict: evidence from Colombia.pdf",
    ROOT / "2. paper 1/0. literature/Bo ́ et al (2011) Workers, warriors, and criminals: social conflict in gneral equilibrium.pdf",
    ROOT / "2. paper 1/0. literature/Kirchberger (2017) Natural disasters and labor markets.pdf",
    ROOT / "2. paper 1/0. literature/Fetzer (2020) Can workfare programs moderate conflict? Evidence from India.pdf",
    ROOT / "2. paper 1/0. literature/Gignoux et.al (2016) Benefit in the wake of disaster: Long-run effects of earthquakes on welfare in rural Indonesia.pdf",
    ROOT / "2. paper 1/0. literature/Juan et al. (2020) Natural disasters, aid distribution, and social conflict – Micro-level evidence from the 2015 earthquake in Nepal.pdf",
    ROOT / "2. paper 1/0. literature/Berman et al. (2011) Can Hearts and Minds Be Bought? The Economics of Counterinsurgency in Iraq.pdf",
    ROOT / "2. paper 1/0. literature/Crost et al. (2014) Aid Under Fire: Development Projects and Civil Conflict.pdf",
    ROOT / "2. paper 1/0. literature/Brancati (2007) Political aftershocks: The impact of earthquakes on intrastate conflict.pdf",
    ROOT / "5. main literature/0. other/literature/Kikuta (2019) Postdisaster Reconstruction as a Cause of Intrastate Violence: An Instrumental Variable Analysis with Application to the 2004 Tsunami in Sri Lanka.pdf",
    ROOT / "5. main literature/0. other/literature/Aksoy et al. (2024) Unearthing the impact of earthquakes: A review of economic and social consequences.pdf",
]

KEYWORDS = [
    "opportunity cost",
    "wage",
    "employment",
    "labor",
    "labour",
    "construction",
    "reconstruction",
    "aid",
    "conflict",
    "violence",
    "grievance",
    "rapacity",
]


def slugify(path: Path) -> str:
    stem = path.stem.lower()
    stem = re.sub(r"[^a-z0-9]+", "_", stem).strip("_")
    return stem[:120] or "paper"


def snippets(text: str, max_hits: int = 12) -> list[str]:
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    hits: list[str] = []
    for line in lines:
        low = line.lower()
        if len(line) < 45:
            continue
        if any(k in low for k in KEYWORDS):
            hits.append(line[:420])
        if len(hits) >= max_hits:
            break
    return hits


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    converter = MarkItDown()
    audit_lines = [
        "# MarkItDown Literature Audit: Opportunity Cost and Reconstruction Channels",
        "",
        "This file is generated from local PDFs using MarkItDown. Snippets are used only to audit the mechanism framing; consult the original papers before final quotation.",
        "",
    ]

    for pdf in PDFS:
        if not pdf.exists():
            audit_lines.extend([f"## MISSING: {pdf}", ""])
            continue

        result = converter.convert(str(pdf))
        text = result.text_content
        out_md = OUT / f"{slugify(pdf)}.md"
        out_md.write_text(text, encoding="utf-8")

        audit_lines.extend([f"## {pdf.name}", "", f"- Markdown: `{out_md.name}`", ""])
        hits = snippets(text)
        if not hits:
            audit_lines.append("- No keyword snippets found by the simple scanner.")
        else:
            for hit in hits:
                audit_lines.append(f"- {hit}")
        audit_lines.append("")

    (OUT / "opportunity_cost_mechanism_audit.md").write_text(
        "\n".join(audit_lines), encoding="utf-8"
    )
    print(OUT)
    print(OUT / "opportunity_cost_mechanism_audit.md")


if __name__ == "__main__":
    main()
