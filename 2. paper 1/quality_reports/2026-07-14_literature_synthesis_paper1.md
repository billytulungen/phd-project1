# Literature Synthesis for Paper 1 — Strengthening the Argument
Date: 2026-07-14
Scope: full local corpus (38 PDFs in `0. literature/` + 185 markitdown conversions),
plus Travis Cassidy's PODES resources (web, not local). Focus: what strengthens the
identification, exposure measurement, mechanism, and positioning of the earthquake →
communal-conflict paper.

## Bottom line
The paper's DiD-methods and conflict-positioning citations are already strong. The
value is in **five additions** that close real gaps, each tied to a specific claim:
Cassidy (2025) for the PODES crosswalk; Irsyam et al. (2020) for the KRB sample;
Worden et al. (2012/2018) for MMI↔ground-motion; Buonanno et al. (2023) for the
capacity mechanism; and Borusyak & Hull (2023) for the non-random-exposure concern.

---

## 1. Travis Cassidy on PODES (NEW — highest data-section value)
**Cassidy, Traviss. 2025. "Revenue Persistence and Public Service Delivery." *Economic
Journal* 135(670): 2017–2053.** Companion resource: public crosswalks + do-files
merging PODES villages across 1993, 1996, 2000, 2003, 2005, 2008, 2011, 2014 (+ a
2013–2021 supplement) and to the 2010 population census; pemekaran/boundary handling
documented in the paper's Data Appendix (traviss-cassidy.com/code.html).

**Why it strengthens us.** Our single most exposed methodological choice is the
`id_parent_2003`/`id_parent_2005` parent-village crosswalk that makes the panel
balanced across pemekaran. Cassidy is the canonical, *published-in-a-top-field-journal*
PODES-merging methodology. Citing it (a) shows our crosswalk follows an accepted
standard rather than an ad hoc fix, (b) gives referees an external benchmark, and (c)
lets us frame our chain-crosswalk as consistent-with / validated-against Cassidy.
**Deploy:** Data section, village-harmonization paragraph (main.tex ~§4 "Village
boundary harmonization") and crosswalk-robustness appendix.

## 2. Irsyam et al. (2020), Indonesia national seismic hazard maps (NEW)
**Irsyam, M., et al. 2020. "Development of the 2017 National Seismic Hazard Maps of
Indonesia." *Earthquake Spectra* 36(S1): 112–136.** The authoritative source behind
Indonesia's official hazard mapping (fault catalog, GMPEs, PGA maps).

**Why.** The KRB Medium/High sample restriction is currently cited to PVMBG/ESDM only.
Irsyam et al. is the peer-reviewed scientific basis for the hazard classification and
for the Indonesian GMPEs, which also underpins any PGA/PGV work (referee Priority 2).
**Deploy:** Data §5.5 (sample restriction) and the PGA/PGV robustness paragraph.

## 3. Worden et al. (2012) + Worden et al. (2018), GMICE / ShakeMap interpolation (NEW)
**Worden, C.B., M.C. Gerstenberger, D.A. Rhoades, D.J. Wald. 2012. "Probabilistic
Relationships between Ground-Motion Parameters and Modified Mercalli Intensity in
California." *BSSA* 102(1): 204–221.** and **Worden et al. 2018 (spatial interpolation
of ground-motion, the ShakeMap engine).**

**Why.** We convert/interpret MMI and cite only **Wald et al. (1999)**. Worden (2012)
is the modern ground-motion-to-intensity conversion equation (GMICE) actually used in
current ShakeMap, and Worden (2018) is the interpolation that produces the raster we
overlay. Citing them upgrades exposure measurement from a 1999 relation to the current
USGS standard and directly supports the PGA/PGV conversion robustness (Priority 2).
**Deploy:** Treatment-variable/exposure construction (§ around main.tex:512) and the
PGA robustness paragraph (main.tex:3239).

## 4. Buonanno, Plevani & Puca (2023), earthquake hazard → civic capital (NEW — mechanism)
**Buonanno, Paolo, Giacomo Plevani, Marcello Puca. 2023. "Earthquake hazard and civic
capital." *European Journal of Political Economy*.** Finds earthquake hazard *increases*
civic capital and cooperation in Italian municipalities (neighbor-pair FE), driven by
high-magnitude past events.

**Why.** This is external, causal evidence for the exact node our mechanism needs:
seismic exposure can *build* the cooperative/organizational fabric of a community. It
gives the "motive without mobilization" story a published theoretical anchor for the
capacity/coordination channel that suppresses collective violence, and it is a natural
counterpoint to Bai (2023), who finds the opposite-signed legitimacy/focal-point
channel in historical China. Together they bracket why the sign is context-dependent.
**Caveat:** their outcome is long-run civic capital under hazard, not acute conflict, so
cite as "consistent with a capacity channel," not as identical design.
**Deploy:** Theory of change (§ "state capacity / social order") and mechanism
discussion.

## 5. Borusyak & Hull (2023), non-random exposure to exogenous shocks (NEW — identification)
**Borusyak, Kirill, Peter Hull. 2023. "Non-Random Exposure to Exogenous Shocks."
*Econometrica* (vol. 91).** Even when shocks are exogenous, exposure built by a known
formula (shock location/size mapped to units) is non-random; the fix is to recenter on
expected exposure across counterfactual shocks.

**Why.** Our MMI is exactly such a formula: quasi-random earthquakes mapped to fixed
village locations. Villages near faults have systematically higher *expected* exposure,
which is the identification threat we address by restricting to the KRB hazard band and
by village fixed effects. Borusyak–Hull provides the formal language for this concern
and a recentering benchmark. **Use conservatively:** cite to *frame* the concern and
argue the KRB restriction + village FE approximate the recentering logic; only claim a
full BH recentering if we actually implement it. Optional stronger version: implement a
shock-counterfactual recentering as a robustness (feasible but non-trivial).
**Deploy:** Identification/parallel-trends discussion.

---

## Already well-covered (no action needed)
- **Staggered DiD methods:** Goodman-Bacon (2021), Callaway–Sant'Anna (2021),
  Sun–Abraham (2021), de Chaisemartin–D'Haultfœuille (2024), Sant'Anna–Zhao (2020),
  Roth et al. (2023), Rambachan–Roth (2023), Bertrand et al. (2004) — all cited.
- **Earthquake–conflict positioning:** Bai (2023, opposite sign), Brancati (2007),
  Nel–Righarts (2008), Slettebak (2012), De Juan et al. (2020), Gignoux–Menéndez
  (2016), Kirchberger (2017) — all cited.
- **Opportunity-cost / conflict core:** Becker (1968), Dube–Vargas (2013), Miguel et
  al. (2004), Bazzi–Blattman (2014), Ray–Esteban (2017), Esteban–Ray — all cited.
- **Disaster–social capital:** Aldrich (2015), Cassar et al. (2017) — cited; Buonanno
  (2023) and Yamamura (2016) available to add depth if desired.

## Secondary/context candidates (optional)
- **Olken (2009)** TV/radio → social capital in Indonesia — context for the
  social-fabric mechanism; minor.
- **Voors et al. (2012)** Burundi, conflict exposure → social/risk preferences —
  supports "shocks reshape cooperation" but different shock; minor.
- **Yudhistira et al. (2021)** IT and local conflict in Indonesia (cited) — pairs with
  Olken for the information/coordination angle.

## Recommended citation priority
1. Cassidy (2025) — data credibility, highest marginal value, cheap to add.
2. Irsyam et al. (2020) — sample + PGA provenance.
3. Worden (2012/2018) — exposure measurement, supports Priority 2.
4. Buonanno et al. (2023) — mechanism anchor.
5. Borusyak & Hull (2023) — identification framing (conservative use).

All five are ready to drop into `references.bib`; verify exact vol/issue/pages for
Worden (2018) and Borusyak–Hull (2023) before final insertion.
