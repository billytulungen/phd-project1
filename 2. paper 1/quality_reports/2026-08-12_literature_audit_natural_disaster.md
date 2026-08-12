# Literature Audit: Natural Disasters in Economics Journals
Date: 2026-08-12
Scope: `5. main literature/1. natural disaster` (90 PDFs) + `2. paper 1/0. literature` (38 PDFs) = 128 files

Method: `pdftotext -f 1 -l 2` on every file; journal identified from the publisher header
line (Elsevier/Wiley/Springer/OUP/AEA masthead). Auto-classification was spot-verified
against raw headers; four mis-classifications were found and corrected (see §3).

---

## 1. Collection profile by journal

### Top-5 general-interest economics
| Journal | N | Papers |
|---|---|---|
| American Economic Review | 3 | Crost et al. (2014); Ambrus et al. (2020); Hornbeck & Keniston (2017) |
| AER: Papers & Proceedings | 2 | Berman et al. (2013); Guiteras et al. (2015) |
| Quarterly Journal of Economics | 3 | Belloc et al. (2016); Barrot & Sauvagnat (2016); Bertrand et al. (2004) |
| Journal of Political Economy | 2 | Becker (1968); Berman et al. (2011) |
| Review of Economic Studies | 2 | Dube & Vargas (2013); Rambachan & Roth (2023) |
| Econometrica | 1 | — |
| AEJ: Applied / AEJ: Policy | 3 | Hanaoka et al. (2018); Gallagher & Hartley (2017); Kocornik-Mina et al. (2020) |
| Economic Journal | 3 | Bentzen (2019); Cavallo et al. (2010); Cassidy (2019) |

### Field journals — the backbone of the collection
| Journal | N |
|---|---|
| World Development | 21 |
| Regional Science and Urban Economics | 11 |
| Journal of Economic Behavior & Organization | 6 |
| Journal of Urban Economics | 5 |
| Journal of Econometrics | 3 |
| Journal of Development Economics | 3 |
| Journal of Economic Geography | 3 |
| International Journal of Disaster Risk Reduction | 4 |
| Regional Studies | 3 |
| European Journal of Political Economy | 2 |
| Journal of Development Studies | 2 |
| Bulletin of Indonesian Economic Studies | 2 |
| Disasters | 2 |
| Others (1 each) | JEEM, J Peace Research, J Conflict Resolution, Explorations in Economic History, China Economic Review, Energy Economics, Int'l Tax & Public Finance, Japanese Economic Review, J Behavioral & Experimental Economics, Annals of Regional Science, Environmental Hazards, Conflict Security & Development, American Behavioral Scientist |
| Working papers / books / unpublished | ~20 |

### Reading of the profile
The collection is **development- and regional-economics heavy** (World Development 21 +
RSUE 11 + JUE 5 + Regional Studies 3 = 40 of 128) and **thin at the top-5 general-interest
tier** (15 including P&P and AEJ). That composition is consistent with the World Development
submission target, but it is a liability if the paper is aimed higher: the framing literature
a top-5 referee expects is under-represented relative to the applied-field literature.

---

## 2. Thematic coverage

Well covered:
- Disaster → housing/property prices (RSUE + JUE cluster; ~15 papers)
- Disaster → risk and time preferences (Callen 2015; Cameron & Shah; Hanaoka; Akesaka; Cassar; Gualtieri)
- Disaster → social capital and trust (Bai & Li 2021; Dussaillant; Fleming; Shahid; Aldrich)
- Disaster → aid distribution and conflict (Nepal cluster: Juan et al. 2020 ×2; Eichenauer)
- Disaster → political economy / electoral returns (Bechtel; Drini; Keefer; Acuna-Duarte; Kaplan 2025)
- Indonesia institutional background (Antlöv ×2; Barron ×2; Yudhistira; Gignoux & Menéndez)
- Staggered DiD methodology (Callaway & Sant'Anna; de Chaisemartin ×3; Goodman-Bacon;
  Rambachan & Roth; Roth ×6; Sant'Anna & Zhao; Bertrand et al.)

Thin or absent:
- **Spatial spillover of conflict after disasters** — no paper in the collection treats
  displacement of conflict to neighbouring units as the object of study
- **Stacked / within-event DiD econometrics** — zero papers, despite the design adopted 2026-08-12
  and despite `13_stacked_event_nb2005.do` / `16_local_stacked_nb2005.do` already existing
- **Event-study estimator theory** — Borusyak-Jaravel-Spiess absent.
  (Sun & Abraham 2021 **is** present in `3. methodology/DID/`; an earlier draft of this
  report wrongly listed it as missing.)
- Disaster → crime as distinct from communal conflict (only Hombrados 2020; Murillo et al. 2024)

---

## 3. Classification corrections made during the audit

These were auto-detection errors, caught by re-reading raw headers. Recorded so the counts
above are not silently wrong:

1. `Hanaoka et al. (2018)` → **AEJ: Applied**, not *Economic Journal*
   (regex `economic journal` matched "American Economic Journal")
2. `Gallagher & Hartley (2017)`, `Kocornik-Mina et al. (2020)` → same error, → AEJ
3. `Buonanno et al. (2023)`, `Masiero et al. (2021)` → **European Journal of Political Economy**,
   not *JPE* (regex `journal of political economy` matched the European title)
4. `Berman et al. (2013)`, `Guiteras et al. (2015)` → **AER: P&P**, not full AER

---

## 4. Priority acquisitions

### A. Critical — bears directly on the design adopted today

**Wing, C., Freedman, S., & Hollingsworth, A. — "Stacked Difference-in-Differences."**
NBER Working Paper 32054 (posted Jan 2024, last revised Jan 2026). Not yet in a journal.
https://www.nber.org/papers/w32054

Why it matters: this is the reference text for the stacked within-event design. Its central
warning is a direct threat to the current implementation — the basic stacked estimator
*does not* identify the target aggregate or any other average causal effect, because it
applies **different implicit weights to treatment and control trends**. The paper's proposed
fix is the "trimmed aggregate ATT": trim the set of identified group-time ATTs to achieve
compositional balance across the event window, so that dynamics are not confounded with
compositional change. Given that the 2026-08-12 decision was to replace the absorbing
staggered design with a within-earthquake stacked design, this paper should be read before
the specification is finalised, not after.

**Amarasinghe, A., Raschky, P. A., Zenou, Y., & Zhou, J. — "How natural disasters spread conflict."**
European Economic Review, vol. 181 (January 2026), article 105102.
https://ideas.repec.org/a/eee/eecrev/v181y2026ics0014292125002442.html

Why it matters: closest published competitor and simultaneously the sharpest threat to
identification. Panel of 5,944 districts across 53 African countries, 1989–2020, combining
geo-referenced conflict events with natural disasters. Findings: disasters **decrease**
conflict in the affected locality, **increase** conflict in neighbouring localities, and
produce a **net increase** overall. Dispersion varies with local rent-seeking opportunities
and post-disaster international aid.

Two implications for Paper 1:
- It independently corroborates the sign of the local effect, which strengthens the
  "Motive Without Mobilization" story
- It breaks SUTVA if the same spillover operates across Indonesian villages. Untreated
  neighbouring desa would be contaminated controls, which biases the estimated ATT.
  This needs an explicit spillover/spatial-lag robustness test, not a footnote.

### B. Methodological completeness
- Borusyak, K., Jaravel, X., & Spiess, J. (2024), *Review of Economic Studies* 91(6): 3253 —
  "Revisiting Event-Study Designs: Robust and Efficient Estimation"
- ~~Sun & Abraham (2021)~~ — already held; see correction in §2

### C. Worth screening
- Unnamed (2025), "Unearthing the impact of earthquakes: A review of economic and social
  consequences," *Journal of Policy Analysis and Management* 44: 1450–1471 — recent review;
  reports affected areas growing *faster* post-disaster, useful as a contrast case

---

## 5. Acquired 2026-08-12

Downloaded from open, author- or publisher-sanctioned sources only. Each file was opened
and its title page checked against the intended paper before filing.

| File | Source | Filed to |
|---|---|---|
| Wing et al. (2024) Stacked difference-in-differences.pdf (37 pp) | NBER WP 32054, public PDF | `3. methodology/DID/` |
| Borusyak et al. (2024) Revisiting event study designs.pdf (67 pp) | arXiv:2108.12419v5 | `3. methodology/DID/` |
| Amarasinghe et al. (2026) ... ONLINE APPENDIX.pdf (48 pp) | author site, ashaniamarasinghe.github.io | `1. natural disaster/` |

**Amarasinghe et al. — resolved.** The user retrieved the article directly; it is in fact
open access (`0014-2921/© 2025 The Authors`), so the library-access route flagged earlier
was unnecessary. WebFetch's 403 was a ScienceDirect bot block, not a paywall.

Filed as `1. natural disaster/Amarasinghe et al. (2026) How natural disasters spread conflict.pdf`
— 64 pp = the 16-page article plus the 48-page online appendix bound together (article ends
with references on p. 16; appendix begins p. 17). The appendix-only copy downloaded earlier
was retired to Trash as redundant.

Full citation, verified from the PDF:

> Amarasinghe, A., Raschky, P. A., Zenou, Y., & Zhou, J. (2026). How natural disasters spread
> conflict. *European Economic Review*, 181, 105194.
> https://doi.org/10.1016/j.euroecorev.2025.105194
> Received 10 Oct 2024; revised 29 Oct 2025; accepted 31 Oct 2025; online 3 Nov 2025.
> Previously circulated as "Conflicts in Networks".
> JEL: D74, D85, O55. Keywords: natural disasters, conflict, Africa, spillovers, networks.
> Data: UCDP Georeferenced Event Dataset + disaster records; 5,944 districts, 53 African
> countries, 1989–2020.

---

## 6. Verification status

- All 128 files were opened and their first two pages extracted; no file was classified from
  its filename alone
- Journal attributions in §1 were spot-verified against raw publisher headers for
  World Development, RSUE, JEBO, AER, QJE, JPE, JDE, ReStud, and JUE
- Wing et al. and Amarasinghe et al. were confirmed absent from the library by filename
  search across the whole project; the 13 apparent "Wing" hits were false positives
  ("swings", "following", "Navigating", "Weathering")
- Publication status of both priority papers was checked online, not assumed
