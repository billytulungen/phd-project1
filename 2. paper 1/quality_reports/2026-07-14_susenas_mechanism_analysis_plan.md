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

| Channel | Prediction for household economics | Prediction for conflict |
|---|---|---|
| **Opportunity-cost / income destruction** (Becker; Dube-Vargas) | income/consumption FALL, unemployment RISES | should RAISE conflict — contradicted by reduced form |
| **Scarcity / resource stress** (Ray-Esteban) | welfare FALLS | raises individual predation (theft ↑), not collective |
| **Capacity / mobilization disruption** (paper's reading) | welfare need not fall much; recovery/labor demand may RISE | lowers collective violence via contact/coordination loss |

**The decisive test:** does household welfare fall (opportunity-cost/scarcity) or
hold up / recover (capacity)? If welfare does NOT collapse but theft rises, the
theft is a *composition* signal, not an income-collapse signal, and the capacity
reading survives. If welfare collapses AND conflict still falls, the capacity
channel must dominate the opportunity-cost channel — quantify by how much.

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

1. **If capacity channel is right:** per-capita consumption does NOT fall
   significantly after exposure (or recovers by year 1-2); construction employment
   RISES; transfers RISE; food share roughly flat. Theft rise is then a composition
   signal, not income collapse.
2. **If opportunity-cost dominates:** consumption and employment FALL, food share
   RISES — which would sit in tension with the conflict decline and require the
   capacity channel to be even stronger to overturn it. Report honestly either way.
3. **Recurrence link:** if welfare effects are ALSO concentrated in prior-conflict /
   high-polarization areas, that ties the household channel to the conflict
   concentration; if welfare moves everywhere but conflict only in prone villages,
   that separates the economic shock (broad) from the collective-violence margin
   (concentrated) — the paper's core distinction.

## 5. Deliverables when run

- Table: Susenas welfare/labor/transfer outcomes under the conflict design (CS +
  event study + shock-level bootstrap), parallel to the conflict tables.
- One paragraph in §7 (Mechanisms) upgrading "disciplines competing explanations"
  to a directional statement on the opportunity-cost vs capacity split.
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
