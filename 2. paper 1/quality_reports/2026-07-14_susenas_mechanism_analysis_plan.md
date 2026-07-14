# Susenas Mechanism Analysis Plan (ready-to-run on BPS data arrival)

**Goal:** Convert the paper's mechanism from "consistent with / disciplines competing
explanations" to **identified**, by testing the household economic channels directly.
This is the single change that most moves JDE/EER probability (referee consensus).

**Status:** Blocked on BPS Susenas microdata (data request pending). This plan pins
down the exact tests so they run immediately on arrival. Do NOT run until data lands.

---

## 1. The question the mechanism tests must answer

The reduced form: strong earthquakes REDUCE communal conflict (concentrated in
prior-conflict villages), while individual THEFT rises broadly. Three candidate
channels compete, and PODES alone cannot separate them:

| Force | Prediction for household economics | Prediction for conflict |
|---|---|---|
| **Opportunity-cost / income destruction** (Becker; Dube-Vargas) | income/consumption FALL, unemployment RISES | predicts MORE conflict (both individual and collective) — this is the force the reduced form must OVERCOME |
| **Capacity / mobilization disruption** (paper's reading) | consistent with welfare FALLING (economic stress is real) | collective violence FALLS because the shock destroys mobilization capacity, DESPITE the raised motive |

**Key point (correcting an earlier oversimplification):** welfare falling is
EXPECTED and SUPPORTIVE, not evidence for opportunity-cost. Opportunity-cost
"winning" would mean conflict RISES; since communal conflict FALLS, the capacity
channel dominates regardless of whether welfare falls. Economic stress (welfare
down) is the MOTIVE that surfaces as individual theft (which needs no collective
capacity); communal violence needs mobilization capacity, which the shock destroys,
so it falls even as the motive rises. This is "motive without mobilization."

**What Susenas actually tests (not a binary that could overturn the paper):**
1. **Confirm the economic stress exists** (welfare/employment path) — the motive
   that drives the theft rise.
2. **Quantify the opportunity-cost force the capacity channel must overcome** — the
   larger the welfare loss, the more impressive that communal conflict still falls,
   sharpening "motive without mobilization."
3. **Interpret the theft rise:** if welfare falls WITH theft rising, the theft is
   income-collapse-driven; if welfare holds/recovers (via aid, reconstruction
   labor), the theft rise is guardianship/aid/opportunity-driven and the
   opportunity-cost force is weak. Both are consistent with the reduced form.

---

## 2. Susenas variables required (Kor + Konsumsi/KP modules)

Aggregate household/individual → village-year (or kabupaten-year if village id
unavailable), weighted. Confidential microdata stays local/restricted (governance
rules); only aggregate analysis-ready outputs enter project outputs.

**Welfare / consumption (opportunity-cost & scarcity):**
- per-capita monthly consumption expenditure (real, deflated) — PRIMARY welfare proxy
- food vs non-food consumption shares (food share ↑ signals stress, Engel)
- poverty headcount / expenditure below line

**Labor market (opportunity-cost):**
- employment rate, unemployment rate (working-age)
- sector composition: share in agriculture vs construction vs services
  (construction ↑ = reconstruction labor demand, the Kirchberger 2017 margin)
- wage / earnings where available

**Housing damage / reconstruction (the shock's first-order effect):**
- housing quality / wall-roof-floor materials, ownership
- access to electricity, clean water (damage + recovery)

**Transfers / aid (post-disaster resources):**
- receipt of government transfers (Raskin/BPNT, PKH, BLT), aid
  (tests whether transfers offset the income shock — the "aid cushions welfare" path)

**Social / collective spending (capacity-adjacent):**
- religious/social contributions, community-fee spending (if in KP module)

---

## 3. Identification & merge

- Merge Susenas village/kabupaten-year aggregates to the SAME earthquake exposure
  (windowed first exposure, MMI≥VI at native-2005 boundaries) used for conflict.
- Same estimators as the conflict outcome for comparability:
  - CS(2021) absorbing first-exposure, village (or kabupaten) + wave FE, lagged controls;
  - report event-study leads (pre-trend test) for EACH welfare outcome;
  - earthquake-level bootstrap for shock-level inference (mirror the conflict tables).
- Timing: Susenas is annual, so it can resolve the SHORT-run (year 0-1) welfare path
  that PODES's triennial spacing cannot — a genuine value-add, not just replication.

## 4. Pre-registered predictions (commit before seeing data)

The reduced form already establishes that the capacity force dominates the
opportunity-cost force for COLLECTIVE violence (conflict falls, not rises). Susenas
sharpens the interpretation; either outcome below is consistent with the paper.

1. **Welfare FALLS (the sharper, more likely case):** per-capita consumption and
   employment fall (at least short-run), food share rises. This CONFIRMS the
   economic-stress motive that drives the theft rise, and makes "motive without
   mobilization" clean: the motive demonstrably rises (welfare down, the
   opportunity-cost force that predicts MORE conflict), yet communal conflict still
   falls, so the mobilization-capacity channel must overcome it. Quantify by how
   much (the size of the welfare loss the capacity channel overcomes).
2. **Welfare HOLDS UP or recovers** (via transfers, reconstruction labor demand,
   Kirchberger 2017): then the theft rise is NOT income-collapse-driven but reflects
   weaker guardianship, aid inflows, or opportunity, and the opportunity-cost force
   is weak — the capacity channel operates with little opposition. Also consistent.
3. **Recurrence link:** if welfare effects are ALSO concentrated in prior-conflict /
   high-polarization areas, that ties the household channel to the conflict
   concentration; if welfare moves everywhere but conflict only in prone villages,
   that separates the economic shock (broad) from the collective-violence margin
   (concentrated) — the paper's core distinction.

## 5. Deliverables when run

- Table: Susenas welfare/labor/transfer outcomes under the conflict design (CS +
  event study + shock-level bootstrap), parallel to the conflict tables.
- One paragraph in §7 (Mechanisms) upgrading "disciplines competing explanations"
  to an identified statement: whether the shock lowers household welfare (confirming
  the motive behind the theft rise) and, given that communal conflict still falls,
  by how much the mobilization-capacity channel overcomes the opportunity-cost force.
- Update abstract/intro: "We do not identify the economic channel directly" →
  the identified statement the data support.

## 6. Do-file skeleton (create on data arrival)

```
28_susenas_prep.do        -- ingest Susenas Kor+KP, build village/kab-year aggregates (weighted)
29_susenas_merge.do       -- merge to earthquake exposure (windowed first exposure, MMI>=VI)
30_susenas_channels.do    -- CS(2021) + event study + earthquake bootstrap on each channel outcome
31_susenas_tables.do      -- esttab -> tab_susenas_channels; event-study figures
```

**Governance:** confidential raw Susenas microdata must NOT enter shared outputs,
git, or markitdown; only weighted village/kab-year aggregates. No YOLO/skip-perms on
raw BPS microdata.
