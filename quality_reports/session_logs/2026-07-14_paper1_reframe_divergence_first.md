# Session Log: Paper 1 reframe to divergence-first (push score >91)

Date: 2026-07-14

## Goal
Raise Paper 1 holistic quality above the 91/92 submission gate without new data,
keeping earthquake->communal-conflict central and without losing substance.

## Diagnosis (binding constraint)
Econometric hygiene already passes the project rubric (CS2021+SunAbraham+dCdH,
Bacon, HonestDiD, Oster, Conley, correct lags/FE/clustering, verified numbers).
The gap to >91 was a FRAMING incoherence: front matter led with the fragile
communal decline (pooled CS p=0.034, warga null, province wild-cluster p~0.15,
equal-weighted event mean p=0.60) while the ROBUST result is the theft-vs-communal
divergence (shock-level bootstrap p=0.031, FWER<0.01). The conclusion already
led with the composition; the abstract/intro did not.

## Approach chosen
Surgical framing + prose edits only; no table/number changes; move nothing out
of the paper (author veto on losing substance).

## Decisions Log
- Title -> declarative "Motive Without Mobilization: How Earthquakes Reshape the
  Composition of Communal Conflict in Indonesia" (was question-mark form; also
  harmonizes with appendix running head).
- Abstract rewritten to lead with the divergence as "the clearest result," decline
  presented as net-effect "carried by the larger earthquakes"; honest caveats kept
  (income channel not identified; decline weaker under equal-earthquake inference).
- Contribution paragraph: one ~200-word run-on split into digestible sentences,
  divergence foregrounded as "the paper's central evidence"; ALL citations preserved
  (brancati2007, nel_righarts2008, slettebak2012, amarasinghe x2, bai2023, becker1968,
  dube_vargas2013, ray_esteban2017, blattman_miguel2010, barron_et_al2009).
- Fixed 2 style-guide violations: "I combine"/"I estimate" -> authorial "we".
- Broke the 156-word "Taking Stock" candor sentence into 6 sentences (readability;
  zero substance loss).
- Verify: latexmk exit 0, 118pp, no undefined refs/citations, numbers unchanged.

## Session End
Status: Done (framing coherence fixed, compiles clean).
Open (data-blocked, caps top-5 ceiling but not field-journal placement):
- Income/welfare channel needs Susenas microdata (request pending with BPS).
Next options:
- Run /review-paper 6-agent panel for an independent validated score.
LEARN tags:
- [LEARN:writing] When robust evidence and headline diverge, align front matter to
  the conclusion's own honesty; that framing fix is the highest-leverage score move.

## Addendum: Dube & Vargas (2013) integration (same day)
Studied full RESTUD paper incl. Table 2 (coffee int x price: guerrilla -0.611**,
paramilitary -0.160***, clashes -0.712***, casualties -1.828*; oil x price:
paramilitary +0.726***; N=17,604; KP F=15.94). Three prose edits to main.tex
(no numbers touched, compiles clean 118pp):
- E1 (framework income-destruction channel): expanded D&V to its full TWO-FORCES
  structure (opportunity-cost vs rapacity, net sign set by which dominates) + added
  positioning hook: D&V PURGE earthquake municipalities as a nuisance (their robustness
  drops 1999 coffee-region quake municipalities); we put that shock at the center.
- E2 (Mechanisms, rising-theft): converted hand-wave ("weaker guardianship/abandoned
  dwellings/aid inflows") into two NAMED, CITED motive-side forces (opportunity-cost +
  rapacity, \citep{dube_vargas2013}); sharpened argument = motive side is over-determined
  yet communal still fails to rise -> isolates the capacity channel.
- E3 (framework testable-implication 2): methodological positioning = our discrimination
  by differential OUTCOME response mirrors D&V's discrimination by differential COMMODITY
  response. Term "rapacity" defined (E1) -> named (E3) -> applied (E2): coherent ordering.
Caveat honored: used D&V for two-forces THEORY + discrimination STRATEGY only, framed
theft as individual/property-scale rapacity, NOT natural-resource rapacity by armed groups.
