# Stata 19 — Causal Inference and Treatment-Effects Estimation Reference Manual
## Comprehensive Study Notes

**Source:** *Stata Causal Inference and Treatment-Effects Estimation Reference Manual, Release 19*
StataCorp LLC, Stata Press, College Station, TX, 2025. ISBN-13: 978-1-59718-420-5. Revision 9.
786 pages, 58 command entries + Glossary + Index.

**Suggested citation:** StataCorp. 2025. *Stata 19 Causal Inference and Treatment-Effects Estimation Reference Manual*. College Station, TX: Stata Press.

**Location:** `5. main literature/3. methodology/Stata manuals/`

**Files in this folder** (all filenames prefixed `StataCorp (2025) `):

| File | Engine | Size | Use |
|---|---|---|---|
| `Stata 19 Causal Inference and Treatment-Effects Estimation Reference Manual.pdf` | — | 6.7 MB | The source PDF |
| `CAUSAL manual - STUDY NOTES.md` | — | 0.4 MB | **This file** — comprehensive digest of all 58 entries + Glossary |
| `CAUSAL manual - docling.md` | Docling (layout + table models) | 2.9 MB / 27,006 lines | **Best all-round read** — clean prose, Unicode math, tables rendered as pipe-tables |
| `CAUSAL manual - markitdown.md` | MarkItDown stack (pdfminer.six, `LAParams(word_margin=0.1)`) | 1.8 MB | Flat Markdown-ish text |
| `CAUSAL manual - layout.txt` | `pdftotext -layout` (poppler) | 2.2 MB / 36,978 lines | **Highest fidelity for Stata console output** — monospace coefficient columns preserved |

All three conversions run cover-to-cover (p. 1 through the index on p. 781) and were verified complete.
Line numbers cited in §0 below refer to the **`- layout.txt`** file.

> **Fidelity notes.**
> - For **Stata output blocks** (regression tables, coefficient columns) use the **layout.txt** version.
> - For **narrative text, equations, and the manual's own tables** use the **docling.md** version.
> - ⚠️ MarkItDown's default PDF path (pdfplumber) **silently strips inter-word spaces** on this document —
>   the first pass produced 12,195 run-together tokens and only 93,706 recoverable words. The file kept here
>   was regenerated through pdfminer.six with `word_margin=0.1`, giving **223,979 words and 172 residual
>   run-together tokens** (mostly URLs and DOIs), in line with the other two engines. If you re-run MarkItDown
>   yourself, expect the broken output unless you set `LAParams` explicitly.
> - Docling and pdftotext each report **0** run-together tokens.
> - The three are complementary; none alone is lossless.

---

# 0. Map of the Manual

Line numbers refer to the `- layout.txt` file; page numbers to the PDF.

| # | Entry | Page | Line |
|---|---|---|---|
| 1 | Intro — Introduction to causal inference and treatment-effects estimation | 1 | 172 |
| 2 | Causal inference commands | 16 | 910 |
| 3 | cate | 24 | 1268 |
| 4 | cate postestimation | 86 | 4409 |
| 5 | DID intro | 104 | 5238 |
| 6 | didregress | 119 | 5935 |
| 7 | didregress postestimation | 157 | 7668 |
| 8 | eteffects | 175 | 8453 |
| 9 | eteffects postestimation | 187 | 8989 |
| 10 | etpoisson | 192 | 9194 |
| 11 | etpoisson postestimation | 206 | 9814 |
| 12 | etregress | 210 | 9968 |
| 13 | etregress postestimation | 238 | 11261 |
| 14 | gencohort | 243 | 11447 |
| 15 | hdidregress | 245 | 11501 |
| 16 | hdidregress postestimation | 267 | 12598 |
| 17 | latebalance | 283 | 13416 |
| 18 | latebalance density | 287 | 13607 |
| 19 | latebalance overid | 290 | 13727 |
| 20 | latebalance summarize | 292 | 13797 |
| 21 | lateffects | 294 | 13865 |
| 22 | lateffects postestimation | 307 | 14490 |
| 23 | lateoverlap | 310 | 14598 |
| 24 | mediate intro | 314 | 14760 |
| 25 | mediate | 329 | 15424 |
| 26 | mediate postestimation | 369 | 17415 |
| 27 | mediate multiple | 381 | 17929 |
| 28 | mediate multiple postestimation | 425 | 20017 |
| 29 | stteffects | 432 | 20302 |
| 30 | stteffects intro | 433 | 20331 |
| 31 | stteffects ipw | 453 | 21244 |
| 32 | stteffects ipwra | 463 | 21674 |
| 33 | stteffects postestimation | 493 | 23354 |
| 34 | stteffects ra | 503 | 23792 |
| 35 | stteffects wra | 514 | 24281 |
| 36 | tebalance | 522 | 24645 |
| 37 | tebalance box | 535 | 25356 |
| 38 | tebalance density | 540 | 25546 |
| 39 | tebalance overid | 545 | 25791 |
| 40 | tebalance summarize | 550 | 26010 |
| 41 | teffects | 556 | 26267 |
| 42 | teffects intro | 557 | 26302 |
| 43 | teffects intro advanced | 570 | 26902 |
| 44 | teffects aipw | 584 | 27541 |
| 45 | teffects ipw | 608 | 28838 |
| 46 | teffects ipwra | 617 | 29205 |
| 47 | teffects multivalued | 627 | 29646 |
| 48 | teffects nnmatch | 637 | 30116 |
| 49 | teffects postestimation | 653 | 30917 |
| 50 | teffects psmatch | 661 | 31261 |
| 51 | teffects ra | 670 | 31662 |
| 52 | telasso | 682 | 32176 |
| 53 | telasso postestimation | 704 | 33232 |
| 54 | teoverlap | 707 | 33350 |
| 55 | xthdidregress | 714 | 33693 |
| 56 | xthdidregress postestimation | 736 | 34814 |
| 57 | xtswitchdid | 737 | 34827 |
| 58 | xtswitchdid postestimation | 766 | 36306 |
| — | Glossary | 773 | — |
| — | Subject and author index | 781 | — |

A `+` after an entry title in the manual's own table of contents marks **StataNow** features
(features released between Stata versions to StataNow subscribers): `didregress`, `hdidregress`,
`hdidregress postestimation`, all four `latebalance` entries, `lateffects`, `lateffects postestimation`,
`lateoverlap`, `mediate multiple`, `mediate multiple postestimation`, `xthdidregress`,
`xthdidregress postestimation`, `xtswitchdid`, `xtswitchdid postestimation`.

**Manual shorthand used in cross-references:** `[U]` User's Guide, `[R]` Base Reference,
`[CAUSAL]` this manual, `[LASSO]`, `[XT]` panel data, `[ST]` survival, `[ERM]` extended regression,
`[SEM]`, `[SVY]`, `[TS]`, `[G]` graphics, `[D]` data management, `[P]` programming, `[M]` Mata.

---

# 1. Intro — Introduction to causal inference and treatment-effects estimation
*(pp. 1–15)*

Sections: Description · Remarks and examples · References.
Recommended deeper reading given by StataCorp: Imbens and Rubin (2015), Robins and Greenland (1992),
Hernán and Robins (2020), Pearl (2009).

## 1.1 Motivation: causation versus association

Causal questions ask what happens **under an intervention**, or what *would have happened* had a variable
not changed. Associative questions only describe observed patterns.

| Causal question | Associative counterpart |
|---|---|
| Does receiving a treatment cure the illness? | How do cure rates compare between treated and untreated patients? |
| What would inflation have been had the Fed not raised rates? | Is there a correlation between interest rates and inflation? |
| Does smoking reduce fetal growth? | Is mean birthweight different for smoking vs. non-smoking mothers? |
| Does raising the minimum wage decrease unemployment? | Is the unemployment rate different in states that raised the minimum wage? |

**Running example ("Statanium").** A software company asks whether the *number of breaks* taken by
developers causes higher *productivity*. Unit = developer; treatment = taking additional breaks;
outcome = productivity improvement.

**The three-figure argument (Figures 1–4):**
- Figure 1 — randomized experiment: `X → Y`, `T → Y`, **no** arrow `X → T`. Treatment is controlled by the
  experimenter, hence unrelated to all other determinants of the outcome.
- Figure 2 — observational data: arrows from `X` to **both** `T` and `Y`. The measured `T`–`Y` association now
  contains the causal path `T → Y` **plus** the non-causal backdoor path `T ← X → Y`.
- Figure 3 — raw scatter of productivity on breaks: **positive** slope.
- Figure 4 — same scatter split by job satisfaction (dissatisfied / satisfied / highly satisfied): within each
  level the slope turns **negative**.

That sign reversal is **Simpson's paradox** (Blyth 1972). The overall effect appears positive but flips once
adjusted for a confounder. Moral: if job satisfaction is unobserved or ignored, the estimated association
cannot be read as causal.

## 1.2 Causal inference workflow (three phases)

Following Pearl (2009), Imbens (2020), Heckman and Pinto (2022):

1. **Hypothetical modeling.** State assumptions about relationships among variables — not only treatment and
   outcome but anything related to either. *These assumptions are not testable from data*; their validity must
   come from theory or the researcher's expertise.
2. **Causal effect identification.** Given those assumptions, determine whether the causal effect *can* be
   identified.
3. **Parameter estimation.** Only if phase 2 succeeds, estimate — using the commands in
   `[CAUSAL] Causal inference commands`.

## 1.3 Potential-outcomes framework

Motivated by the idea of a **natural experiment** (Imbens 2020): find settings/identification strategies where
assignment is *as good as random* even though data are observational.

Lineage: Splawa-Neyman (1923) → Fisher (1925), who added **physical randomization**, formally defining the
treatment-assignment mechanism → Rubin (1974), formal introduction → Imbens and Rubin (2015).

**Notation.** Unit `i`; binary treatment `T_i ∈ {0,1}`; binary outcome `Y_i`. Potential outcome of treatment
level `t` for unit `i` is `Y_i(T_i = t)` or `Y_i(t)`.

- Treated group: units with `T = 1`. Control group: `T = 0`.
- **Observed-outcome / consistency link:** `Y_i = T_i·Y_i(1) + (1 − T_i)·Y_i(0)`.
- A potential outcome that is **not** observed is a **counterfactual outcome**.
- **Fundamental problem of causal inference** (Holland 1986): for a given unit only one potential outcome is
  ever observed.

### Treatment-effect estimands

**Individual treatment effect (ITE)**
```
ITE_i = Y_i(T_i = 1) − Y_i(T_i = 0)
```
Not directly identifiable without assumptions on counterfactuals and assignment. Still useful — e.g. in
epidemiology, estimated ITEs indicate whether a treatment is likely to help a particular patient.

**Average treatment effect (ATE)** — a.k.a. average causal effect:
```
ATE = E[Y(1) − Y(0)] = E[Y(1)] − E[Y(0)]                                    (1)
```
The ATE *exists* if `E[Y(1)] ≠ E[Y(0)]`.

Interpretations: Statanium — expected productivity difference if **all** developers took extra breaks versus
**none** did. Illness — expected difference in the proportion cured if everyone were treated vs. no one.
Minimum wage — expected change in the unemployment rate if the minimum wage were raised for everyone vs.
left unchanged.

**Association difference** (the naive contrast) is
```
E[Y | T = 1] − E[Y | T = 0]   estimated by   (Σ Y_i T_i)/(Σ T_i)  −  (Σ Y_i(1−T_i))/(Σ(1−T_i))
```
`T` and `Y` are *associated* if `E[Y|T=1] ≠ E[Y|T=0]`. **In general ATE ≠ association difference**;
were they equal, association would be causation.

**Figure 5** makes the distinction geometrically: to infer **causation** we imagine each intervention applied
to the *entire* population and contrast `E[Y(1)]` with `E[Y(0)]` *in the same population*; to infer
**association** we condition on `T = t` and contrast **subsets** of the population.

**Average treatment effect on the treated (ATET)**
```
ATET = E[Y(1) | T = 1] − E[Y(0) | T = 1]
```
Useful when interest is in those who actually received treatment — how a treatment performs for the
subpopulation it targeted. Statanium: expected productivity difference for developers who took extra breaks
versus what their productivity would have been had they not. Minimum wage: effect for the states that
actually enacted the increase.

**Additional estimands.**
- *Mediation.* `T` may affect `Y` directly and indirectly via a **mediator** `M` (`T → M → Y`). Example:
  breaks improve focus, focus raises productivity. Direct/indirect effect estimands: Robins and Greenland
  (1992), VanderWeele (2015), Pearl and MacKenzie (2018).
- *Heterogeneous treatment effects.* Recent surge of interest (Athey and Imbens 2016; Künzel et al. 2019;
  Nie and Wager 2021). At subgroup level the estimand is the **conditional average treatment effect (CATE)**:
  ```
  CATE = E[Y(1) | X = x] − E[Y(0) | X = x]
  ```

### Assumptions required in the potential-outcomes framework

Goal: conditions under which `ATE = E[Y(1)] − E[Y(0)] = E[Y|T=1] − E[Y|T=0]`.
A causal quantity is **identifiable** if it can be computed from a *statistical* quantity `E[Y|T=t]` —
something estimable from data.

1. **SUTVA** (stable unit treatment value assumption), together with consistency: for a given unit, the
   treatment of *other* units does not affect that unit's outcome. Two distinct failure sources:
   - *Consistency violation* (Cole and Frangakis 2009; Schwartz, Gatto, and Campbell 2011). Usually caused by
     **vagueness of the assigned treatment**: "additional breaks" could be one break or three, so `Y(T=t)` is
     not well defined if different doses have different effects.
   - *Interference*: units influenced by others' assignment — spillovers, noncompliance, social networks.
     E.g. controls notice treated developers are less productive and change their own behaviour.
     See Hernán and Robins (2020, ch. 3).
2. **Unconfoundedness** — a.k.a. conditional-independence, ignorability, exchangeability:
   ```
   (Y(1), Y(0)) ⟂⟂ T | X
   ```
   Makes treated and control comparable *within strata defined by X*. Intuition: had the treatment gone to the
   control group instead, the ATE would be unchanged.
   ⚠️ **Critical distinction:** `Y(t) ⟂⟂ T | X` does **not** imply `Y ⟂⟂ T | X`. On the contrary, if the ATE is
   nonzero then `Y` and `T` *are* associated.
3. **Overlap / positivity:** `P(T = t | X = x) > 0` — assignment must be stochastic. If highly satisfied
   developers are *always* treated, `T = 0` is meaningless for them. **Unlike unconfoundedness, overlap can
   sometimes be verified from data.** See Hernán and Robins (2020, ch. 12).

When all three hold, the ATE is identified and the `teffects` suite applies.

### Relaxing causal assumptions

Unconfoundedness is **not testable**. Unobserved confounders (endogeneity) are handled by endogenous-treatment
estimators or instrumental-variable methods (Imbens and Rubin 2015; Wooldridge 2010; Angrist and Pischke 2009).

The potential-outcomes framework is *not* restricted to selection-on-observables. It also permits recovering
the **ATET by controlling for individual and time-varying unobservables without covariate adjustment** — the
**difference-in-differences** method, which compares the *change* in outcomes between treatment and control
groups over time.

## 1.4 Causal diagrams (DAGs / SCM)

Intellectual lineage: geneticist Wright (1921, 1934); econometricians Frisch and Waugh (1933), Haavelmo (1944).
Early econometricians were formalizing that, unlike correlation, the regression of `Y` on `T` has a **natural
direction** and differs from the regression of `T` on `Y`. Led to Pearl (2009) and Heckman and Pinto (2022),
and to **"the ladder of causality"** (Pearl and MacKenzie 2018) — lowest rung = association, higher rungs =
causal queries.

DAGs = nodes + directed edges. **Absence of an edge means no direct causal effect.** Unlike SEM path diagrams,
**independent unobserved error terms are not drawn** in DAGs.

**Figure 6 (left) — unconfoundedness.** `X` confounds `T` and `Y` but is *observed*, so it can be adjusted for
as a covariate. The path `T ← X → Y` is a **backdoor path** (it enters the *back* of node `T`). Not conditioning
on `X` leaves the path **open** and the causal effect unestimable. Adjusting for `X` closes all paths entering
`T` — the **backdoor path criterion** is met.

**Figure 6 (right) — instrumental variable.** `X` is *unobserved* (shaded node), so it cannot be conditioned
on and the backdoor criterion fails. But `Z` can serve as an instrument: it has **no direct effect on `Y`** and
there are **no unobserved confounders between `Z` and `X` or between `Z` and `Y`**.

For complex graphs, algorithms exist to check identification and construct a **valid adjustment set**:
Shpitser and Pearl (2008), Pearl (2009), Maathuis and Colombo (2015), Perković et al. (2015),
van der Zander, Liśkiewicz, and Textor (2019).

### Worked DAG example — polycystic kidney disease and mortality

Five-year mortality of polycystic kidney disease (PKD) among patients undergoing peritoneal dialysis (PD);
hypothetical model borrowed from Evans et al. (2012).

**Table 2. Variable definitions**

| Node | Meaning |
|---|---|
| PKD | polycystic kidney disease — **treatment** |
| M | mortality — **outcome** |
| A | patient age |
| G | patient gender |
| C (CI) | patient's comorbidities summary index |
| PD | indicator for patients undergoing peritoneal dialysis |
| AT | type of medical assistance — **unobserved** (gray node) |
| DT | type of peritoneal dialysis |

If *all* variables were observed, the effect would be identified by the backdoor criterion. But `AT` is
unobserved, leaving three unblocked backdoor paths:

```
P1: PKD ← CI → AT → M
P2: PKD ← A  → AT → M
P3: PKD ← CI ← G  → AT → M
```

⚠️ **Against the common misconception:** conditioning on *all* observed variables does **not** fix this.
Consider `PKD → DT ← AT` — a **v-structure** with `DT` a **collider**. PKD and AT are unrelated because the
collider *blocks* the path. Including `DT` would *introduce* selection bias through `PKD → DT ← AT → M`.

Resolution: P1, P2, P3 are all blocked by conditioning on `CI` and `A`. **`{CI, A}` is the necessary minimal
sufficient adjustment set.** Then estimate, e.g.
```stata
. teffects ipw (M) (PKD CI A)
```

## 1.5 Importance of identification before estimation

Two simulated examples clearing up the misconception that "it is harmless to control for more variables."
Further reading: Cinelli, Forney, and Pearl (2024); Hünermund, Louw, and Caspi (2021).

### Example 1 — collider bias (v-structure), Figure 7: `T → X ← Y`

DGP (`N = 1,000`, `ε_T, ε_Y, ε_X ~ N(0,1)`):
```
T := ε_T
Y := ε_Y
X := 2×T − 0.5×Y + ε_X
```
True causal effect of `T` on `Y` is **0** (the collider `X` blocks the path).

*Controlling for the collider (wrong):* `regress Y T X` →

| Y | Coefficient | Std. err. | t | P>\|t\| | [95% conf. interval] |
|---|---|---|---|---|---|
| T | .8088171 | .0607918 | 13.30 | 0.000 | .6895225 .9281117 |
| X | −.3942266 | .0263994 | −14.93 | 0.000 | −.4460314 −.3424219 |
| _cons | .0345212 | .0289833 | 1.19 | 0.234 | −.0223541 .0913965 |

(N = 1,000; F(2,997) = 111.51; R² = 0.1828; Root MSE = .91653)

*Not controlling (right):* `regress Y T` →

| Y | Coefficient | Std. err. | t | P>\|t\| | [95% conf. interval] |
|---|---|---|---|---|---|
| T | .0049212 | .0312266 | 0.16 | 0.875 | −.0563562 .0661986 |
| _cons | .0347662 | .0320452 | 1.08 | 0.278 | −.0281175 .0976498 |

(F(1,998) = 0.02; R² = 0.0000; Root MSE = 1.0134) — recovers the true effect of **0**.

`T` and `X` both look great "for prediction purposes" judged by p-values; `X` is nonetheless a **bad control**
for the causal question.

### Example 2 — descendant of a collider, Figure 8: `T → Y → X`

Here the harm from controlling `X` is **not explicit**. Recall the omitted error nodes: with `ε_Y` present,
`Y` is a collider (`T → Y ← ε_Y`), and `Y → X` makes `X` a **descendant of the collider**. Controlling on a
descendant of a collider induces an association between `T` and `ε_Y` (Pearl 2009, sec. 11.3), opening a
backdoor path and destroying identification.

DGP:
```
T := ε_T
Y := 2×T + ε_Y
X := −0.5×Y + ε_X
```
True causal effect = **2**.

*`regress Y T X` (wrong):*

| Y | Coefficient | Std. err. | t | P>\|t\| | [95% conf. interval] |
|---|---|---|---|---|---|
| T | 1.626137 | .0379613 | 42.84 | 0.000 | 1.551644 1.700631 |
| X | −.3942266 | .0263994 | −14.93 | 0.000 | −.4460314 −.3424219 |
| _cons | .0345212 | .0289833 | 1.19 | 0.234 | −.0223541 .0913965 |

(F(2,997) = 2631.17; R² = 0.8407) — biased toward 1.63.

*`regress Y T` (right):*

| Y | Coefficient | Std. err. | t | P>\|t\| | [95% conf. interval] |
|---|---|---|---|---|---|
| T | 2.004921 | .0312266 | 64.21 | 0.000 | 1.943644 2.066199 |
| _cons | .0347662 | .0320452 | 1.08 | 0.278 | −.0281175 .0976498 |

(F(1,998) = 4122.35; R² = 0.8051) — recovers **2**.

**Takeaway.** Determine *whether and how* the effect is identified **before** estimating. Many ordinary Stata
regression commands can estimate treatment effects once identification holds; Stata additionally offers
purpose-built commands.

## 1.6 References cited in Intro

Angrist & Pischke (2009) *Mostly Harmless Econometrics*; Athey & Imbens (2016, PNAS 113:7353–7360);
Bareinboim, Correa, Ibeling & Icard (2022); Blyth (1972, JASA 67:364–366); Cinelli, Forney & Pearl (2024,
*Sociological Methods and Research* 53:1071–1104, "A crash course in good and bad controls");
Cole & Frangakis (2009, *Epidemiology* 20:3–5); Evans, Chaix, Lobbedez, Verger & Flahault (2012,
*BMC Med Res Methodol* 12:156); Fisher (1925); Frisch & Waugh (1933, *Econometrica* 1:387–401);
Haavelmo (1944, *Econometrica* 12 Suppl.:1–115); Heckman & Pinto (2022, NBER WP 29787);
Hernán & Robins (2020) *Causal Inference: What If*; Holland (1986, JASA 81:945–960);
Hünermund, Louw & Caspi (2021, arXiv:2108.11294); Imbens (2020, JEL 58:1129–1179);
Imbens & Rubin (2015); Künzel, Sekhon, Bickel & Yu (2019, PNAS 116:4156–4165);
Maathuis & Colombo (2015, *Ann. Statist.* 43:1060–1088); Nie & Wager (2021, *Biometrika* 108:299–319);
Pearl (2009) *Causality* 2nd ed.; Pearl & MacKenzie (2018) *The Book of Why*; Perković, Textor, Kalisch &
Maathuis (2015); Peters, Janzing & Schölkopf (2017); Robins & Greenland (1992, *Epidemiology* 3:143–155);
Rubin (1974, *J. Educ. Psychol.* 66:688–701); Schwartz, Gatto & Campbell (2011);
Shpitser & Pearl (2008, JMLR 9:1941–1979); Splawa-Neyman (1923); van der Zander, Liśkiewicz & Textor (2019,
*Artificial Intelligence* 270:1–40); VanderWeele (2015); Wooldridge (2010); Wright (1921, 1934).

---

# 2. Causal inference commands — Introduction to causal inference commands
*(pp. 16–23)*

A selection guide. For each command family the manual reports: data type required, assumptions, estimands
(ATE / ATET / POM), outcome type (continuous, binary, count, fractional, nonnegative), treatment type
(binary, multivalued, continuous), and **which models must be specified** (outcome, treatment, both, none).

## 2.1 `teffects` — cross-sectional treatment effects

Assumptions: **SUTVA + unconfoundedness + overlap**.

| Command | Estimator |
|---|---|
| `teffects ra` | Regression adjustment |
| `teffects ipw` | Inverse-probability weighting |
| `teffects ipwra` | Inverse-probability-weighted regression adjustment |
| `teffects aipw` | Augmented inverse-probability weighting |
| `teffects nnmatch` | Nearest-neighbor matching |
| `teffects psmatch` | Propensity-score matching |

| Command | Estimand | Outcome types | Treatment types | Models specified |
|---|---|---|---|---|
| `teffects ra` | ATE, ATET, POM | continuous, binary, count, fractional, nonnegative | binary, multivalued | outcome |
| `teffects ipw` | ATE, ATET, POM | continuous, binary, count, fractional, nonnegative | binary, multivalued | treatment |
| `teffects ipwra` | ATE, ATET, POM | continuous, binary, count, fractional, nonnegative | binary, multivalued | outcome + treatment |
| `teffects aipw` | ATE, ATET, POM | continuous, binary, count, fractional, nonnegative | binary, multivalued | outcome + treatment |
| `teffects psmatch` | ATE, ATET | continuous, binary, count, fractional, nonnegative | binary | treatment |
| `teffects nnmatch` | ATE, ATET | continuous, binary, count, fractional, nonnegative | binary | outcome\* |

\* `nnmatch` includes covariates for modeling the outcome but **does not require specification of a functional
form** for the outcome model.

## 2.2 `stteffects` — survival-time treatment effects

Assumptions: SUTVA + unconfoundedness + overlap, **plus correct adjustment for censoring**.

| Command | Estimator |
|---|---|
| `stteffects ra` | Survival-time regression adjustment |
| `stteffects wra` | Survival-time weighted regression adjustment |
| `stteffects ipw` | Survival-time inverse-probability weighting |
| `stteffects ipwra` | Survival-time inverse-probability-weighted regression adjustment |

| Command | Estimand | Treatment types | Models specified |
|---|---|---|---|
| `stteffects ra` | ATE, ATET, POM | binary, multivalued | outcome |
| `stteffects wra` | ATE, ATET, POM | binary, multivalued | outcome + censoring |
| `stteffects ipw` | ATE, ATET, POM | binary, multivalued | treatment + censoring |
| `stteffects ipwra` | ATE, ATET, POM | binary, multivalued | outcome + treatment + censoring (optional) |

## 2.3 `telasso` — treatment effects with lasso-selected controls

Cross-sectional data; uses lasso to select among **many potential control variables**.
Assumptions: SUTVA + unconfoundedness + overlap.
Outcome: continuous, binary, count, or nonnegative. Treatment: **binary only**.
Models specified for **both** outcome and treatment. Estimands: ATE, ATET, POM.

## 2.4 `cate` — conditional average treatment effects

Three CATE estimates:
- **IATE** (individualized ATE) — conditional on observation-level characteristics; **one per observation**.
- **GATE** (group ATE) — conditional on **prespecified** groups; one effect per group.
- **GATES** (sorted group ATE) — for a prespecified *number* of groups, formed from **quantiles of the
  individual-level treatment-effect values**.

Purpose: study treatment-effect heterogeneity and evaluate treatment-assignment policy.
Assumptions: SUTVA + unconfoundedness + overlap.
Outcome: **continuous** only. Treatment: **binary**.
Fits a CATE function, an outcome model, and a treatment-assignment model. CATE function estimated by the
**partialing-out (PO)** or **AIPW** estimator, via random forest or parametric regression. Outcome and
treatment models estimated with **cross-fitting** via lasso, random forest, or parametric regression.

## 2.5 `lateffects` — local average treatment effects (compliers)

Cross-sectional data **with an instrument**. The instrument may be treatment *assignment* (experimental) or a
variable that **encourages, persuades, or otherwise motivates** individuals to self-select into a treatment
status (observational). Estimand: average treatment effect **for compliers** = **LATE**.

Assumptions: SUTVA, unconfoundedness, overlap — but note these are defined **with respect to the propensity
score of the instrument, not of the treatment indicator**. Plus: **exclusion restriction** (instrument affects
outcome only through treatment) and **no defiers** (nobody acts contrary to assignment).

| Command | Estimator |
|---|---|
| `lateffects ipwra` | Inverse-probability-weighted regression adjustment |
| `lateffects kappa` | Normalized kappa |
| `lateffects balancing` | Normalized covariate balancing |

| Command | Estimand | Outcome types | Treatment | Instrument | Models specified |
|---|---|---|---|---|---|
| `lateffects ipwra` | LATE | continuous, binary, count, fractional | binary | binary | outcome + treatment + instrument |
| `lateffects kappa` | LATE | continuous | binary | binary | instrument |
| `lateffects balancing` | LATE | continuous | binary | binary | instrument |

## 2.6 Difference in differences

Setting: some units observed **both before and after** a treatment, some remain untreated.

| Command | Purpose |
|---|---|
| `didregress` | DiD, repeated cross-sections |
| `xtdidregress` | DiD, panel data |
| `hdidregress` | Heterogeneous DiD, repeated cross-sections |
| `xthdidregress` | Heterogeneous DiD, panel data |
| `gencohort` | Create a cohort variable for heterogeneous DiD |
| `xtswitchdid` | DiD with **switching** treatments, panel data |

- `didregress` / `hdidregress` → **repeated cross-sectional** data; `xtdidregress` / `xthdidregress` → **panel**.
- `didregress` / `xtdidregress` estimate **a single ATET**.
- `hdidregress` / `xthdidregress` allow **heterogeneous** effects and report **separate ATETs for each time and
  treatment cohort**.
- These estimators require treatments that are **binary and absorbing**. Assumptions: SUTVA, unconfoundedness,
  overlap, **plus parallel trends**.
- `xtswitchdid` estimates **event-study** effects for panel data where treatments may be **multivalued and
  switching (nonabsorbing)**. Assumptions: **parallel trends and no anticipation**.

## 2.7 Endogenous treatment (`et` commands)

For when unconfoundedness is **violated** because assignment is not independent of potential outcomes.

| Command | Estimand | Outcome types | Treatment | Models specified |
|---|---|---|---|---|
| `eteffects` | ATE, ATET, POM | continuous, binary, count, fractional, nonnegative | binary | outcome + treatment |
| `etpoisson` | ATE, ATET, POM | count, nonnegative | binary | outcome + treatment |
| `etregress` | ATE, ATET, POM | continuous | binary | outcome + treatment |

- `eteffects` provides ATE, ATET, POM **directly**.
- `etregress` estimates the **ATE directly**; ATET and POM come from `margins` afterwards.
- `etpoisson` — ATE, ATET, and POM **all** obtained from `margins` afterwards.

## 2.8 Causal mediation

`mediate` fits models with **one or two mediators**.
- Single mediator: outcome and mediator may be continuous, binary, count, nonnegative; treatment may be
  binary, multivalued, **or continuous**.
- Two mediators: fits **parallel as well as sequential** mediation models and gives a decomposition into
  **all path-specific effects**. Outcome and mediator must be **continuous**; treatment binary or continuous.
- Assumptions: SUTVA + unconfoundedness + overlap.

Single-mediator estimands: **NIE** (natural indirect effect), **NDE** (natural direct effect),
**PNIE** (pure natural indirect effect), **TNDE** (total natural direct effect), **TE** (total causal effect).

Two-mediator estimands: **NIE₁, NIE₂** (indirect through each mediator alone), **NIE₁₂** (through both,
sequential), **MS-NIE₁, MS-NIE₂** (mediator-specific natural indirect effects), **NDE**, **TE**.

## 2.9 Extended regression models (ERM)

Account for treatment (exogenous or endogenous), endogenous covariates, and **nonrandom sample selection** —
one at a time or in combination. Cross-sectional and panel.

| Command | Outcome |
|---|---|
| `eregress` / `xteregress` | continuous |
| `eintreg` / `xteintreg` | interval-censored |
| `eprobit` / `xteprobit` | binary |
| `eoprobit` / `xteoprobit` | ordinal |

All allow **binary and multivalued treatments**. After fitting, use **`estat teffects`** to get ATE, ATET, POM.
See `[ERM] Intro 1`.

Related: when accounting **only** for endogenous covariates, `eregress` and `ivregress` give equivalent
parameter estimates. `ivregress`, `ivprobit`, `ivpoisson`, `ivtobit` handle endogeneity (unobserved
confounding); sometimes their parameter is directly the causal effect, otherwise postestimation yields
ATE/ATET/POM.

## 2.10 `margins`

Available after many estimation commands. Once identification assumptions are satisfied, ordinary estimation
+ `margins` yields ATE, ATET, POM. Example:
```stata
. regress y c.x##i.trt, vce(robust)
. margins trt, vce(unconditional)        // POM
. margins r.trt, vce(unconditional)      // ATE — the r. operator requests the contrast
```
The ATE is a **contrast** of the POM. See `[R] margins`.

---

# 3. `cate` — Conditional average treatment-effects estimation
*(pp. 24–85 — the longest entry in the manual)*

Sections: Description · Quick start · Menu · Syntax · Options · Remarks and examples · Stored results ·
Methods and formulas · References · Also see.

## 3.1 Description

`cate` estimates **conditional average treatment effects (CATEs)** — ATEs conditional on a set of variables
along which effects may vary. Three flavours:

- **IATE** — individualized ATE, conditional on observation-level characteristics; one per observation.
- **GATE** — group ATE, conditional on **prespecified** groups.
- **GATES** — sorted group ATE, for a prespecified *number* of groups formed from **quantiles of the IATEs**.

`cate` fits an **outcome model** and a **treatment-assignment model** (via cross-fitting with lasso, random
forest, or parametric regression) and then the **CATE function** itself (partialing-out `po` or augmented
IPW `aipw` estimator, via random forest or linear regression).

## 3.2 Syntax

```stata
* Partialing-out estimator
cate po   (ovar catevarlist) (tvar) [if] [in] [, options]

* Augmented inverse-probability weighting estimator
cate aipw (ovar catevarlist) (tvar) [if] [in] [, options]
```
- `ovar` — a **continuous** outcome.
- `catevarlist` — covariates of the CATE model (the conditioning variables for the treatment effects). May
  contain factor variables.
- `tvar` — must be **binary**.

`collect` is allowed.

### Menu
Statistics ▸ Causal inference/treatment effects ▸ Continuous outcomes ▸ Conditional average treatment effects

## 3.3 Options

**Model**

| Option | Meaning |
|---|---|
| `controls(varlist)` | control variables for the outcome and treatment models. If omitted, `catevarlist` alone are the covariates in both models. |
| `group(varname)` \* | compute the GATE for each level of `varname`. The grouping variable is added as a factor variable in `catevarlist`. |
| `group(#)` \* | divide the data into `#` groups from IATE quantiles and compute GATESs |
| `rseed(#)` | random-number seed (equivalent to `set seed #`). **Required for reproducibility** — random numbers produce the cross-fitting split samples. |
| `xfolds(#)` | folds for cross-fitting; default `xfolds(10)` |

\* Only one of `group(varname)` or `group(#)`.

`group(#)` ordering convention: with `group(4)` the **first** group holds observations with IATE estimates
**above the 75th percentile**, the second between the 50th and 75th, the third between 25th and 50th, the last
below the 25th.

**Method**

| Option | Default | Choices |
|---|---|---|
| `omethod(om_spec)` | `lasso` | `lasso[, lasso_options]` (linear lasso), `sqrtlasso[, …]`, `rforest[, rforest_options]`, `regress` |
| `tmethod(tm_spec)` | `lasso` | `lasso[, …]` (logit lasso), `rforest[, …]`, `logit`, `probit` |
| `cmethod(cm_spec)` | `rforest` | `rforest[, …]`, `regress` |

`lasso_options` allowed: `selection()`, `grid()`, `stop()`, `cvtolerance()`, `bictolerance()`,
`tolerance()`, `dtolerance()` (see `[LASSO] lasso options`). If `selection()` is not specified,
**`selection(plugin)` is assumed** — the plugin penalty parameter.

**`rforest_options`**

| Option | Default | Meaning |
|---|---|---|
| `samprate(#)` | `0.5` | sampling rate (without replacement) for observations per tree; must be in (0,1). Random per-tree samples make the forest more robust to overfitting. |
| `ntrees(#)` | `2000` | number of trees. More trees ⇒ more stable estimates but longer computation. |
| `cintrees(#)` | `2` | trees per group/bag in the **bootstrap of little bags** used for CIs. Trees in the same bag draw from the same half-size sample, which lets us estimate the variance of the forest's prediction. |
| `splitminobs(#)` | `6` | minimum observations required in a node to split it |
| `splitmeanvars(#)` | `ceil(sqrt(p)+20)` | mean number of variables searched per node. Actual count = `max(min(m,p),1)` with `p` = dim(`catevarlist`) and `m ~ Poisson(#)`. |
| `nohonest` | — | do **not** use an honest tree. ⚠️ **CIs and SEs for the forest's prediction cannot be estimated when `nohonest` is specified** — honest splitting is what permits inference. |
| `honestrate(#)` | `0.5` | fraction of the tree's sample `S` used as part `A` (splitting); part `B` labels the tree |

**Advanced**

| Option | Meaning |
|---|---|
| `reestimate` | recompute GATEs/GATESs under a new `group()` **without refitting the IATE function** — much faster. Two usages: (a) `reestimate group(new_varname)` requires `new_varname` to have been a **factor variable in `catevarlist`** in the previous `cate`; (b) `reestimate group(#)` requires that `group(#)` was specified previously. |
| `oob` | use out-of-bag prediction instead of cross-fitting. Requires **both** `omethod(rforest)` and `tmethod(rforest)`. Generally faster. ⚠️ **Cannot compute GATESs — may not be combined with `group(#)`** (nor with `xfolds()`). |
| `treatcontrols(varlist)` | use `varlist` as treatment-model controls instead of `controls()`. **AIPW estimator only.** |
| `pstolerance(#)` | overlap tolerance; default `1e-5`. `cate` **exits with an error** if any observation's estimated propensity score is below it. |
| `osample(newvar)` | generate indicator for observations violating overlap |
| `rflistwise` | use listwise deletion when random forest is used for all models. By default, when `omethod(rforest)`, `tmethod(rforest)` and `cmethod(rforest)` are **all** specified, observations with missing covariates **are used** (random forest can handle them). |

**Reporting:** `level(#)`, `[no]log`, and standard `display_options`
(`noci`, `nopvalues`, `noomitted`, `vsquish`, `noemptycells`, `baselevels`, `allbaselevels`, `nofvlabel`,
`fvwrap(#)`, `fvwrapon(style)`, `cformat()`, `pformat()`, `sformat()`, `nolstretch`).

## 3.4 Concepts

### Why CATE and not just ATE
The ATE fully characterizes the distribution of effects **only if the effect is constant**. With heterogeneous
effects, "the estimated ATE may be close to zero when some groups experience positive effects while other
groups experience adverse effects." Metaphor used by the manual: the ATE is a microscope at the coarsest
setting; CATEs let you zoom in. Two-fold advantage: (1) understanding heterogeneity; (2) a foundation for
**optimizing treatment assignment**.

### Formal definition
```
CATE ≡ τ(x) = E{ y_i(1) − y_i(0) | x_i = x }
```

**Partial linear model** (constant-effect case):
```
y = d·τ + g(x,w) + ε
d = f(x,w) + u
⇒ y(1) = τ + g(x,w) + ε ;  y(0) = g(x,w) + ε ;  ATE = τ
```
**Heterogeneous version:**
```
y = d·τ(x) + g(x,w) + ε
⇒ y(1) = τ(x) + g(x,w) + ε ;  y(0) = g(x,w) + ε ;  E{y(1) − y(0)|x} = τ(x)
```
`τ(x)` is a function of **x only, not w**. `w` is an optional, potentially **high-dimensional** vector of
extra controls for the outcome and treatment models. No parametric assumption is imposed on `τ(x)` or
`g(x,w)`.

If one *does* impose `τ(x) = x'β` and `g(x,w) = x'γ₁ + w'γ₂`, the model is just a regression of `y` on
`x`, `w`, and `d × x` interactions. `cate` instead targets the general nonparametric case via the
**generalized random forest** of Athey, Tibshirani, and Wager (2019).

### The three versions in detail
- **IATE.** Finest level. Under unconfoundedness, `τ(x)` is identifiable and estimable **if x is
  low-dimensional and τ(x) is smooth enough** in the sense of Athey, Tibshirani, and Wager (2019). Note the
  manual's terminology warning: "In literature, people often refer to IATE as CATE, even though IATE is a
  special version of CATE."
- **GATE.** `τ(g) = E{y_i(1) − y_i(0) | G_i = g}`. ⚠️ **The group variable `G_i` must be specified *before*
  analyzing the data to avoid p-value hacking** (Head et al. 2015).
- **GATES.** Groups discovered data-driven from sorted IATEs, then GATEs estimated as usual.

### Questions `cate` answers
1. Are the treatment effects heterogeneous?
2. How do the treatment effects vary with some variables?
3. Do the treatment effects vary between prespecified groups?
4. Do the data discover groups where treatment effects are different?

Plus, with `estat policyeval` / `estat ate`:
1. If we implement a policy, how would the average outcome in the population change?
2. Which policy is better among a candidate set?

## 3.5 Overview of the `cate` suite

**Estimation**

| Command | What it does | Source |
|---|---|---|
| `cate po` | IATE function via the **PO estimator**, using the generalized random forest. **Default; also known as causal forest.** | Nie and Wager (2021); Athey, Tibshirani, and Wager (2019) |
| `cate aipw` | IATE function via the **AIPW estimator**, using the honest regression random forest by default | Knaus (2022); Kennedy (2023); Wager and Athey (2018) |
| `cate …, group(varname)` | GATEs = means of the model-implied **AIPW scores** over the group variable | Semenova and Chernozhukov (2021); Knaus (2022) |
| `cate …, group(#)` | GATESs for `#` groups from IATE rankings | Chernozhukov et al. (2006) |

**Prediction** — `predict` gives the IATE function `τ(x)`, its standard errors, and lower/upper pointwise CI
bounds. SEs and CIs come from the **bootstrap of little bags** (Athey, Tibshirani, and Wager 2019).

**Visualization**

| Command | Plot |
|---|---|
| `categraph histogram` | histogram of estimated IATEs — preliminary view of heterogeneity |
| `categraph gateplot` | GATE or GATES estimate + CI per group; shows the trend |
| `categraph iateplot` | IATE function as one x varies, others fixed |

**Inference**

| Command | Purpose |
|---|---|
| `estat heterogeneity` | test whether treatment effects are heterogeneous (Chernozhukov et al. 2006) |
| `estat gatetest` | test whether estimated GATEs/GATESs are equal across groups |
| `estat classification` | compare means of a variable between the largest-effect and smallest-effect groups |
| `estat ate` | ATE for a subpopulation — useful for policy evaluation |
| `estat projection` | linear regression of estimated IATE on variables — linear approximation of the IATE function |
| `estat series` | **nonparametric series regression** of the IATE on variables (B-spline, piecewise polynomial spline, or polynomial basis) (Semenova and Chernozhukov 2021) |
| `estat policyeval` | evaluate/compare prespecified treatment-assignment policies |

## 3.6 The five workflows

**Workflow 1 — Exploiting the IATE function heterogeneity**
```stata
cate po (y x1-x5) (treat), controls(w1-w100)
categraph histogram
estat heterogeneity
estat projection x1-x5
estat ate if x1 > 0.8
estat iateplot x1, at((mean) x2-x5)
```

**Workflow 2 — Prespecified group hypothesis testing**
```stata
cate aipw (y x1-x5) (treat), controls(w1-w100) group(gvar)
categraph gateplot
estat gatetest
```

**Workflow 3 — Data-driven group hypothesis testing**
```stata
cate aipw (y x1-x5) (treat), controls(w1-w100) group(5)
categraph gateplot
estat gatetest
estat classification x1
```

**Workflow 4 — Evaluation of counterfactual policies**
```stata
cate po (y x1-x5) (treat), controls(w1-w100)
estat policyeval policy1
estat policyeval policy1 policy2
```

**Workflow 5 — Evaluating policies designed using the IATE estimates** (train/test split)
```stata
splitsample, split(0.6 0.4) generate(group)
cate po (y x1-x5) (treat) if group == 1, controls(w1-w100)
predict tauhat if group == 2
cate po (y x1-x5) (treat) if group == 2, controls(w1-w100)
estat ate if group == 2
estat ate if group == 2 & tauhat >= 50
```

## 3.7 Worked examples — 401(k) eligibility and net financial wealth (examples 1–7)

Data: `assets3.dta`, excerpt from **Chernozhukov and Hansen (2004)**; households in the **1990 Survey of
Income and Program Participation (SIPP)**. Outcome `assets` (net financial assets), treatment `e401k`
(401(k) eligibility). Covariates on the head of household: `incomecat`, `age`, `educ`, `pension`, `married`,
`ira`, `ownhome`, `twoearn`. **N = 9,913.**

```stata
. use https://www.stata-press.com/data/r19/assets3
. global catecovars age educ i.(incomecat pension married twoearn ira ownhome)
```

### Example 1 — Explore treatment-effect heterogeneity (PO, no extra controls)
```stata
. cate po (assets $catecovars) (e401k), rseed(12345671)
```
Header: Estimator **Partialing out**; Outcome model **Linear lasso**; Treatment model **Logit lasso**;
CATE model **Random forest**; folds in cross-fit **10**; outcome/treatment/CATE variables all **17**.

| Parameter | Coef. | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| **ATE** `e401k` (Eligible vs Not eligible) | **7937.182** | 1153.017 | 6.88 | 0.000 | 5677.309 – 10197.05 |
| **POmean** `e401k` Not eligible | 14016.38 | 833.4423 | 16.82 | 0.000 | 12382.87 – 15649.9 |

Reading: if everyone were 401(k)-eligible, net financial assets would average **$7,937 more** than if no one
were; net financial assets are expected to be **$14,016** if no one is eligible.

Sequence in the log: cross-fit folds → *Performing random forest for IATE* → *Estimating AIPW scores* →
*Estimating ATE*. ⚠️ The **AIPW scores** here are **not** the AIPW *estimator* — they are doubly robust
estimates of individual-level treatment effects whose average is the ATE.

`categraph histogram` → `(bin=39, start=-40204.13, width=2975.4332)`. Effects mostly positive with a **fat
right tail**, so the ATE may understate the effect for some groups.

⚠️ **The histogram is not evidence of heterogeneity.** With a small sample or a very large `catevarlist`,
estimation noise alone produces a well-spread histogram even when the true CATE function is constant. Test it:

```stata
. estat heterogeneity
Treatment-effects heterogeneity test
H0: Treatment effects are homogeneous
    chi2(1) =   4.11        Prob > chi2 = 0.0427
```

`estat projection` (no varlist ⇒ projects the AIPW scores on all of `x`): N = 9,913, F(11, 9901) = 4.90,
Prob > F = 0.0000, R² = 0.0045, Adj R² = 0.0034, Root MSE = 1.146e+05.

| Term | Coef. | Robust SE | t | P>\|t\| |
|---|---|---|---|---|
| age | 205.1206 | 117.9809 | 1.74 | 0.082 |
| educ | −442.4583 | 488.4721 | −0.91 | 0.365 |
| incomecat 1 | −2439.222 | 2013.522 | −1.21 | 0.226 |
| incomecat 2 | 1874.817 | 2295.155 | 0.82 | 0.414 |
| incomecat 3 | 5707.689 | 3298.341 | 1.73 | 0.084 |
| **incomecat 4** | **18194.6** | 5398.391 | **3.37** | **0.001** |
| pension (Receives) | 3817.355 | 2454.437 | 1.56 | 0.120 |
| married (Married) | −2399.333 | 3403.066 | −0.71 | 0.481 |
| twoearn (Yes) | −1428.041 | 4347.025 | −0.33 | 0.743 |
| ira (Yes) | −2438.404 | 3619.217 | −0.67 | 0.500 |
| ownhome (Yes) | 3162.649 | 1669.587 | 1.89 | 0.058 |
| _cons | 232.7251 | 8072.023 | 0.03 | 0.977 |

Interpretation given: being in the highest income category raises the 401(k) eligibility effect on assets by
**$18,195** over the lowest income category, **if** effects are linearly approximated by `x`.

`categraph iateplot educ` holds other covariates fixed: continuous at sample means (`age` = 41.05891),
factors at base levels. Below 10 years of education effects look constant; larger for 12–14 years; varying
for 15+. **But CIs are wide, so one cannot conclude the IATEs vary across education levels.**

### Example 2 — Add high-dimensional controls
```stata
. global fvars incomecat pension married twoearn ira ownhome
. global controls c.(educ age)#i.($fvars)
. cate po (assets $catecovars) (e401k), rseed(12345671) controls($controls) nolog
```
Now **47** outcome and treatment controls (CATE variables still 17).

| Parameter | Coef. | Robust SE | z | 95% CI |
|---|---|---|---|---|
| **ATE** | **8107.563** | 1144.817 | 7.08 | 5863.763 – 10351.36 |
| POmean (Not eligible) | 13902.88 | 838.5924 | 16.58 | 12259.27 – 15546.49 |

Larger than example 1's $7,937. Histogram `(bin=39, start=-41089.941, width=2938.3059)`.
`estat heterogeneity`: chi2(1) = **4.19**, Prob > chi2 = **0.0406** — same conclusion.

### Example 3 — GATEs over prespecified groups

Income categories (`table incomecat, stat(min income) stat(max income) stat(median income) nototal`):

| Income category | Minimum | Maximum | Median |
|---|---|---|---|
| 0 | 0 | 17,196 | 12,240 |
| 1 | 17,214 | 26,523 | 21,735 |
| 2 | 26,526 | 37,275 | 31,482 |
| 3 | 37,296 | 53,841 | 44,379 |
| 4 | 53,844 | 242,124 | 69,612 |

Levels 0–1 low income, 2–3 middle, 4 high.

```stata
. cate, group(incomecat) reestimate
```

| GATE `incomecat` | Coef. | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| 0 | 4089.228 | 900.535 | 4.54 | 0.000 | 2324.212 – 5854.244 |
| 1 | 830.3422 | 1687.517 | 0.49 | 0.623 | −2477.13 – 4137.815 |
| 2 | 5602.296 | 1300.555 | 4.31 | 0.000 | 3053.256 – 8151.336 |
| 3 | 9084.531 | 2265.143 | 4.01 | 0.000 | 4644.933 – 13524.13 |
| 4 | 20929.77 | 4706.377 | 4.45 | 0.000 | 11705.44 – 30154.1 |
| **ATE** | 8107.563 | 1144.817 | 7.08 | 0.000 | 5863.763 – 10351.36 |
| POmean (Not eligible) | 13902.88 | 838.5924 | 16.58 | 0.000 | 12259.27 – 15546.49 |

Higher earners benefit more. `estat gatetest`: chi2(4) = **21.84**, Prob > chi2 = **0.0002**.

`contrast r.incomecat` (note the benign `warning: cannot perform check for estimable functions`):

| Contrast | df | chi2 | P>chi2 | Contrast est. | Std. err. | 95% CI |
|---|---|---|---|---|---|---|
| 1 vs 0 | 1 | 2.90 | 0.0884 | −3258.886 | 1912.767 | −7007.84 – 490.0682 |
| 2 vs 0 | 1 | 0.91 | 0.3388 | 1513.068 | 1581.899 | −1587.397 – 4613.534 |
| 3 vs 0 | 1 | 4.20 | 0.0404 | 4995.303 | 2437.588 | 217.7184 – 9772.887 |
| 4 vs 0 | 1 | 12.35 | 0.0004 | 16840.54 | 4791.758 | 7448.869 – 26232.22 |
| Joint | 4 | 21.84 | 0.0002 | | | |

Home ownership (`cate, group(ownhome) reestimate`):

| GATE `ownhome` | Coef. | Robust SE | z | 95% CI |
|---|---|---|---|---|
| 0 | 3319.503 | 795.4385 | 4.17 | 1760.472 – 4878.534 |
| 1 | 10858.26 | 1742.672 | 6.23 | 7442.69 – 14273.84 |

`estat gatetest`: chi2(1) = **15.49**, p = **0.0001**.
`contrast r.ownhome`: Yes vs No = **7538.76** (SE 1915.627), 95% CI 3784.201 – 11293.32.

### Example 4 — ATEs over values of a **continuous** variable (`estat series`)

Semenova and Chernozhukov (2021) propose a nonparametric **series regression** of the AIPW scores on `Z`.

```stata
. estat series income if income <= 150000, graph knots(5)
Cubic B-spline estimation      Number of obs = 9,884      Number of knots = 5
```
| | Effect | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| income | **.1966117** | .0521898 | 3.77 | 0.000 | .0943216 – .2989018 |

*Note: Effect estimates are averages of derivatives.* So the average marginal effect of a change in income on
the treatment effect is about **$0.20**. Sample restricted to income ≤ $150,000 (the 99th percentile) to
limit outlier influence. The series graph reveals a **more nuanced and nonlinear** income–effect relation
than the categorical `gateplot`, though CIs widen at high income.

### Example 5 — The AIPW estimator (fully interactive model)

```
asset(1) = g₁(x,w) + ε₁
asset(0) = g₀(x,w) + ε₂
e401k    = f(x,w₂) + u
```
`w₂` defaults to `w` but can differ. Three nuisance functions must be estimated. **More general than the
partial linear model** because the treatment effect may interact with both `x` and `w`.

```stata
. cate aipw (assets $catecovars) (e401k), rseed(12345671) controls($controls)
```
Log shows **two potential-outcome models plus a treatment model** fit by ten-fold cross-fitting
(linear lasso for the POs, logit lasso for treatment).

| Parameter | Coef. | Robust SE | z | 95% CI |
|---|---|---|---|---|
| **ATE** | **8164.364** | 1151.125 | 7.09 | 5908.2 – 10420.53 |
| POmean (Not eligible) | 13910.87 | 842.0945 | 16.52 | 12260.39 – 15561.34 |

Close to example 2's $8,108.

**PO vs AIPW — the trade-off (stated twice in the entry):**
- Both are **Neyman orthogonal** ⇒ robust to machine-learning estimation error in the nuisance functions.
- **AIPW is asymptotically more efficient** than PO (Kennedy 2023).
- **AIPW is doubly robust** — only one of the outcome model or the treatment model needs to be correctly
  specified for a consistent ATE (Chernozhukov et al. 2018).
- **AIPW allows different controls in outcome vs treatment models** (`treatcontrols()`).
- ⚠️ **PO is more robust when propensity scores are near 0 or 1.** AIPW must invert `f(x,w)` or `1 − f(x,w)`,
  so it **may be undefined** when propensity estimates approach the boundary. PO has no such problem.

With `treatcontrols($controls c.age#c.age)` (48 treatment controls vs 47 outcome controls) the ATE is
**unchanged at 8164.364** — results robust to that control specification.

### Example 6 — Data-driven group hypothesis testing (GATES)

```stata
. cate po (assets $catecovars) (e401k), rseed(12345671) controls($controls) group(4) xfolds(5)
```
Log adds *Estimating IATE rankings* inside each fold — **rankings are computed by cross-fitting to avoid
overfitting** (one sample estimates the IATE function, a different sample predicts it).

| GATES `rank` | Coef. | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| 1 | 13529.88 | 3792.728 | 3.57 | 0.000 | 6096.266 – 20963.49 |
| 2 | 11190.14 | 1646.548 | 6.80 | 0.000 | 7962.962 – 14417.31 |
| 3 | 4026.967 | 1154.876 | 3.49 | 0.000 | 1763.452 – 6290.481 |
| 4 | 3993.897 | 1627.408 | 2.45 | 0.014 | 804.236 – 7183.558 |
| **ATE** | 8183.327 | 1148.204 | 7.13 | 0.000 | 5932.888 – 10433.77 |
| POmean | 13881.65 | 840.706 | 16.51 | 0.000 | 12233.89 – 15529.4 |

⚠️ **Important caveat spelled out by the manual:** the highest-ranking group does **not necessarily** have a
greater GATES than the lowest, because rankings come from cross-fitting. "The rankings depend on the IATE
estimates' quantiles in each cross-fitting fold but not the whole sample. Thus, an observation with a higher
ranking implies only that this observation has greater IATE estimates compared with other observations in a
particular fold." If effects really are homogeneous, GATES estimates will look similar across ranks.

```stata
. estat gatetest 1 4
chi2(1) = 5.34    Prob > chi2 = 0.0209
```

`estat classification` — t tests with equal variances comparing rank 1 vs rank 4:

| Variable | Group 1 mean (n=2,480) | Group 4 mean (n=2,475) | diff | SE | t | df |
|---|---|---|---|---|---|---|
| `income` | 62,522.61 | 26,420.44 | 36,102.17 | 631.2817 | 57.1887 | 4953 |
| `ownhome` | .8584677 | .4056566 | .4528112 | .0120983 | 37.4278 | 4953 |
| `age` | 45.16815 | 35.26747 | 9.90067 | .2828416 | 35.0043 | 4953 |

All p < 0.0001. **Conclusion:** individuals who are **older, own a home, and have higher income** see a
substantially larger effect of 401(k) eligibility on net financial assets — learned without any ex-ante
assumption.

`cate, group(2) reestimate` (2 ranking levels): rank 1 = 12360.48 (SE 2067.996), rank 2 = 4010.449 (SE 997.4399).

### Example 7 — Flexible models (parametric vs random forest)

Three models to specify: **outcome**, **treatment-assignment** (both nuisance), and **CATE** (object of
interest).

*Fully parametric:* `τ(x) = x'β`, so
```
asset = e401k·(x'β) + x'γ₁ + ε
Pr(e401k = 1|x) = exp(x'γ₂)/{1 + exp(x'γ₂)}
```
```stata
. cate po (assets $catecovars) (e401k), rseed(12345671) omethod(regress) tmethod(logit) cmethod(regress) nolog
```
ATE = **7904.218** (SE 1155.565, z 6.84); POmean = 13977.45 (SE 831.0932).
`categraph iateplot educ` now gives a **straight line** (as forced by `τ(x) = x'β`), showing a **downward**
trend in education with **CIs including zero at every education level** — a conclusion *very different* from
examples 1–2. "It may imply that the parametric assumptions on the IATE function are too strong."

*Fully nonparametric with out-of-bag:*
```stata
. cate po (assets $catecovars) (e401k), rseed(12345671) omethod(rforest) tmethod(rforest) oob
```
Header reports *Number of folds in cross-fit = 1*. ATE = **8225.258** (SE 1173.862, z 7.01);
POmean = 14016.34 (SE 850.1257). `estat heterogeneity`: chi2(1) = **4.07**, p = **0.0437**.
`categraph iateplot educ` is now **nonlinear**, with larger effects for 12–15 years of education.

**Method-choice guidance (stated in both Remarks and Methods and formulas):**
- **Random forest** — suitable when covariates are **low-dimensional relative to N** and the function is
  smooth enough; fewest assumptions; but **cannot handle high-dimensional controls like lasso** and is
  **much slower** with many observations.
- **Lasso** — semiparametric, approximating a function with basis functions; works well when the DGP is
  **sparse** (few nonzero coefficients among high-dimensional controls); generally **faster** than random forest.
- **Parametric regression** — easy to compute and interpret but imposes strong, often unsatisfiable assumptions.

### Example 8 — Treatment-assignment policy evaluation (lung transplants)

**Policy value:**
```
Π(π) = E{ π_i · y_i(1) + (1 − π_i) · y_i(0) }
```
with `π_i ∈ [0,1]` a prespecified assignment probability. Policy comparison: `Π(π_A) − Π(π_B)`.

Data: fictional `lung.dta`, inspired by **Koch, Vock, and Wolfson (2018)**. **Bilateral lung transplant (BLT)**
has a higher short-term death rate but greater quality-of-life improvement than **single lung transplant (SLT)**.
Outcome `fev1p` = percentage of predicted FEV1 (forced expiratory volume in one second) one year post-op;
treatment `transtype`. **31 variables** on patients and donors; N = **937**.

```stata
. global cvars bmip heightp o2amt lungals centervol walkdist bmid heightd distd lungpo2 hratio ischemict
. global fvars diabetesp karn racep sexp lifesvent assisvent o2rest raced smoked cmv deathcause diabetesd expandd sexd lungalloc genderm racem
. global catecovars c.($cvars) i.($fvars)
. global controls  c.($cvars)#i.($fvars)
. generate policy1 = walkdist > 500 & !diabetesp & !missing(walkdist)
. cate aipw (fev1p $catecovars) (transtype), rseed(12345671) controls($controls) nolog
```
Header: 454 outcome controls, 454 treatment controls, 46 CATE variables.

| Parameter | Coef. | Robust SE | z | 95% CI |
|---|---|---|---|---|
| **ATE** `transtype` (BLT vs SLT) | 37.5243 | .1646795 | 227.86 | 37.20153 – 37.84707 |
| POmean SLT | 46.49502 | .2025403 | 229.56 | 46.09805 – 46.892 |

`estat policyeval treatall treatnone` (where `treatall = 1`, `treatnone = 0`):

| | Coef. | Robust SE | z | 95% CI |
|---|---|---|---|---|
| Value: treatall | 84.01932 | .3085432 | 272.31 | 83.41459 – 84.62406 |
| Value: treatnone | 46.49502 | .2025403 | 229.56 | 46.09805 – 46.892 |
| Contrast (treatall vs treatnone) | 37.5243 | .1646795 | 227.86 | 37.20153 – 37.84707 |

**Identity worth remembering:**
```
Π(treatnone) = E{0·fev1p(1) + 1·fev1p(0)} = E{fev1p(0)} = POmean for SLT = 46.5
Π(treatall)  = E{1·fev1p(1) + 0·fev1p(0)} = E{fev1p(1)}                    = 84.0
Π(treatall) − Π(treatnone) = ATE                                          = 37.5
```
**The ATE is a special case of policy evaluation** — everyone treated vs no one treated.

`estat policyeval policy1` → Value = **72.66426** (SE .714435).
`estat policyeval policy1 transtype` → policy1 = 72.66426, observed `transtype` = 66.53891 (SE .5149955);
**Contrast = 6.125348** (SE .9130896, z 6.71, 95% CI 4.335725 – 7.91497). Average FEV1% would be **6.1
percentage points higher** under `policy1` than under the observed assignment.

## 3.8 Stored results (`e()`)

**Scalars:** `e(N)`, `e(n_xfolds)`, `e(k_controls_om)`, `e(k_controls_tm)`, `e(k_cate_covars)`,
`e(gateslevel)` (sub-levels in the data-driven group if `group(#)`), plus per-model random-forest tuning
scalars for outcome (`_om`), treatment (`_tm`) and CATE (`_cm`) models: `e(samprate_*)`, `e(ntrees_*)`,
`e(cintrees_*)`, `e(splitminobs_*)`, `e(splitmeanvars_*)`, `e(honestrate_*)`.

**Macros:** `e(cmd)`=cate, `e(cmdline)`, `e(depvar)`, `e(tvar)`, `e(gate_var)`, `e(cate_covars)`,
`e(covars_om)`, `e(covars_tm)`, `e(lasso_selection_om)`, `e(lasso_selection_tm)`, `e(estimator)`,
`e(omethod)`, `e(tmethod)`, `e(cmethod)`, `e(title)`, `e(predict)`, `e(vce)`, `e(vcetype)`, `e(rngstate)`,
`e(properties)`, `e(marginsnotok)`.

**Matrices:** `e(b)`, `e(V)`. **Functions:** `e(sample)`. Also `r(table)` in `r()`.

## 3.9 Methods and formulas

### PO for the partial linear model

Model: `y = d·τ(x) + g(x,w) + ε`, `d = f(x,w) + u`.

Unconfoundedness implies `E(ε|x,w) = E(u|x,w) = 0`, hence `E(d|x,w) = f(x,w)`, and
```
E(y|x,w) = f(x,w)·τ(x) + g(x,w)
y − E(y|x,w) = {d − f(x,w)}·τ(x) + ε          ← g(x,w) is removed
```
With `h(x,w) = E(y|x,w)`, form partialed-out residuals `ỹ = y − ĥ(x,w)`, `d̃ = d − f̂(x,w)`, then solve the
**local moment condition**
```
Σᵢ [ α(xᵢ)·d̃ᵢ·{ỹᵢ − d̃ᵢ·τ(x)} ] = 0
```
where `α(xᵢ)` are **local weights** giving more weight to observations close to `x`. Solved by the
generalized random forest. Alternatively assume `τ(x) = xβ` and use linear regression.

In practice residuals use **out-of-sample** predictions `ĥ^(−i)`, `f̂^(−i)`.

**Algorithm 1 — PO for the IATE using cross-fitting** *(the default for `cate po`)*
1. Inputs: number of folds `K`; outcome-model method (random forest / lasso / square-root lasso / linear
   regression); treatment-model method (**probability forest** / lasso / probit / logit).
2. Randomly split into `K` folds. For each fold `k`: main sample `S^M` = fold `k`, auxiliary `S^A` = the rest.
   - Train `ĥ^A(x,w)` on `S^A`; predict `ŷ^M` on `S^M`; residual `ỹ^M = y − ŷ^M`.
   - Train `f̂^A(x,w)` on `S^A`; predict `d̂^M`; residual `d̃^M = d − d̂^M`.
3. On the full sample estimate `τ(x)` via linear regression or generalized random forest.

**Algorithm 2 — PO for the IATE using out-of-bag prediction** (`oob`)
1. Fit a **regression forest** for the outcome on the full sample; out-of-bag prediction `ŷ^(oob)`;
   `ỹ = y − ŷ^(oob)`.
2. Fit a **probability forest** for the treatment; `d̂^(oob)`; `d̃ = d − d̂^(oob)`.
3. Estimate `τ(x)` as above.

The out-of-bag prediction for an observation uses **only the trees that do not contain that observation** —
equivalent to cross-fitting but faster.

**What must be specified in `cate po`:** (1) `y` and `d`; (2) `x` = `catevarlist`; (3) `controls()` = `w`
(empty by default); (4) `cmethod()` (rforest default); (5) `omethod()` (lasso default); (6) `tmethod()`
(lasso default). **Minimum: points 1 and 2.**

### PO GATE estimator with prespecified groups

The **AIPW score** implied by the partial linear model:
```
Γᵢ = τ̂^(−i)(xᵢ) + [ dᵢ − f̂^(−i)(xᵢ,wᵢ) ] / [ f̂^(−i)(xᵢ,wᵢ)·{1 − f̂^(−i)(xᵢ,wᵢ)} ] · { yᵢ − μ̂^(−i)(xᵢ,wᵢ,dᵢ) }
```
where
```
μ̂^(−i)(xᵢ,wᵢ,dᵢ) = ĥ^(−i)(xᵢ,wᵢ) + { dᵢ − f̂^(−i)(xᵢ,wᵢ) }·τ̂^(−i)(xᵢ)
```
Derivation: with `h(x,w) = τ(x)f(x,w) + g(x,w)`,
```
μ₀(x,w) = g(x,w) = h(x,w) − τ(x)f(x,w)
μ₁(x,w) = μ₀(x,w) + τ(x) = h(x,w) + {1 − f(x,w)}·τ(x)
```
**Algorithm 3:** set `G`; run algorithm 1 or 2; compute out-of-bag IATE prediction `τ̂^(−i)(xᵢ)`;
compute AIPW scores `Γᵢ`; **OLS of `Γᵢ` on the group dummies — the coefficients are the GATEs.**

### PO GATES estimator with data-driven groups

Rankings generated by cross-fitting: per fold, train the IATE model on `S^A`, predict `τ̂(x)^(k)` on `S^M`,
rank by the quantiles of `τ̂(x)^(k)`. **Costly:** requires a separate random-forest IATE fit per fold and a
large sample. See Chernozhukov et al. (2006, sec. E) and Golub Capital Social Impact Lab (2023, ch. 4).

**Algorithm 4** adds, inside each fold, the "construct the IATE ranking" step (iv) and computes the
main-sample AIPW score `Γ^M`, then regresses `Γ` on the group dummies.

### AIPW for the fully interactive model
```
y(1) = g₁(x,w) + ε₁
y(0) = g₀(x,w) + ε₀
d    = f(x,w₂) + u
τ(x) = E{y(1) − y(0)|x} = E{g₁(x,w) − g₀(x,w)|x}
```
Regressing `g₁ − g₀` on `x` is **regression adjustment (RA)** — "vulnerable to machine learning mistakes."
Plain IPW is "also a bad choice." The classical **AIPW estimator is doubly robust and Neyman orthogonal**:
```
y(1)_AIPW = g₁(x,w) + I(d=1)·{y − g₁(x,w)} / f(x,w₂)
y(0)_AIPW = g₀(x,w) + I(d=0)·{y − g₀(x,w)} / {1 − f(x,w₂)}
τ(x) = E{ y(1)_AIPW − y(0)_AIPW | x }
```
Solve the local moment condition `Σᵢ [α(xᵢ)·{Γ̂ᵢ − τ(x)}] = 0` with `Γ̂ = ŷ(1)_AIPW − ŷ(0)_AIPW`, using the
**honest regression forest** (Wager and Athey 2018) implemented via the generalized random forest.

**Algorithm 5 — AIPW IATE using cross-fitting** *(the default for `cate aipw`)*: per fold, train
`ĝ₁^A` on **treated** auxiliary observations, `ĝ₀^A` on **untreated** auxiliary observations, and `f̂^A`;
predict `ŷ(1)^M`, `ŷ(0)^M`, `d̂^M` on the main sample; form
```
Γ^M = [ ŷ(1)^M + dᵢ{yᵢ − ŷ(1)^M}/d̂^M ] − [ ŷ(0)^M + (1−dᵢ){yᵢ − ŷ(0)^M}/(1−d̂^M) ]
```
then fit an honest random forest (or linear) regression of `Γ` on `x`.

**Algorithm 6** is the out-of-bag analogue (`oob`).

**Algorithm 7 — AIPW GATE with prespecified group:** obtain `Γ^(−i)` from algorithm 5 or 6; OLS of `Γ` on
group indicators.
**Algorithm 8 — AIPW GATES with data-driven groups:** identical to algorithm 4 but with the fully interactive
AIPW scores.

### Generalized random forest

Solves `E{ψ_θ(x)(oᵢ) | xᵢ = x} = 0`, empirically `Σᵢ αᵢ(x)·ψ_θ(x)(oᵢ) = 0`, with `αᵢ(x)` local weights obtained
by **averaging the neighbourhood implied by a forest**.

| Forest type | Parameter | Moment condition | Split cost function |
|---|---|---|---|
| Regression / probability forest | `θ(x) = E(y|x)` | `E{yᵢ − θ(x)|xᵢ=x} = 0` | MSE of the outcome / **Gini index** |
| Causal forest | `θ(x) = τ(x)` | `E[d̃ᵢ{ỹᵢ − θ(x)d̃ᵢ} | xᵢ=x] = 0` | squared sum of the influence function implied by the causal-forest moment condition |

**Tree construction = splitting + labeling.**
```
(x_s, v_s) = argmin over (x_m, v_m) ∈ x × D(x_m) of { cost(x_m ≤ v_m) + cost(x_m > v_m) }
```
Splitting stops when a node has too few observations (`splitminobs()`).
Labeling: regression/probability forest → the leaf mean of the outcome; **causal forest → the means of the
outcome, the treatment, and their interactions.**

**Algorithm 9 — Honest tree:** split the sample into `A` and `B` (`honestrate()` sets the fraction in `A`);
use `A` to **split** the tree; use `B` to **label** it.

**Algorithm 10 — Honest random forest:** `B` trees (`ntrees()`); each tree draws a random subsample
(`samprate()`); each node searches only a random subset of variables whose size has mean `μ`
(`splitmeanvars()`); build local weights `αᵢ(x)` and solve the moment condition.

**Confidence intervals** — delta method (Athey, Tibshirani, and Wager 2019, sec. 4):
```
lim_{n→∞} E[ θ(x) ∈ { θ̂(x) ± Φ⁻¹(1 − α/2)·σ̂(x) } ] = α
Var{θ(x)} = ξ′ V(x)⁻¹ H(x) V(x)⁻¹ ξ ,   V(x) = ∂E{ψ_θ(x)(o)|xᵢ=x}/∂θ(x),   H(x) = Var{Σᵢ αᵢ ψ_θ(x)(oᵢ)}
```
`ξ` is the subvector selector. `H(x)` is estimated by the **bootstrap of little bags**:

**Algorithm 11 — Bootstrap of little bags**
1. `l` = trees per bag (`cintrees()`); `B` = trees in the forest (`ntrees()`).
2. For each bag `g = 1,…,⌈B/l⌉`, draw a random **half-sample** `H_g ⊂ {1,…,n}` of size `⌈n/2⌉`.
3. For each tree `b = 1,…,B`, draw `I_b ⊆ H_⌈b/l⌉` and build an honest tree — so **trees in the same bag draw
   from the same half-sample.**
4. With `Ψ_b{θ(x)} = Σᵢ α_{bi}(x)ψ_θ(x)(oᵢ)` (tree-level) and `Ψ{θ(x)} = Σᵢ αᵢ(x)ψ_θ(x)(oᵢ)` (forest-level),
```
Ĥ(x) = E{ ( (1/l)Σ_b Ψ_b − Ψ )² } − [1/(l−1)]·E{ (1/l)Σ_b ( Ψ_b − (1/l)Σ_b Ψ_b )² }
```
   with expectation taken over bags.

### Missing values

Random forest can handle missing covariate values. At a split, **three scenarios** are computed for every
variable in the random search subset and the one with the best cost function wins (Twala, Jones, and Hand 2008):
1. All non-missing observations for that covariate go left; all others go right. *(Missingness itself can be
   informative about the dependent variable.)*
2. Split at the optimal non-missing value, sending missing observations **right**.
3. Split at the optimal non-missing value, sending missing observations **left**.

In `cate`, observations with missing covariates are **kept** only when `omethod()`, `tmethod()` **and**
`cmethod()` all use `rforest`; `rflistwise` drops them anyway. If **any** of the three does not use
`rforest`, missing-covariate observations are dropped **before any computation** — because lasso / regress /
probit would predict a missing value, which makes the IATE regression's dependent variable missing, and
random forest cannot handle a missing dependent variable.

## 3.10 References (cate)

Athey, Tibshirani & Wager (2019, *Ann. Statist.* 47:1148–1178, "Generalized random forests");
Cerulli (2025, *Stata Journal* 25:309–343, "Optimal policy learning using Stata");
Chernozhukov, Chetverikov, Demirer, Duflo, Hansen, Newey & Robins (2018, *Econometrics J.* 21:C1–C68,
double/debiased ML); Chernozhukov, Demirer, Duflo & Fernández-Val (2006, NBER WP 24678, generic ML inference
on heterogeneous treatment effects — immunization in India); Chernozhukov & Hansen (2004, *ReStat*
86:735–751); Golub Capital Social Impact Lab (2023, *Machine Learning-based Causal Inference Tutorial*,
Stanford); Head, Holman, Lanfear, Kahn & Jennions (2015, *PLOS Biology* 13:e1002106, p-hacking);
Kennedy (2023, *EJS* 17:3008–3049); Knaus (2022, *Econometrics J.* 25:602–627); Koch, Vock & Wolfson (2018,
*Biometrics* 74:8–17); Nie & Wager (2021, *Biometrika* 108:299–319); Semenova & Chernozhukov (2021,
*Econometrics J.* 24:264–289); Twala, Jones & Hand (2008, *Pattern Recognition Letters* 29:950–956);
Wager & Athey (2018, *JASA* 113:1228–1242).

---

# 4. `cate postestimation` — Postestimation tools for cate
*(pp. 86–103)*

## 4.1 Special postestimation commands

| Command | Description |
|---|---|
| `estat heterogeneity` | test for treatment-effects heterogeneity |
| `estat gatetest` | test for group treatment-effects heterogeneity |
| `estat ate` | ATE for a subpopulation |
| `estat projection` | linear projection of the IATE estimates on variables |
| `estat series` | nonparametric series regression of the IATE estimates on variables |
| `estat policyeval` | evaluate treatment-assignment policy |
| `estat tassigneval` | **synonym of `estat policyeval`** |
| `estat classification` | classification analysis of the data-driven groups |
| `categraph histogram` | histogram of the IATE predictions |
| `categraph gateplot` | plot of GATE or GATES estimates |
| `categraph iateplot` | plot of the IATE function estimates |

Also available: `contrast`, `estat summarize`, `estat vce`, `estimates`, `etable`, `lincom`, `nlcom`,
`predict`, `predictnl`, `pwcompare`, `test`, `testnl`.

⚠️ `estat gatetest` and `estat classification` are **only allowed when `group()` was specified in `cate`**.

⚠️ **`estimates save filename` after `cate` writes THREE files**, not one: `filename.ster`,
`filename.stgrf`, and `filename.stxer`.

## 4.2 `predict`

```stata
predict [type] newvar   [if] [in] [, iate stdp]
predict [type] newvarll [type] newvarul [if] [in], ci [level(#)]
```
Available **in and out of sample**; add `if e(sample)` to restrict.

- `iate` (default) — IATE point estimates per observation. Computed by the generalized random forest if
  `cmethod(rforest)`, by parametric linear regression if `cmethod(regress)`.
- `stdp` — standard errors. **Random-forest IATEs → bootstrap of little bags; linear-regression IATEs →
  parametric delta method.**
- `ci` — confidence intervals (`newvarll`, `newvarul`); `level(#)` default 95.

## 4.3 `estat` syntax and options

```stata
estat heterogeneity
estat gatetest [grnumlist] [, mtest[(mtest_options)]]
estat ate [if] [in] [, level(#) display_options]
estat projection [varlist] [if] [in] [, vce(ols|robust) level(#) noconstant post display_options]
estat series indepvars_series [if] [in] [, series_options]
estat policyeval policyvar1 [policyvar2] [if] [in] [, level(#) display_options]
estat classification varname [if] [in] [, unequal welch level(#)]
```
- `grnumlist` — group levels to test; if omitted, all levels.
- `estat projection` without `varlist` uses the `catevarlist` from `cate`. **Default `vce(robust)`.**
- `policyvar1`/`policyvar2` specify the **probability** of assigning each observation to treatment; with two,
  the command reports both values and their difference.

**`mtest_options`:** `noadjust` (default), `bonferroni`, `holm`, `sidak`. Bare `mtest` ≡ `mtest(noadjust)`.

**`series_options`**

| Option | Meaning |
|---|---|
| `bspline` / `bspline(#)` | third-order B-spline basis (**the default**) / order `#` ∈ {1,2,3} |
| `spline` / `spline(#)` | third-order piecewise polynomial spline / order `#` ∈ {1,2,3} |
| `polynomial` / `polynomial(#)` | polynomial basis / order `#`, integer 1–16 |
| `asis(varlist)` | include untransformed; **may not also appear in `indepvars_series`** |
| `nointeract(seriesvarlist)` | basis terms from these variables are **not interacted** with other basis terms; must be in `indepvars_series` |
| `criterion(crittype)` | `cv` (**default**), `gcv`, `aic`, `bic`, `mallows` (Mallows's Cₚ) |
| `knots(#)` | ≥ 1; **maximum is 4,096 or two-thirds of the sample size, whichever is smaller** |
| `knotsmat(matname)` | one row of knots per continuous covariate; same number of knots each; unlabeled rows assumed to follow `indepvars_series` order |
| `distinct(#)` | minimum distinct values in continuous covariates; default **10**. "Continuous variables with few distinct values provide little information for determining an appropriate basis function and may produce unreliable estimates." |
| `vce(robust|ols)` | default `vce(robust)` |
| `graph[(seriesgraph_opts)]` | plot the predicted CATEs. ⚠️ **only one variable allowed in `indepvars_series`** |
| `level(#)`, `aequations` | `aequations` displays the auxiliary regression coefficients; **by default only the average marginal effects of covariates on treatment effects are reported** |

`seriesgraph_opts`: `noci`, `cateopts(scatter_opts)`, `ciopts(area_opts)`, `twoway_options` (not `by()`).

**`estat classification` options:** `unequal` (do not assume equal variances), `welch` (Welch's 1947 df
formula instead of the default Satterthwaite 1946 approximation; **`welch` implies `unequal`**), `level(#)`.

## 4.4 `categraph`

```stata
categraph histogram [if] [in] [, histogram_options]        // options from [R] histogram
categraph gateplot [, gateplot_options]
categraph iateplot xvar [if] [in] [, iateplot_options]
```
`xvar` must be a variable named in `catevarlist`; may be regular or factor, but **interaction and product
notations are not allowed**.

**`gateplot_options`:** `level(#)`, `noci`, `gateopts(scatter_opts)`, `ciopts(area_opts)`, `twoway_options`.

**`iateplot_options`**

| Option | Meaning |
|---|---|
| `range(#min #max)` or `range(varname)` \* | plotting range; defaults to the min/max of `xvar` in the data |
| `n(#)` \* | evaluate at `#` evenly spaced points; default **300** |
| `level(#)` | default 95 |
| `at(atspec)` | fix values for all `catevarlist` covariates **except `xvar`** |
| `iateopts(scatter_opts)`, `noci`, `ciopts(area_opts)`, `twoway_options` | rendering |

\* `range()` and `n()` are **not allowed if `xvar` is a factor variable**.

**`atspec` grammar:** `(stat) varlist` or `varname = #`. Names must be `catevarlist` covariates other than
`xvar`; may be continuous or factor. `varlist` may be one of the standard lists `all`, `factor`, `continuous`.

| `stat` | Description | Variables allowed |
|---|---|---|
| `mean` | means — **default for continuous** | continuous |
| `base` | base level — **default for factors** | factors |
| `median` / `p50` | medians | continuous |
| `p1`–`p99` | percentiles | continuous |
| `min`, `max` | minimums, maximums | continuous |
| `zero` | fixed at zero | continuous |

## 4.5 Methods and formulas

### IATE predictions
Random-forest based → see *Generalized random forest* in `[CAUSAL] cate`. Linear-regression based → see
`[R] predict`; **confidence intervals obtained via the delta method**.

### Test of treatment-effects heterogeneity (`estat heterogeneity`)
Implements Chernozhukov et al. (2006). With `τ₀(x)` the true IATE function, `τ̂(x)` its estimate,
`τ = E{τ̂(x)}` and `τ̌` the sample average of `τ̂(x)`, the **best linear prediction** of `τ₀(x)` given `τ̂(x)` is
```
τ₀(x) = γ₁·τ + γ₂·{τ̂(x) − τ} + ε
```
**If `γ₂ = 0`, the `τ̂(x)` predictions are pure noise and `τ₀(x)` is constant (homogeneous).** The test is a
**Wald test of `γ₂ = 0`**.

Under the **PO** estimator, `γ₁` and `γ₂` are identified from
```
y − ĥ(x,w) = γ₁·τ̌·{d − f̂(x,w)} + γ₂·{τ̂(x) − τ̌}·{d − f̂(x,w)} + ε
```
Under the **AIPW** estimator, regress the fully-interactive-model AIPW scores on `τ̌` and `τ̂(x) − τ̌`.

### Other
- `estat gatetest` — Wald tests on the GATE coefficients (`[R] test`).
- `estat ate` — **average of the model-implied AIPW scores over the subsample** (Chernozhukov et al. 2018;
  Knaus 2022).
- `estat projection` / `estat series` — **the linear projection is a special case of the series projection**
  in which the basis functions are the variables themselves. `estat series` runs a series regression of the
  AIPW scores on the basis functions (Semenova and Chernozhukov 2021; see `[R] npregress series`).
- `estat policyeval` — `Π(π) = E[π(x)·y(1) + {1 − π(x)}·y(0)]`; contrast `Π(π₁) − Π(π₂)`.
- `estat classification` — two-sample t test comparing the mean of a variable between the **least** and
  **most** affected groups (`[R] ttest`).

## 4.6 Stored results (selected)

- `estat heterogeneity` → `r(p)`, `r(df)`, `r(chi2)`; matrices `r(b)` (coefficients in the best linear
  prediction of the IATE), `r(V)`.
- `estat gatetest` → `r(p)`, `r(df)`, `r(chi2)`, `r(drop)` (1 if constraints were dropped).
- `estat ate` → `r(N)`; `r(b)`, `r(V)`, `r(table)`.
- `estat projection` → `r(N)`, `r(mss)`, `r(df_m)`, `r(rss)`, `r(df_r)`, `r(r2)`, `r(r2_a)`, `r(F)`,
  `r(rmse)`, `r(ll)`, `r(ll_0)`, `r(rank)`; `r(b)`, `r(V)`, `r(beta)`, `r(V_modelbased)`, `r(table)`.
  With `post` the same content goes to `e()` with `e(cmd) = regress`, `e(model) = ols`.
- `estat series` → `r(N)`, `r(converged)`, `r(order)`, `r(rank)`; `r(b)`, `r(V)`, `r(V_modelbased)`,
  `r(ilog)` (iteration log, up to 20 iterations), `r(table)`.
- `estat policyeval` → `r(N)`; `r(policy_var1)`, `r(policy_var2)`; `r(b)`, `r(V)`, `r(table)`.
- `estat classification` → `r(N_1)`, `r(N_2)`, `r(p_l)`, `r(p_u)`, `r(p)`, `r(se)`, `r(t)`, `r(sd_1)`,
  `r(sd_2)`, `r(sd)`, `r(mu_1)`, `r(mu_2)`, `r(df_t)`, `r(level)`.
- `categraph iateplot` → `r(xvar)`, `r(vtype_list)`, `r(vname_list)`, `r(stat_list)`, matrix `r(at)`.

**Added references:** Satterthwaite (1946, *Biometrics Bulletin* 2:110–114); Welch (1947, *Biometrika* 34:28–35).

---

# 5. DID intro — Introduction to difference-in-differences estimation
*(pp. 104–118)*

> **The single most important conceptual entry for applied DiD work in this manual.**

## 5.1 Description — what each command does

DiD estimates the **average effect of a treatment on those who receive it (ATET)**. Applicable to two data
types: **repeated cross-sections** (different individuals at different time points) and **panel data** (the
same individuals over time).

| Command | Data | Effects | Notes |
|---|---|---|---|
| `didregress` | repeated cross-sections | **homogeneous** | also fits **DDD** |
| `xtdidregress` | panel | homogeneous | also fits DDD |
| `hdidregress` | repeated cross-sections | **heterogeneous** — ATET per time × treatment cohort | `twfe`, `ra`, `ipw`, `aipw` |
| `xthdidregress` | panel | heterogeneous | `twfe`, `ra`, `ipw`, `aipw` |
| `xtswitchdid` | panel | **event-study effects** | treatments may be **multivalued and switching (nonabsorbing)** |

- `didregress` / `xtdidregress` estimate the ATET of a **binary or continuous** treatment on a
  **continuous** outcome, fitting a linear model with **time fixed effects and group or panel fixed effects**.
- **Treatment cohorts** = groups subject to intervention at different points in time. `hdidregress` /
  `xthdidregress` add interactions of the treatment with time and treatment cohorts, fit by the **two-way
  fixed-effects (TWFE)** estimator, and additionally offer **RA, IPW, and AIPW**.
- `xtswitchdid` implements **de Chaisemartin and D'Haultfœuille (2026)**. Its event-study effects are "the
  average effect of being exposed to a treatment weakly stronger than a group's initial treatment state after
  a given number of periods." They are **dynamic** — they can include the effect of treatment values from
  past periods. ⚠️ **In the binary, absorbing case these can be compared with the dynamic aggregation of
  ATETs after `xthdidregress` via `estat aggregation, dynamic`.**

Reading list given by StataCorp — **homogeneous DiD:** Angrist and Pischke (2009, 2015), Blundell and Dias
(2009), Imbens and Wooldridge (2009), Lechner (2011), Abadie and Cattaneo (2018), Wing, Simon, and
Bello-Gomez (2018). **Heterogeneous DiD:** Roth et al. (2022), de Chaisemartin and D'Haultfœuille (2023).
**Switching treatments:** de Chaisemartin and D'Haultfœuille (2026).

## 5.2 Introduction and the graphical argument

DiD "is one of the most venerable causal inference methods." Unlike `teffects` (one cross-section), DiD uses
**variation over time**. Key appeal: **"our model specification does not require us to control for individual
characteristics to identify treatment effects"** — the opposite of what `teffects` demands.

The three-figure progression:
- **Figure 1** — treated group only, treatment in 2010; the outcome clearly changes after 2010. But is it the
  treatment or unobserved time effects (weather, an economic downturn)?
- **Figure 2** — add a control group subject to the same unobserved time effects but not treated. Both groups
  fall after 2010, so the treated group's decline is not attributable to treatment. *(These are simulated data
  where the treatment truly has no effect.)*
- **Figure 3** — both fall, but the treatment group's fall is more substantial. **A treatment effect implies a
  systematic deviation from a common trend.**

"Researchers may motivate their analysis with such graphs. However, graphical evidence is not enough. We need
statistical validation, so we fit a model."

The ATET is estimated by **differencing over time** (eliminating time-invariant unobserved characteristics)
**and differencing across groups** (eliminating time-varying unobserved effects common to both groups) —
hence the name. "More appealing is the fact that you can get the effect of interest, the ATET, from one
parameter in a linear regression."

### John Snow (1813–1858) — the historical origin

Snow (1849, 1855), *On the Mode of Communication of Cholera*, is cited as the first known DiD application.
He argued cholera spread by **sewage-polluted water**, not contaminated air (the miasma theory) or blood.
The manual quotes his Thomas Street, Horsleydown natural experiment: two adjacent courts — **Surrey Buildings**
(devastated by cholera) and **Trusscott's Court** (one fatal case, one recovery) — differing only in that
in the former, dirty slop water poured into a channel in front of the houses reached the well supplying
drinking water.

- **1st edition (1849):** deaths from cholera 23 Sep 1848 – 25 Aug 1849 for five London districts; higher in
  the South and East districts, tracking their water supply. **Motivation only** — no before/after.
- **2nd edition (1855):** data **before and after** the closing of the contaminated **Broad Street pump**,
  London — now a treated vs control comparison before and after a treatment. **This is the DiD.**

Biography box: born in York; apprentice/assistant to surgeons in northeast England and Yorkshire from age 14;
moved to London 1836; Royal College of Surgeons 1838, Royal College of Physicians 1850; died of a stroke 1858.
Calculated dosages for ether and chloroform; **personally administered chloroform to Queen Victoria for the
births of her last two children**, helping obstetric anaesthesia gain acceptance. Mapped the clustering of
cholera cases around the pump and related mortality to water sources, showing higher death rates in areas
supplied by the **Southwark and Vauxhall Waterworks Company**, which drew water from sewage-polluted
sections of the Thames. The Broad Street well had been dug very close to an old cesspit; the local council
removed the pump handle. Regarded as a pioneer of public health, epidemiology, and medical geography.

## 5.3 Intuition for estimating effects — the formal setup

Repeated cross-section; treatment occurs at the **group** level (state, county, hospital). Index individuals
`i`, groups `g`, time `t`. Treatment `D_igt ∈ {0,1}`, outcome `Y_igt`.

```
E{ Y_igt(0) | g, t } = γ_g + γ_t                (1)
E{ Y_igt(1) | g, t } = γ_g + γ_t + δ            (2)
⇒  Y_igt = γ_g + γ_t + D_gt·δ + ε_igt
```
A regression estimate of `δ` consistently estimates the ATET **given overlap, SUTVA, and conditional
independence, plus one additional assumption.**

### Parallel-trends assumption

With `g ∈ {0,1}` (control, treatment) and `t ∈ {0,1}` (before, after):
```
E(Y_ig1(0) | D_gt = 1) − E(Y_ig0(0) | D_gt = 1)  =  E(Y_ig1(0) | D_gt = 0) − E(Y_ig0(0) | D_gt = 0)
```
Stated in terms of the **potential outcomes of NOT being treated**, `Y_igt(0)`, conditional on `D_gt`.
It says that had the treated not been treated, the two groups would have had the same trends.
**For this to be true, group effects must be time invariant and time effects must be group invariant.**
The framework in (1)–(2) satisfies it by construction.

**Graphical check:** the paths of the outcome over time are parallel between control and treatment groups
**prior to** the treatment date. After `didregress` / `xtdidregress`:
```stata
. estat trendplots     // both the mean-outcome plot and the trends plot
```

**Anticipation framing:** parallel trends in the pretreatment period also means treatment and control groups
**do not change behaviour in anticipation** of treatment — i.e. **no treatment effect before treatment**.
Test with a **Granger-type causality model** augmenting the model with dummies for each pretreatment period
for the treated observations; a **joint test of those coefficients against 0** tests the null of no
anticipatory effects:
```stata
. estat granger
```

## 5.4 DiD with heterogeneous treatment effects

The homogeneous setup imposed a single `δ`. Nothing prevents `δ_gt` varying over groups and time. **Critically:
"when we assume that the effect is homogeneous but the true model is heterogeneous, our treatment-effect
estimates are going to be inconsistent"** — de Chaisemartin and D'Haultfœuille (2020), Borusyak, Jaravel, and
Spiess (2021), Sun and Abraham (2021), Goodman-Bacon (2021).

### Goodman-Bacon (2021) decomposition

For `Y_igt = γ_g + γ_t + D_gt·δ + ε_igt` with multiple time periods and staggered timing, `δ̂` is a
**weighted average of contrasts** between groups treated at different times and groups that are not treated.

- Contrasts of treated groups against **never-treated or not-yet-treated** groups are **informative**.
- Contrasts between groups that are **both already treated** are **not a treatment effect and introduce bias**.
- ⚠️ **"The bias can be significant and change not only the magnitude but also the sign of the coefficient."**

For **balanced-panel datasets**, after `xtdidregress`:
```stata
. estat bdecomp
```
Interpretation: homogeneity is warranted if the different contrasts' coefficients are **similar to the ATET
estimate**; if the contrasts differ substantially, **the estimates are misleading**.

### Two workflows when heterogeneity is a concern
1. **Balanced panels:** fit the homogeneous model first, then `estat bdecomp` to decide.
2. **Any panel or repeated cross-section:** fit the heterogeneous model, then `estat aggregation`.

### The ATET(c,t) object
`c` = the moment in time when a group receives treatment (**a cohort**); `t` = time. Example: a state-level
policy starting in 1995 for some states and 1998 for others gives `ATET(1995,t)` and `ATET(1998,t)` — the
effect **differs by cohort** and **changes over time**. With a sample from 1993 to 2000, the 1995 cohort has
`ATET(1995,1993)`, `ATET(1995,1994)`, …, `ATET(1995,2000)`.

**Parallel trends and no anticipation must now hold for each cohort.** Diagnostics:
```stata
. estat ptrends     // test of parallel trends
. estat atetplot    // one graph per cohort, before and after treatment
```
Consistency requirements: Wooldridge (2021), Callaway and Sant'Anna (2021), Roth et al. (2022).

## 5.5 Standard error considerations *(essential for applied practice)*

**Bertrand, Duflo, and Mullainathan (2004):** DiD standard errors are **inconsistent if they do not account
for serial correlation** of the outcome. Because outcomes usually vary at the group and time levels, correct
for serial correlation. **Cluster–robust SEs at the group level where treatment occurs** give correct coverage
in the presence of serial correlation **when the number of groups is not too small**.

**Bester, Conley, and Hansen (2011):** cluster–robust SEs with **`t(G − 1)` critical values** (`G` = number of
groups) are **asymptotically valid for a fixed number of groups with a growing sample size** — the number of
groups need not grow. ⇒ **Cluster–robust SEs with `G − 1` degrees of freedom are the default for `didregress`
and `xtdidregress`.**

**But** cluster–robust SEs may still have **poor coverage when the number of groups is very small, or when the
number of treated groups is small relative to the number of control groups** — "these scenarios with small
group sizes are common in DID studies."

**Three alternatives when the number of groups is small:**

| Alternative | Source | Note |
|---|---|---|
| **Wild cluster bootstrap** imposing the null that the ATET is 0 | Cameron, Gelbach, and Miller (2008); MacKinnon and Webb (2018) | better inference than cluster–robust with `t(G−1)` critical values |
| **Bias-corrected SEs** with the Bell and McCaffrey (2002) degrees-of-freedom adjustment | Imbens and Kolesár (2016) | for a small number of groups |
| **Aggregation-type methods** | Donald and Lang (2007) | works well when the number of groups is small **but the number of individuals in each group is large** |

⚠️ **When the disparity between treatment and control groups is large** — e.g. only one treated group, or
group sizes vary greatly — **cluster–robust SEs and the other methods above underperform.** The
**bias-corrected and cluster–bootstrap methods still improve on cluster–robust SEs.**

**For `hdidregress` / `xthdidregress`:** the above applies when the underlying estimator is linear
regression. For the **RA, AIPW, and IPW** estimators, think of them as a **multiple-equation model** in which
each `ATET(c,t)` could have been estimated separately; standard errors are **by default equivalent to a method
of moments estimator clustering at the group level where treatment is administered** (see `[R] gmm`).

**Uniform inference.** Because heterogeneous DiD has many equations and parameters, you may want inference on
**all `ATET(c,t)` simultaneously**. Use the bootstrap of Callaway and Sant'Anna (2021):
```stata
. estat sci     // simultaneous confidence intervals
```

## 5.6 Different types of data and specification

### Repeated cross-section
```
y_ist = γ_s + γ_t + z_ist·β + D_st·δ + ε_ist        (3)
```
```stata
. didregress (y z1 z2) (d), group(state) time(year)
```
First parentheses: outcome + covariates `z_ist`. Second: the treatment variable. Group and time effects come
from `group()` and `time()`. **Cluster–robust SEs at the state level by default.** Exactly equivalent to
```stata
. regress y z1 z2 i.year i.state d, vce(cluster state)
```

### Heterogeneous version
```stata
. hdidregress twfe (y) (d), group(state) time(year)     // or ra, ipw, aipw
```
Multiple cohort-time treatment effects instead of one ATET. **Where you put covariates matters:**
- **first parentheses only** → modeling the **outcome**;
- **second parentheses only** → modeling the **treatment**;
- **both** → modeling treatment and outcome.
Same convention as `teffects ra` / `teffects ipw` / `teffects aipw`.

### Triple differences (DDD)
Augment DiD with **another control group**. If treatment occurs at the state level but also varies for people
older than 65 vs younger (binary `g`):
```
y_isgt = γ_s + γ_g + γ_t + γ_s·γ_t + γ_g·γ_t + γ_s·γ_g + z_isgt·β + D_sgt·δ + ε_isgt
```
```stata
. didregress (y z1 z2) (d), group(state g) time(year)
```
"Although the model has a large set of interactions and looks much more complex than the DID model, the only
difference in what we type is the addition of `g` to the set of group variables." **Cluster–robust SEs are
computed at the highest level of clustering — here, `state`.**

**No time component?** You can difference across multiple grouping variables:
```stata
. didregress (y z1 z2) (d), group(state g1 g2)      // DDD across three groups
. didregress (y z1 z2) (d), group(g1 g2)            // DID across two groups
```
⚠️ **With these last two specifications, diagnostics that rely on time variables are not available.**

### Panel data
```
y_ist = γ_i + γ_t + z_ist·β + D_st·δ + ε_ist        (4)
```
```stata
. xtset id
. xtdidregress (y z1 z2) (d), group(state) time(year)
```
⚠️ **Key distinction:** `γ_i` replaces `γ_s`. **"The group variable defines the level of clustering, whereas
the `xtset` variable defines the panel identifier. In other words, we are fitting a fixed-effects model with
individual fixed effects, not one with state fixed effects."** The two may coincide but need not.

Heterogeneous panel version — must `xtset` with **both** panel and time, because **"the heterogeneous
estimates rely on first differences of the outcome variable"**:
```stata
. xtset id time
. xthdidregress ra (y z1 z2) (d), group(state)
```
The panel variable and the group variable need not be the same **but must be related**.

### Specifying groups and time as binary indicators
The models above are **"generalized DID models"** in the terminology of Wing, Simon, and Bello-Gomez (2018) —
a generalization of the classic 2-period 2-group specification, and the way Angrist and Pischke (2009) write it.

To write it instead with binary indicators — a treated-group indicator `gtreated` and a post indicator `post`:
```stata
. didregress (y z1 z2 i.post i.gtreated) (d), group(state) time(year) nogteffects
```
fitting
```
y_ist = 1{s = treated} + 1{t = post} + z_ist·β + D_st·δ + ε_ist
```
⚠️ **You still specify `group()` and `time()`** — to obtain correct standard errors, validate the DiD
assumptions, and get group- and time-level statistics. Same syntax works for `xtdidregress`.

### Excluding group and time effects
- `nogteffects` — excludes group and time effects.
- `nointeract` (DDD only) — excludes group and time **interactions**.
- Both together exclude group and time effects altogether:
```stata
. didregress (y z) (d), group(s g) time(t) nogteffects nointeract
⇒  y_isgt = β₀ + z_igst·β + D_sgt·δ + ε_ist
```
You may still add your own group/time interactions in the first set of parentheses.

### Exploring treatment-effect heterogeneity
`estat aggregation` averages the `ATET(c,t)` surface along one dimension: within a cohort across all periods,
within a period across cohorts, or over both to recover a single ATET.

**For `twfe` only**, the level of heterogeneity can be chosen at the **estimation** stage via `hettype()`:
```stata
. hdidregress ..., ... hettype(cohort)   // model cohort heterogeneity, disregard time heterogeneity
```

## 5.7 DiD with switching treatments for panel data (`xtswitchdid`)

"The concept of an ATET becomes less useful and harder to define when treatments can be nonbinary and
nonabsorbing (switching). However, we can still use the principle of difference in differences…"

Consider a treated group whose **treatment path** over five periods is `(0, 1, 1, 2, 2)`. It is natural to
consider the effect of that path **relative to the counterfactual path `(0, 0, 0, 0, 0)`** in which the group
stayed at its initial value. For group `g` whose **first switch away from its initial treatment value was `ℓ`
periods ago**:
```
δ_{g,ℓ} = E( Y_{g, t_g + ℓ} − Y_{g, t_g + ℓ}(0,0,0,0,0) | D )
```
where `t_g` is the first period in which `g` had a treatment different from its initial treatment and `D` is
the stacked vector of observed treatment paths across all groups.

de Chaisemartin and D'Haultfœuille (2026) define the **event-study parameter `δ_ℓ`** as an aggregation of the
`δ_{g,ℓ}` across groups that experience a treatment shock and for which **at least one suitable control group
exists**.

⚠️ Two restrictions:
- Attention is restricted to groups for which treatment **either rises above or falls below the initial level,
  but not both**.
- A **suitable control group** for `g` at exposure `ℓ` is one that **shares the same initial treatment value**
  and **has not switched away from that treatment as of period `t_g + ℓ`**.

**Estimation:** the difference `Y_{g,t_g+ℓ} − Y_{g,t_g}` is itself differenced against the average of
`Y_{g′,t_g+ℓ} − Y_{g′,t_g}` across relevant control groups `g′`; that difference is aggregated (with
appropriate weights) across all `g` with available controls at exposure `ℓ` to give `δ̂_ℓ`.
**Interpretation: the average effect of being exposed to a treatment weakly stronger than the initial
treatment level after `ℓ` periods.**

**SEs:** analytic, **clustered at the group level by default**; bootstrap also available.

Restrict to a specific path:
```stata
. xtswitchdid ..., ... path(0 1 1 2 2)
```
giving event-study effects interpretable as the effect of experiencing that path up to a given exposure,
relative to remaining at treatment level 0.

Assumptions: **parallel trends and no anticipation**, testable via placebo effects:
```stata
. estat ptrends
```

## 5.8 Conclusion (as stated)

`didregress` / `xtdidregress` → ATET via DiD and DDD, panel and repeated cross-sections.
`hdidregress` / `xthdidregress` → ATETs varying over time and treatment cohorts.
`xtswitchdid` → event-study effects for nonbinary, nonabsorbing treatments.
All four offer standard-error computations addressing issues such as a small number of groups, plus
post-estimation diagnostics and tests to validate the DiD/DDD assumptions and internal validity.

## 5.9 References (DID intro) — the DiD reading list

Abadie & Cattaneo (2018, *Annu. Rev. Econ.* 10:465–503); Angrist & Pischke (2009) *Mostly Harmless
Econometrics*, (2015) *Mastering Metrics*; Bell & McCaffrey (2002, *Survey Methodology* 28:169–181);
**Bertrand, Duflo & Mullainathan (2004, QJE 119:249–275, "How much should we trust difference-in-differences
estimates?")**; Bester, Conley & Hansen (2011, *J. Econometrics* 165:137–151); Blundell & Dias (2009, *JHR*
44:565–640); **Borusyak, Jaravel & Spiess (2021, arXiv:2108.12419)**; **Callaway & Sant'Anna (2021,
*J. Econometrics* 225:200–230)**; Cameron, Gelbach & Miller (2008, *ReStat* 90:414–427); Cameron & Miller
(2015, *JHR* 50:317–372); Clarke, Pailañir, Athey & Imbens (2024, *Stata Journal* 24:557–598, synthetic DiD);
**de Chaisemartin & D'Haultfœuille (2020, AER 110:2964–2996)**, (2023, *Econometrics J.* 26:C1–C30 survey),
**(2026, *ReStat* 108:863–880, intertemporal treatment effects)**; Donald & Lang (2007, *ReStat* 89:221–233);
**Goodman-Bacon (2021, *J. Econometrics* 225:254–277)**; Imbens & Kolesár (2016, *ReStat* 98:701–712);
Imbens & Wooldridge (2009, JEL 47:5–86); Kaspereit (2021, *Stata Journal* 21:462–497, event studies with
daily stock returns); Lechner (2011, *Found. Trends Econometrics* 4:165–224); MacKinnon (2019, *CJE*
52:851–881); MacKinnon & Webb (2018, *Econometrics J.* 21:114–135); Roodman, MacKinnon, Nielsen & Webb (2019,
*Stata Journal* 19:4–60, `boottest`); **Roth, Sant'Anna, Bilinski & Poe (2022, arXiv:2201.01194, "What's
trending in difference-in-differences?")**; Snow (1849, 1855); **Sun & Abraham (2021, *J. Econometrics*
225:175–199)**; Wing, Simon & Bello-Gomez (2018, *Annu. Rev. Public Health* 39:453–469);
**Wooldridge (2021, two-way Mundlak regression working paper, SSRN 3906345)**.

---

# 6. `didregress` / `xtdidregress` — Difference-in-differences estimation ⁺
*(pp. 119–156; ⁺ includes StataNow features)*

## 6.1 Description

`didregress` estimates the **ATET** from observational data by **DID** or **DDD**, for **repeated
cross-sections**. `xtdidregress` does the same for **panel data**.
Treatment: **binary or continuous** (continuous = treatment intensity). Outcome: **continuous**.
Model: linear with **time fixed effects** plus **group** (didregress) or **panel** (xtdidregress) fixed effects.

## 6.2 Syntax

```stata
didregress   (ovar omvarlist) (tvar [, continuous]) [if] [in] [weight], group(groupvars) [time(timevar) options]
xtdidregress (ovar omvarlist) (tvar [, continuous]) [if] [in] [weight], group(groupvars) [time(timevar) options]
```
- `omvarlist` — covariates in the **outcome model**; may contain factor variables.
- `tvar` — binary indicator of observations subject to treatment, **or** a continuous variable measuring
  treatment intensity.
- `groupvars` — categorical variables giving the **group level at which the treatment occurs**. At least one
  required. **If `timevar` is specified, at most TWO group variables; if `timevar` is not specified, at most
  THREE.**
- `timevar` — **required when `groupvar` has only one variable.**
- For `xtdidregress`, a panel variable must be set with `xtset`.
- `by`, `collect`, `statsby` allowed. `fweights`, `aweights`, `pweights` allowed —
  ⚠️ **`pweights` are not allowed with `vce(hc3)`.**

**Menu:** Statistics ▸ Causal inference/treatment effects ▸ Continuous outcomes ▸ Difference in differences (DID)
▸ **DID** (didregress) / **Panel-data DID (FE)** (xtdidregress).

## 6.3 Options

**Model**

| Option | Meaning |
|---|---|
| `group(groupvars)` **required** | group level at which treatment occurs (states, counties, hospitals). Defines the group effects (DID) / group interactions (DDD) **and the level of clustering for the default cluster–robust SEs**. |
| `time(timevar)` | required when only one group variable is given |
| `nointeract` | exclude `group()`×`time()` interactions. **By default they are included whenever there is more than one group variable.** |
| `nogteffects` | do not add group and time effects. By default `didregress` adds **group and time dummies**; `xtdidregress` adds **time dummies** to the fixed-effects specification. |
| `aggregate(aggmethod)` | aggregate to levels defined by `groupvars` × `timevar`; `aggmethod` = `standard` or `dlang[, constant|varying]` |
| `wildbootstrap[(wildopts)]` | wild bootstrap CIs and p-values |

**`aggregate()` in detail**
- `standard` — regress the original outcome on covariates that vary **within** levels of the groupvars×timevar
  interaction; the estimated group-time level effects become a **new dependent variable**; those effects plus
  the remaining covariates are aggregated to the groupvars×timevar level; final results come from regressing
  the estimated group-time effects on the remaining covariates in the aggregated data, with **group-level
  cluster–robust standard errors**.
- `dlang[, constant]` — Donald and Lang (2007); **ordinary least-squares standard errors** in the second stage.
  A **single** first-step regression, so the coefficients are **constant** across groupvars×timevar levels.
- `dlang[, varying]` — **separate** first-step regressions for each groupvars×timevar level, so covariate
  coefficients may **vary**. The **constant from each regression** forms the new dependent variable. Final
  regression and SEs identical to `constant`.

**`wildopts`**

| Option | Default | Meaning |
|---|---|---|
| `errorweight(edtype)` | `rademacher` | `rademacher`, `mammen`, `webb`, `normal`, `gamma` |
| `reps(#)` | `1000` | wild bootstrap replications |
| `rseed(#)` | — | random-number seed |
| `blocksize(#)` | — | run the bootstrap in blocks of `#` replications |

The wild bootstrap is **restricted** — constructed **imposing the null that the ATET is 0**. Confidence
intervals are computed **separately from the p-values**, with bounds found by a **bisection optimization
algorithm**.

**Error weight definitions**

| `edtype` | Multiplier applied to residuals |
|---|---|
| `rademacher` (default) | +1 with prob 0.5, −1 with prob 0.5 |
| `mammen` | `1 − φ` with prob `φ/√5`, `φ` otherwise, where `φ = (1 + √5)/2` |
| `webb` | −√(3/2), −√(2/2), −√(1/2), √(1/2), √(2/2), √(3/2), **each with probability 1/6** |
| `normal` | normal variate with first four moments 0, 1, 0, 3 |
| `gamma` | gamma variate, **shape 4, scale 1/2** |

`blocksize(#)`: the wild bootstrap needs a **(# groups) × (# replications)** matrix; if that is too large,
reduce it to **(# groups) × (# block size)** and loop `(# replications)/(# block size)` times.
**With the same random seed, a different block size does not change the numerical results** — it only changes
the computation method. Block size must be ≤ the number of replications.

**SE/Robust — `vce(vcetype)`**

| `vcetype` | Meaning |
|---|---|
| `cluster clustvar` | intragroup correlation. **`vce(cluster groupvar1)` — the FIRST variable in `group()` — is the default.** |
| `robust` | heteroskedasticity-robust, no intragroup correlation (didregress). ⚠️ **With `xtdidregress`, `vce(robust)` is EQUIVALENT to `vce(cluster groupvar1)`.** |
| `hc2 [clustvar]` | bias-corrected cluster–robust with the **Bell and McCaffrey (2002)** df adjustment |
| `hc3 [clustvar][, hansen]` ⁺ | as above, plus the **additional scale adjustment of Hansen (2025b)** if `hansen` is specified |
| `bootstrap` | bootstrap sampling **at the group level** |

If `clustvar` is omitted in `hc2`/`hc3`, clustering uses the **first** `group()` variable. Residuals are
rescaled by the projection matrix to improve small-sample properties. *(Optional `clustvar` in `vce(hc2)` and
the whole `vce(hc3 [clustvar][, hansen])` option are StataNow features.)*

**Reporting:** `level(#)`, `aequations` (**display the outcome-model parameters — by default these auxiliary
parameters are NOT displayed**), `display_options`, `coeflegend`.

## 6.4 Worked examples

### Example 1 — Fitting a DID model (`hospdd.dta`)

A health provider studies a new hospital admissions procedure's effect on patient satisfaction. Monthly data,
January–July; the procedure was implemented in **April** by hospitals under new management. **46 hospitals,
18 treated.** Outcome `satis` = average of responses to four questions, range 0–10.

```stata
. use https://www.stata-press.com/data/r19/hospdd
. didregress (satis) (procedure), group(hospital) time(month)
```
**Treatment and time information:** Control `procedure = 0`, Treatment `procedure = 1`.
Group `hospital`: **28 control, 18 treatment**. Time: Minimum 1 / 4, Maximum 1 / 4.
*(The Time block reports the first time we observe control hospitals and the first time we observe treatment
for treated hospitals. Here all adopters switched in April = period 4, so min = max = 4. Staggered adoption
would give different min and max.)*

**N = 7,368**, Data type: Repeated cross-sectional, SEs adjusted for **46 clusters in hospital**.

| | Coefficient | Robust std. err. | t | P>\|t\| | 95% CI |
|---|---|---|---|---|---|
| **ATET** `procedure` (New vs Old) | **.8479879** | .0321121 | 26.41 | 0.000 | .7833108 – .912665 |

*Note: ATET estimate adjusted for group effects and time effects.*

Reading: **almost a 1-point increase in satisfaction** — had the treated hospitals not adopted the procedure,
their satisfaction ratings would be lower by almost one point on average.

```stata
. estat trendplots      // Figure 1: observed means + linear-trends model, side by side
. estat ptrends
Parallel-trends test (pretreatment time period)
H0: Linear trends are parallel
F(1, 45) =   0.55        Prob > F = 0.4615
```
Both the graph and the test support parallel trends.

### Example 2 — Fitting a DDD model

Concern: survey responses may relate to how frequently individuals visit the hospital, and patients may have
unobserved characteristics affecting both visit frequency and feelings about the procedure. Estimate the ATET
**for patients who visit with high or very high frequency** by adding a second group dimension.

```stata
. generate hightrt = procedure==1 & (frequency==3 | frequency==4)
. label define trt 0 "Untreated" 1 "Treated"
. label values hightrt trt
. didregress (satis) (hightrt), group(hospital frequency) time(month)
```
Group table now shows `hospital` 28/18 and `frequency` 2/2 (low + medium are controls; high + very high are
treated). N = 7,368, 46 clusters.

| | Coefficient | Robust std. err. | t | P>\|t\| | 95% CI |
|---|---|---|---|---|---|
| **ATET** `hightrt` (Treated vs Untreated) | **.764154** | .0402603 | 18.98 | 0.000 | .6830655 – .8452425 |

*Note: ATET estimate adjusted for group effects, time effects, and group- and time-effects interactions.*

⚠️ The output header shows omitted factor-variable interactions involving base categories — "common when you
fit DDD models that by default include group interactions and group and time interactions." The ATET is
**smaller** than in the DID (0.76 vs 0.85), but the policy still increases satisfaction.

### Example 3 — DID for panel data (Moser and Voena 2012)

**Compulsory licensing and domestic invention.** Compulsory licensing lets firms in developing countries
produce foreign inventions **without the consent of foreign patent owners** — access to foreign technology may
**discourage** domestic invention but could also **enhance local production**.

Setting: the **Trading With the Enemy Act (TWEA)** during World War I. By **1919** German-owned patents were
systematically licensed to US companies. Treated = a **subclass** in the chemical industry granted at least one
TWEA patent **after 1918** (per USPTO). A **subclass** = a group of firms in an industry employing similar
technologies, as defined by the USPTO.

Outcome `uspatents` = number of patents granted to **US** inventors in that subclass (domestic innovation).
Control `fpatents` = non-TWEA patents granted to the subclass **from foreign inventors** (non-US innovation).
Same subclasses observed **1875 to 1939** ⇒ panel.

```stata
. use https://www.stata-press.com/data/r19/patents
. xtset classid
Panel variable: classid (balanced)
. xtdidregress (uspatents fpatents) (gotpatent), group(classid) time(year)
```
Group `classid`: **6,912 control, 336 treatment**. Time: Minimum 1875 / 1919, Maximum 1875 / 1919.
**N = 471,120**, Data type: Longitudinal, SEs adjusted for **7,248 clusters in classid**.

| | Coefficient | Robust std. err. | t | P>\|t\| | 95% CI |
|---|---|---|---|---|---|
| **ATET** `gotpatent` (Patent vs None) | **.150516** | .0356081 | 4.23 | 0.000 | .0807137 – .2203183 |

*Note: ATET estimate adjusted for covariates, panel effects, and time effects.*

Reading: in subclasses awarded one or more patents, **domestic inventors produced an average of 0.15 additional
patents after the TWEA** relative to the no-award counterfactual.

### Examples 4–6 — Graphical diagnostics and tests (`parallelt.dta`, simulated)

Panel data, 10 time points, treatment between `t1 = 5` and `t1 = 6`.

**Example 4 — parallel trends FAIL.**
```stata
. xtset id1     // (unbalanced)
. xtdidregress (y1 c.x1##c.x2) (treated1), group(id1) time(t1)
```
Group `id1`: 102 control, 98 treatment. N = 2,000, 200 clusters.
**ATET = .5069426** (robust SE .0220218, t 23.02, 95% CI .4635166 – .5503686).

`estat trendplots` (Figure 2): observed-mean trajectories differ before treatment — both decline but **the
control declines more rapidly, especially between time points 3 and 5.** The **linear-trends** panel shows
group-level trajectories **relative to a common reference point `t1 = 1`**, which makes non-parallelism easy
to see. ⚠️ **"Posttreatment time periods are not relevant when assessing the parallel-trends assumption."**

```stata
. estat ptrends
F(1, 199) = 39.97     Prob > F = 0.0000     ← reject parallel trends
. estat granger
Granger causality test — H0: No effect in anticipation of treatment
F(4, 199) = 18.17     Prob > F = 0.0000     ← reject no anticipation
```
**Conclusion: concerned about identification of the ATET.**

⚠️ **Degrees of freedom insight:** "the parallel-trends F test consumes only **1 numerator degree of
freedom**, while the Granger causality F test consumes **4**. That is because we have five pretreatment time
periods and thus four coefficients to test. In this example, both tests would be appropriate, but **the
parallel-trends test has higher statistical power**. However … **the less-powered Granger test is more flexible
and can be used in situations where the differences between treatment and control groups are nonlinear in
pretreatment periods.**"

**Example 5 — nonlinear (U-shaped) pretreatment differences: `ptrends` misses it, `granger` catches it.**
```stata
. xtset id2     // (balanced)
. xtdidregress (y2 c.z1##c.z2) (treated2), group(id2) time(t2)
```
Group `id2`: 480 control, 520 treatment. N = 10,000, 1,000 clusters.
**ATET = .2636651** (SE .0097188, t 27.13, 95% CI .2445936 – .2827367).

Observed means: no considerable change for the treatment group; a **somewhat U-shaped** trajectory for the
control group. In the linear-trends plot **both** look U-shaped and **almost parallel**.
```stata
. estat ptrends   → F(1, 999) =  2.13   Prob > F = 0.1446   ← FAILS to reject (a false negative)
. estat granger   → F(4, 999) =  9.86   Prob > F = 0.0000   ← correctly rejects
```
**"The Granger causality test can handle cases in which the trajectories are nonlinear and for which
`estat ptrends` will fail to reject the null hypothesis when it should."**

**Example 6 — parallel trends SATISFIED.**
```stata
. xtset id3     // (balanced)
. xtdidregress (y3 c.w1##c.w2) (treated3), group(id3) time(t3)
```
Group `id3`: 502 control, 498 treatment. N = 10,000, 1,000 clusters.
**ATET = .4996049** (SE .0102458, t 48.76, 95% CI .4794991 – .5197107).
```stata
. estat ptrends   → F(1, 999) = 0.00   Prob > F = 0.9688
. estat granger   → F(4, 999) = 0.52   Prob > F = 0.7220
```
Neither null rejected.

### Example 7 — Time-specific treatment effects (event study) via `estat grangerplot`

Beyond testing pretreatment effects, it is instructive to inspect **posttreatment effects that vary over time**.
Fit a model with **lags and leads** of an indicator for the treatment-start period. "This model is also
sometimes referred to as an **event study model** in the literature" — Schmidheiny and Siegloch (2019);
Clarke and Tapia-Schythe (2021).

```stata
. use https://www.stata-press.com/data/r19/hospdd
. didregress (satis) (procedure), group(hospital) time(month)      // ATET = .8479879
. estat grangerplot
```
Figure 5: "Effects over time, leads and lags with 95% CIs."
⚠️ **By default `estat grangerplot` uses all available leads and lags** — here two leads and four lags — and
**omits the FIRST LEAD for identification**, setting to 0 the coefficient for the period **prior to** treatment
administration. Plotted effects are **normalized with respect to that period**. Change it with `baseline()`.

Reading: the two pretreatment lead coefficients are close to 0 (no substantial pre-treatment effects);
posttreatment effects for months 4–7 range **≈ 0.8 to 0.9**, and accounting for the 95% CIs the effects look
**stable over time**.

```stata
. estat grangerplot, nodraw verbose
Linear regression, absorbing indicators   N = 7,368   Absorbed variable: hospital (46 categories)
F(12, 45) = 94.68   Prob > F = 0.0000   R² = 0.5334   Adj R² = 0.5298   Root MSE = 0.7240
```
| Term | Coefficient | Robust SE | t | P>\|t\| | 95% CI |
|---|---|---|---|---|---|
| month February | −.007044 | .0263953 | −0.27 | 0.791 | −.0602068 – .0461188 |
| month March | .0335696 | .0255925 | 1.31 | 0.196 | −.0179764 – .0851156 |
| month April | .0187852 | .0250623 | 0.75 | 0.457 | −.0316927 – .0692632 |
| month May | −.0211152 | .0269569 | −0.78 | 0.438 | −.0754092 – .0331788 |
| month June | .0091208 | .0179016 | 0.51 | 0.613 | −.026935 – .0451766 |
| month July | −.0203444 | .0306266 | −0.66 | 0.510 | −.0820296 – .0413407 |
| **_lead3** | .027897 | .035569 | 0.78 | 0.437 | −.0437426 – .0995367 |
| **_lead2** | .0217322 | .0380076 | 0.57 | 0.570 | −.054819 – .0982833 |
| **_lag0** | .8228153 | .0494933 | 16.62 | 0.000 | .7231307 – .9224999 |
| **_lag1** | .9040498 | .0469682 | 19.25 | 0.000 | .8094511 – .9986486 |
| **_lag2** | .844724 | .0608006 | 13.89 | 0.000 | .7222654 – .9671826 |
| **_lag3** | .8978885 | .0511588 | 17.55 | 0.000 | .7948494 – 1.000928 |
| _cons | 3.433074 | .0198449 | 173.00 | 0.000 | 3.393104 – 3.473044 |

**Two nesting facts worth remembering:**

1. **The original DID model is the event-study model with one lead and no lags:**
```stata
. estat grangerplot, nodraw verbose nleads(1) nlags(0)
⇒ _lag0 = .8479879 (SE .0321121, t 26.41)     ← exactly the didregress ATET
```
(F(7,45) = 138.73, R² = 0.5333, Root MSE = 0.7238.)

2. **The `estat granger` model is the event-study model with all leads and no lags:**
```stata
. estat grangerplot, nodraw verbose post nlags(0)
⇒ _lead3 = .027897, _lead2 = .0217322, _lag0 = .8673694
. test _lead3 _lead2
F(2, 45) = 0.33   Prob > F = 0.7239
. quietly didregress (satis) (procedure), group(hospital) time(month)
. estat granger
F(2, 45) = 0.33   Prob > F = 0.7239           ← identical
```
**"Using `estat grangerplot` followed by `test` allows us to perform additional tests of lags and leads that
are not available through `estat granger`."**

### Example 8 — Specifying a 2-by-2 DID

"`didregress` and `xtdidregress` **by default fit generalized DID models, also known as two-way fixed-effects
models**." A 2×2 DID gives **equivalent results**; the generalized form is the default because it "allows for a
wider range of specifications that would not be feasible within the 2-by-2 framework, **such as cases when the
intervention occurs at different points in time**."

```stata
. bysort hospital: egen treated = max(procedure)
. generate post = month>3
. didregress (satis i.treated i.post) (procedure), nogteffects group(hospital) time(month)
```
| | Coefficient | Robust SE | t | 95% CI |
|---|---|---|---|---|
| ATET `procedure` (New vs Old) | **.8479879** | .0320051 | 26.50 | .7835263 – .9124494 |

*Note: ATET estimate adjusted for covariates.*
⚠️ **"The point estimates are identical. What changes are the standard errors. They change because we have a
different number of regressors."** (.0320051 vs .0321121.)

### Example 9 — Standard errors with a small number of groups (`smallg.dta`)

Simulated: **2,000 individuals, five time periods, six counties; counties 1 and 2 treated. The TRUE ATET is
−1.0.** Groups are **unbalanced**:

| County | Freq. | Percent |
|---|---|---|
| 1 | 715 | 7.15 |
| 2 | 2,570 | 25.70 |
| 3 | 3,410 | 34.10 |
| 4 | 2,285 | 22.85 |
| 5 | 920 | 9.20 |
| 6 | 100 | 1.00 |
| **Total** | **10,000** | 100.00 |

**(a) Default cluster–robust** — "perform well with many balanced groups but not necessarily well with data
like these."
```stata
. didregress (outcome x i.b) (treated), group(county) time(year)
```
N = 10,000; SEs adjusted for **6 clusters in county**; Time min/max: control 2011, treatment 2013.

| | Coefficient | Robust SE | t | P>\|t\| | 95% CI |
|---|---|---|---|---|---|
| ATET (Treated vs Untreated) | **−.9394987** | .0884134 | −10.63 | 0.000 | −1.166773 – −.7122247 |

**(b) Wild cluster bootstrap** — Cameron, Gelbach & Miller (2008); MacKinnon & Webb (2018); Roodman et al. (2019).
```stata
. didregress (outcome x i.b) (treated), group(county) time(year) wildbootstrap(rseed(123) errorweight(webb))
```
Console messages worth knowing:
```
note: lower-bound CI achieved F(-1.25) = 0.0240, but target is F(x) = .025.
note: the sorted bootstrap t statistics have at least two tied values adjacent to the t statistic
      under the null; this prevents the CI bound from converging to the target.
```
Result — **DID with wild-cluster bootstrap inference**, Replications = 1,000, Error weight: webb:

| | Coefficient | t | P>\|t\| | **[95.10% conf. interval]** |
|---|---|---|---|---|
| ATET (Treated vs Untreated) | −.9394987 | −10.63 | **0.020** | −1.248532 – −.5549851 |

*Note: 95.10% confidence interval is wider than requested.*
⚠️ "The optimization algorithm sometimes converges to a level that is below the test size. In such cases the
confidence interval is **conservative**." **`errorweight(webb)` "is best in cases with less than 10 groups, as
suggested by Roodman et al. (2019)."** The wild bootstrap suggests **more uncertainty** than the default.

**(c) Aggregation + bias-corrected (hc2) SEs** — "computationally intensive, so it is well suited for cases
where the dimensionality of the problem is reduced via aggregation."
```stata
. didregress (outcome x i.b) (treated), group(county) time(year) aggregate(standard) vce(hc2)
```
**Number of obs = 30** (six counties × five years!), No. of clusters = 6, Aggregation: Standard.

| | Coefficient | Robust HC2 SE | t | P>\|t\| | 95% CI |
|---|---|---|---|---|---|
| ATET | **−.9958521** | .1373277 | −7.25 | **0.017** | −1.566242 – −.4254624 |

**(d) Donald–Lang aggregation**
```stata
. didregress (outcome x i.b) (treated), group(county) time(year) aggregate(dlang)
```
Number of obs = 30, Aggregation: Donald-Lang.

| | Coefficient | Std. err. | t | P>\|t\| | 95% CI |
|---|---|---|---|---|---|
| ATET | **−.9958521** | .1224496 | −8.13 | 0.000 | −1.248576 – −.7431287 |

⚠️ **Practical rule stated by the manual:** "Whenever you have **few elements for each group and the groups are
unbalanced**, as in this example, you should be careful **not to base your conclusions solely on the default
cluster–robust standard errors**. … You should validate your conclusions by using one of the standard error
computations suggested above."

### Example 10 — Default cluster–robust SEs: `didregress` vs `xtdidregress`

You **can** use `xtdidregress` on repeated cross-sections:
```stata
. xtset hospital     // (unbalanced)
. xtdidregress (satis) (procedure), group(hospital) time(month)
⇒ ATET = .8479879, robust SE .0320138, t 26.49, 95% CI .7835088 – .9124669
```
Same point estimate as `didregress`, **different standard errors**. Why:

- **`xtdidregress` uses `xtreg, fe`** — with cluster–robust SEs it **does not count the group variables as
  regressors in the degrees-of-freedom correction**. It relies on fixed-effects asymptotics, where the number of
  group effects is expected to **grow with the sample size**.
- **`didregress` uses `areg`** — which **assumes the number of groups is fixed and counts them** in the
  degrees-of-freedom computation.

⚠️ **Practical consequence:** the two are close when the number of observations per cluster is large; as
observations per cluster shrink, they diverge, **with `didregress` standard errors tending to be larger**.
**"If you think your data should be treated as panel data, with the number of groups growing with the sample
size, then even if you have repeated cross-sections, you should use `xtdidregress`."**

## 6.5 Stored results

`didregress` / `xtdidregress` store in `e()`:

**Scalars:** `e(N)`, `e(N_clust)`, `e(tmin)` (minimum of first observed treatment time across groups),
`e(tmax)`, `e(N_reps)`, `e(df_r)`, `e(blocksize)`.

**Macros:** `e(cmd)`, `e(cmdline)`, `e(depvar)`, `e(treatment)`, **`e(treatment_type)`** (binary or continuous),
`e(wtype)`, `e(wexp)`, `e(wb_weight)`, `e(datatype)`, `e(groupvars)`, `e(clustvar)`, **`e(panelvar)`
(xtdidregress only)**, `e(timevar)`, `e(vce)`, `e(vcetype)`, `e(properties)`, `e(estat_cmd)`, `e(predict)`,
`e(marginsnotok)`, `e(_contrast_not_ok)`.

**Matrices:** `e(b)`, `e(V)`, `e(group_count)` (number of groups and treatment time), **`e(adj_ci)` and
`e(adj_p)` — adjusted CIs and p-values when `vce(hc3, hansen)` is specified**, `e(fwboot)` (wild bootstrap
estimates), `e(wboot)` (wild bootstrap statistics and constraint), `e(aggmethod)`.

**Functions:** `e(sample)`. Also `r(table)` in `r()`.

## 6.6 Methods and formulas

### DID for repeated cross-sectional data
```
y_ist = γ_s + γ_t + z_ist·β + D_st·δ + ε_ist                                  (1)
```
`i` observation, `s` group, `t` time. `D_st` varies at the group and time levels and **may be binary or
continuous**.

**Exact equivalence:**
```stata
didregress (y z1 z2) (d), group(state) time(year)
≡  areg y z1 z2 i.year d, absorb(state) vce(cluster state)
```
Formulas: `[R] areg`.

### DDD model
```
y_isgt = γ_s + γ_g + γ_t + γ_s·γ_t + γ_g·γ_t + γ_s·γ_g + z_isgt·β + D_sgt·δ + ε_isgt      (2)
```
```stata
didregress (y z1 z2) (d), group(state group2) time(year)
```
`didregress` constructs the group and time interactions in (2) and fits a linear regression (`[R] areg`).

### DID and DDD with longitudinal data
```
y_ist = α_i + γ_t + z_ist·β + D_st·δ + ε_ist                                  (3)
```
⚠️ **"Individuals, `i`, are assumed to be nested within the group; thus, group effects are subsumed by the
individual effects."**

**Exact equivalence:**
```stata
xtset id year
xtdidregress (y z1 z2) (d), group(state) time(year)
≡  xtreg y z1 z2 i.year d, fe vce(cluster state)
```
Formulas: the **within estimator** of `xtreg, fe` (`[XT] xtreg`).

Longitudinal DDD:
```
y_isgt = α_i + γ_t + γ_t·γ_s + γ_t·γ_g + z_ist·β + D_st·δ + ε_isgt
```

### Aggregation estimators
Split the covariates into group-and-time-invariant `z1_st` and time-, group-, and individual-varying `z2_ist`:
```
y_ist = γ_s + γ_t + z1_st·β₁ + z2_ist·β₂ + D_st·δ + ε_ist
y_ist = z2_ist·β₂ + C_st + ε_ist                                              (4)
C_st  = γ_s + γ_t + z1_st·β₁ + D_st·δ + ν_st                                  (5)
```
- **`standard` and `dlang, constant`:** regress `y_ist` on `z2_ist` in (4); obtain `Ĉ_st` from
  `y_ist − z2_ist·β̂₂ − ε̂_ist` — **"These effect estimates come from using `predict` with option `d` after
  `areg`."** Aggregate at the `s`,`t` levels; regress `Ĉ_st` on `z1_st` and `D_st` with group and time fixed
  effects, as in (5).
  **`dlang` uses OLS standard errors from this second stage; `standard` uses cluster–robust SEs clustered at
  the group level by default.**
- **`dlang, varying`:** run a **separate regression for each `s`,`t` group**, taking `Ĉ_st` as the **set of
  constants**. `β₂` now differs by group. Second step identical to `dlang, constant`.

### Wild bootstrap confidence intervals and p-values

"The wild cluster–bootstrap is a bit different from the conventional bootstrap in that it **keeps the covariates
fixed and constructs the new dependent variables using the residuals from the original regression**."

1. Fit the **restricted** model with ATET constrained to 0; obtain `ŷ_r` and residuals `û_r`. Also fit the
   unrestricted model and compute the t statistic `t` testing ATET = 0.
2. At each of the next `B − 1` steps compute
   ```
   y* = ŷ_r + û_r ⊙ (K·w)
   ```
   where `w` is a length-`S` column vector of wild bootstrap weights (`S` = number of clusters), `K` is
   `N × S` with `k_{i,j} = 1` if observation `i` is in group `j`, and `⊙` is the **Hadamard (elementwise)
   product**. Default: rademacher.
3. For each bootstrap sample compute the unrestricted model and the null-hypothesis t statistic `t*`.
   **Include the observed `t` in this set.**
4. With `B` bootstrapped statistics `t*_b`:
   ```
   P_l(t) = (1/B)·Σ_b I(|t| < |t*_b|)          lower-tail
   P_u(t) = (1/B)·Σ_b I(|t| > |t*_b|)          upper-tail
   Reported equal-tail p-value:  P_et(t) = 2·min{P_l(t), P_u(t)}
   ```
5. Compute the CI by searching the lower and upper limits **separately** with the **bisection root-finding
   algorithm**: find `ATET = c_l` and `ATET = c_u`, `c_l < c_u`, such that `(100 − L)/2 %` of the bootstrapped
   t-statistic distribution testing `ATET = c` lies in the lower or upper tail. Default `L = 95`.

⚠️ **Why the achieved level can exceed the requested level:**
- If `B(100 − L)/200` is **not an integer**, there is no slot in the sorted `t*` vector corresponding to the
  tail area `(100 − L)/200` (see Roodman et al. 2019, p. 8).
- If any computed `t*` is numerically **equal** to the `t` testing `ATET = c`, or there are **ties** adjacent to
  it, the algorithm cannot achieve optimal coverage; Stata then chooses the **more conservative** interval and
  **reports the achieved confidence level in the ATET coefficient table**.
- **"The chance of ties in `t*` increases if the number of clusters, `S`, is small and the `rademacher` error
  weights are used, because there are `2^S` possible combinations of the two values 1 and −1 in the weight
  vector `w`. For example, if `S = 10`, then there are 1,024 possible combinations."** *(This is exactly why
  `webb` is recommended below 10 groups.)*

### Bias-corrected clustered standard errors
Formulas for `vce(hc2 [clustvar])` and `vce(hc3 [clustvar][, hansen])` → `[R] regress`. Critical values,
adjusted degrees of freedom, and the **scaled t statistics** implemented by `hansen` → `[R] areg` and
`[R] regress`.

## 6.7 Acknowledgment

"The algorithm used to compute the wild bootstrap was made faster using techniques described in Roodman et al.
(2019). We thank **David Roodman** for bringing this to our attention."

## 6.8 References (didregress) — additions beyond DID intro

Clarke & Tapia-Schythe (2021, *Stata Journal* 21:853–884, "Implementing the panel event study");
**Hansen (2025a, "Jackknife standard errors for clustered regression", unpublished, U. Wisconsin)**;
**Hansen (2025b, *J. Applied Econometrics* 40:291–309, "Standard errors for difference-in-difference
regression")**; **Moser & Voena (2012, AER 102:396–427, "Compulsory licensing: Evidence from the Trading with
the Enemy Act")**; Schmidheiny & Siegloch (2019, IZA DP 12079, "On event study designs and distributed-lag
models: Equivalence, generalization and practical implications"); Yan & Chen (2022, *Stata Journal* 22:842–883,
`rcm` regression control method).

---

# 7. `didregress postestimation` — Postestimation for didregress and xtdidregress
*(pp. 157–174)*

## 7.1 Commands of special interest

| Command | Description |
|---|---|
| `estat trendplots` | graphical diagnostics for parallel trends |
| `estat ptrends` | parallel-trends test |
| `estat granger` | Granger causality test |
| `estat grangerplot` | time-specific treatment effects (event study) |
| `estat bdecomp` | treatment-effect (**Bacon**) decomposition |

Standard commands also available: `estat summarize`, `estat vce`, `estimates`, `etable`, **`forecast`**,
`lincom`, `nlcom`, `predict`, `predictnl`, `test`, `testnl`.

## 7.2 `predict`

```stata
predict [type] newvar [if] [in] [, xb | residuals]
```
- `xb` (default) — linear predictor. ⚠️ **"It EXCLUDES the effect of the first group or of the panel
  identifier. All other effects, including the time fixed effects, are included."**
- `residuals` — the **overall** residuals: outcome minus the linear predictor **including all group, panel, and
  time effects**. ⚠️ "In other words, it is **not** just the difference of the outcome and the linear predictor."

## 7.3 What each `estat` does

- **`estat trendplots`** — two plots. (1) Two lines showing the **mean of the outcome over time** for treatment
  and control. (2) The **DID model augmented with interactions of time with a treatment indicator**, plotting
  the predicted values for both groups. **Both plots include a vertical line one period before treatment.**
- **`estat ptrends`** — tests whether the **linear trends** in the outcome are parallel between control and
  treatment **during the pretreatment period**.
- **`estat granger`** — tests whether treatment effects can be observed **in anticipation** of treatment.
- **`estat grangerplot`** — graph of time-specific treatment effects, plotting coefficients from **leads and
  lags** of the treatment indicator.
- **`estat bdecomp`** — Bacon decomposition into all 2-by-2 treatment-effect components when there are
  multiple cohorts with different treatment timing; optionally plots the components against their weights.
  ⚠️ **Requires the data to be STRONGLY BALANCED** — units defined by the group variable must have the **same
  number of observations**, and **observation times must be the same across all units**.

## 7.4 Options

**`estat trendplots [, trend_options plot_options]`**

| Option | Meaning |
|---|---|
| `omeans` / `omeans(plot_options)` | include the observed-means graph. ⚠️ **Specifying it suppresses the linear-trends graph unless `ltrends` is also given.** |
| `ltrends` / `ltrends(plot_options)` | include the linear-trends graph; symmetric suppression rule |
| `notitle` | suppress the overall title |
| `noxline` | suppress the treatment-time reference line |
| `nocommonlegend` | show two individual legends instead of one common one |
| `legendfrom(#)` | which legend to use; default `legendfrom(1)` = the first plot (observed means). **Not allowed with `nocommonlegend`.** |

**Default is `omeans ltrends`** — both graphs, unmodified.
`plot_options`: `cline_options`, `line1opts()` (**controls**), `line2opts()` (**treated**), `twoway_options`.

**`estat grangerplot [, grangerplot_options]`**

| Option | Meaning |
|---|---|
| `nleads(#)` | number of leads; **default all available; must be > 0** |
| `nlags(#)` | number of lags; **default all available; must be ≥ 0** |
| `baseline(#)` | baseline period whose lead/lag is omitted. **Default: the first lead — the period prior to intervention.** |
| `lagview` | show the x axis in **lags** instead of time values |
| `verbose` | display the underlying regression output |
| `post` | post the underlying regression results in `e()` |
| `noci`, `noyline` | suppress CIs / the reference line |
| `recastci(plottype)` | `rarea`, `rbar`, `rspike`, `rcap`, `rcapsym`, `rline`, `rconnected`, `rscatter` |
| `ciopts(rcap_options)`, `level(#)` | CI rendering / level |
| `addplot(plot)`, `twoway_options` | overlays |

**`estat bdecomp [, bdecomp_options]`**

| Option | Meaning |
|---|---|
| `summaryonly` | decomposition summary only |
| `fulldecomponly` | full decomposition only |
| `noheader`, `notable` | suppress header / table |
| `graph` | plot components against their weights |
| `copts()` | markers for cohorts |
| `tnopts()` | markers for **treated versus never treated** |
| `laopts()` | markers for **later versus always treated** |
| `leopts()` | markers for **later versus earlier treated** |
| `elopts()` | markers for **earlier versus later treated** |
| `atetlineopts()` / `noatetline` | ATET reference line |

## 7.5 The Bacon decomposition — concept

A **2-by-2 DID design** = two periods (before/after) and two groups (treatment/control); **all treated units
receive treatment at the same time**. A **staggered DID design** has multiple treatment times. Goodman-Bacon
(2021): in that case the ATET is a **weighted average of all possible 2-by-2 DID estimators comparing treatment
cohorts with each other**.

**Concrete illustration with two treatment times** (three groups: earlier-treated, later-treated, never-treated)
⇒ **four 2-by-2 comparisons**:
1. First-treated vs never-treated.
2. Second-treated vs never-treated.
3. Earlier-treated vs later-treated **(before the later group was treated)**.
4. **Later-treated vs earlier-treated (beginning at the point where the earlier group received treatment).**

⚠️ **"This fourth comparison is of particular concern if the 2-by-2 DID estimate substantially differs from the
overall ATET estimate and if the corresponding weight is considerably large. In that case, this 2-by-2 estimate
induces bias in the overall ATET estimate."** If bias is suspected, switch to `hdidregress` /
`xthdidregress`.

Summary reference: Baker, Larcker, and Wang (2022). Applications: Rabideau et al. (2021);
Strasseri, Oggenfuss, and Wolter (2022).

## 7.6 Example — AKC dog-breed registrations (`akc.dta`, fictional)

Units are **dog breeds**, registrations at the American Kennel Club observed over 10 years (2031–2040). Does
being **featured in a widely shown movie** change registrations? Example rows: **Old English Sheepdog** is
featured from 2037 (treated); **Otterhound** is never treated.

```stata
. use https://www.stata-press.com/data/r19/akc
. xtset breed     // (balanced)
. xtdidregress (registered) (movie), group(breed) time(year)
```
Group `breed`: **119 control, 22 treatment**. Time: **Minimum 2031 / 2034, Maximum 2031 / 2037** — the
min ≠ max on the treatment side signals staggered adoption. N = 1,410; 141 clusters.

| | Coefficient | Robust SE | t | P>\|t\| | 95% CI |
|---|---|---|---|---|---|
| **ATET** `movie` (1 vs 0) | **2129.655** | 78.16241 | 27.25 | 0.000 | 1975.124 – 2284.186 |

*Note: ATET estimate adjusted for panel effects and time effects.*
*Note: **Treatment occurs at different times.*** ← the staggered-timing flag

```stata
. estat bdecomp
DID treatment-effect decomposition
ATET = 2129.655      N obs = 1,410    N groups = 141    N cohorts = 4
```

**ATET decomposition summary**

| Component | ATET component | Weight |
|---|---|---|
| Treated vs never treated | 2166.021 | **0.970810** |
| Treated earlier vs later | 936.70729 | 0.013157 |
| Treated later vs earlier | 906.60588 | 0.016033 |

**Full ATET decomposition**

| 2×2 comparison | Coefficient | Weight |
|---|---|---|
| *Treated vs never treated* | | |
| 2034 vs never treated | 1673.5688 | 0.157125 |
| 2036 vs never treated | 1999.2515 | 0.140290 |
| 2037 vs never treated | 2315.6702 | **0.673394** |
| *Treated earlier vs later* | | |
| 2034 vs 2036 | 580.59722 | 0.001132 |
| 2034 vs 2037 | 836.17778 | 0.008488 |
| 2036 vs 2037 | 1291.9333 | 0.003537 |
| *Treated later vs earlier* | | |
| 2036 vs 2034 | 542.825 | 0.001886 |
| 2037 vs 2034 | 831.70833 | 0.011318 |
| 2037 vs 2036 | 1448.7167 | 0.002829 |

*Note: **Number of cohorts includes never treated.*** (Four cohorts = treated in 2034, 2036, 2037, plus never
treated.)
*Note: The ATET reported by `xtdidregress` is a weighted average of the ATET components. If any component is
substantially different from the ATET and the weight is large, consider accounting for treatment-effect
heterogeneity by using `xthdidregress`.*

**Reading the output:** the treated-vs-never-treated component (2166) is close to the overall ATET (2130) and
carries weight ≈ **0.97 — 97% of the overall estimate**. The other two components are not close to the overall
effect, "which would be a potential concern, especially for the later- versus earlier-treated comparisons, if
the corresponding weight was considerably large. **However, the weights are small here**" — together only 3%.
Within the treated-vs-never-treated block, **about two thirds is driven by the group treated last**, and the
2×2 coefficients are **increasing**, "which provides some indication that the treatment effect may be changing
over time."

```stata
. estat bdecomp, graph notable noheader
```
Blue circles = treated vs never treated; red diamonds = earlier vs later treated; green triangles = later vs
earlier treated; dashed reference line = the overall ATET. Triangles and diamonds sit far from the ATET **but
at near-zero weight**, so their contribution is negligible. **"If that number [of treatment times] is large, it
can be instructive to plot the 2-by-2 coefficients against their weights."**

## 7.7 Stored results

- `estat ptrends` → `r(N)`, `r(F)`, `r(df_r)`, `r(p)`, `r(df_m)`.
- `estat granger` → same five scalars.
- `estat grangerplot, post` → underlying regression results in `e()` and `r()`.
- `estat bdecomp` → scalars `r(N_groups)`, `r(N_obs)`, `r(N_cohorts)`, `r(atet)`, `r(atet_between_b)`,
  `r(atet_within_b)`, `r(atet_between_w)`, `r(atet_within_w)`; macro `r(ttimes)` (times of treatment);
  matrices `r(atet_comp_b)`, `r(atet_comp_w)`, `r(coefs)`, `r(wgts)`.

## 7.8 Methods and formulas

Base panel DID model (works identically for repeated cross-sections):
```
y_ist = γ_i + γ_t + x_ist·β + D_st·δ + ε_ist
y_ist = DID_ist + ε_ist                                          (1)
```

### `estat ptrends` — linear-trends model
Let `d_{t,0} = 1(d_t = 0)` indicate **pretreatment** periods, `d_{t,1} = 1(d_t = 1)` indicate **posttreatment**
periods, and `w_i = 1` if the individual belongs to a treated group. Two **3-way interactions** are added:
```
y_ist = DID_ist + w_i·d_{t,0}·t·ζ₁ + w_i·d_{t,1}·t·ζ₂ + ε_ist    (2)
```
`ζ₁` captures the **difference in slopes between treatment and control in pretreatment periods**; `ζ₂` the same
posttreatment. **If `ζ₁ = 0` the pretreatment linear trends are parallel.** ⚠️ "**Posttreatment differences in
trends are not relevant for assessing the parallel-trends assumption.**" `estat ptrends` is a **Wald test of
`ζ₁` against 0**; the **null is that the linear trends ARE parallel**.

### `estat granger` — Granger-type causality
If treatment took place at `t = j`, then `D_st = 1(t ≥ j)·w_i`. The test augments the model with
**counterfactual treatment-time indicators** — `1(t_it ≥ j−1)·w_i`, `1(t_it ≥ j−2)·w_i`, … — the **leads**.
With `J` the treatment time, the model uses **all leads leaving out one for identification**:
```
y_ist = DID_ist + Σ_{j=2}^{J−1} 1(t_it ≥ j)·w_i·λ_j + ν_ist      (3)
```
The result is a **joint Wald test on the `λ_j`**; the null is that they are **jointly 0** — no anticipatory
effects.

### `estat grangerplot` — the generalized event-study model
Let `I_s` be the time of treatment, `m < 0` the number of periods before `I_s`, `q ≥ 0` the number after, and
`b` the baseline period.
```
y_ist = γ_i + γ_t + x_ist·β + Σ_{k=m, k≠b}^{q} B^k_st · w_i · λ_k + ε_ist

           ⎧ 1(t_it ≤ I_s + k),  if k = m
B^k_st  =  ⎨ 1(t_it = I_s + k),  if m < k < q
           ⎩ 1(t_it ≥ I_s + k),  if k = q
```
This yields a model with `|m|` leads and `q` lags.

⚠️ **Maximum available leads/lags:** with `b = −1` (the default, the period prior to treatment), `t = 1,…,T`
and `I_s = J`, a maximum of
```
n_leads = J − 2        and        n_lags = T − J + 1
```
is available. **If all available leads and lags are used, `B^k_st` reduces to `1(t_it = I_s + k)`** because
there are no periods before or after `I_s + k`. **With FEWER than the available leads and lags
(`|m| < n_leads` or `q < n_lags`), the corresponding indicator variables CAPTURE THE PERIODS BEYOND THE
ENDPOINTS** corresponding to `m` and `q` — i.e. the endpoint coefficients are **binned**.

**Two nesting results proved here:**
- The **minimum** model has a single lead ⇒ `m = −1`, `q = 0`; after omitting the base, `k = 0` and
  `B^k_st = 1(t_it ≥ I_s)`, so `B^k_st·w_i` **is the original treatment indicator `D_st`**. Hence the
  single-lead / no-lag model **is exactly the DID model (1)**.
- The `estat granger` model (3) is **equivalent to `estat grangerplot` with all available leads and no lags**,
  although "(3) uses a different parameterization because the indicator variables are constructed differently."

### `estat trendplots` — the second plot
Based on model (2) but with the **continuous time variable centred at its minimum**:
```
y_ist = DID_ist + w_i·d_{t,0}·{t − min(t)}·ζ₁ + w_i·d_{t,1}·{t − min(t)}·ζ₂ + μ_ist
```
"**Centering around the minimum time value provides a common reference point at the first observed time point
such that deviations from parallelism are easily detectable.**" The graph shows predicted values from this
model at all observed time points for each treatment group, **evaluated at the means of the covariates**.

### `estat bdecomp` — the Goodman-Bacon (2021) decomposition

**Cohorts** ("timing groups") are defined by treatment-administration times and also include a **never-treated**
group and potentially an **always-treated** group.

Model without covariates: `y_it = γ_i + γ_t + D_it·δ^DD + ε_it`. Let `t_i` be the time unit `i` receives
treatment; never-treated units get `t_i = U > T` (cohort `U`); a unit treated in period `k` belongs to cohort
`k`. `K` = the set of all cohorts including `U`. Then
```
δ̂^DD = Σ_{k≠U} w_{kU}·δ̂^{2×2}_{kU}  +  Σ_{k≠U} Σ_{l>k} [ w^k_{kl}·δ̂^{2×2,k}_{kl} + w^l_{kl}·δ̂^{2×2,l}_{kl} ]
```
with weights
```
w_{kU}  = (s_k + s_U)²·s_{kU}·(1 − s_{kU})·D_k·(1 − D_k) / V̂^D

w^k_{kl} = [(s_k + s_l)(1 − D_l)]²·s_{kl}·(1 − s_{kl})·((D_k − D_l)/(1 − D_l))·((1 − D_k)/(1 − D_l)) / V̂^D

w^l_{kl} = [(s_k + s_l)·D_k]²·s_{kl}·(1 − s_{kl})·(D_l/D_k)·((D_k − D_l)/D_k) / V̂^D
```
where
- `s_j ≡ Σ_i 1(t_i = j)/N` — the **share of cohort `j`**;
- `s_ab ≡ s_a/(s_a + s_b)` — the **relative size of cohort `a` with respect to cohort `b`**;
- `D_j ≡ Σ_t 1(t ≥ j)/T` — the **proportion of time spent in treatment by cohort `j`**;
- `V̂^D` — the **sample variance of the treatment indicator demeaned with respect to both group and time fixed
  effects**.

⚠️ **The weights sum to unity:** `Σ_{k≠U} w_{kU} + Σ_{k≠U} Σ_{l>k} [w^k_{kl} + w^l_{kl}] = 1`.

**With time-varying covariates** `x_it`, for `y_it = γ_i + γ_t + x_it·β + D_it·δ^{DD|x} + ε_it`, the
covariate-adjusted ATET splits into a **within** and a **between** component:
```
δ̂^{DD|x} = Ω·δ̂^p_w + (1 − Ω)·δ̂^d_b
```
Procedure: partial the covariates out of `D_it`,
```
D̃_it = x̃_it·Γ̂ + d̃_it = p̃_it + d̃_it                                 (4)
```
(`D̃_it`, `x̃_it` demeaned w.r.t. both group and time fixed effects). Split the residual `d̃_it = d̃_{i(k)t} + d̃_{kt}`:
- **Within:** `d̃_{i(k)t} = (d_it − d_i) − (d_kt − d_k)` with `d_it = D_it − Γ̂·x_it` (treatment status adjusted
  by covariates only), and `d_i`, `d_k`, `d_kt` the averages of `d_it` by individual, by cohort, and by
  cohort × year. **Captures deviations of `d_it` from cohort averages and cohort-by-year averages.**
- **Between:** `d̃_kt = (d_kt − d_k) − (d_t − d)`, with `d_t` and `d` the averages by year and overall.

Get `δ̂^p_w` and `δ̂^d_b` by regressing `y_it` separately on `d̃_{i(k)t}` and on `d̃_kt`. The weight is the
**ratio of variances** `Ω = V̂^d_w / V̂^d`, where `V̂^d_w` and `V̂^d` are the sample variances of `d̃_{i(k)t}` and
`d̃_it`.

The **between** component decomposes further into 2-by-2 pieces:
```
δ̂^d_b = Σ_k Σ_{l>k} w^{b|x}_{kl} · δ̂^{2×2|d}_{kl}

δ̂^{2×2|d}_{kl} = ( V̂^D_{kl}·δ̂^{2×2}_{kl} − V̂^p_{b,kl}·δ̂^p_{b,kl} ) / V̂^d_{b,kl}
w^{b|x}_{kl}   = (s_k + s_l)² · V̂^d_{b,kl} / V̂^d_b
```
where `V̂^d_b`, `V̂^d_{b,kl}` are the sample variances of `d̃_kt` overall and in the `{k,l}` subsample;
`V̂^D_{kl}`, `V̂^p_{b,kl}` are the sample variances of `D̃_it` and `p̃_it` in the `{k,l}` subsample; and
`δ̂^{2×2}_{kl}`, `δ̂^p_{b,kl}` are the coefficients from regressing `y_it` on `D̃_it` and on `p̃_it` in the
`{k,l}` subsample.

**Full decomposition with controls:**
```
δ̂^{DD|x} = Ω·δ̂^p_w + (1 − Ω)·Σ_k Σ_{l>k} w^{b|x}_{kl}·δ̂^{2×2|d}_{kl}
```

## 7.9 References (didregress postestimation)

**Baker, Larcker & Wang (2022, *J. Financial Economics* 144:370–395, "How much should we trust staggered
difference-in-differences estimates?")**; **Goodman-Bacon (2021, *J. Econometrics* 225:254–277)**;
Rabideau, Eisenberg, Reid & Sood (2021, *J. Health Economics* 76:102424); Strasseri, Oggenfuss & Wolter
(2022, CESifo WP 9912).

---

# 8. `eteffects` — Endogenous treatment-effects estimation
*(pp. 175–186)*

## 8.1 Description

Estimates **ATE, ATET, and POMs** from observational data **when treatment assignment is correlated with the
potential outcomes**. Outcomes: continuous, binary, count, fractional, nonnegative. Treatment: **binary**.

**Mechanism — the control-function approach:** the estimator **includes residuals from the treatment model as
a regressor in the models for the potential outcomes**. Implementation follows Wooldridge (2010).

Relationship to `teffects`: `eteffects` **extends the regression-adjustment (RA) estimators of
`teffects ra` to allow for endogenous treatments** — i.e. it relaxes the conditional-mean-independence
assumption. Collectively the estimators are **control-function RA estimators**.

## 8.2 Syntax

```stata
eteffects (ovar omvarlist [, omodel noconstant])
          (tvar tmvarlist [, noconstant]) [if] [in] [weight] [, stat options]
```
- `ovar` — outcome depvar; `omvarlist` — **exogenous** indepvars in the outcome model.
- `tvar` — the **binary** treatment; `tmvarlist` — covariates predicting treatment assignment.
- Both varlists may contain factor variables.
- `bayesboot`, `bootstrap`, `by`, `collect`, `jackknife`, `statsby` allowed. `fweights`, `iweights`,
  `pweights` allowed; **weights not allowed with the `bootstrap` prefix.**

| `omodel` | Outcome model |
|---|---|
| `linear` | **default** |
| `fractional` | fractional probit |
| `probit` | probit |
| `exponential` | exponential mean |

| `stat` | Estimand |
|---|---|
| `ate` | **default** |
| `atet` | average treatment effect on the treated |
| `pomeans` | potential-outcome means for each treatment level |

**Treatment model is always probit.**

**Options:** `noconstant`; `vce(robust | cluster clustvar | bootstrap | jackknife)`; `level(#)`;
**`aequations`** (display outcome-model or treatment-model parameters — hidden by default); `display_options`;
`maximize_options` (`iterate(#)`, `[no]log`, `from(init_specs)` — "seldom used");
`pstolerance(#)` (default `1e-5`; **`eteffects` exits with an error if any estimated propensity score falls
below it**); `osample(newvar)`; `coeflegend`.

**Menu:** Statistics ▸ Causal inference/treatment effects ▸ Endogenous treatment ▸ **Control function
estimator** ▸ {Continuous | Binary | Count | Fractional | Nonnegative} outcomes.

## 8.3 Examples

### Example 1 — Linear outcome, ATE: maternal smoking and birthweight

Data: `cattaneo2.dta`, excerpt from **Cattaneo (2010, *J. Econometrics* 155:138–154)**. `bweight` =
birthweight; `mbsmoke` = mother smoked while pregnant.

Modeling choices (note that the two equations condition on **different** covariate sets):
- Outcome `bweight`: `prenatal1` (first-trimester prenatal exam), `mmarried`, `mage`, `fbaby`.
- Treatment `mbsmoke` (probit): `mmarried`, `mage`, `fbaby`, `medu`, `fedu`.

**The identifying story:** `teffects` would suffice if no unobservable affects both the smoking decision and
potential birthweights. But **"we do not observe a mother's health consciousness, which affects both the
smoking decision and each potential birthweight through other behaviors such as intake of prenatal vitamins."**
Under that assumption `eteffects` is consistent and `teffects` is not.

```stata
. use https://www.stata-press.com/data/r19/cattaneo2
. eteffects (bweight i.prenatal1 i.mmarried mage i.fbaby) (mbsmoke i.mmarried mage i.fbaby medu fedu)
```
N = 4,642. Outcome model: linear. Treatment model: probit.

| | Coefficient | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| **ATE** `mbsmoke` (Smoker vs Nonsmoker) | **−455.9119** | 212.4393 | −2.15 | 0.032 | −872.2853 – −39.53852 |
| POmean, Nonsmoker | 3437.964 | 31.21145 | 110.15 | 0.000 | 3376.791 – 3499.138 |

Reading: average birthweight is **3,438 g** when no mother smokes; **456 g less** when all mothers smoke.

**Comparison ignoring endogeneity** (`teffects ipwra`, same two equations):

| | Coefficient | Robust SE | z | 95% CI |
|---|---|---|---|---|
| ATE (Smoker vs Nonsmoker) | **−233.6835** | 25.07695 | −9.32 | −282.8335 – −184.5336 |
| POmean, Nonsmoker | 3403.191 | 9.529709 | 357.11 | 3384.513 – 3421.869 |

⚠️ **"In magnitude, the estimated ATE is more than half the estimate that allows for endogenous treatment
assignment. If there is endogeneity, disregarding it UNDERESTIMATES the effect of smoking on birthweight."**
Note also the much smaller standard error — the price of the control function is efficiency.

### Example 2 — ATET
```stata
. eteffects (bweight ...) (mbsmoke ...), atet
```
| | Coefficient | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| **ATET** (Smoker vs Nonsmoker) | **−409.8527** | 161.4816 | −2.54 | 0.011 | −726.3507 – −93.35466 |
| POmean, Nonsmoker | 3547.512 | 160.0595 | 22.16 | 0.000 | 3233.801 – 3861.223 |

Reading: **in the population of mothers who smoke**, average infant birthweight would be **3,548 g** if none of
them smoked; for these mothers, birthweight is **410 g less** than that counterfactual.

### Example 3 — Exponential-mean outcome: urban residence and wages

Data: `nlsy80.dta`, a subset of the **National Longitudinal Survey in 1980** found in Wooldridge (2010).
Assumption: conditional on work experience (`exper`), `college`, and `iq`, wages follow an **exponential mean**.
Treatment `urban` predicted by `college` and `fcollege` (father attained a bachelor's degree or higher).

```stata
. eteffects (wage exper iq i.college, exponential nocons) (urban i.college fcollege)
```
N = 935.

| | Coefficient | Robust SE | z | 95% CI |
|---|---|---|---|---|
| **ATE** `urban` (1 vs 0) | **481.0465** | 31.74882 | 15.15 | 418.82 – 543.2731 |
| POmean, urban = 0 | 233.8083 | 13.51028 | 17.31 | 207.3286 – 260.288 |

Reading: **$234/month** when everyone lives outside urban areas; **$481/month greater** when everyone lives in
urban areas.

## 8.4 Stored results

**Scalars:** `e(N)`, `e(nj)` (observations at treatment level `j`), `e(k_eq)`, `e(k_levels)`, `e(rank)`,
`e(converged)`.
**Macros:** `e(cmd)`, `e(cmdline)`, `e(depvar)`, `e(tvar)`, **`e(omodel)`** (fractional / linear / probit /
exponential), **`e(stat)`** (ate / atet / pomeans), `e(wtype)`, `e(wexp)`, `e(title)`, `e(tlevels)`, `e(vce)`,
`e(vcetype)`, `e(properties)`, `e(estat_cmd)`, `e(predict)`, `e(marginsnotok)`, `e(asbalanced)`,
`e(asobserved)`.
**Matrices:** `e(b)`, `e(V)`. **Functions:** `e(sample)`. Plus `r(table)`.

## 8.5 Methods and formulas

The model:
```
y_i0 = E(y_i0 | x_i) + ε_i0                                                       (1)
y_i1 = E(y_i1 | x_i) + ε_i1                                                       (2)
t_i  = E(t_i  | z_i) + ν_i                                                        (3)
y_i  = t_i·y_i1 + (1 − t_i)·y_i0                                                  (4)
E(ε_ij | x_i, z_i) = E(ε_ij | z_i) = E(ε_ij | x_i) = 0   for j ∈ {0,1}            (5)
E(ε_ij | t) ≠ 0                                          for j ∈ {0,1}            (6)
```
⚠️ **Equations (1)–(5) describe the parametric treatment-effects models in `[CAUSAL] teffects`.
Equation (6) is what adds endogeneity** — the unobservables in the potential-outcome equations are correlated
with treatment status. `z_i` "does not need to differ from `x_i`."

**The control-function logic** rests on (3), (5), (6). Since (5) makes the potential-outcome unobservables
independent of `z_i`, the correlation between `t_i` and the unobservables must equal the correlation between
`ε_ij` and `ν_i`:
```
E(ε_ij | t_i) = E(ε_ij | E(t|z_i) + ν_i)     [from (3)]
              = E(ε_ij | ν_i)                [from (5)]
              = ν_i·β_2j
```
Estimate (3) by **probit**, take `ν̂_i = t_i − Φ(z_i'π̂)`, and use it to compute
`E(y_ij | x_i, ν_i, t_i)`:
```
linear:       E(y_ij | x_i, ν_i, t_i = j) = x_i'β_1j + ν_i·β_2j                   (7)
probit:       E(y_ij | x_i, ν_i, t_i = j) = Φ(x_i'β_1j + ν_i·β_2j)                (8)
exponential:  E(y_ij | x_i, ν_i, t_i = j) = exp(x_i'β_1j + ν_i·β_2j)              (9)
```

**Estimation is by GMM** (`[R] gmm`), moment equations being the sample analogs of `E{w_i'·ε_i(θ)} = 0`.
For the linear model:
```
(1/n)·Σ x_i'(y_i − x_i'β̂_1j + ν̂_i·β̂_2j)·t_i        = 0                            (10)
(1/n)·Σ x_i'(y_i − x_i'β̂_1j + ν̂_i·β̂_2j)·(1 − t_i)  = 0                            (11)
(1/n)·Σ z_i'{ t_i·φ(z_i'π̂)/Φ(z_i'π̂) − (1 − t_i)·φ(z_i'π̂)/(1 − Φ(z_i'π̂)) } = 0     (12)
(1/n)·Σ {(x_i'β̂_10 + ν̂_i·β̂_20) − POM0̂} = 0
(1/n)·Σ {(x_i'β̂_11 + ν̂_i·β̂_21) − POM0̂ − ATÊ} = 0                                  (13)
```
For **ATET**, replace (13) with
```
(1/n)·Σ {(x_i'β̂_11 + ν̂_i·β̂_21)·(n/n_t) − POM0̂·(n/n_t) − ATET̂} = 0
```
(`n_t` = number of treated units). For **POMs**, replace (13) with
```
(1/n)·Σ {(x_i'β̂_11 + ν̂_i·β̂_21) − POM1̂} = 0                                        (14)
```

For the **exponential-mean** outcome model, replace `x_i'β̂_1j + ν̂_i·β̂_2j` with
`exp(x_i'β̂_1j + ν̂_i·β̂_2j)` throughout (10)–(14).
For the **probit** outcome model, (10)–(11) become
```
(1/n)·Σ t_i·x_i'{ y_i·φ(·)/Φ(·) − (1 − y_i)·φ(·)/(1 − Φ(·)) } = 0
(1/n)·Σ (1 − t_i)·x_i'{ y_i·φ(·)/Φ(·) − (1 − y_i)·φ(·)/(1 − Φ(·)) } = 0
```
with `(·) = x_i'β̂_1j + ν̂_i·β̂_2j`, and elsewhere `x_i'β̂_1j + ν̂_i·β̂_2j` is replaced by
`Φ(x_i'β̂_1j + ν̂_i·β̂_2j)`.
⚠️ **"The fractional probit model uses the same moment conditions as the probit model."**

## 8.6 Acknowledgment and references

"We thank **Jeffrey Wooldridge** of Michigan State University for helpful conversations and advice about the
literature and methods in this area."

Cattaneo (2010, *J. Econometrics* 155:138–154); Cerulli (2014, *Stata Journal* 14:453–480, `ivtreatreg`),
(2022) *Econometric Evaluation of Socio-Economic Programs* 2nd ed.; Drukker (2016, *Stata Journal* 16:826–836);
Lee & Han (2024, *Stata Journal* 24:72–92); **Terza, Basu & Rathouz (2008, *J. Health Economics* 27:531–543,
"Two-stage residual inclusion estimation")**; Wooldridge (2010), (2014, *J. Econometrics* 182:226–234).

---

# 9. `eteffects postestimation`
*(pp. 187–191)*

## 9.1 Commands

Of special interest: **`estat endogenous`** — a **Wald test of whether the estimated correlations between the
treatment-assignment and potential-outcome models differ from zero**. **Null: the correlations are jointly
zero. Rejection suggests endogeneity.** `collect` is allowed with it.

Standard: `estat summarize`, `estat vce`, `estimates`, `etable`, **`hausman`**, `lincom`, `nlcom`, `predict`,
`predictnl`, `test`, `testnl`.

## 9.2 `predict`

```stata
predict [type] {stub* | newvar | newvars} [if] [in] [, statistic tlevel]
predict [type] stub* [if] [in], scores
```

| statistic | Meaning |
|---|---|
| `te` | **treatment effect (default)** — specify **one** new variable |
| `cmean` | conditional mean at treatment level |
| `ps` | propensity score |
| `xb` | linear prediction |
| `psxb` | linear prediction **for the propensity score** |
| `xbtotal` | linear prediction **using residuals from the treatment model** as regressors |

⚠️ **`cmean`, `ps`, and `xb` take one OR two new variables.** With one variable you get the **control** group;
with two you get control **and** treatment; **`tlevel` gives the treatment group only.**

`scores` — for `eteffects` these are the **residuals in the GMM moment conditions**. **Parameter-level scores**
are computed for the ATE, ATET, and POMs; **equation-level scores** for the auxiliary equations.

## 9.3 Example — testing for endogeneity

Continuing example 3 of `eteffects` (urban residence and wages): "If there is no endogeneity, we would prefer
to use one of the `teffects` estimators because they will give us the more efficient standard errors."

```stata
. use https://www.stata-press.com/data/r19/nlsy80
. eteffects (wage exper iq i.college, exponential nocons) (urban i.college fcollege)
. estat endogenous
Test of endogeneity
H0: Treatment and outcome unobservables are uncorrelated
    chi2(2) = 275.36        Prob > chi2 = 0.0000
```
Null rejected — unobservable factors that determine wages mediate the decision to live in an urban area.

**Technical note.** The estimated correlations are auxiliary parameters displayed under **`TEOM0`** and
**`TEOM1`** with `aequations` — **treatment residuals (TE) for outcome model 0 (OM0) and outcome model 1
(OM1)**. Full `aequations` output for the example:

| Equation / term | Coefficient | Robust SE | z | P>\|z\| |
|---|---|---|---|---|
| **ATE** urban (1 vs 0) | 481.0465 | 31.74882 | 15.15 | 0.000 |
| **POmean** urban = 0 | 233.8083 | 13.51028 | 17.31 | 0.000 |
| **TME1** college 1 | .195811 | .1012119 | 1.93 | 0.053 |
| TME1 fcollege | .1069748 | .0992075 | 1.08 | 0.281 |
| TME1 _cons | .498012 | .056408 | 8.83 | 0.000 |
| **OME0** exper | .0193244 | .0085633 | 2.26 | 0.024 |
| OME0 iq | .0099473 | .0036949 | 2.69 | 0.007 |
| OME0 college 1 | −.3718598 | .2678636 | −1.39 | 0.165 |
| **OME1** exper | .0238566 | .017597 | 1.36 | 0.175 |
| OME1 iq | .0148581 | .0113311 | 1.31 | 0.190 |
| OME1 college 1 | 1.236947 | .6401383 | 1.93 | 0.053 |
| **TEOM0** _cons | **−7.771932** | .6406251 | −12.13 | 0.000 |
| **TEOM1** _cons | **16.7739** | 4.777519 | 3.51 | 0.000 |

**Equivalence:** the endogeneity test is exactly a joint test on the treatment-residual coefficients:
```stata
. test [TEOM0]_cons [TEOM1]_cons
chi2(2) = 275.36     Prob > chi2 = 0.0000       ← identical to estat endogenous
```

---

# 10. `etpoisson` — Poisson regression with endogenous treatment effects
*(pp. 192–205)*

## 10.1 Description and model

Estimates a **Poisson regression model in which one of the regressors is an endogenous binary treatment**.
Both **ATE and ATET** can be estimated (via `margins`). Dependent variable must be a **Poisson-distributed
count** — though the manual notes `y_j` "may be a count **or continuous and nonnegative** in this specification."

Also known as an **endogenous binary-variable model** or **endogenous dummy-variable model**. It "uses a
nonlinear model for the outcome and a **constrained normal distribution to model the deviation from the
conditional independence assumption** imposed by `teffects`." In treatment-effects jargon, it is a
**nonlinear potential-outcome model that allows for a specific correlation structure between the unobservables
affecting treatment and those affecting the potential outcomes.** The linear-outcome analogue is `etregress`.

```
E(y_j | x_j, t_j, ε_j) = exp(x_j·β + δ·t_j + ε_j)
t_j = 1 if w_j·γ + u_j > 0, else 0
(ε_j, u_j) bivariate normal, mean 0, covariance  [ σ²  σρ ; σρ  1 ]
```
`x_j` and `w_j` are **exogenous**. **Terza (1998)** derives the ML estimator and categorizes this as an
**endogenous-switching model** — "models [that] involve a binary switch that is endogenous for the outcome."
The likelihood requires **numeric approximation of integrals via Gauss–Hermite quadrature**: "computationally
intensive, but the computational costs are reasonable on modern computers."

## 10.2 Syntax and options

```stata
etpoisson depvar [indepvars] [if] [in] [weight],
    treat(depvar_t = indepvars_t [, noconstant offset(varname_o)]) [options]
```
**`treat()` is required**; `depvar_t` **must be coded 0 or 1**.

| Option | Notes |
|---|---|
| `noconstant`, `exposure(varname_e)`, `offset(varname_o)`, `constraints()` | standard; `exposure()` includes `ln(varname_e)` with coefficient constrained to 1 |
| `vce(vcetype)` | `oim`, `robust`, `cluster clustvar`, `opg`, `bootstrap`, `jackknife` |
| `level(#)`, **`irr`**, `nocnsreport`, `display_options` | `irr` reports `e^β` (incidence-rate ratios); affects **display only**, may be given at estimation or replay |
| **`intpoints(#)`** | Gauss–Hermite quadrature points. **Default 24; maximum 128.** "Increasing this value improves the accuracy but also increases computation time. **Computation time is roughly proportional to its value.**" |
| `maximize_options` | `difficult`, `technique()`, `iterate()`, `[no]log`, `trace`, `gradient`, `showstep`, `hessian`, `showtolerance`, `tolerance()`, `ltolerance()`, `nrtolerance()`, `nonrtolerance`, `from()`. ⚠️ **`technique(bhhh)` resets the default vcetype to `vce(opg)`.** |
| `collinear`, `coeflegend` | not in the dialog box |

`bayesboot`, `bootstrap`, `by`, `collect`, `jackknife`, `rolling`, `statsby`, **`svy`** allowed.
Weights not allowed with `bootstrap`; `aweights` not allowed with `jackknife`; `vce()` and weights not allowed
with `svy`.

**Menu:** Statistics ▸ Causal inference/treatment effects ▸ Endogenous treatment ▸ **Maximum likelihood
estimator** ▸ Count outcomes.

## 10.3 Examples — household trips and car ownership (`trip1.dta`, simulated, N = 5,000)

Outcome `trips` = trips taken by household members in the 24 hours before interview. Covariates: `cbd`
(distance to central business district), `ptn` (distance to a public transit node), `worker` (full-time worker
in household), `weekend`, `realinc` (household income ÷ census-tract median), `owncar`.
**"We suspect that unobservables that affect the number of trips also affect the household's propensity to own
a car."**

⚠️ `vce(robust)` is specified **because `margins` later needs `vce(unconditional)`**.

```stata
. use https://www.stata-press.com/data/r19/trip1
. etpoisson trips cbd ptn worker weekend, treat(owncar = cbd ptn worker realinc) vce(robust)
```
*(Iterations 0–3 report "not concave" before converging.)*
**Poisson regression with endogenous treatment (24 quadrature points)**, N = 5,000,
Wald chi2(5) = 397.94, Prob > chi2 = 0.0000, Log pseudolikelihood = −12412.696.

| Equation / term | Coefficient | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| **trips** cbd | −.0100919 | .0020071 | −5.03 | 0.000 | −.0140258 – −.006158 |
| trips ptn | −.0204038 | .0020289 | −10.06 | 0.000 | −.0243805 – −.0164272 |
| trips worker | .692301 | .0548559 | 12.62 | 0.000 | .5847854 – .7998166 |
| trips weekend | .0930517 | .034538 | 2.69 | 0.007 | .0253585 – .160745 |
| **trips 1.owncar** | **.5264713** | .1124157 | 4.68 | 0.000 | .3061406 – .746802 |
| trips _cons | −.2340772 | .0810812 | −2.89 | 0.004 | −.3929934 – −.0751609 |
| **owncar** cbd | .007218 | .00239 | 3.02 | 0.003 | .0025337 – .0119023 |
| owncar ptn | .0084769 | .0024518 | 3.46 | 0.001 | .0036714 – .0132824 |
| owncar worker | .543643 | .0504267 | 10.78 | 0.000 | .4448085 – .6424774 |
| owncar realinc | .176479 | .0108746 | 16.23 | 0.000 | .1551652 – .1977928 |
| owncar _cons | −.4611246 | .0592161 | −7.79 | 0.000 | −.5771859 – −.3450633 |
| /athrho | .5741169 | .0957832 | 5.99 | 0.000 | .3863852 – .7618486 |
| /lnsigma | −.2182037 | .0256281 | −8.51 | 0.000 | −.2684338 – −.1679735 |
| **rho** | **.5183763** | .0700449 | | | .3682398 – .6421645 |
| **sigma** | .8039617 | .020604 | | | .764576 – .8453762 |

**Wald test of indep. eqns. (rho = 0): chi2(1) = 35.93, Prob > chi2 = 0.0000.**

**Interpretation notes from the manual:**
- The coefficient on `1.owncar` is **the logarithm of the ratio of the treatment POM to the control POM**.
  Because the treatment does not interact with any outcome covariate, each regressor's effect is the same in
  both regimes and cancels from the ratio ⇒ **the ratio equals `exp(coefficient on 1.owncar)`**.
- ρ̂ = **0.518** — "unobservables that increase the number of trips tend to occur with unobservables that
  increase the chance of car ownership."
- ⚠️ **The ancillary parameters are transformed:** `etpoisson` estimates **`atanh ρ = ½·ln{(1+ρ)/(1−ρ)}`** and
  **`ln σ`**, not `ρ` and `σ` directly — **"for numerical stability during optimization."**

```stata
. lincom [trips]_b[1.owncar], eform
⇒ exp(b) = 1.692948 (SE .1903139, z 4.68, 95% CI 1.358173 – 2.110241)
```
"The potential-outcome mean for the treatment regime is **1.69 times** the potential-outcome mean for the
control regime."

### Example 2 — ATE via `margins`
```stata
. margins r.owncar, vce(unconditional) contrast(nowald)
Expression: Potential-outcome mean, predict()
```
| | Contrast | Unconditional SE | 95% CI |
|---|---|---|---|
| owncar (1 vs 0) | **1.058914** | .1922909 | .6820309 – 1.435797 |

**"The average household will take 1.06 more trips when it owns a car."**
(`r.` requests the contrast of POMs; `contrast(nowald)` suppresses the Wald tests `margins` shows by default.)

### Example 3 — ATET via `margins`
```stata
. margins, predict(cte) vce(unconditional) subpop(owncar)
Expression: Conditional treatment effect, predict(cte)
N = 5,000, Subpop. no. obs = 3,504
```
| | Margin | Unconditional SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| _cons | **1.251971** | .2059201 | 6.08 | 0.000 | .8483747 – 1.655567 |

ATET = **1.25**, higher than the ATE of 1.06. ⚠️ **"In this model, the ATE and ATET will only coincide when
there is NO correlation between the treatment errors and outcome errors AND the exogenous covariates `x` have
the same distribution in the general population and treated subpopulation."**

## 10.4 Methods and formulas

Let `z_j = (w_j, x_j)` be all exogenous covariates. (Offsets `o_jβ`, `o_jγ` simply replace `x_jβ` by
`x_jβ + o_jβ` and `w_jγ` by `w_jγ + o_jγ`; offsets are then included in `z_j`.)

**Conditional density of the outcome:**
```
f(y_j | z_j, t_j, ε_j) = exp{−exp(x_jβ + δt_j + ε_j)}·{exp(x_jβ + δt_j + ε_j)}^{y_j} / y_j !
```
**Conditional on `ε_j`, `u_j` is normal with mean `ε_j·ρ/σ` and variance `(1 − ρ²)`**, hence
```
Pr(t_j | z_j, ε_j) = t_j·Φ{ (w_jγ + (ρ/σ)ε_j) / √(1−ρ²) } + (1 − t_j)·[1 − Φ{ (w_jγ + (ρ/σ)ε_j) / √(1−ρ²) }]
```
Joint density `f(y_j, t_j, ε_j | z_j) = f(y_j | z_j, t_j, ε_j)·P(t_j | z_j, ε_j)·f(ε_j)`; integrate out `ε_j`
(normal, mean 0, variance σ²):
```
f(y_j, t_j | z_j) = ∫ f(y_j|·)·P(t_j|·)·(1/(σ√(2π)))·exp{−(ε_j/(σ√2))²} dε_j
```
**No closed form.** Change variable to `η_j = ε_j/(σ√2)`:
```
f(y_j, t_j | z_j) = (1/√π)·∫ f(y_j | z_j, t_j, √2·σ·η_j)·P(t_j | z_j, √2·σ·η_j)·exp(−η_j²) dη_j
```
approximated by **Gauss–Hermite quadrature**. Log likelihood `ln L = Σ_j w_j·ln{f(y_j, t_j | z_j)}`
(`w_j` = optional weights). **Directly estimated: `ln σ` and `atanh ρ`.**

### Nesting in a potential-outcome model
```
E(y_0j | x_j, ε_j) = exp(x_j·β₀ + ε_0j)
E(y_1j | x_j, ε_j) = exp(x_j·β₁ + ε_1j)
t_j = 1 if w_jγ + u_j > 0
y_j = t_j·y_1j + (1 − t_j)·y_0j
```
Control intercept `β_00`; **treatment intercept `β_11 = β_00 + δ`**. Interactions of `t_j` with `x_j` would
allow other coefficients to differ across regimes — "the two formulations are equivalent."

`(ε_0j, ε_1j, u_j)'` is trivariate normal, mean 0, covariance
```
[ σ²  θ   σρ ]
[ θ   σ²  σρ ]
[ σρ  σρ  1  ]
```
⚠️ **`θ` is the covariance between the two potential outcomes. "We cannot estimate `θ` because we have no
observations in which an individual is observed in both potential outcomes. Fortunately, `θ` is not required
for the calculations that we present."**

### ATE
```
E(y_tj | z_j) = exp(x_j·β_t + σ²/2)
E(y_1j − y_0j | z_j) = {exp(x_jβ₁) − exp(x_jβ₀)}·exp(σ²/2)
ATE = E[{exp(x_jβ₁) − exp(x_jβ₀)}·exp(σ²/2)]
```
"When the coefficients are the same across the regimes, the ratio of potential-outcome means will be equal to
`exp(δ)`; this is true of the conditional and marginal potential-outcome means." Estimated as a
**predictive margin**.

### ATET
```
E(y_tj | z_j, t_j) = exp(x_jβ_t + σ²/2)·{ Φ(ρσ + w_jγ)/Φ(w_jγ) }^{t_j}·{ (1 − Φ(ρσ + w_jγ))/(1 − Φ(w_jγ)) }^{1−t_j}

E(y_j | z_j, t_j) = t_j·exp(x_jβ₁ + σ²/2)·Φ(ρσ + w_jγ)/Φ(w_jγ)
                  + (1 − t_j)·exp(x_jβ₀ + σ²/2)·(1 − Φ(ρσ + w_jγ))/(1 − Φ(w_jγ))

ATET = E[ {exp(x_jβ₁) − exp(x_jβ₀)}·exp(σ²/2)·Φ(ρσ + w_jγ)/Φ(w_jγ)  |  t_j = 1 ]
```
Estimated as a predictive margin **on the treated subpopulation**.
⚠️ **"When `ρ = 0`, the correction factor involving Φ will disappear from the ATET. Then the ATE and ATET will
be equivalent if the distribution of `x_j` under the treated population is identical to the distribution over
the entire population."**

Conditional probability:
```
Pr(y_j = n | z_j, t_j) = f(y_j = n, t_j | z_j) / { Φ(w_jγ)^{t_j}·Φ(−w_jγ)^{1−t_j} }
```

## 10.5 Stored results (selected)

Scalars: `e(N)`, `e(k)`, `e(k_eq)`, `e(k_eq_model)`, `e(k_aux)`, `e(k_dv)`, `e(df_m)`, `e(ll)`, `e(N_clust)`,
`e(chi2)`, **`e(chi2_c)`** (χ² for the ρ = 0 comparison test), **`e(n_quad)`**, `e(p)`, `e(p_c)`, `e(rank)`,
`e(ic)`, `e(rc)`, `e(converged)`.
Macros include `e(offset1)`, `e(offset2)`, `e(chi2type)`, `e(chi2_ct)`, `e(ml_method)`, `e(user)`,
`e(technique)`, `e(marginsok)`.
Matrices: `e(b)`, `e(Cns)`, `e(ilog)`, `e(gradient)`, `e(V)`, `e(V_modelbased)`.

## 10.6 References

Cerulli (2022); **Hasebe (2020, *Stata Journal* 20:627–646, endogenous switching regression with count-data
outcome)**; **Terza (1998, *J. Econometrics* 84:129–154, "Estimating count data models with endogenous
switching")**.

**Also see:** `[R] heckpoisson`, `[R] ivpoisson`, `[R] ivprobit`, `[R] ivregress`, `[R] ivtobit`,
`[R] poisson`, `[SVY] svy estimation`.

---

# 11. `etpoisson postestimation`
*(pp. 206–209)*

Standard commands: `contrast`, `estat ic` (AIC, CAIC, AICc, BIC), `estat summarize`, `estat vce`,
`estat (svy)`, `estimates`, `etable`, `hausman`\*, `lincom`, `lrtest`\*, `margins`, `marginsplot`, `nlcom`,
`predict`, `predictnl`, `pwcompare`, **`suest`**, `test`, `testnl`.
\* **`hausman` and `lrtest` are not appropriate with `svy` estimation results.**

## 11.1 `predict`

```stata
predict [type] newvar [if] [in] [, statistic nooffset]
predict [type] stub* [if] [in], scores
```

| statistic | Meaning |
|---|---|
| **`pomean`** | **potential-outcome mean (the predicted count) — the default** |
| `omean` | observed-outcome mean (the predicted count) |
| `cte` | **conditional treatment effect** — the difference of POMs, conditioned on treatment level |
| `pr(n)` | `Pr(y_j = n)`, `n` a nonnegative integer, number or variable |
| `pr(a,b)` | `Pr(a ≤ y_j ≤ b)` |
| `xb` | linear prediction: `x_jβ`; `x_jβ + offset_j^β` with `offset()`; `x_jβ + ln(exposure_j)` with `exposure()` |
| `xbtreat` | linear prediction for the treatment equation: `w_jγ` (+ `offset_j^α` if `offset()` given inside `treat()`) |

⚠️ **`pr(a,b)` conventions:** `b` missing (`b ≥ .`) means **+∞**; `pr(20,.)` gives `Pr(y_j ≥ 20)`;
`pr(20,b)` gives `Pr(y_j ≥ 20)` where `b ≥ .` and `Pr(20 ≤ y_j ≤ b)` elsewhere; **`pr(.,b)` produces a syntax
error**; a missing value in `a` yields a missing result for that observation.

`nooffset` — ignore the offset/exposure variable; **it removes the offset from calculations involving BOTH the
`treat()` equation and the dependent count variable.**

`scores` — four equation-level score variables, in order:
`∂lnL/∂(x_jβ)`, `∂lnL/∂(w_jγ)`, `∂lnL/∂atanh ρ`, `∂lnL/∂lnσ`.

## 11.2 `margins`

```stata
margins [marginlist] [, options]
margins [marginlist], predict(statistic ...) [predict(statistic ...) ...] [options]
```
Same statistic list as `predict`. **"Statistics not allowed with `margins` are functions of stochastic
quantities other than `e(b)`."** ATE → example 2 of `[CAUSAL] etpoisson`; ATET → example 3.

---

# 12. `etregress` — Linear regression with endogenous treatment effects
*(pp. 210–237)*

## 12.1 Description

Estimates an **ATE** and the other parameters of a **linear regression model augmented with an endogenous
binary-treatment variable**. Three estimators: **full maximum likelihood**, a **two-step consistent
estimator**, and a **control-function (CF) estimator**. The **ATET** can also be obtained when the outcome is
not conditionally independent of the treatment.

Also known as the **endogenous binary-variable / endogenous dummy-variable model**. It "uses a **linear** model
for the outcome and a **normal distribution to model the deviation from the conditional independence
assumption**." The nonlinear counterpart is `etpoisson`.

**Intellectual history given by the manual:** Heckman (1976, 1978) brought the model into the modern
literature. **Maddala (1983)** derives the ML and CF estimators, reviews empirical applications, and describes
it as an **endogenous-switching model**. **Barnow, Cain, and Goldberger (1981)** give another derivation,
concentrating on **"deriving the conditions for which the self-selection bias of the simple OLS estimator of
the treatment effect, δ, is nonzero and of a specific sign."** Cameron and Trivedi (2005, §16.7, §25.3.4) and
Wooldridge (2010, §21.4.1) link it to recent work.

**`etregress` performs CF estimation in ONE step using GMM with stacked moments** (Newey 1984;
Wooldridge 2010, §14.2). Two-step CF estimation is also supported.

## 12.2 The two model forms

**Constrained model** (no interactions between `t_j` and `x_j`):
```
y_j = x_j·β + δ·t_j + ε_j
t_j = 1 if w_j·γ + u_j > 0, else 0
(ε_j, u_j) bivariate normal, mean 0, covariance [ σ²  ρσ ; ρσ  1 ]
```
Called **"constrained" because the variance and correlation parameters are identical across the treatment and
control groups."** `x_j` and `w_j` are exogenous. Interactions between `x_j` and `t_j` **are allowed** in the
outcome equation.

**General potential-outcome model** (`poutcomes` — separate variance and correlation per group):
```
y_0j = x_j·β₀ + ε_0j
y_1j = x_j·β₁ + ε_1j
t_j  = 1 if w_j·γ + u_j > 0
y_j  = t_j·y_1j + (1 − t_j)·y_0j
```
`(ε_0j, ε_1j, u_j)'` trivariate normal, mean 0, covariance
```
[ σ₀²    σ₀₁    σ₀ρ₀ ]
[ σ₀₁    σ₁²    σ₁ρ₁ ]
[ σ₀ρ₀   σ₁ρ₁   1    ]
```
⚠️ **`σ₀₁` cannot be identified** because `y_1j` and `y_0j` are never observed together. **"However,
identification of `σ₀₁` is not necessary to estimate the other parameters because all covariates and the
outcome are observed in observations from each group. We normalize the treatment error variance to be 1
because we observe only whether an outcome occurs under treatment."**

⚠️ **"Rather than showing two separate regression equations, `etregress` reports ONE outcome equation with
interaction terms between the treatment and outcome covariates."**

⚠️ **Which estimator supports which model:** ML and the **one-step CF** (`cfunction`) fit **both** the
constrained and the generalized model. **The two-step CF estimator provides consistent estimates for the
CONSTRAINED model only.**

## 12.3 Syntax

```stata
* Basic
etregress depvar [indepvars], treat(depvar_t = indepvars_t) [twostep | cfunction]

* ML (default)
etregress depvar [indepvars] [if] [in] [weight], treat(depvar_t = indepvars_t [, noconstant]) [etregress_ml_options]

* Two-step consistent
etregress depvar [indepvars] [if] [in], treat(depvar_t = indepvars_t [, noconstant]) twostep [etregress_ts_options]

* Control function
etregress depvar [indepvars] [if] [in] [weight], treat(depvar_t = indepvars_t [, noconstant]) cfunction [etregress_cf_options]
```

| Option | ML | two-step | CF |
|---|---|---|---|
| `treat()` **required** | ✓ | ✓ | ✓ |
| `noconstant` | ✓ | ✓ | ✓ |
| **`poutcomes`** — separate treatment/control variance and correlation | ✓ | ✗ | ✓ |
| `constraints()` | ✓ | ✗ | ✗ |
| `vce()` | `oim`, `robust`, `cluster`, `opg`, `bootstrap`, `jackknife` | **`conventional` (default)**, `bootstrap`, `jackknife` | **`robust`**, `bootstrap`, `jackknife` |
| `level(#)`, `first`, **`hazard(newvar)`**, `display_options` | ✓ | ✓ | ✓ |
| `lrmodel`, `nocnsreport` | ✓ | ✗ | ✗ |
| `maximize_options` | full set (incl. `difficult`, `technique()`) | ✗ | `iterate()`, `[no]log`, `from()` |
| `collinear`, `coeflegend` | ✓ | `coeflegend` | `coeflegend` |

- `first` — display the **first-step probit estimates of the treatment equation** before estimation.
- `hazard(newvar)` — create a variable containing the **hazard from the treatment equation**, computed from the
  estimated treatment-equation parameters.
- ⚠️ **`technique(bhhh)` resets the default vcetype to `vce(opg)`.**

Prefixes: `bayesboot`, `bootstrap`, `by`, `collect`, **`fp`**, `jackknife`, `rolling`, `statsby`, `svy`.
Weights not allowed with `bootstrap`; `aweights` not allowed with `jackknife`;
**`twostep`, `cfunction`, `vce()`, `first`, `hazard()`, `lrmodel`, and weights are not allowed with `svy`.**
`pweights`, `aweights`, `fweights`, `iweights` allowed for ML and CF; ⚠️ **no weights at all with `twostep`.**

**Menu:** Statistics ▸ Causal inference/treatment effects ▸ Endogenous treatment ▸ Maximum likelihood
estimator ▸ Continuous outcomes.

## 12.4 Examples

### Example 1 — Basic constrained model: union membership and wages (`union3.dta`)

**"a nonrepresentative extract of the National Longitudinal Survey on young women who were ages 14–26 in
1968."** Variables: `wage`, `grade` (years of schooling), `smsa` (living in a standard metropolitan
statistical area), `black`, `tenure`, `south`.

```stata
. use https://www.stata-press.com/data/r19/union3
. etregress wage age grade smsa black tenure, treat(union = south black tenure)
```
N = 1,210; Estimator: Maximum likelihood; Wald chi2(6) = 681.89; Log likelihood = −3051.575.

| Equation / term | Coefficient | Std. err. | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| **wage** age | .1487409 | .0193291 | 7.70 | 0.000 | .1108566 – .1866252 |
| wage grade | .4205658 | .0293577 | 14.33 | 0.000 | .3630258 – .4781058 |
| wage smsa | .9117044 | .1249041 | 7.30 | 0.000 | .6668969 – 1.156512 |
| wage black | −.7882471 | .1367078 | −5.77 | 0.000 | −1.05619 – −.5203048 |
| wage tenure | .1524015 | .0369596 | 4.12 | 0.000 | .0799621 – .2248409 |
| **wage 1.union** | **2.945815** | .2749621 | 10.71 | 0.000 | 2.4069 – 3.484731 |
| wage _cons | −4.351572 | .5283952 | −8.24 | 0.000 | −5.387208 – −3.315936 |
| **union** south | −.5807419 | .0851111 | −6.82 | 0.000 | −.7475566 – −.4139271 |
| union black | .4557499 | .0958042 | 4.76 | 0.000 | .2679771 – .6435226 |
| union tenure | .0871536 | .0232483 | 3.75 | 0.000 | .0415878 – .1327195 |
| union _cons | −.8855758 | .0724506 | −12.22 | 0.000 | −1.027576 – −.7435753 |
| /athrho | −.6544347 | .0910314 | −7.19 | 0.000 | −.832853 – −.4760164 |
| /lnsigma | .7026769 | .0293372 | 23.95 | 0.000 | .645177 – .7601767 |
| **rho** | **−.5746478** | .060971 | | | −.682005 – −.4430476 |
| **sigma** | 2.019151 | .0592362 | | | 1.906325 – 2.138654 |
| **lambda** | −1.1603 | .1495097 | | | −1.453334 – −.8672668 |

**LR test of indep. eqns. (rho = 0): chi2(1) = 19.84, Prob > chi2 = 0.0000.**

ρ̂ = **−0.575** — **"unobservables that raise observed wages tend to occur with unobservables that lower union
membership."** Estimated **ATE = 2.95**.

⚠️ **"The ATET is the SAME as the ATE in this case because the treatment indicator variable has not been
interacted with any of the outcome covariates, AND the correlation and variance parameters are identical
across the control and treatment groups."**

**Technical note.** For numerical stability `etregress` estimates **`atanh ρ = ½·ln{(1+ρ)/(1−ρ)}`** and
**`ln σ`**, and additionally reports **`λ = ρσ`** with its standard error and confidence interval.

### Example 2 — `poutcomes` + `cfunction`: health insurance and drug spending (`drugexp.dta`)

Simulated random sample of individuals aged 25–64. Outcome `lndrug` = ln(out-of-pocket prescription drug
spending); covariates `chron` (chronic condition), `age`, `lninc`; treatment `ins`; treatment covariates
`age`, `married`, `lninc`, `work`. **Outcome error variance and correlation allowed to differ between insured
and uninsured.**

```stata
. etregress lndrug chron age lninc, treat(ins=age married lninc work) poutcomes cfunction
```
N = 6,000; Estimator: **Control function**.

| Equation / term | Coefficient | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| **lndrug** chron | .4671725 | .0319731 | 14.61 | 0.000 | .4045064 – .5298387 |
| lndrug age | .1021359 | .00292 | 34.98 | 0.000 | .0964128 – .1078589 |
| lndrug lninc | .0550672 | .0225036 | 2.45 | 0.014 | .0109609 – .0991735 |
| **lndrug 1.ins** | **−.8598836** | .3483648 | −2.47 | 0.014 | −1.542666 – −.1771011 |
| lndrug _cons | 1.665539 | .2527527 | 6.59 | 0.000 | 1.170153 – 2.160925 |
| **ins** age | .021142 | .0022961 | 9.21 | 0.000 | .0166416 – .0256424 |
| ins married | .084631 | .0359713 | 2.35 | 0.019 | .0141286 – .1551334 |
| ins lninc | .1023032 | .0225009 | 4.55 | 0.000 | .0582022 – .1464041 |
| ins work | .288418 | .0372281 | 7.75 | 0.000 | .2154522 – .3613837 |
| ins _cons | −.622993 | .108795 | −5.73 | 0.000 | −.8362273 – −.4097587 |
| /athrho0 | .4035094 | .1724539 | 2.34 | 0.019 | .0655059 – .7415129 |
| /lnsigma0 | .3159269 | .0500476 | 6.31 | 0.000 | .2178353 – .4140184 |
| /athrho1 | .7929459 | .2986601 | 2.66 | 0.008 | .2075829 – 1.378309 |
| /lnsigma1 | .1865347 | .0613124 | 3.04 | 0.002 | .0663646 – .3067048 |
| **rho0** | .3829477 | .1471637 | | | .0654124 – .6300583 |
| **sigma0** | 1.37153 | .0686418 | | | 1.243382 – 1.512885 |
| lambda0 | .5252243 | .226367 | | | .0815532 – .9688954 |
| **rho1** | .6600746 | .1685343 | | | .2046518 – .880572 |
| **sigma1** | 1.205066 | .0738855 | | | 1.068616 – 1.35894 |
| lambda1 | .7954338 | .2513036 | | | .3028878 – 1.28798 |

**Wald test of indep. (rho0 = rho1 = 0): chi2(2) = 8.88, Prob > chi2 = 0.0118.**

Both `ρ₀` and `ρ₁` are **positive** — unobservables that increase drug spending occur with unobservables that
increase insurance coverage, in both groups. **`ρ₁ > ρ₀`** ⇒ "a stronger relationship between the unobservables
and treatment outcomes in the treated group." **ATE = −0.86.** `σ₀ > σ₁` slightly ⇒ "greater variability in the
unobservables among the untreated group." ⚠️ **Here ATE ≠ ATET** (unlike example 1).

### Examples 3–6 — Treatment × covariate interactions, ATE and ATET via `margins`

**Example 3 (constrained, ATE).** Let `black` and `tenure` coefficients differ by union membership.
`vce(robust)` is required because `margins` later needs `vce(unconditional)`.
```stata
. etregress wage age grade smsa i.union#c.(black tenure), treat(union = south black tenure) vce(robust)
```
Wald chi2(8) = 493.40; Log pseudolikelihood = −3049.2838; ρ = −.5871562; σ = 2.025042; λ = −1.189016.
Wald test of indep. eqns. (rho = 0): chi2(1) = 9.24, p = 0.0024.
Key interaction coefficients: `union#c.black` 0 = **−.6685582**, 1 = **−1.1831**;
`union#c.tenure` 0 = **.168746** (p 0.001), 1 = **.0836367** (p 0.355 — "the coefficient on `tenure` for
members is 0"); `1.union` = 3.342859.

⚠️ **"Because we interacted the treatment variable with two of the covariates, the estimated coefficient on the
treatment level is NOT an estimate of the ATE."**
```stata
. margins r.union, vce(unconditional) contrast(nowald)
⇒ union (1 vs 0) Contrast = 3.042688, Unconditional SE .5305151, 95% CI 2.002898 – 4.082478
```
"essentially the same as the one produced by the constrained model in example 1." **`vce(unconditional)`
gives standard errors for the POPULATION ATE instead of the sample ATE.**

**Example 4 (`poutcomes` + interaction, ATE).** `i.ins#i.chron`. ⚠️ **"Because we are using a CF estimator,
the VCE is already robust so we do not specify `vce(robust)`."**
Key: `ins#chron` 0 1 = .3798705, **1 1 = .4957773**; `1.ins` = −.89703; `rho0` = .3838786, `rho1` = .6612655.
Wald test of indep.: chi2(2) = 8.90, p = 0.0117.
```stata
. margins r.ins, vce(unconditional) contrast(nowald)
⇒ ins (1 vs 0) Contrast = −.8632045, SE .3484924, 95% CI −1.546237 – −.1801718
```

**Example 5 (constrained, ATET).** Restrict `margins` to union members:
```stata
. margins r.union, vce(unconditional) contrast(nowald) subpop(union)
Subpop. no. obs = 253
⇒ union (1 vs 0) Contrast = 2.968977, SE .5358456, 95% CI 1.918739 – 4.019215
```
"The estimated ATET and ATE are close, indicating that the average predicted outcome for the treatment group
is similar to the average predicted outcome for the whole population."

**Example 6 (`poutcomes`, ATET).** ⚠️ **"Even if there is NO interaction between treatment assignment and a
covariate in the outcome equation, the estimated ATE and ATET WILL DIFFER if the variances of the outcome
errors and their correlations with the treatment-assignment errors differ across the control and treatment
groups."** Use `predict, cte` through `margins`:
```stata
. margins, predict(cte) subpop(ins) vce(unconditional)
Subpop. no. obs = 4,556
⇒ _cons = −.7558373, SE .3827579, z −1.97, P>|z| 0.048, 95% CI −1.506029 – −.0056457
```
"In absolute value, the treatment effect on the treated of −0.76 is **smaller** than the population average
effect of −0.86 that we found in example 4."

## 12.5 Methods and formulas

Reference derivations: **Maddala (1983, 117–122 and 223–228)** for both ML and CF; Greene (2012, 890–894).

### Constrained model — ML
```
y_j = x_jβ + δt_j + ε_j                                    (1)
t_j* = w_jγ + u_j ;   t_j = 1 if t_j* > 0
```
Log likelihood for observation `j` (using Greene 2000, 180's reduction of a bivariate normal to a univariate
normal and ρ):
```
t_j = 1:  ln Φ{ (w_jγ + (y_j − x_jβ − δ)ρ/σ) / √(1 − ρ²) } − ½·((y_j − x_jβ − δ)/σ)² − ln(√(2π)·σ)
t_j = 0:  ln Φ{ (−w_jγ − (y_j − x_jβ)ρ/σ)   / √(1 − ρ²) } − ½·((y_j − x_jβ)/σ)²     − ln(√(2π)·σ)
```
`ln σ` and `atanh ρ` are directly estimated. **The standard error of `λ = ρσ` is approximated by the delta
method:** `Var(λ) ≈ D·Var{(atanh ρ, ln σ)}·D'` with `D` the Jacobian of `λ` with respect to `atanh ρ` and
`ln σ`.

### Constrained model — two-step CF estimator (Maddala 1983, 120–122)

Stage 1: probit `Pr(t_j = 1 | w_j) = Φ(w_jγ)`. Compute the **hazard**:
```
h_j = φ(w_jγ̂)/Φ(w_jγ̂)              if t_j = 1
h_j = −φ(w_jγ̂)/{1 − Φ(w_jγ̂)}       if t_j = 0
d_j = h_j·(h_j + w_jγ̂)
```
Then
```
E(y_j | t_j, x_j, w_j)   = x_jβ + δt_j + ρσ·h_j
Var(y_j | t_j, x_j, w_j) = σ²·(1 − ρ²·d_j)
```
Stage 2: **augment the regression with the hazard** — regressors become `[x  t  h]`, giving an extra
coefficient `β_h`. Then
```
σ̂² = (e'e + β_h²·Σ_j d_j) / N        and        ρ̂ = β_h / σ̂
```
**Conventional VCE** with `A = [x t h]` and `D` diagonal with `(1 − ρ̂²·d_j)`:
```
V_twostep = σ̂²·(A'A)⁻¹·(A'DA + Q)·(A'A)⁻¹ ,   Q = ρ̂²·(A'DA)·V_p·(A'DA)
```
`V_p` = the VCE from the probit treatment equation.

### Constrained model — one-step CF (GMM with stacked moments)

Parameter vector `θ = (β', δ, γ', atanh ρ, ln σ)'`. Error functions:
```
u_t(t_j, w_j, θ) = φ(w_jγ)/Φ(w_jγ)          if t_j = 1
                 = −φ(w_jγ)/{1 − Φ(w_jγ)}   if t_j = 0
u_m = y_j − x_jβ − δt_j − ρσ·u_{t,j}
u_v = u_{m,j}² − σ²·[1 − ρ²·{u_{t,j}(u_{t,j} + w_jγ)}]
```
Compute `h_j` **prior to estimation** from a probit of `t_j` on `w_j`; set `z̃_j = (x_j, t_j, h_j)` and
```
Z_j = [ z̃_j  0    0 ;  0  w_j  0 ;  0  0  1 ]
s_j = Z_j'·(u_{m,j}, u_{t,j}, u_{v,j})'
```
The CF estimator `θ̂` solves `0 = (1/N)·Σ s_j`.

**VCE — Huber/White/robust sandwich** (Wooldridge 2010, ch. 14; Cameron and Trivedi 2005, ch. 6;
Newey and McFadden 1994):
```
V̂ = (1/N)·G·S·G'
G = {(1/N)·Σ_i ∂s_j/∂θ̂}⁻¹
S = (1/N)·Σ_i s_j·s_j'
```
⚠️ **"The matrix `G` is NOT symmetric because our estimator comes from stacking the moment conditions instead
of optimizing one objective function. The implication is that the ROBUST FORMULA SHOULD ALWAYS BE USED because,
even under correct specification, the nonsymmetric `G` and the symmetric `S` converge to different matrices."**

### General potential-outcome model

Likelihood (Maddala 1983, 224), with `w_j` an optional weight:
```
t_j = 1:  ln Φ{ (w_jγ + (y_j − x_jβ₁)ρ₁/σ₁) / √(1 − ρ₁²) } − ½·((y_j − x_jβ₁)/σ₁)² − ln(√(2π)·σ₁)
t_j = 0:  ln Φ{ (−w_jγ − (y_j − x_jβ₀)ρ₀/σ₀) / √(1 − ρ₀²) } − ½·((y_j − x_jβ₀)/σ₀)² − ln(√(2π)·σ₀)
ln L = Σ_j w_j·ln f_j
```
Directly estimated: `ln σ₀`, `ln σ₁`, `atanh ρ₀`, `atanh ρ₁`.
`θ = (β₀', β₁', γ', atanh ρ₀, ln σ₀, atanh ρ₁, ln σ₁)'`.

CF error functions:
```
u_m   = y_j − t_j·(x_jβ₁ + ρ₁σ₁·u_{t,j}) − (1 − t_j)·(x_jβ₀ + ρ₀σ₀·u_{t,j})
u_{v,0} = (1 − t_j)·( u_{m,j}² − σ₀²·[1 − ρ₀²·{u_{t,j}(u_{t,j} + w_jγ)}] )
u_{v,1} = t_j·( u_{m,j}² − σ₁²·[1 − ρ₁²·{u_{t,j}(u_{t,j} + w_jγ)}] )
```
derived from the identities
```
E(y_j | t_j, x_j, w_j)      = t_j·(x_jβ₁ + ρ₁σ₁·u_{t,j}) + (1 − t_j)·(x_jβ₀ + ρ₀σ₀·u_{t,j})
Var(y_j | t_j = 0, x_j, w_j) = σ₀²·[1 − ρ₀²·{u_{t,j}(u_{t,j} + w_jγ)}]
Var(y_j | t_j = 1, x_j, w_j) = σ₁²·[1 − ρ₁²·{u_{t,j}(u_{t,j} + w_jγ)}]
```
with `z̃_j = {x_j, t_j·h_j, (1 − t_j)·h_j}` and a 4×4 block `Z_j`; same sandwich VCE and the same
non-symmetric-`G` caution.

### ATE
```
E(y_1j − y_0j) = E{x_j(β₁ − β₀)}
```
⚠️ **"This expectation can be estimated as a predictive margin WHEN `x_j(β₁ − β₀)` VARIES IN `x_j`. Otherwise,
the ATE is estimated as the coefficient of `t_j` in the model."**

### ATET
```
E(y_tj | x_j, w_j, t_j = 1) = x_jβ_t + ρ_t·σ_t·φ(w_jγ)/Φ(w_jγ)
ATET = E{ x_j(β₁ − β₀) + (ρ₁σ₁ − ρ₀σ₀)·φ(w_jγ)/Φ(w_jγ) | t_j = 1 }
```
⚠️ **"This expectation can be estimated as a predictive margin on the treated population when `x_j(β₁ − β₀)`
varies in `x_j` OR WHEN THE VARIANCE AND CORRELATION PARAMETERS DIFFER BY TREATMENT GROUP. Otherwise, the ATET
is estimated as the coefficient of `t_j` in the model."**

## 12.6 References

Barnow, Cain & Goldberger (1981); Brave & Walstrum (2014, *Stata Journal* 14:191–217, marginal treatment
effects); Brown & Mergoupis (2011, *Stata Journal* 11:545–555); Cameron & Trivedi (2005) *Microeconometrics*;
Cerulli (2015, `ctreatreg`; 2022); Greene (2000, 2012) *Econometric Analysis*; **Heckman (1976; 1978,
*Econometrica* 46:931–959, "Dummy endogenous variables in a simultaneous equation system")**;
**Maddala (1983) *Limited-Dependent and Qualitative Variables in Econometrics***; Nannicini (2007, *Stata
Journal* 7:334–350, simulation-based sensitivity analysis for matching); **Newey (1984, *Economics Letters*
14:201–206, "A method of moments interpretation of sequential estimators")**; Newey & McFadden (1994,
*Handbook of Econometrics* vol. 4); Nichols (2007, *Stata Journal* 7:507–541, "Causal inference with
observational data"); Vella & Verbeek (1998, *JAE* 13:163–183, "Whose wages do unions raise?");
Wooldridge (2010).

**Also see:** `[ERM] eregress`, `[R] heckman`, `[R] probit`, `[R] regress`, `[SVY] svy estimation`.

---

# 13. `etregress postestimation`
*(pp. 238–242)*

Standard commands: `contrast`, `estat ic`\*, `estat summarize`, `estat vce`, `estat (svy)`, `estimates`,
`etable`, `hausman`\*, `lincom`, `lrtest`\*, `margins`, `marginsplot`, `nlcom`, `predict`, `predictnl`,
`pwcompare`, `suest`\*, `test`, `testnl`.

⚠️ **`estat ic`, `lrtest`, and `suest` are NOT appropriate after `etregress, twostep` or
`etregress, cfunction`.** `hausman` and `lrtest` are not appropriate with `svy` results.

## 13.1 `predict`

```stata
* After ML, twostep, or cfunction
predict [type] newvar [if] [in] [, statistic]
* After ML or cfunction only
predict [type] stub* [if] [in], scores
```

| statistic | Meaning |
|---|---|
| **`xb`** | linear prediction `x_j·b` — **the default** |
| `cte` | conditional treatment effect — difference of POMs conditioned on treatment level |
| `stdp` | standard error of the prediction (of the predicted expected value / fitted value) |
| `stdf` | standard error of the **forecast** — the point prediction for one observation. ⚠️ **"By construction, the standard errors produced by `stdf` are always larger than those produced by `stdp`."** Not allowed with `svy` results. |
| `yctrt` | `E(y_j | treatment = 1)` |
| `ycntrt` | `E(y_j | treatment = 0)` |
| `ptrt` | `Pr(treatment = 1) = Pr(w_jγ + u_j > 0)` |
| `xbtrt` | linear prediction for the treatment equation |
| `stdptrt` | SE of the linear prediction for the treatment equation |

**`scores` (not available with `twostep`)** — equation-level score variables, in order:
1. `∂lnL/∂(x_jβ)`
2. `∂lnL/∂(w_jγ)`
3. **constrained model:** `∂lnL/∂atanh ρ`; **general PO model:** `∂lnL/∂atanh ρ₀`
4. **constrained model:** `∂lnL/∂lnσ`; **general PO model:** `∂lnL/∂lnσ₀`
5. general PO model only: `∂lnL/∂atanh ρ₁`
6. general PO model only: `∂lnL/∂lnσ₁`

## 13.2 `margins` — allowed statistics differ by estimator

| statistic | ML / CF results | Two-step results |
|---|---|---|
| `xb` | ✓ default | ✓ default |
| `cte` | ✓ | **not allowed** |
| `yctrt`, `ycntrt` | ✓ | **not allowed** |
| `ptrt`, `xbtrt` | ✓ | ✓ |
| `stdp`, `stdf`, `stdptrt` | not allowed | not allowed |

## 13.3 When is `margins` needed?

| Situation | ATE | ATET |
|---|---|---|
| Constrained model, **no** treatment×covariate interactions | **estimated directly** (example 1) | **estimated directly** (example 1) |
| General PO model (`poutcomes`), no interactions | **estimated directly** (example 2) | needs `margins, predict(cte) subpop()` (example 6) |
| Interactions present, constrained | `margins r.t, vce(unconditional)` (example 3) | `margins r.t, ... subpop()` (example 5) |
| Interactions present, general PO | `margins r.t, vce(unconditional)` (example 4) | `margins, predict(cte) subpop()` (example 6) |

---

# 14. `gencohort` — Create a cohort variable
*(pp. 243–244)*

Creates a **categorical variable indicating the first time period at which units within a group are treated**
— a **cohort variable**. ⚠️ **"Cohort variables created by `gencohort` are meant to be used as inputs for the
`hdidregress` and `xthdidregress` commands."**

```stata
gencohort newvar [if] [in], group(groupvar) time(timevar) treat(tvar)
```
- `group(groupvar)` **required** — the group level at which treatment occurs (states, counties, hospitals).
- `time(timevar)` **required** — the time variable used to define treatment-time cohorts.
- `treat(tvar)` **required** — a **binary** variable indicating observations subject to treatment.

**Quick start**
```stata
gencohort mycohort, group(country) time(year) treat(policy)
gencohort mycohort if y>0, group(country) time(year) treat(policy)
```
**Menu:** Data ▸ Create or change data ▸ Other variable-creation commands ▸ Create cohort variable.
Examples live in `[CAUSAL] hdidregress` and `[CAUSAL] xthdidregress`.

---

# 15. `hdidregress` — Heterogeneous difference in differences ⁺
*(pp. 245–266)*

## 15.1 Description

Estimates **ATETs that may vary over time and over treatment cohorts**. Four estimators:
**extended TWFE**, **RA**, **IPW**, and **AIPW**. **For repeated cross-sectional data**; the panel counterpart
is `xthdidregress`.

Setting: "data where the treated groups are subject to the treatment at different points in time and **they
remain exposed to the treatment**." Examples given: a raise in the minimum cigarette-purchase age adopted by
one region and then imitated by others; a minimum-rest-hours work policy first adopted by airlines then by
similar industries. **"Some similar industries may never adopt the policy, remaining untreated, or it might be
that all similar industries eventually adopt the policy."**

Each `ATET(g,t)` "has the same interpretation that the parameters of a two-time two-group DID parameter would
have. Because there are multiple DID parameters, we refer to them as **heterogeneous treatment effects** or as
**heterogeneous DID**." If you assume no variation across time or cohort, use `didregress`.

**Estimator provenance and choice rule:**

| Estimator | Models | Source | When it is best |
|---|---|---|---|
| `twfe` | outcome | **Wooldridge (2021)** | outcome model correct — **more efficient than RA** |
| `ra` | outcome | Callaway and Sant'Anna (2021) | outcome model correct |
| `ipw` | treatment | Callaway and Sant'Anna (2021) | treatment model correct |
| `aipw` | **both** | Callaway and Sant'Anna (2021) | **doubly robust** — consistent if *at least one* model is correct |

## 15.2 Syntax

```stata
hdidregress twfe (ovar [omvarlist]) (tvar)              [if] [in] [weight], group(groupvar) time(timevar) [options]
hdidregress ra   (ovar [omvarlist]) (tvar)              [if] [in] [weight], group(groupvar) time(timevar) [options]
hdidregress ipw  (ovar)             (tvar [tmvarlist])  [if] [in] [weight], group(groupvar) time(timevar) [options]
hdidregress aipw (ovar [omvarlist]) (tvar [tmvarlist])  [if] [in] [weight], group(groupvar) time(timevar) [options]
```
⚠️ Note the asymmetry: **`ipw` takes no outcome covariates; `ra`/`twfe` take no treatment covariates;
`aipw` takes both.**

`by`, `collect`, `statsby` allowed; `fweights`, `aweights`, `pweights` allowed.

**Menu:** Statistics ▸ Causal inference/treatment effects ▸ Continuous outcomes ▸ Heterogeneous DID ▸
Heterogeneous DID (TWFE / RA / IPW / AIPW).

## 15.3 Options

| Option | Notes |
|---|---|
| **`group(groupvar)`** required | group level at which treatment occurs; **also defines the clusters for the default cluster–robust SEs**. ⚠️ **"You may specify only ONE group variable."** |
| **`time(timevar)`** required | defines treatment-time cohorts |
| `controlgroup(cgtype)` | `never` (**default**) or `notyet` |
| `cohortvar(cvar [, replace])` | name for the generated cohort variable |
| `usercohort(varname)` | supply your own cohort indicator |
| `basetime(btspec)` † | `adaptive` (**default**) or `common` |
| `hettype(hetspec)` ‡ | `timecohort` (**default**), `time`, `cohort` |
| `over(overspec)` ⁺‡ | `cohort` (**default**) or `timecohort` |
| `noxinteract` ⁺‡ | omit covariate interactions |
| `vce(vcetype)` | `cluster clustvar` (**default = the `group()` variable**), `robust`, `bootstrap`, `jackknife` |
| `level(#)`, `[no]log`, `nodots`, `display_options`, `coeflegend` | reporting |

† `basetime()` **only with `ra`, `ipw`, or `aipw`.**
‡ `hettype()` and `noxinteract` **only with `twfe`**; `over()` **only with `twfe` AND `hettype(timecohort)`.**

**Control group definitions.** A **never-treated** group = units untreated **from the first to the last
period**. A **not-yet-treated** group = units untreated **up to a specific period**.

**Cohort variable.** A categorical variable indicating **the period when the unit is first treated**. Default
name **`_did_cohort`**; ⚠️ **"If `_did_cohort` already exists in the dataset, it is REPLACED if option
`cohortvar()` is not specified."** `usercohort()` overrides generation — **"useful, for instance, when there
are gaps in the estimation sample, but you know a group was treated at the time when the gap is present."**

**Base time (`basetime()`) — important detail:**
- `adaptive` (default): for each **pretreatment** period `t` of cohort `g`, the base time is **`t − 1`**.
- `common`: a **common base time of `g − 1`** for all pretreatment ATETs of cohort `g`.
  ⚠️ **"A long-run violation of the parallel trends assumption is easier to identify when using this common
  base time."** (See Roth 2024.)
- ⚠️ **"The base time for POSTTREATMENT periods is `g − 1`, regardless of whether the adaptive or common base
  time is used for pretreatment periods."**

**`over()`** (StataNow): the subpopulation over which effects are averaged for `twfe` with
`hettype(timecohort)`. "When covariates are specified, we need to control for their variation when computing
treatment effects." `cohort` = averaged over each cohort **and adjusted for the time period effect** (default);
`timecohort` = averaged over each time period and cohort. ⚠️ **"If there are no covariates, this option has no
effect."** Not allowed when `hettype()` is `time` or `cohort`.

**`noxinteract`** (StataNow): covariates in `omvarlist` are **not interacted with the DID regressors** in the
TWFE model — **"Covariates are still included in the model as levels."**

## 15.4 Worked example — Healthy Habits and BMI (`hhabits.dta`, fictional)

A school-district program (`hhabit`) that adds exercise time and increases fruit/vegetable intake; outcome is
student BMI (`bmi`). **Repeated samples of students ages 11–14 from 40 school districts, 2032–2040.**

Modeling story: treatment `hhabit` modeled with `parksd` (number of parks) — "school districts with more parks
consider exercise spaces more important in their urban planning … therefore more amenable to the program."
Outcome modeled with `medu` (mother's education), `sports`, and `girl` ("to account for behavioral differences
and differences in body types of boys and girls at this age").

### Example 1 — AIPW
```stata
. use https://www.stata-press.com/data/r19/hhabits
. hdidregress aipw (bmi medu i.girl i.sports) (hhabit parksd), group(schools) time(year)
note: variable _did_cohort, containing cohort indicators formed by treatment variable hhabit
      and group variable schools, was added to the dataset using the estimation sample.
Computing ATET for each cohort and time:
Cohort 2034 (8): ........ done
Cohort 2036 (8): ........ done
Cohort 2038 (8): ........ done
```
Time variable `year`, Time interval **2032 to 2040**. Control `_did_cohort = 0`; Treatment `_did_cohort > 0`.

| `_did_cohort` | Number of obs |
|---|---|
| **Number of cohorts** | **4** |
| Never treated | 11,355 |
| 2034 | 1,231 |
| 2036 | 2,097 |
| 2038 | 2,042 |

**N = 16,725**; Estimator: Augmented IPW; Treatment level: schools; Control group: Never treated;
SEs adjusted for **40 clusters in schools**.

| Cohort | Year | ATET | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|---|
| **2034** | 2033 | .6544681 | .5946048 | 1.10 | 0.271 | −.5109359 – 1.819872 |
| | 2034 | −1.226451 | .379168 | −3.23 | 0.001 | −1.969607 – −.4832957 |
| | 2035 | −2.491842 | .4169657 | −5.98 | 0.000 | −3.30908 – −1.674605 |
| | 2036 | −2.72486 | .2363878 | −11.53 | 0.000 | −3.188171 – −2.261548 |
| | 2037 | −2.786634 | .6672867 | −4.18 | 0.000 | −4.094492 – −1.478776 |
| | 2038 | −3.980456 | .2993279 | −13.30 | 0.000 | −4.567127 – −3.393784 |
| | 2039 | −.604415 | .5929199 | −1.02 | 0.308 | −1.766517 – .5576866 |
| | 2040 | −.6522272 | .3640416 | −1.79 | 0.073 | −1.365736 – .0612812 |
| **2036** | 2033 | .6635794 | .3089663 | 2.15 | 0.032 | .0580167 – 1.269142 |
| | 2034 | −1.3933 | .3871204 | −3.60 | 0.000 | −2.152042 – −.6345582 |
| | 2035 | .5947865 | .4065947 | 1.46 | 0.144 | −.2021245 – 1.391697 |
| | 2036 | −1.71427 | .4565384 | −3.75 | 0.000 | −2.609069 – −.8194714 |
| | 2037 | −3.170542 | .5221368 | −6.07 | 0.000 | −4.193912 – −2.147173 |
| | 2038 | −2.967701 | .4247053 | −6.99 | 0.000 | −3.800108 – −2.135294 |
| | 2039 | .0360098 | .6868764 | 0.05 | 0.958 | −1.310243 – 1.382263 |
| | 2040 | −.957117 | .3510986 | −2.73 | 0.006 | −1.645258 – −.2689763 |
| **2038** | 2033 | −1.434451 | .5163232 | −2.78 | 0.005 | −2.446426 – −.422476 |
| | 2034 | 1.010288 | .4808165 | 2.10 | 0.036 | .067905 – 1.952671 |
| | 2035 | −.3809733 | .4336764 | −0.88 | 0.380 | −1.230963 – .4690169 |
| | 2036 | .5199519 | .4849723 | 1.07 | 0.284 | −.4305763 – 1.47048 |
| | 2037 | −.0315794 | .5863875 | −0.05 | 0.957 | −1.180878 – 1.117719 |
| | 2038 | −3.602114 | .3498692 | −10.30 | 0.000 | −4.287845 – −2.916383 |
| | 2039 | −1.388906 | .6765493 | −2.05 | 0.040 | −2.714919 – −.0628943 |
| | 2040 | −.6222491 | .5510466 | −1.13 | 0.259 | −1.70228 – .4577824 |

*Note: ATET computed using covariates.*
*Note: Base time for pretreatment ATETs is the previous period.*

**How to read it:** the 2033 ATET of 0.65 for the 2034 cohort has a CI covering 0 — **"This is as expected;
before treatment, the effect should be 0."** Interpretation: "among the school districts that adopted the
Healthy Habits program in 2034, the expected `bmi` is 0.65 higher than if the districts had never
participated." At onset (2034) BMI falls by 1.23. **In the last two periods the effect has diminished** —
CIs for 2039 and 2040 include 0.

The cohort-count table "gives you a sense of the amount of information available in each cohort and **might
hint at the variability of cohort-level estimates**."

### Example 2 — Visualization
```stata
. estat atetplot
```
One panel per cohort; pretreatment and posttreatment ATETs with pointwise CIs. For the 2034 cohort the program
reduces BMI by **approximately 2 to 4 points, but the tendency seems to start reverting in 2038**.

### Example 3 — Aggregation
```stata
. estat aggregation, cohort
```
| Cohort | ATET | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| 2034 | −2.065755 | .1999412 | −10.33 | 0.000 | −2.457633 – −1.673877 |
| 2036 | −1.7781 | .4013978 | −4.43 | 0.000 | −2.564825 – −.9913744 |
| 2038 | −1.869405 | .4650349 | −4.02 | 0.000 | −2.780857 – −.9579538 |

*Note: Aggregation weights vary across times and cohorts.*
⚠️ **"Aggregation occurs only for the POSTTREATMENT periods and not for the pretreatment periods."** The 2034
estimate is a weighted average of all post-2034 treatment-effect estimates for that cohort.
"Now we have 3 treatment effects to analyze instead of 24."

```stata
. estat aggregation, time
```
| Time | ATET | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| 2034 | −1.226451 | .379168 | −3.23 | 0.001 | −1.969607 – −.4832957 |
| 2035 | −2.491842 | .4169657 | −5.98 | 0.000 | −3.30908 – −1.674605 |
| 2036 | −2.111619 | .3654785 | −5.78 | 0.000 | −2.827943 – −1.395294 |
| 2037 | −3.028686 | .4278557 | −7.08 | 0.000 | −3.867268 – −2.190104 |
| 2038 | −3.449829 | .2670184 | −12.92 | 0.000 | −3.973176 – −2.926483 |
| 2039 | −.6624494 | .44865 | −1.48 | 0.140 | −1.541787 – .2168884 |
| 2040 | −.7575068 | .2816374 | −2.69 | 0.007 | −1.309506 – −.2055078 |

Add `graph` for the plot: `estat aggregation, time graph`.

### Example 4 — Dynamic (event-time) treatment effects
```stata
. estat aggregation, dynamic graph
```
| Exposure | ATET | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| −5 | −1.434451 | .5163232 | −2.78 | 0.005 | −2.446426 – −.422476 |
| −4 | 1.010288 | .4808165 | 2.10 | 0.036 | .067905 – 1.952671 |
| −3 | .1338267 | .3091619 | 0.43 | 0.665 | −.4721195 – .739773 |
| −2 | −.4256324 | .4292553 | −0.99 | 0.321 | −1.266957 – .4156925 |
| −1 | .3727141 | .3197563 | 1.17 | 0.244 | −.2539967 – .999425 |
| **0** | **−2.285098** | .3827362 | −5.97 | 0.000 | −3.035248 – −1.534949 |
| 1 | −2.344265 | .3829047 | −6.12 | 0.000 | −3.094744 – −1.593785 |
| 2 | −2.045521 | .3911543 | −5.23 | 0.000 | −2.81217 – −1.278873 |
| 3 | −1.045601 | .6840119 | −1.53 | 0.126 | −2.38624 – .2950372 |
| 4 | −2.145004 | .5952525 | −3.60 | 0.000 | −3.311678 – −.978331 |
| 5 | −.604415 | .5929199 | −1.02 | 0.308 | −1.766517 – .5576866 |
| 6 | −.6522272 | .3640416 | −1.79 | 0.073 | −1.365736 – .0612812 |

*Note: Base time for pretreatment ATETs is the previous period.*
*Note: **Exposure is the number of periods since the first treatment time.***
*Note: Aggregation weights vary across times and cohorts.*

Reading: **"In the three periods prior to treatment, there is no effect. This suggests no anticipation to
treatment. At the onset, the program reduces `bmi`, but the effect decreases for school districts that remain
for more than four years in the program."**

### Example 5 — TWFE estimation

Context given by the manual: **"The literature on heterogeneous DID started by pointing out the problems that
arise when one assumes erroneously that the treatment effects are homogeneous. It suggested that TWFE
estimation was inadequate. Wooldridge (2021) suggests that fixed-effects estimation CAN be used if we extend
it to include interactions between treatment-time cohorts and time."**

Second Wooldridge insight: **"you can use pooled ordinary least squares and add panel-level averages of
covariates and obtain the same point estimates as one would get with fixed-effects estimation in the context of
DID estimation. This is an extension of the intuition by Mundlak (1978)."** `xthdidregress` and `hdidregress`
fit **pooled OLS** using these ideas.

```stata
. hdidregress twfe (bmi medu i.girl i.sports) (hhabit), group(schools) time(year)
```
Header adds: Data type: Repeated cross-sectional; **Heterogeneity: Cohort and time; Over: Cohort.**

| Cohort | Year | ATET | Robust SE | t | P>\|t\| | 95% CI |
|---|---|---|---|---|---|---|
| **2034** | 2034 | −.8057824 | .2723491 | −2.96 | 0.005 | −1.35666 – −.2549045 |
| | 2035 | −1.951481 | .2098279 | −9.30 | 0.000 | −2.375898 – −1.527064 |
| | 2036 | −2.091438 | .2081903 | −10.05 | 0.000 | −2.512542 – −1.670333 |
| | 2037 | −2.329408 | .4674253 | −4.98 | 0.000 | −3.274865 – −1.383952 |
| | 2038 | −3.623645 | .4658056 | −7.78 | 0.000 | −4.565826 – −2.681464 |
| | 2039 | −.1729334 | .7543583 | −0.23 | 0.820 | −1.698767 – 1.3529 |
| | 2040 | −.2267266 | .3344035 | −0.68 | 0.502 | −.9031216 – .4496684 |
| **2036** | 2036 | −1.671963 | .3424563 | −4.88 | 0.000 | −2.364646 – −.9792798 |
| | 2037 | −3.27542 | .3496365 | −9.37 | 0.000 | −3.982627 – −2.568213 |
| | 2038 | −2.995124 | .2853544 | −10.50 | 0.000 | −3.572308 – −2.41794 |
| | 2039 | −.0792949 | .5152787 | −0.15 | 0.878 | −1.121544 – .9629547 |
| | 2040 | −.9852905 | .1856743 | −5.31 | 0.000 | −1.360852 – −.6097289 |
| **2038** | 2038 | −3.389082 | .154181 | −21.98 | 0.000 | −3.700942 – −3.077221 |
| | 2039 | −.7309226 | .5173441 | −1.41 | 0.166 | −1.77735 – .3155046 |
| | 2040 | −.6942153 | .3558485 | −1.95 | 0.058 | −1.413987 – .0255563 |

⚠️ **Two noteworthy differences from the Callaway–Sant'Anna estimators:** (1) it fits an **extended TWFE
regression**; (2) **"the ATET parameters are shown for each cohort only at the time of treatment exposure and
for the periods thereafter but NOT for the pretreatment periods. As discussed in Wooldridge (2021), these are
the parameters identified using the parallel-trends assumption he derives."** Also note `t` statistics rather
than `z`.

### Example 6 — Reducing model complexity with `hettype()`

⚠️ **Why it matters:** "The complexity of the model grows with the number of cohorts and the number of time
periods. … **the `aipw` estimator uses a different subset of the data to obtain each parameter. To get a
reliable estimator of each parameter, you need sufficient data for each subsample. Sometimes, there are few
observations for a given cohort in a given set of time periods.**"

```stata
. hdidregress twfe (bmi medu i.girl i.sports) (hhabit), group(schools) time(year) hettype(cohort)
```
Header: **Heterogeneity: Cohort.**

| Cohort | ATET | Robust SE | t | P>\|t\| | 95% CI |
|---|---|---|---|---|---|
| 2034 | −1.619553 | .2223114 | −7.29 | 0.000 | −2.069221 – −1.169886 |
| 2036 | −1.832602 | .1954433 | −9.38 | 0.000 | −2.227924 – −1.437281 |
| 2038 | −1.739144 | .2152765 | −8.08 | 0.000 | −2.174582 – −1.303706 |

Use `hettype(time)` for effects varying over time but not cohort.
⚠️ **"For the estimators proposed by Callaway and Sant'Anna (2021), heterogeneity is BUILT IN, so we need to
estimate all the ATET parameters."** — `hettype()` is a TWFE-only lever.

### Example 7 — Defining your own cohort

Problem: with a gap in the data (e.g. no observations for 2034 for school 1, which was treated in 2034),
`hdidregress` will misclassify the district into the **2035** cohort.
⚠️ **"`hdidregress`'s inability to determine the proper cohort is not exclusive to situations with gaps in
your repeated cross-section. In fact, Stata excludes observations in your sample if ANY of the variables used
during estimation are missing. If all observations for the time period in which a group is first treated are
omitted because of missing values, `hdidregress` cannot assign the group to the appropriate cohort."**

Two fixes:
```stata
. hdidregress twfe (bmi) (hhabit), group(schools) time(year) usercohort(mycohort)
```
or build the cohort variable from the **treatment** information only (which may be present even when the
outcome is missing):
```stata
. replace bmi = . if year==2034 & schools==1
. gencohort mycohort, treat(hhabit) time(year) group(schools)
⇒ rows with bmi = . for 2034 still carry mycohort = 2034
. hdidregress ..., usercohort(mycohort)
```

## 15.5 Stored results

**Scalars:** `e(N)`, `e(N_clust)`, `e(tmin)` (first time period), `e(tmax)` (last), `e(rank)`,
**`e(xinteract)`** (1 if covariate interactions included).
**Macros:** `e(cmd)`, `e(cmdline)`, `e(depvar)`, `e(clustvar)`, **`e(control_group)`**, **`e(het_type)`**,
**`e(over_type)`**, **`e(cohortvar)`**, **`e(usercohort)`**, `e(ovar)`, `e(wtype)`, `e(wexp)`,
`e(marginsnotok)`, `e(timevar)`, `e(treatname)`, **`e(basetime)`**, `e(estat_cmd)`, `e(vce)`, `e(vcetype)`,
**`e(method)`**, `e(properties)`.
**Matrices:** `e(b)`, `e(V)`, **`e(cohort_count)`**. **Functions:** `e(sample)`. Plus `r(table)`.

## 15.6 Methods and formulas

### Setup and the estimand

Time `t = 1,…,T`; cohort `g`; individuals `i = 1,…,N`. `G_ig = 1` if unit `i` is **first treated at time `g`**;
**`G_i0 = 1` denotes never treated — "cohort 0 indicates all the units that are never treated."**
⚠️ **"We assume that once a unit is treated, it will remain treated."** `d_it` indicates treatment of unit `i`
at time `t`.
```
θ(g,t) = E{ y_t(g) − y_t(0) | G_g = 1 }                                     (ATET)
```
`y_t(g)` = potential outcome at `t` for those first treated at `g`; `y_t(0)` = potential outcome for the never
treated. **All four estimators target this same `θ(g,t)`**, which cannot be computed directly because the
potential outcomes are unobservable.

### The RA, IPW, and AIPW estimators

Core idea: **"transform the estimation into a classical two groups and two periods difference-in-differences
setup."** Restrict to two groups (cohort `g` vs a control group) and two periods (time `t` vs a **base time**
when cohort `g` is untreated).

Control-group indicators:
```
C^NEV = G_0                          (never treated)
C^NY_{g,t} = (1 − G_g)(1 − d_t)      (not yet treated by t)
```
generically written `C*_{g,t}`.

Base time generically written `t₀`: **adaptive** ⇒ `t₀ = t − 1` for pretreatment, `t₀ = g − 1` for
posttreatment; **common** ⇒ `t₀ = g − 1` throughout. ⚠️ "The common base time is useful for identifying a
violation of the parallel trends assumption in event studies as discussed in **Roth (2024)**."

Observed per unit: `{τ_i, y_{i,τ_i}, x_{i,τ_i}, d_{i,τ_i}, z_{i,τ_i}}`, where `x` are **pretreatment
covariates for the outcome model**, `z` are covariates for the treatment-assignment model, and `τ_i` indicates
the time when unit `i` is observed. `T_t = 1` if the unit is observed at time `t`.

Nuisance objects:
```
m^treat_{g,s}(x)   = E(y | x, G_g = 1, τ = s)
m^comp_{g,s,t}(x)  = E(y | x, C*_{g,t} = 1, τ = s)

w^treat_{g,s}      = T_s·G_g / E(T_s·G_g)
w^comp_{g,s,t}(z)  = [ T_s·p_{g,t}(z)·C*_{g,t} / (1 − p_{g,t}(z)) ] / E{ T_s·p_{g,t}(z)·C*_{g,t} / (1 − p_{g,t}(z)) }

p_{g,t}(z) = Pr(G_g = 1 | z, G_g + C*_{g,t} = 1)                            (Pz)
```

**The three estimands:**
```
θ_RA(g,t)   = E( G_g/E(G_g) · [ {m^treat_{g,t}(x) − m^treat_{g,g−1}(x)} − {m^comp_{g,t,t}(x) − m^comp_{g,g−1,t}(x)} ] )         (RA)

θ_IPW(g,t)  = E{ (w^treat_{g,t} − w^treat_{g,g−1})·y } − E[ {w^comp_{g,t,t}(z) − w^comp_{g,g−1,t}(z)}·y ]                        (IPW)

θ_AIPW(g,t) = E( G_g/E(G_g) · [ {m^treat_{g,t}(x) − m^treat_{g,g−1}(x)} − {m^comp_{g,t,t}(x) − m^comp_{g,g−1,t}(x)} ] )
            + E[ w^treat_{g,t}·{y − m^treat_{g,t}(x)} − w^treat_{g,g−1}·{y − m^treat_{g,g−1}(x)} ]
            − E[ w^comp_{g,t,t}(z)·{y − m^comp_{g,t,t}(x)} − w^comp_{g,g−1,t}(z)·{y − m^comp_{g,g−1,t}(x)} ]                     (AIPW)
```
**Callaway and Sant'Anna (2021) show that under regularity conditions
`θ(g,t) = θ_RA(g,t) = θ_IPW(g,t) = θ_AIPW(g,t)`**, and the estimands are estimable because they rest on
observed variables.

**Three estimation steps:**
1. Restrict the sample to times `t` and `t₀`, keeping only units in cohort `g` or in `C*_{g,t}`.
   With `basetime(adaptive)`: `t₀ = g − 1` if `t ≥ g`; `t₀ = t − 1` if `t < g`.
   With `basetime(common)`: `t₀ = g − 1`.
2. **Parametric** nuisance models: **linear regression** for the outcome means `m^treat`/`m^comp`;
   **logit regression** for the propensity `p_{g,t}(z)`; then form the probability weights.
3. Plug in, replacing `E(·)` by the sample average.

**VCE — the influence-function approach of Callaway and Sant'Anna (2021).** ⚠️ **"The influence function
approach is numerically EQUIVALENT to the generalized method of moments approach. However, it is much FASTER
because it avoids computing the covariance matrix for the parameters in the nuisance functions."**
(Hampel et al. 1986; Newey and McFadden 1994; Jann 2020.)

### The TWFE estimator

Baseline TWFE for repeated cross-sections: `y_i = α_h + γ_t + x_i·β + d_i·τ + ε_i` (`h` = the group level at
which treatment occurs). Wooldridge (2021) extends it with interactions between `d_i`, cohort `G_ig`,
**posttreatment period indicators `f_s`** (`s` from `q` to `T`, with `q` the first period treatment is
observed), and covariates. Without `noxinteract`:
```
y_i = η + Σ_{g=q}^{T} G_ig·θ_g + Σ_{s=2}^{T} f_s·γ_s + Σ_{g=q}^{T} Σ_{s=g}^{T} d_i·G_ig·f_s·τ_gs
        + Σ_{g=q}^{T} G_ig·x_i·θ^x_g + Σ_{s=2}^{T} f_s·x_i·γ^x_s
        + Σ_{g=q}^{T} Σ_{s=g}^{T} d_i·G_ig·f_s·x_i·τ^x_gs + x_i·β + ε_i                        (TWFE)
```
Fit by **pooled OLS using the Mundlak (1978) estimator**. ⚠️ **"This gives the same point estimates as using
the within estimator with `h` as the panel level … but has DIFFERENT DEGREES OF FREEDOM because of the
additional terms added by the Mundlak approach. Unlike within estimation, the Mundlak approach works for BOTH
repeated cross-sectional data and panel data."** It also "has good properties to obtain partial effects under
various data-generating processes" (Wooldridge 2019).

Conceptually the cohort-time effects would be obtained by
```stata
. margins, dydx(d) at(year=q ... year=T) over(cohort) vce(unconditional)      // default over(cohort)
. margins, dydx(d) over(year cohort) vce(unconditional)                        // if over(timecohort)
```
⚠️ **"We use `vce(unconditional)` to account for the variation in the covariates. When there are no covariates
specified or when `noxinteract` is specified, `vce(unconditional)` has no effect."**

With `noxinteract` the model reduces to
```
y_i = η + Σ_g G_ig·θ_g + Σ_s f_s·γ_s + Σ_g Σ_s d_i·G_ig·f_s·τ_gs + x_i·β + ε_i
```
and **`τ_gs` ARE the treatment effects**.

⚠️ **Implementation detail:** "In practice, `hdidregress` computes the treatment effects **analytically**
rather than by use of `margins`. Specifically, **a modified Mundlak regression model is fit. The modified
regression interacts treatment indicators with DEMEANED covariates instead of the covariates themselves. By
default, the covariates are demeaned by cohort-specific covariate means. If `over(timecohort)` is specified,
the covariates are demeaned by cohort-time-specific means.** Treatment-effect parameters can be estimated as
coefficients of this regression rather than as linear combinations of regression coefficients." The modified
regression is treated as following a set of first-stage regressions of each covariate on cohort indicators;
**GMM-style standard errors account for that first stage and are equivalent to `margins, vce(unconditional)`.**

**`hettype(time)`:**
```
y_i = η + Σ_g G_ig·θ_g + Σ_s f_s·γ_s + Σ_{s=q}^{T} d_i·f_s·τ_s + Σ_g G_ig·x_i·θ^x_g + Σ_s f_s·x_i·γ^x_s + Σ_{s=q}^{T} d_i·f_s·x_i·τ^x_s + x_i·β + ε_i
```
**`hettype(cohort)`:**
```
y_i = η + Σ_g G_ig·θ_g + Σ_s f_s·γ_s + Σ_{g=q}^{T} d_i·G_ig·τ_g + Σ_g G_ig·x_i·θ^x_g + Σ_s f_s·x_i·γ^x_s + Σ_{g=q}^{T} d_i·G_ig·x_i·τ^x_g + x_i·β + ε_i
```

⚠️ **`controlgroup(notyet)` with TWFE:** "the `G_ig` indicator **excludes the last treated cohort**. As
discussed in Wooldridge (2021), when **every group is eventually treated, we cannot identify the treatment
effect for this cohort. It is therefore sensible to use the last treated cohort as a control group. When some
of the units in our sample are never treated, we can always identify all cohorts, and the `twfe` estimator
will always revert to using `controlgroup(never)`.**"

## 15.7 Acknowledgments — the community-contributed landscape

StataCorp thanks **Fernando Rios-Avila** (Levy Economics Institute of Bard College) — "His community-contributed
commands **`csdid`** and **`drdid`** implement some of the methods in this entry and a few others we have yet
to include"; **Pedro H. C. Sant'Anna** (Emory University); **Jeff Wooldridge** (Michigan State University) on
extended two-way fixed effects; and **Austin Nichols** (Amazon) for organizing the **WHYDC causal inference
conference**.

**Community-contributed heterogeneous-DID commands named by StataCorp:**
`csdid` (Fernando Rios-Avila); `did2s` (Kyle Butts); `did_multiplegt` (Clement de Chaisemartin and Xavier
D'Haultfœuille); `did_imputation` (Kirill Borusyak, Xavier Jaravel, Jann Spiess); `eventstudyinteract`
(Liyang Sun and Sarah Abraham); `jwdid` (Fernando Rios-Avila).
```stata
. search heterogeneous difference in differences
```

## 15.8 References

**Callaway & Sant'Anna (2021, *J. Econometrics* 225:200–230)**; de Chaisemartin & D'Haultfœuille (2023);
Hampel, Ronchetti, Rousseeuw & Stahel (1986) *Robust Statistics: The Approach Based on Influence Functions*;
Jann (2020, U. Bern Working Paper 35, "Influence functions continued"); **Mundlak (1978, *Econometrica*
46:69–85, "On the pooling of time series and cross section data")**; Newey & McFadden (1994);
**Roth (2024, arXiv:2401.12309, "Interpreting event-studies from recent difference-in-differences methods")**;
Roth, Sant'Anna, Bilinski & Poe (2022); Wooldridge (2019, *J. Econometrics* 211:137–150, correlated random
effects with unbalanced panels); **Wooldridge (2021, "Two-way fixed effects, the two-way Mundlak regression,
and difference-in-differences estimators", SSRN 3906345)**.

---

# 16. `hdidregress postestimation` — Postestimation for hdidregress and xthdidregress ⁺
*(pp. 267–282)*

## 16.1 Commands of special interest

| Command | Description | Restrictions |
|---|---|---|
| `estat ptrends` | parallel-trends test — **tests that ALL pretreatment periods are equal to zero** | after TWFE, **only when `hettype(timecohort)` was specified** |
| `estat atetplot` | plot the ATET coefficients for each cohort across periods | — |
| `estat aggregation` | aggregate the ATETs to characterize heterogeneity | ⚠️ **not allowed after estimation with bootstrap or jackknife standard errors** |
| `estat moderation` ⁺ | moderating effects of covariates | ⚠️ **only after TWFE**; not after bootstrap/jackknife SEs; **not allowed after `noxinteract`** |
| `estat sci` | multiplier bootstrap for **simultaneous** confidence intervals | ⚠️ **may NOT be used after TWFE** |

Also available: `estat summarize`, `estat vce`, `estimates`, `etable`, `lincom`, `nlcom`, `test`, `testnl`.

`estat aggregation` can aggregate **within cohorts, time periods, time exposed to treatment, or within cohort
and time periods**, and can display output "simultaneously as a table and a graph. **The default is the tabular
output.**"

`estat moderation` reports **"the marginal effects of each covariate on the ATETs"**. Factor variables allowed;
**interaction terms are not.**

`estat sci` gives **"simultaneous confidence intervals for ATETs using the multiplier bootstrap method proposed
in Callaway and Sant'Anna (2021)."**

## 16.2 Syntax

```stata
estat ptrends
estat atetplot [cohort_list] [, atetplot_options]
estat aggregation [, aggregation_options]
estat moderation [varlist] [, level(#)]
estat sci [, level(#) sci_options]
```
⚠️ **`cohort_list` is not allowed when TWFE is combined with `hettype(time)` or `hettype(cohort)`.**

**`atetplot_options`**

| Option | Notes |
|---|---|
| `level(#)` | default 95 |
| `sci[(sci_options)]` \* | plot **simultaneous** CIs. **By default 999 bootstrap replications.** SCIs "simultaneously cover the true values of all the ATETs with a predefined probability level." ⚠️ **Not allowed after TWFE, nor after estimation with bootstrap/jackknife SEs for RA, IPW, AIPW.** **By default `estat atetplot` plots POINTWISE CIs.** |
| `noci` | — |
| `preteopts(scatter_opts)` \* | pretreatment scatterplot rendition |
| `postteopts(scatter_opts)` | posttreatment scatterplot rendition |
| `[no]zeroline`, `zerolineopts(refline_opts)` | ⚠️ **After RA/IPW/AIPW the zero reference line IS plotted by default; after TWFE it is NOT.** |
| `[no]cohortline` †, `cohortlineopts(refline_opts)` † | x-axis reference line at the treatment-start time for each cohort; **plotted by default**; not allowed after TWFE |
| `ciopts(area_opts)`, `byopts(byopts)` †, `twoway_options` | — |

\* not allowed for TWFE. † not allowed when TWFE is combined with `hettype(time)` or `hettype(cohort)`.

**`aggregation_options`**

| Option | Notes |
|---|---|
| `overall` | aggregate within cohorts **and** time periods — **the default** |
| `dynamic[(event_list)]` | aggregate within **exposures** to treatment (`event_list` = a numlist of exposure lengths) |
| `time[(time_list)]` | aggregate within time periods |
| `cohort[(cohort_list)]` | aggregate within cohorts |
| `weights(weight_type)` \* | `timecohort` (**default**) or `cohort` |
| `[no]graph`, `graph[(graph_opts)]` | ⚠️ **`nograph` is the default** |
| `level(#)`, `sci[(sci_options)]` \* | ⚠️ **By default `estat aggregation` plots POINTWISE CIs if `graph()` is specified.** |

⚠️ **Only one of `overall`, `dynamic()`, `cohort()`, `time()` is allowed.** \* not allowed after TWFE.

**`sci_options`:** `rseed(#)` (**makes results reproducible — critical values are drawn from a bootstrap
sample**), `reps(#)` (**default 999**).

## 16.3 Methods and formulas

### `estat ptrends`
Tests that **all pretreatment-period ATETs are zero** — **"This should be satisfied if BOTH parallel trends
AND no anticipation of treatment hold for the pretreatment period."**

For **RA, IPW, AIPW** it is a **Wald test** that all pretreatment ATET estimates equal zero.
For **TWFE**, Stata fits the augmented model
```
y_it = η + Σ_{g=q}^{T} G_ig·α_g + Σ_{s=q}^{T} f_s·γ_s
         + Σ_{g=2}^{q−1} Σ_{s=g}^{q−1} d_it·G_ig·f_s·ω_gs        ← pretreatment terms
         + Σ_{g=q}^{T} Σ_{s=g}^{T} d_it·G_ig·f_s·δ_gs + ε_it
```
and **jointly tests whether the `ω_gs` terms are zero** using `test`.

### Aggregations for RA, IPW, AIPW

Every aggregation is a weighted sum:
```
θ̄ = Σ_{g∈G} Σ_{t=t₁}^{T} w(g,t)·θ(g,t)
```
`G` = the set of cohort values **except the never-treated group**; `T` = the maximum number of time periods;
`t₁` = the first period when treatment starts.

**Four aggregation types:**
1. **Overall** — across cohorts and posttreatment periods.
2. **Dynamic** — given a fixed length of exposure. **"Commonly referred to as event studies."**
3. **Cohort** — within a specific cohort, across posttreatment periods.
4. **Time** — at a specific time, across cohorts.

**Two weight types:**
- **(a) `weights(timecohort)` — weights differ by cohort AND time.** "The weights are determined by the data
  used to compute each `θ(g,t)`, which varies by cohort and time. Therefore, **cohorts with more observations at
  a given point in time will receive more weight.** This accommodates situations in which the relative size of
  cohorts or the number of observations for a given cohort changes over time." **(the Stata default)**
- **(b) `weights(cohort)` — weights differ only by cohort.** "Weights that vary by cohort but not over time are
  reasonable if the groups sampled at each point in time have similar sizes … or if the sizes of the groups
  sampled over time change but the relative proportions of the groups are roughly the same." **This is the
  weighting proposed by Callaway and Sant'Anna (2021).**

⚠️ **"In the common case where the groups sampled over time are of similar sizes, both weighting types give
equivalent results."**

**Notation:**
- `I(G_i = g)`, `I(T_i = t)` — cohort and time indicators.
- **`S_i(g,t)` = 1 if observation `i` is observed in a time period used in estimating `θ(g,t)`.**
  ⚠️ **Repeated cross-section: `S_i(g,t) = I(T_i = t or T_i = g−1)`. Panel data: `S_i(g,t) = I(T_i = g−1)`.**
- `N(g,t) = Σ_i I(G_i = g)·I(T_i = t)` — observations in cohort `g` at time `t`.
- `M(g,t) = Σ_i I(G_i = g)·I(S_i(g,t) = 1)`. ⚠️ **Repeated cross-section: `M(g,t) = N(g,t) + N(g,g−1)`.
  Panel data: `M(g,t) = N(g,g−1)`.**
- `N_g = Σ_i I(G_i = g)` — observations in cohort `g`.

**Overall aggregation**
```
θ̄_o^(a) = Σ_{g∈G} Σ_{t=t₁}^{T} w_o^(a)(g,t)·θ(g,t)
w_o^(a)(g,t) = (1/κ_o^(a))·I(t ≥ g)·Pr(G = g, S(g,t) = 1 | G ≤ T)
κ_o^(a)      = Σ_{g'} Σ_{t'=t₁}^{T} I(t' ≥ g')·Pr(G = g', S(g',t') = 1 | G ≤ T)      ← rescaling so weights sum to 1
ŵ_o^(a)(g,t) = I(t ≥ g)·M(g,t) / Σ_{g'} Σ_{t'=t₁}^{T} I(t' ≥ g')·M(g',t')
```
```
θ̄_o^(b) : w_o^(b)(g,t) = (1/κ_o^(b))·I(t ≥ g)·Pr(G = g | G ≤ T)
ŵ_o^(b)(g,t) = I(t ≥ g)·N_g / Σ_{g'} Σ_{t'=t₁}^{T} I(t' ≥ g')·N_{g'}
```

**Dynamic aggregation** with exposure `e = t − g`:
```
θ̄_d^(a)(e) = Σ_{g∈G} w_d^(a)(g, g+e)·θ(g, g+e)
ŵ_d^(a)(g,g+e) = I(g+e ≤ T)·M(g,g+e) / Σ_{g'} I(g'+e ≤ T)·M(g',g'+e)

w_d^(b)(g,g+e) = I(g+e ≤ T)·Pr(G = g | G + e ≤ T)
ŵ_d^(b)(g,g+e) = I(g+e ≤ T)·N_g / Σ_{g'} I(g'+e ≤ T)·N_{g'}
```

**Cohort aggregation**
```
θ̄_c^(a)(g) = Σ_{t=t₁}^{T} w_c^(a)(g,t)·θ(g,t)
ŵ_c^(a)(g,t) = I(t ≥ g)·M(g,t) / Σ_{t'=2}^{T} I(t' ≥ g)·M(g,t')

w_c^(b)(g,t) = I(t ≥ g) / (T − g + 1)          ← simple equal weighting over post periods
```

**Time aggregation** — "the average effect of participating in the treatment in period `t` (among cohorts that
are treated by time `t`)":
```
θ̄_t^(a)(t) = Σ_{g∈G} w_t^(a)(g,t)·θ(g,t)
ŵ_t^(a)(g,t) = I(t ≥ g)·M(g,t) / Σ_{g'} I(t ≥ g')·M(g',t)

w_t^(b)(g,t) = I(t ≥ g)·Pr(G = g | G ≤ t)
ŵ_t^(b)(g,t) = I(t ≥ g)·N_g / Σ_{g'} I(t ≥ g')·N_{g'}
```

VCE for `θ̄`: **the influence-function approach of Callaway and Sant'Anna (2021, §4.2)**; with `sci`,
the multiplier bootstrap of the same section.

### Aggregations for the TWFE estimator — the equivalent `margins` calls

"Aggregation after TWFE uses `margins` after the **Mundlak** estimation of the model."
```stata
* overall
. margins r.treat, subpop(if treat==1) vce(unconditional)
* cohort
. margins, subpop(if treat==1) dydx(treat) over(cohort) vce(unconditional)
* time
. margins, subpop(if treat==1) dydx(treat) over(time) vce(unconditional)
* dynamic
. margins, subpop(if treat==1) dydx(treat) over(exposure) vce(unconditional)
```

### Moderating effects (StataNow) — the equivalent `margins` calls

"the marginal changes in the ATET with respect to each covariate. **For factor variables, the marginal effect is
the difference between the margin for the specified level and the margin for the base level.**"
```stata
* hettype(timecohort) + over(cohort)
. margins r.treat, dydx(x1 x2) over(cohort) at(time=q ... time=T) vce(unconditional)
* hettype(timecohort) + over(timecohort)
. margins r.treat, dydx(x1 x2) over(cohort time) vce(unconditional)
* hettype(cohort)
. margins r.treat, dydx(x1 x2) over(cohort) vce(unconditional)
* hettype(time)
. margins r.treat, dydx(x1 x2) over(time) vce(unconditional)
```
⚠️ **"if a covariate `x1` appears as BOTH a factor variable and a continuous variable in the model, moderating
effects for `x1` cannot be computed."** And `estat moderation` is not allowed after `noxinteract`.

### SCIs — the multiplier bootstrap (Callaway and Sant'Anna 2021, §4.1)

⚠️ **"Unlike the traditional bootstrap, the multiplier bootstrap RESAMPLES THE INFLUENCE FUNCTIONS (which are
already computed in the estimation step). Thus, the multiplier bootstrap is much FASTER than the traditional
bootstrap because there is no need to recompute the estimators."**

Linear representation of the estimator:
```
θ̂(g,t) − θ(g,t) = (1/n)·Σ_i ψ_{g,t}(w_i) + o_p(1)
```
Bootstrap draw `b`:
```
θ̂^b = θ̂ + (1/n)·Σ_i V_i · Ψ̂_i
```
where `{V_i}` is a **Bernoulli draw** with
```
P(V = 1 − η) = η/√5 ,  P(V = η) = 1 − η/√5 ,  η = (√5 + 1)/2
```
(the Mammen two-point distribution).

**Steps:**
1. Draw `B` samples of `{V_i}` and compute `θ̂^b`.
2. Bootstrap diagonal of `Σ^{1/2}`:
   ```
   Σ̂^{1/2}_{g,t} = ( q_{0.75}(g,t) − q_{0.25}(g,t) ) / ( z_{0.75} − z_{0.25} )
   ```
   with `q_p(g,t)` the `p`th sample quantile of `R̂^b_{g,t} = √n·{θ̂^b(g,t) − θ̂(g,t)}` over the `B` draws and
   `z_p` the `p`th standard-normal quantile. *(An interquartile-range–based robust scale estimate.)*
3. Per draw, `t_test^b = max_{(g,t)} |R̂^b_{g,t}|·Σ̂^{−1/2}_{g,t}` — **the max-t statistic**.
4. Critical value `ĉ_{1−α/2}` = the `1 − α/2` quantile of the `B` draws of `t_test^b`.
5. ```
   Ĉ(g,t) = { θ̂(g,t) − ĉ_{1−α/2}·Σ̂^{1/2}_{g,t}/√n ,  θ̂(g,t) + ĉ_{1−α/2}·Σ̂^{1/2}_{g,t}/√n }
   ```

## 16.4 Stored results

- `estat ptrends` → `r(F)`, `r(chi2)`, `r(df)`, `r(p)`, `r(df_r)`, `r(drop)`.
- `estat atetplot` → `r(table)`.
- `estat aggregation` → `r(reps)`; `r(agg_type)`, **`r(weights)`** (cohort or timecohort); `r(b)`, `r(V)`,
  `r(table)`.
- `estat moderation` → `r(covariates)`; `r(b)`, `r(V)`, `r(table)`.
- `estat sci` → `r(reps)`; `r(table)` (coefficients, **bootstrap** standard errors, and SCIs).

---

# 17–20. `latebalance` family — Check balance after `lateffects` ⁺
*(pp. 283–293; all StataNow)*

## 17.1 `latebalance` (overview entry, pp. 283–286)

```stata
latebalance subcommand ... [, options]
```
| subcommand | Description |
|---|---|
| `summarize` | compare means and variances in raw and balanced data |
| `overid` | **overidentification test** (the only formal test) |
| `density` | kernel density plots for raw and balanced data |

⚠️ **`latebalance` is NOT available after `lateffects balancing`.**

**Definition.** "A covariate is said to be **balanced** when its distribution does not vary over
treatment-assignment levels." Covariates are balanced automatically in **experimental data with full
compliance** because assignment is independent of covariates by design. In observational data they must be
balanced **by weighting or matching**. "The estimators implemented in `lateffects` use a model to make the
potential outcomes independent of the treatment assignment conditional on covariates. **If the model is well
specified, it should balance the covariates.** Balance diagnostic techniques and tests check the specification
of the conditioning method."

Introductions recommended: Austin (2009, 2011); Guo and Fraser (2015, sec. 5.52).
**Imai and Ratkovic (2014) derived the test implemented in `latebalance overid`.**

### Methods and formulas

Sample mean and variance of covariate `x` at treatment level `t` with frequency weights `w_i`:
```
μ̂_x(t) = Σ_i I(t_i = t)·w_i·x_i / N_t
σ̂²_x(t) = Σ_i I(t_i = t)·w_i·{x_i − μ̂_x(t)}² / (N_t − 1)      with N_t = Σ_i w_i·I(t_i = t)
```
**Standardized difference** (Austin 2011) between level `t` and the control `t₀`:
```
δ_x(t) = { μ̂_x(t) − μ̂_x(t₀) } / √( {σ̂²_x(t) + σ̂²_x(t₀)} / 2 )
```
**Variance ratio:** `ρ_x(t) = σ̂²_x(t) / σ̂²_x(t₀)`.
⚠️ **The kernel density estimates from `latebalance density` are computed by `kdensity` using the NORMALIZED
INSTRUMENT INVERSE PROPENSITY SCORES for each treatment level.**

**Testing the propensity-score model specification (Imai and Ratkovic 2014).** The logic: "**The score
equations for parameters of the propensity-score model define an EXACTLY IDENTIFIED GMM estimator. Imai and
Ratkovic (2014) use the conditions imposed by MEAN BALANCE as OVERIDENTIFYING conditions. A standard GMM test
for the validity of the overidentifying conditions is then a test for covariate balance**" — i.e.
**Hansen's J test**.

Treatment-model score (two-level, conditional treatment `t̃`, control `t₀`):
```
s_tm,i(x_i, γ) = [ I(t_i = t̃)/p(x_i, t̃, γ) − I(t_i = t₀)/{1 − p(x_i, t̃, γ)} ] · ∂p(x_i, t̃, γ)/∂γ'
               = [ { I(t_i = t̃) − p(x_i, t̃, γ) } / { p(x_i,t̃,γ)·(1 − p(x_i,t̃,γ)) } ] · ∂p(x_i,t̃,γ)/∂γ'
```
**Covariate-balancing moment conditions** — the same bracket, times `x_i`:
```
w_tm,i(x_i, γ) = [ { I(t_i = t̃) − p(x_i,t̃,γ) } / { p(x_i,t̃,γ)·(1 − p(x_i,t̃,γ)) } ] · x_i
```
Stack them: `g_tm(X,γ) = (1/N)·Σ_i ( s_tm,i ; w_tm,i )`. The overidentified GMM estimator is
```
γ̃ = argmin_γ  N·g_tm(X,γ)'·W_tm(X,γ)⁻¹·g_tm(X,γ)                         (1)
W_tm(X,γ) = (1/N)·Σ_i E_T{ g_tm,i(x,γ)·g_tm,i(x,γ)' }        (expectation w.r.t. the treatment distribution)
```
⚠️ **"The weight matrix `W_tm(X,γ)` is computed EXPLICITLY (Imai and Ratkovic 2014), and (1), written as a
maximization problem, is solved using `ml`."**

**Hansen's J at the minimum:**
```
J = N·g_tm(X,γ̃)'·W_tm(X,γ̃)⁻¹·g_tm(X,γ̃)   ~ χ²(d)
d = rank{W_tm(X,γ̃)} − rank[ (1/N)·Σ_i E_T{ s_tm,i(x_i,γ̃)·s_tm,i(x_i,γ̃)' } ]
```

References: Austin (2009, *Statistics in Medicine* 28:3083–3107), (2011, *Multivariate Behavioral Research*
46:399–424); Guo & Fraser (2015) *Propensity Score Analysis* 2nd ed.; **Imai & Ratkovic (2014, JRSS-B
76:243–263, "Covariate balancing propensity score")**; Jann (2021, *Stata Journal* 21:885–951, relative
distribution analysis).

## 17.2 `latebalance density` (pp. 287–289)

Kernel density plots to check balance after **`lateffects ipwra` or `lateffects kappa`**.
```stata
latebalance density varname [, kernel(kernel) line#opts(line_options) bwidth(*#) twoway_options byopts(by_option)]
```
- `kernel()`: `epanechnikov` (**default**), `triangle`, `epan2`, `biweight`, `cosine`, `gaussian`, `parzen`,
  `rectangle`.
- `line#opts()` — **"The line numbers are in the same order as the treatment levels specified in
  `e(tlevels)`."**
- `bwidth(*#)` — **a factor by which the default bandwidths are RESCALED.** "A bandwidth is the half-width of
  the kernel, the width of the density window around each point. Each kernel density plot has its own
  bandwidth, and by default, each … uses its own optimal bandwidth."
- ⚠️ **`latebalance density` uses `by()` internally to differentiate raw vs weighted/matched samples**, "and
  some `twoway` options will be repeated for by graph and might be better specified as `byopts()`."

Interpretation: "**If the weighted-sample kernel density plots of the covariate are the same over the assigned
treatment levels, the covariate is balanced in the weighted sample.**"

**Stored results:** `r(bwc_adj)`, `r(Nc_adj)`, `r(bwt_adj)`, `r(Nt_adj)` (weighted sample);
`r(bwc_raw)`, `r(Nc_raw)`, `r(bwt_raw)`, `r(Nt_raw)` (raw sample); `r(kernel)`.

## 17.3 `latebalance overid` (pp. 290–291)

```stata
latebalance overid [, bconly nolog iterate(#)]
```
- **`bconly`** — include **only the base covariates** in the test. ⚠️ **"By default, the powers and interactions
  specified by factor-variable notation in the `lateffects` model are ALSO included in the test for balance."**
- `nolog` — suppress the optimization search log.
- `iterate(#)` — maximum GMM iterations.

Logic: "**If the treatment-assignment model is well specified, instrumental-variables propensity-score
functions of the covariates from the model are balanced.**"

**Stored results:** `r(p)`, `r(df)` (overidentifying constraints = test df), `r(chi2)`.

## 17.4 `latebalance summarize` (pp. 292–293)

```stata
latebalance summarize [varlist] [, baseline]
```
Reports raw and weighted **standardized differences** and **variance ratios**. `baseline` reports **means and
variances by treatment level** instead. `varlist` may contain factor variables.

**Stored results:** `r(size)` (observations in the raw and weighted samples), `r(table)`.

---

# 21. `lateffects` — Local average treatment-effect estimation ⁺
*(pp. 294–306)*

## 21.1 Description

Estimates **LATEs by weighting estimators**. Outcome: continuous, binary, count, or fractional (also
nonnegative). Treatment: **binary**. Three estimators: **IPWRA**, **normalized kappa**, **normalized covariate
balancing**.

## 21.2 The LATE framework — conceptual core

"A LATE is an average treatment effect **for a subpopulation**. We would usually prefer to identify an effect
for the entire population, but in many instances this is not feasible." Imbens and Angrist (1994) and
Angrist, Imbens, and Rubin (1996) show that with a binary variable splitting the population **as if randomly
assigned**, we can identify the effect for those who **comply** — hence also the **complier average treatment
effect**.

**The four latent types** (with observational data, where the assignment variable "can only encourage,
persuade, or otherwise motivate units into a treatment status"):

| Type | Behaviour |
|---|---|
| **Always takers** | opt for treatment regardless of the motivation |
| **Never takers** | always opt out |
| **Defiers** | opt OUT when motivated and IN when motivation is absent |
| **Compliers** | opt in when motivated, out when not — **the target population of the LATE** |

Treatment as a potential outcome: `d = d(1)·z + d(0)·(1 − z)`. **Compliers are those who modify their behaviour
based on treatment assignment: `d(1) = 1` when `z = 1` and `d(0) = 0` when `z = 0`, equivalently
`d(1) > d(0)`.**

**Estimand without covariates:**
```
τ_LATE = { E(y|z=1) − E(y|z=0) } / { E(d=1|z=1) − E(d=1|z=0) } = E{ y(1) − y(0) | d(1) > d(0) }
```
"Without covariates, one can estimate the expression above using **two-stage least squares with `ivregress`**."
Imbens and Angrist (1994) and Angrist, Imbens, and Rubin (1996) show that "the LATE estimand derived from a
potential-outcomes framework … is **equivalent to the instrumental-variables regression**, which is usually
thought of from a simultaneous-equation perspective."

⚠️⚠️ **The critical modern warning:** **"Recent literature (see Słoczyński [2020] and Blandhol et al. [2022])
suggests that, WHEN CONTROLLING FOR COVARIATES, using two-stage least squares does NOT necessarily lead to an
estimate of `τ_LATE`."** Słoczyński, Uysal, and Wooldridge (2022, 2025) propose weighting estimators targeting
```
τ_LATE = E_x{ E(y|z=1,x) − E(y|z=0,x) } / E_x{ E(d=1|z=1,x) − E(d=1|z=0,x) }
```
`lateffects` "provides three estimators that construct weighted estimates for the four conditional
expectations above and then average over the data. **The weights are constructed so that the instrument, once
we condition on the covariates, is as good as if it were randomly assigned.**"

**Assumptions required by all three estimators:** SUTVA, unconfoundedness, overlap — ⚠️ **"for a LATE, these
assumptions are defined with respect to the propensity score of the INSTRUMENT rather than the propensity score
of the treatment indicator"** — plus the **exclusion restriction** and **no defiers**.

## 21.3 Syntax

```stata
lateffects ipwra     (ovar [omvarlist, omodel noconstant]) (tvar [tmvarlist, tmodel noconstant]) (iv [ivvarlist, ivmodel noconstant]) [if] [in] [weight] [, options]
lateffects kappa     (ovar) (tvar) (iv [ivvarlist, ivmodel noconstant]) [if] [in] [weight] [, options]
lateffects balancing (ovar) (tvar) (iv [ivvarlist, ivmodel noconstant]) [if] [in] [weight] [, options]
```
- `iv` = a **binary instrumental variable indicating treatment assignment**; `ivvarlist` = covariates for the
  **instrument propensity-score model**.
- ⚠️ **`kappa` and `balancing` model ONLY the instrument** — no outcome or treatment covariates.

| `omodel` (ipwra only) | | `tmodel` (ipwra only) | | `ivmodel` | |
|---|---|---|---|---|---|
| `linear` | **default** | `logit` | **default** | `logit` | **default** |
| `logit` | logistic | `probit` | | `probit` | |
| `probit` | | | | | |
| `poisson` | count | | | | |
| `flogit` | fractional logistic | | | | |
| `fprobit` | fractional probit | | | | |

**Options:** `vce(robust | cluster clustvar | bootstrap | jackknife)`; `level(#)`; `aequations`;
`display_options`; `maximize_options` (`iterate()`, `[no]log`, `from()`);
⚠️ **`pstolerance(#)` default `1e-5` — `lateffects` exits with an error if an estimated propensity score is
smaller than `#` OR LARGER THAN `1 − #`** (note the two-sided check, unlike `cate`/`eteffects`);
`osample(newvar)`; `coeflegend`.

Prefixes: `bayesboot`, `bootstrap`, `by`, `collect`, `jackknife`, `statsby`. `fweights`, `aweights`,
`iweights`, `pweights` allowed; not with `bootstrap`.

**Menu:** Statistics ▸ Causal inference/treatment effects ▸ {Continuous | Binary | Count | Fractional |
Nonnegative} outcomes ▸ Local average treatment effects.

## 21.4 Example — returns to schooling (Card 1995, `card95.dta`)

"Schooling is an individual choice that is not independent of unobservable characteristics that affect wages,
such as **ability**. In other words, schooling is endogenous." **Card (1995) proposes proximity to a four-year
college as an instrument**: it "affects wages only through the effect it has on schooling decisions … living
in a college town lowers the cost of attending college."

Data provided by **Słoczyński, Uysal, and Wooldridge (2025)**; National Longitudinal Survey of Young Men.
Treatment `somecol` (some post-secondary education), outcome `lwage` (log hourly wage), instrument `nearc4`
(lives near a four-year college). **N = 3,010.**

### Example 1 — kappa, no covariates
```stata
. use https://www.stata-press.com/data/r19/card95
. lateffects kappa (lwage) (somecol) (nearc4)
```
Estimator: Normalized kappa; Outcome model: **Weighted mean**; Treatment model: **Weighted mean**;
IV pscore model: Logit. *(With no covariates "the propensity score is just the mean of `nearc4`.")*

| | Coefficient | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| **LATE** `somecol` (Yes vs No) | **1.278672** | .2203624 | 5.80 | 0.000 | .8467691 – 1.710574 |

Interpretation: "for the complier subpopulation, we expect average log wages to be **1.28 higher** if everyone
has some college education than if no one has college education."

**Exact equivalence with 2SLS when there are no covariates:**
```stata
. ivregress 2sls lwage (somecol=nearc4), vce(robust)
⇒ somecol = 1.278672 (robust SE .2203624, z 5.80), _cons = 5.615699
   Wald chi2(1) = 33.67, Root MSE = .69383
```
**"As was demonstrated in Imbens and Angrist (1994) and Angrist, Imbens, and Rubin (1996), without covariates,
two-stage least squares IS LATE."**

### Example 1 continued — with covariates (Card's basic specification)

Covariates: `black`, `south`, `smsa`, `smsa66` (metropolitan area in the initial survey wave), `region`
(four US regions), and `exper` entering **quadratically**.
```stata
. lateffects kappa (lwage) (somecol) (nearc4 i.(black south smsa smsa66 region) c.exper##c.exper)
```
| | Coefficient | Robust SE | z | P>\|z\| | 95% CI |
|---|---|---|---|---|---|
| **LATE** `somecol` (Yes vs No) | **.3328798** | .2237742 | 1.49 | **0.137** | −.1057095 – .7714691 |

⚠️⚠️ **The headline lesson:** "If we had used two-stage least squares, the coefficient associated with
`somecol` would be **0.69**, which, given the presence of covariates, **cannot be interpreted as a LATE**.
Also, the confidence interval for the LATE parameter in the `lateffects` results **includes 0, which would not
be the case if we had fit the model using `ivregress`.**" — The substantive conclusion reverses.

### Example 2 — Verifying model assumptions

```stata
. latebalance summarize
Covariate balance summary
```
| Number of observations | Raw | Weighted |
|---|---|---|
| Total | 3,010 | 3,010 |
| Assigned to treatment | 2,053 | **1,515.395** |
| Assigned to control | 957 | **1,494.605** |

| Covariate | Std. diff. Raw | Std. diff. Weighted | Var. ratio Raw | Var. ratio Weighted |
|---|---|---|---|---|
| black (Yes) | −.1586972 | .0275062 | .8277845 | 1.037878 |
| south (Yes) | −.484023 | −.0130109 | .8972617 | .995531 |
| smsa (Yes) | .7722047 | −.0029765 | .5854675 | 1.002687 |
| smsa66 (Yes) | 1.079367 | −.0064253 | .7272248 | 1.003921 |
| region Midwest | .0797295 | −.0076143 | 1.094144 | .9917265 |
| region South | −.5598127 | .002059 | .9172754 | 1.000646 |
| region West | .1599008 | .0599971 | 1.501104 | 1.169778 |
| exper | −.1312633 | −.0373534 | .9005343 | 1.038114 |
| exper#exper | −.134808 | −.0248842 | .7968106 | 1.008667 |

**Reading rule:** "**If the instrument propensity-score weights have balanced the distributions of our
covariates, their weighted mean differences should be close to 0 and their weighted variance ratios should be
close to 1.** The table at the top additionally reports the treated and control sample sizes, **which should be
similar after weighting.**" (2,053 / 957 raw → 1,515 / 1,495 weighted.)

```stata
. latebalance density exper     // "Balance plot": Raw panel vs Weighted panel, densities by assignment
. lateoverlap                   // densities of the propensity score for nearc4
```
Overlap reading: "A violation of the overlap assumption would be reflected in a plot where **observations are
bunched toward 0, or toward 1, or toward both extremes, with few treated and control observations sharing the
same regions of the support.**"

## 21.5 Methods and formulas

All three estimators **use `gmm` to obtain correct standard errors** because "the estimators of the LATE …
are functions of estimates themselves."

Instrument propensity score `G(x_zi, γ̂) = P̂(z_i = 1 | x_zi) ≡ G_{1i}`; `1 − G(x_zi, γ̂) ≡ G_{0i}`.
Estimated by probit/logit for **IPWRA and kappa**, and by a **covariate-balancing propensity score** for
**balancing**.

**IPWRA estimator — five steps:**
1. `P̂(d_i = 1 | x_di, z = 0)` **using weights `1/G_{0i}`** ⇒ `Λ_{0i}`.
2. `P̂(d_i = 1 | x_di, z = 1)` **using weights `1/G_{1i}`** ⇒ `Λ_{1i}`.
3. `Ê(y_i | x_yi, z = 0)` using weights `1/G_{0i}` ⇒ `m_{0i}`.
4. `Ê(y_i | x_yi, z = 1)` using weights `1/G_{1i}` ⇒ `m_{1i}`.
5. ```
   τ̂_LATE = { n⁻¹·Σ_i (m_{1i} − m_{0i}) } / { n⁻¹·Σ_i (Λ_{1i} − Λ_{0i}) }
   ```

**Normalized kappa estimator:**
```
              (Σ_i z_i/G_{1i})⁻¹·Σ_i y_i·z_i/G_{1i}  −  (Σ_i (1−z_i)/G_{0i})⁻¹·Σ_i y_i·(1−z_i)/G_{0i}
τ̂_LATE =  ────────────────────────────────────────────────────────────────────────────────────────────
              (Σ_i z_i/G_{1i})⁻¹·Σ_i d_i·z_i/G_{1i}  −  (Σ_i (1−z_i)/G_{0i})⁻¹·Σ_i d_i·(1−z_i)/G_{0i}
```
(The `(Σ …)⁻¹` factors are what makes it **"normalized"**.)

**Normalized covariate-balancing estimator:** the **same formula as normalized kappa**, but the instrument
propensity scores solve the sample analog of
```
E[ d·x_z / G(x_z γ)  −  (1 − d)·x_z / {1 − G(x_z γ)} ] = 0
```

## 21.6 Acknowledgments and references

StataCorp thanks **Derya Uysal** (University of Munich) for her presentation *Abadie's kappa and weighting
estimators of the local average treatment effect* at the **Stata Economics Virtual Symposium of 2023**, and
**Tymon Słoczyński** (Brandeis), Derya Uysal, and **Jeffrey M. Wooldridge** for their **`kappalate`** command.

**Angrist, Imbens & Rubin (1996, JASA 91:444–455, "Identification of causal effects using instrumental
variables")**; Angrist & Pischke (2009, 2015); **Blandhol, Bonney, Mogstad & Torgovitsky (2022, NBER WP 29709,
"When is TSLS actually LATE?")**; **Card (1995, "Using geographic variation in college proximity to estimate
the return to schooling")**; **Imbens & Angrist (1994, *Econometrica* 62:467–475)**; Imbens & Rubin (2015);
**Słoczyński (2020, "When should we (not) interpret linear IV estimands as LATE")**;
**Słoczyński, Uysal & Wooldridge (2022, IZA DP 15727; 2025, *JBES* 43:164–177, "Abadie's kappa and weighting
estimators of the local average treatment effect")**.

---

# 22. `lateffects postestimation` ⁺
*(pp. 307–309)*

Of special interest: **`lateoverlap`** (overlap plots), **`latebalance`** (check covariate balance),
**`estat compliers`** (covariate averages for compliers).
Standard: `estat summarize`, `estat vce`, `estimates`, `etable`, `lincom`, `nlcom`, `predictnl`, `test`,
`testnl`.

## 22.1 `estat compliers`

```stata
estat compliers [lateffectsvarlist] [, genkappa(newvar)]
```
Estimates "the means of covariates used to estimate a LATE **alongside the mean of those same covariates for
the complier subpopulation**." `genkappa(newvar)` saves the weights — **"also known as kappa weights or
Abadie's kappa."**

Why it matters: **"Given that we are estimating a treatment effect for compliers, we would like to know how
compliers compare with the population."** And: "As shown by **Abadie (2003)**, we can use the kappa weights to
**characterize features other than the mean** for the compliers subpopulation. Thus, the kappa weights are an
object of interest in their own right."

**Methods and formulas.** Column 1 = covariate means; column 2 = complier means, an estimator of
```
E(κ_i · x_ik) / E(κ_i)
```
with expectations replaced by sample averages and
```
κ_i = 1 − d_i·(1 − z_i)/{1 − p(z_i = 1|x_zi)} − (1 − d_i)·z_i/p(z_i = 1|x_zi)
```
where `p(z_i = 1|x_zi)` is replaced by the logistic or probit propensity-score estimate used during estimation.

**Stored results:** `r(kappa)` — matrix of covariate means and complier covariate means.
**Reference:** Abadie (2003, *J. Econometrics* 113:231–263, "Semiparametric instrumental variable estimation of
treatment response models").

---

# 23. `lateoverlap` — Overlap plots ⁺
*(pp. 310–313)*

Plots the **estimated densities of the probability of getting each treatment-assignment level** after
`lateffects`, to check the overlap assumption ("each individual has a positive probability of receiving each
treatment-assignment level").

```stata
lateoverlap [, treat_options kden_options]
```

| Option | Notes |
|---|---|
| `ptlevel(treat_level)` | which level's predicted probabilities to compute; **default = the FIRST treatment-assignment level** |
| `tlevels(treatments)` | which observations to obtain predictions for; **default all**; space-delimited list |
| `nolabel` | use values, not value labels, in legend and axis titles |
| `kernel(kernel)` | **default `triangle`**; also `epanechnikov`, `epan2`, `biweight`, `cosine`, `gaussian`, `parzen`, `rectangle` |
| `n(#)` | number of evaluation points; **default `e(N)`**, the estimation sample size |
| `bwidth(#)` | half-width of the kernel |
| `at(var_x)` | evaluate the density at the values in `var_x` — "allows you to more easily obtain density estimates for different variables or different subsamples … and then overlay the estimated densities for comparison" |
| `line#opts(cline_options)`, `addplot(plot)`, `twoway_options` | rendering |

Example of the two options together:
```stata
. lateoverlap, ptlevel(1) tlevels(0 1)
```
"says to predict the probability of getting treatment-assignment level 1 **for those subjects who actually
obtained treatment-assignment levels 0 or 1**."

⚠️ **On the default bandwidth:** "If `bwidth()` is not specified, the 'optimal' width is calculated and used
… The optimal width is the width that would minimize the mean integrated squared error **if the data were
Gaussian and a Gaussian kernel were used**, so it is **not optimal in any global sense**. In fact, **for
multimodal and highly skewed densities, this width is usually too wide and oversmooths the density**
(Silverman 1986)."

**Interpretation.** "The overlap assumption is satisfied when there is a chance of seeing observations in both
the control and the treatment-assignment groups at each combination of covariate values." Intuition for the
failure: "when the overlap assumption is violated, we cannot predict, or otherwise account for, the unobserved
outcomes for some units — specifically, for units **assigned to treatment with characteristics that are absent
in the control group** and for units **assigned to control with characteristics that cannot be found in the
treated group**."
⚠️ **"There is evidence that the overlap assumption is violated when an estimated density has too much mass
around 0 or 1; see Busso, DiNardo, and McCrary (2014). An implication … is that when the overlap assumption is
violated, the estimated densities will have relatively little mass in the regions in which they overlap."**

**Stored results:** `r(bwidth_j)`, `r(n_j)`, `r(scale_j)` (density bin width) per treatment-assignment level
`j`; `r(kernel)`.

**References:** Busso, DiNardo & McCrary (2014, *ReStat* 96:885–897); Silverman (1986) *Density Estimation for
Statistics and Data Analysis*.

---

# 24. `mediate intro` — Introduction to causal mediation analysis
*(pp. 314–328)*

## 24.1 What causal mediation adds

"Causal inference aims to estimate the causal effect of a treatment on an outcome. Causal mediation analysis
further explores the causal effect **by evaluating how that effect may arise**. In particular, the total effect
can be decomposed into a direct effect and one or more indirect effects. An **indirect effect** is an effect in
which the treatment leads to a change in an intervening variable, a **mediator**, and that change then leads to
a change in an outcome."

Running example: does **exercise** (`T`) improve **well-being** (`Y`)? "a question that we cannot answer
empirically with our simple causal model is **why** exercise may increase well-being."

| Figure | Model | What it buys |
|---|---|---|
| 1 | `T → Y` | total effect only |
| 2 | `T → M → Y` | all effect runs through the mediator |
| 3 | `T → M → Y` **plus** `T → Y` | **the classical mediation model** — total effect decomposed into direct + indirect |
| 4 | `T → M₁ → Y`, `T → M₂ → Y`, `T → Y` | **parallel mediators** — neither mediator predicts the other |
| 5 | Figure 4 **plus `M₁ → M₂`** | **sequential mediators** |

With sequential mediators there are **four path-specific effects**: the direct effect `T → Y` (not mediated by
either), one through `M₁` alone, one through `M₂` alone, and one through **both** `M₁` and `M₂`.
**"These four effects combined will sum to the total causal effect."**

## 24.2 Two approaches to mediation analysis

**(1) The classical approach (Baron and Kenny 1986).** Fit two linear regressions — one for `M`, one for `Y` —
and compute direct, indirect, and total effects **as functions of the coefficients**. Can be simplified by
fitting both simultaneously with **`sem`** (see `[SEM] Example 42g`), then **`estat teffects`** for the
decomposition; with two parallel/sequential mediators, `sem` + `estat teffects` + `nlcom`.
⚠️ **"Note that this classical approach relies on the specification of a particular model at the outset of the
process."**

**(2) The potential-outcomes approach — what `mediate` implements.** "The effects are defined in a
**model-free** manner, so the researcher can select an estimation method that is appropriate for his or her
data and then compute estimates of the effects of interest." It "**commonly allows the mediator and the
treatment to interact; thus, we do not assume that the effect of a mediator on the outcome is the same for the
treated and untreated groups.**" The total effect can be decomposed **in multiple ways**.

⚠️ **Bridge between the two:** "**When the outcome and the mediators are modeled using LINEAR regression and
there is NO treatment–mediator interaction (and no mediator–mediator interaction in the two-mediator case), the
classical approach and causal mediation via the potential-outcomes framework will lead to the SAME results.**"

## 24.3 The six-step workflow

1. Specify your research question.
2. Identify the treatment, mediators, and outcome.
3. **Determine which effect decomposition or decompositions can answer your research question.**
4. Evaluate whether assumptions for causal interpretation are appropriate.
5. Select a method for estimating the causal effects.
6. Interpret the results.

## 24.4 One mediator — potential-outcome means and the two decompositions

```stata
. mediate (y) (m) (t), pomeans
Causal mediation analysis      N = 2,000
Outcome model: Linear   Mediator model: Linear   Mediator variable: m   Treatment type: Binary
```
| POmeans | Coefficient | Robust SE | z | 95% CI |
|---|---|---|---|---|
| **Y0M0** | 31.04239 | .2603784 | 119.22 | 30.53205 – 31.55272 |
| **Y1M0** | 29.7409 | .242952 | 122.41 | 29.26473 – 30.21708 |
| **Y0M1** | 26.95702 | .1644953 | 163.88 | 26.63462 – 27.27943 |
| **Y1M1** | 26.2634 | .1281546 | 204.94 | 26.01222 – 26.51458 |

*Note: Outcome equation includes treatment-mediator interaction.*

**Notation:** `Y0` = outcome with treatment set to 0; `M0` = mediator set to the value that would occur when
treatment is 0. So `Y0M0` = everyone untreated; `Y1M1` = everyone treated.
⚠️ **`Y1M0` and `Y0M1` are the CROSS-WORLD potential-outcome means:** `Y1M0` is the expected outcome when
everyone is treated **but counterfactually experiences the mediator value associated with being untreated**;
`Y0M1` is the reverse.

**Default output — the first decomposition:**
```stata
. mediate (y) (m) (t)
```
| Effect | Coefficient | Robust SE | z | 95% CI |
|---|---|---|---|---|
| **NIE** `t` (Yes vs No) | −3.477502 | .2286525 | −15.21 | −3.925653 – −3.029352 |
| **NDE** `t` (Yes vs No) | −1.301482 | .1701042 | −7.65 | −1.63488 – −.9680837 |
| **TE** `t` (Yes vs No) | −4.778984 | .287326 | −16.63 | −5.342133 – −4.215836 |

- **TE** = `Y1M1 − Y0M0` — "It has the same interpretation as an average treatment effect."
- **NIE** = natural indirect effect, **"sometimes called the TOTAL natural indirect effect"** — the portion of
  the total effect attributable to `t → m → y`.
- **NDE** = natural direct effect, **"sometimes called the PURE natural direct effect"** — the portion not
  attributed to mediation through `m`.
- **TE = NIE + NDE.** Here the indirect effect is larger in absolute value, "accounting for over half of the
  total effect."

**Second decomposition:**
```stata
. mediate (y) (m) (t), pnie tnde te
```
| Effect | Coefficient | Robust SE | z | 95% CI |
|---|---|---|---|---|
| **PNIE** `t` (Yes vs No) | −4.085363 | .2791863 | −14.63 | −4.632558 – −3.538168 |
| **TNDE** `t` (Yes vs No) | −.6936208 | .1656556 | −4.19 | −1.0183 – −.3689417 |
| **TE** | −4.778984 | .287326 | −16.63 | −5.342133 – −4.215836 |

⚠️⚠️ **The key methodological point — where the interaction goes.** Because the treatment and mediator interact,
there are **two ways to split the total effect**:

| Decomposition | Interaction is bundled into… | **Nguyen, Schmid & Stuart (2021) recommend when…** |
|---|---|---|
| **NIE + NDE** (default) | the **indirect** effect (direct effect isolated) | "the researcher **assumes a direct effect exists** and is questioning whether **any mediation effect via `m`** exists" |
| **PNIE + TNDE** | the **direct** effect (indirect effect isolated) | "the researcher **assumes that there is a mediating effect via `m`** and is questioning whether **any additional effects** exist" |

⚠️ **"When the research question does not make a prior assumption about a direct or indirect effect, Nguyen,
Schmid, and Stuart (2021) note that BOTH of these decompositions can be reported to characterize the mediating
effects."**

**Controlled direct effect** — "what the direct effect would be if the mediator is set to a specific value":
```stata
. estat cde, mvalue(5)
Controlled direct effect   N = 2,000   Mediator variable: m   Mediator value = 5
⇒ t (Yes vs No) CDE = −2.876864, Delta-method SE .4969117, z −5.79, 95% CI −3.850793 – −1.902935
```
*(Note: `estat cde` uses **delta-method** standard errors, not robust.)*

**Assumptions required.** "we assume that there is **no unobserved confounding in the treatment–outcome
relationship, in the mediator–outcome relationship, or in the treatment–mediator relationship**. In addition,
we assume there are **no confounders in the mediator–outcome relationship that are CAUSED BY THE TREATMENT**."
*(That last one is the distinctively hard mediation assumption.)*

## 24.5 Two parallel mediators — 8 POmeans, 6 decompositions

```stata
. mediate (y) (m2) (m1) (t), tinteraction minteraction pomeans
Mediation type: Parallel   Mediator 1: m1   Mediator 2: m2   Treatment type: Binary
```
**Eight** potential-outcome means, labelled by three digits — ⚠️ **"The first number corresponds to `y`, the
second to `m1`, and the third to `m2`, where 0 corresponds to untreated and 1 corresponds to treated in each of
these positions."** So `001` = everyone untreated, `m1` at its untreated value, `m2` at its treated value.

| POmean | Coefficient | Robust SE | z |
|---|---|---|---|
| 000 | 31.64364 | .3251299 | 97.33 |
| 001 | 31.4691 | .4037414 | 77.94 |
| 010 | 28.3664 | .1809759 | 156.74 |
| 011 | 28.07937 | .16393 | 171.29 |
| 100 | 29.89799 | .3377696 | 88.52 |
| 101 | 29.66508 | .372723 | 79.59 |
| 110 | 26.91666 | .2504554 | 107.47 |
| 111 | 26.44074 | .1378333 | 191.83 |

Effects (`tinteraction minteraction`, the most flexible parallel model):

| Section | Index | Coefficient | Robust SE | z | P>\|z\| |
|---|---|---|---|---|---|
| **NDE** | 00 | −1.745654 | .1767601 | −9.88 | 0.000 |
| | 10 | −1.449735 | .2693148 | −5.38 | 0.000 |
| | 01 | −1.804018 | .2952766 | −6.11 | 0.000 |
| | 11 | −1.638622 | .139265 | −11.77 | 0.000 |
| **NIE1** | 00 | −3.277243 | .3619214 | −9.06 | 0.000 |
| | 10 | −2.981325 | .3508021 | −8.50 | 0.000 |
| | 01 | −3.389729 | .3789566 | −8.94 | 0.000 |
| | 11 | −3.224333 | .4005567 | −8.05 | 0.000 |
| **NIE2** | 00 | −.174545 | .1703176 | −1.02 | 0.305 |
| | 10 | −.2329098 | .2139202 | −1.09 | 0.276 |
| | 01 | −.2870311 | .1642122 | −1.75 | 0.080 |
| | 11 | −.4759182 | .2112993 | −2.25 | 0.024 |
| **TE** | `t` (Yes vs No) | −5.202896 | .3531395 | −14.73 | 0.000 |

⚠️ **"there are SIX possible ways to decompose the total effect into a direct effect, an indirect effect
through `m1`, and an indirect effect through `m2`."** The `00` NDE is "the estimated direct effect when both
mediators are at their values associated with being untreated"; the `00` NIE1 is "the effect via `m1` if
everyone was untreated and if `m2` is set to its value associated with being untreated."

```stata
. estat cde, mvalue(m1=3 m2=5)
⇒ t (Yes vs No) CDE = −1.485701, Delta-method SE .7919253, z −1.88, P>|z| 0.061
```

## 24.6 Two sequential mediators — 16 POmeans, 24 decompositions

```stata
. mediate (y) (m2) (m1) (t), sequential tinteraction minteraction meqtinteraction pomeans
Mediation type: Sequential
```
⚠️ **The most flexible sequential model** "allows for interactions between the treatment and mediators AND
between the mediators in the OUTCOME equation, AND allows for an interaction between the treatment and the
first mediator in the equation for the SECOND mediator" (`meqtinteraction`).

**Sixteen** POmeans, four-digit labels from `0000` (everyone untreated) to `1111` (everyone treated):
0000 = 31.30634, 0001 = 31.20478, 0010 = 31.2244, 0011 = 31.11898, 0100 = 28.0291, 0101 = 27.86208,
0110 = 27.90262, 0111 = 27.72925, 1000 = 29.16931, 1001 = 29.03378, 1010 = 29.04938, 1011 = 28.9087,
1100 = 26.18799, 1101 = 25.91105, 1110 = 25.97183, 1111 = 25.68436.

Effects — **8 of each type**:

| Section | Range of estimates |
|---|---|
| **NDE** | −1.841115 (100) to −2.210278 (011) |
| **NIE1** (through `m1` alone) | −2.981325 (100) to −3.389729 (011) |
| **NIE2** (through `m2` alone) | −.0819393 (000) to −.2266847 (111) |
| **NIE12** (through **both**, sequentially) | −.101568 (000) to −.2874664 (111) |
| **TE** | **−5.62198** (SE .452873, z −12.41) |

⚠️ **"There are 24 possible ways to decompose the total effect into one direct effect, one indirect effect
through `m1`, one indirect effect through `m2`, and one indirect effect through `m1` and `m2`."**
Substantive read: "the largest proportion of the total effect can be attributed to the indirect effect through
`m1` alone."

### Mediator-specific (MS) effects — a coarser decomposition

"if we wanted to focus on the effect through `m1` alone and on any effect that involves `m2`, we could estimate
**mediator-specific natural effects** which isolate the effect through `m1` and **combine the effects through
`m2` alone with those through both `m1` and `m2`**. This decomposition is known as **type-1 mediator-specific
effects**":
```stata
. mediate (y) (m2) (m1) (t), sequential tinteraction minteraction meqtinteraction mseffects(m1)
MS effects: Type 1
```
| Section | Index | Coefficient | Robust SE | z | P>\|z\| |
|---|---|---|---|---|---|
| **MS-NDE** | 00 | −2.137034 | .1755708 | −12.17 | 0.000 |
| | 01 | −2.210278 | .284549 | −7.77 | 0.000 |
| | 10 | −1.841115 | .2914441 | −6.32 | 0.000 |
| | 11 | −2.044882 | .1971614 | −10.37 | 0.000 |
| **MS-NIE1** | 00 | −3.277243 | .3619214 | −9.06 | 0.000 |
| | 01 | −3.389729 | .3789566 | −8.94 | 0.000 |
| | 10 | −2.981325 | .3508021 | −8.50 | 0.000 |
| | 11 | −3.224333 | .4005567 | −8.05 | 0.000 |
| **MS-NIE2** | 00 | −.1873689 | .1647989 | −1.14 | 0.256 |
| | 01 | −.299855 | .1591053 | −1.88 | 0.059 |
| | 10 | −.2606136 | .218082 | −1.20 | 0.232 |
| | 11 | −.5036221 | .2198351 | −2.29 | 0.022 |
| **TE** | | −5.62198 | .452873 | −12.41 | 0.000 |

**Four** estimates of each instead of eight. `MS-NIE2` collects **both pathways involving `m2`**.
**`mseffects(m2)` gives "type-2" mediator-specific effects**, isolating the pathway through `m2` alone.

⚠️ **Complexity management:** "This complexity is reduced as we allow for less flexibility by **omitting
interactions** in our models or when the mediators are **parallel rather than sequential**."

## 24.7 References

**Baron & Kenny (1986, *J. Personality and Social Psychology* 51:1173–1182, "The moderator–mediator variable
distinction …")**; **Nguyen, Schmid & Stuart (2021, *Psychological Methods* 26:255–271, "Clarifying causal
mediation analysis for the applied researcher: Defining effects based on what we want to learn")**.

---

# 25. `mediate` — Causal mediation analysis (one mediator)
*(pp. 329–368)*

## 25.1 Description and syntax

Outcome and mediator may be **continuous, binary, or count**. Treatment may be **binary, multivalued, or
continuous**.

```stata
mediate (ovar  [omvarlist, omodel noconstant])
        (mvar  [mmvarlist, mmodel noconstant])
        (tvar  [, continuous(numlist)]) [if] [in] [weight] [, stat options]
```

| `omodel` / `mmodel` | Meaning |
|---|---|
| `linear` | **default** |
| `expmean` | exponential-mean model |
| `logit` | logistic regression |
| `probit` | probit regression |
| `poisson` | Poisson |

⚠️ **"The `logit` OUTCOME model may not be combined with the `linear` or `expmean` MEDIATOR model; `probit`
rather than `logit` may be used in these cases."**

**`stat` — the five effects under two naming schemes**

| Pearl's labeling | ATE labeling | Definition |
|---|---|---|
| `nie` | `aite` | natural indirect effect / average indirect treatment effect |
| `nde` | `adte` | natural direct effect / average direct treatment effect |
| `te` | `ate` | total effect / total average treatment effect |
| `pnie` | `aitec` | pure natural indirect effect / average indirect treatment effect **with respect to controls** |
| `tnde` | `adtet` | total natural direct effect / average direct treatment effect **with respect to the treated** |

Plus `pomeans` (potential-outcome means) and `all`.
**Default: `nie nde te`.** `all` ≡ `nie nde te pnie tnde pomeans` (or the ATE synonyms with `ateterms`).

**Options**

| Option | Notes |
|---|---|
| `continuous(numlist)` | declares the treatment continuous; the values at which POmeans are evaluated. **The FIRST value in the list is taken as the control.** |
| `nointeraction` | exclude the treatment×mediator interaction. **By default the model INCLUDES it.** |
| `control(# \| label)` | which level of `tvar` is the control; **default = the first treatment level**. ⚠️ **May not be specified with continuous treatments.** |
| `vce()` | `robust`, `cluster clustvar`, `bootstrap`, `jackknife` |
| `nose` | suppress the VCE and standard errors |
| `level(#)`, `ateterms`, `aequations`, `nolegend`, `display_options` | ⚠️ **`ateterms` is strictly a labeling option and "may not be specified on replay."** `aequations` shows the outcome- and mediator-model estimates (hidden by default). |
| `optimization_options` | `conv_maxiter()` (**default `set maxiter`, i.e. 300**), `conv_ptol()` (**default 1e-6**), `conv_vtol()` (**default 1e-7**), `tracelevel()` (`none`, `value`, `tolerance`, `step`, `params`, `gradient`), `[no]log` |
| `force` | ⚠️ **allow more than 10 treatment groups. "By default, only 10 groups are allowed for multivalued treatments. Do NOT use the `force` option if the treatment is continuous; instead, use the `continuous()` option."** |
| `coeflegend` | — |

Prefixes: `bayesboot`, `bootstrap`, `by`, `collect`, `jackknife`, `statsby`. `pweights`, `fweights`,
`iweights` allowed; not with `bootstrap`.

**Remarks section headings (12 worked examples):** Introduction (Research questions · Potential outcomes and
effect decompositions · Evaluating assumptions for causal inference · Estimation of effects) · Technical
overview (Mediation analysis in the potential-outcomes framework · Total, direct, and indirect effects ·
Comparison of potential outcomes and classical mediation analysis · Accounting for treatment–mediator
interaction · Assumptions for causal identification) · Examples 1–12: (1) simple model, (2) covariates +
relaxing no-interaction, (3) alternative naming, (4) binary mediator, (5) binary outcome, (6) binary mediator
**and** binary outcome, (7) count mediator, (8) exponential-mean outcome, (9) multivalued treatment,
(10) continuous treatment, (11) controlled direct effects, (12) effects on different scales.

## 25.2 The algebra that connects causal mediation to Baron–Kenny

**No interaction.** With `Y_i = β₀ + β₁M_i + β₂T_i + ε_i` and `M_i = α₀ + α₁T_i + ν_i`:
```
E[Y_i(1, M_i(1))] = β₀ + β₁α₀ + β₁α₁ + β₂
E[Y_i(1, M_i(0))] = β₀ + β₁α₀ + β₂
δ(1) = β₁·α₁
```
⚠️ **"In this case of a linear model, the indirect treatment effect is the PRODUCT of the treatment coefficient
from the mediator equation and the mediator coefficient from the outcome equation. This is congruent with the
indirect effect definition in the PRODUCT-OF-COEFFICIENTS method for mediation as proposed by the classical
mediation literature; see Baron and Kenny (1986)."**

**With a treatment–mediator interaction.** `Y_i = β₀ + β₁M_i + β₂T_i + β₃M_iT_i + ε_i`. Reduced form:
```
E[Y_i | M_i, T_i] = β₀ + β₂T_i + (β₁ + β₃T_i)(α₀ + α₁T_i)
E[Y_i(1, M_i(1))] = β₀ + β₂ + (β₁ + β₃)(α₀ + α₁)
E[Y_i(1, M_i(0))] = β₀ + β₂ + (β₁ + β₃)·α₀
⇒ NIE = (β₁ + β₃)·α₁
```
⚠️ **"Without the interaction, `δ(0) = δ(1)`. When we allow an interaction, `δ(0) ≠ δ(1)`. Now we have TWO
indirect effects, one with respect to treatment [`δ(1)` = NIE] and one with respect to controls
[`δ(0)` = PNIE]"** — and correspondingly two direct effects, NDE and TNDE. **Both decompositions
(NIE + NDE and PNIE + TNDE) sum to the same TE.**

## 25.3 Assumptions for causal identification

Nonmediation baseline — **conditional independence / conditional ignorability / unconfoundedness / selection on
observables** (Imbens 2004): `Y_i(t) ⟂ T_i | X_i`. "Intuitively, we have a model that resembles an experiment
once we account for observable characteristics."

⚠️ **In the mediation case there is an ADDITIONAL selection process, because "'selection' into the mediator is
also typically not based on random assignment."** This yields **two** conditional independence assumptions:
```
{ Y_i[t,m], M_i(t′) } ⟂ T_i | X_i = x
  Y_i[t,m]            ⟂ M_i(t′) | T_i = t′, X_i = x
```
1. Treatment assignment is independent of potential outcomes **and potential mediators**, given observed
   (pretreatment) covariates.
2. Potential mediators are independent of the potential outcomes, given the observed treatment and observed
   (pretreatment) covariates.

**"Because these assumptions are being made sequentially, this has also been coined the SEQUENTIAL
IGNORABILITY assumption (Imai, Keele, and Tingley 2010)."**

**Overlap** extends too:
```
non-mediation:  0 < Pr(T_i = t | X_i = x),           t ∈ {0,1}
mediation:      0 < p(M_i(t) = m | T_i = t, X_i = x), t ∈ {0,1}
```
Plus **SUTVA** — "potential outcomes do not depend on treatments assigned to other individuals."

## 25.4 Methods and formulas

**Definitions** (binary `T_i`, `POM_{t,t′} ≡ E[Y_i(t, M_i(t′))]`):
```
NIE  ≡ E[ Y_i(1, M_i(1)) − Y_i(1, M_i(0)) ]
NDE  ≡ E[ Y_i(1, M_i(0)) − Y_i(0, M_i(0)) ]
PNIE ≡ E[ Y_i(0, M_i(1)) − Y_i(0, M_i(0)) ]
TNDE ≡ E[ Y_i(1, M_i(1)) − Y_i(0, M_i(1)) ]
TE   ≡ E[ Y_i(1, M_i(1)) − Y_i(0, M_i(0)) ]
```
Synonyms: AITE, ADTE, AITEC, ADTET, ATE.

**The identifying integral** (Imai, Keele, and Tingley 2010) — "a general, NONPARAMETRIC solution that applies
regardless of the underlying outcome and mediator models":
```
E[Y_i(t, M_i(t′)) | X_i = x] = ∫ E[Y_i | M_i = m, T_i = t, X_i = x] · dF[m | T_i = t′, X_i = x]      (1)
POM̂_{t,t′} = (1/N)·Σ_i Y_i(t, M_i(t′)) | X_i = x
```
⚠️ **`mediate` uses ANALYTICAL solutions of this integral for a variety of parametric outcome/mediator model
combinations.**

Index functions with `X_i = {W_i, Z_i}` (potentially overlapping covariate sets):
```
η_i^Y = β₀ + β₁T_i + β₂M_i + β₃T_iM_i + W_i·γ            (2)     [β₃ = 0 under nointeraction]
η_i^M = α₀ + α₁T_i + Z_i·ζ                                (3)
```
| Model | Link function |
|---|---|
| linear | `η_i` |
| exponential mean | `e^{η_i}` |
| Poisson | `e^{η_i}` |
| logit | `Π(η_i)` |
| probit | `Φ(η_i)` |

⚠️ **"all combinations … are allowed with the exception of logit outcome models in combination with linear or
exponential-mean mediator models."**

**Working quantities:**
```
ν_t  = β₀ + β₁t + W_i·γ           (t = counterfactual treatment in the OUTCOME equation)
ξ_t′ = α₀ + α₁t′ + Z_i·ζ          (t′ = counterfactual treatment in the MEDIATOR equation)
κ_t  = β₂ + β₃t
```

**Closed forms for `E[Y_i(t, M_i(t′))]`:**

| Outcome model | Mediator model | Formula |
|---|---|---|
| **linear** | any | `ν_t + Θ_m(ξ_t′)·κ_t` |
| **probit** | linear or expmean | `Φ[ (ν_t + Γ_m(ξ_t′)·κ_t) / √(1 + κ_t²·σ_m²) ]` |
| **probit or logit** | probit or logit | `Λ_y(ν_t + κ_t)·Λ_m(ξ_t′) + Λ_y(ν_t)·{1 − Λ_m(ξ_t′)}` |
| **expmean/Poisson** | linear or expmean | `exp{ ν_t + κ_t·Γ_m(ξ_t′) + (κ_t²·σ_m²)/2 }` |
| **expmean/Poisson** | probit or logit | `Λ_m(ξ_t′)·e^{ν_t + κ_t} + {1 − Λ_m(ξ_t′)}·e^{ν_t}` |
| **expmean, probit, or logit** | **Poisson** | `Σ_{j=0}^{K} Ψ_y(ν_t + κ_t·j)·e^{jξ_t′}·e^{−e^{ξ_t′}} / j!` |

where `Θ_m(·)` = identity (linear mediator) / `Φ` (probit) / `Π` (logit) / `exp` (expmean or Poisson);
`Γ_m(·)` = identity (linear) or `exp` (expmean); `σ_m²` = the mediator-model error variance;
`Λ_y`, `Λ_m` = `Φ` for probit and `Π` for logit; `Ψ_y(·)` = `exp` / `Φ` / `Π` for expmean / probit / logit
outcome models; `j` indexes the mediator counts.

⚠️ **Two subtleties the manual flags explicitly:**
- **"exponential mean and Poisson are synonyms when specifying the MEDIATOR model"** *in the linear-outcome
  case* — "notice, though, that this is **not necessarily the case for other model combinations**."
- **"unlike the case of the mediator model, Poisson and exponential mean ALWAYS refer to the same model"** for
  the **outcome** model.

**Estimation:** "`mediate` uses a **method of moments estimator, also known as an estimating equations
estimator**, to estimate all auxiliary and effect parameters as well as their variance–covariance matrix"
(underlying command: `gmm`).

### Effects on other scales

`estat rr` / `estat irr` — **ratios of potential-outcome means** (write `Y_tM_t′` for `E[Y_i(t, M_i(t′))]`):
```
NIE^RR  ≡ Y_1M_1 / Y_1M_0
NDE^RR  ≡ Y_1M_0 / Y_0M_0
PNIE^RR ≡ Y_0M_1 / Y_0M_0
TNDE^RR ≡ Y_1M_1 / Y_0M_1
TE^RR   ≡ Y_1M_1 / Y_0M_0
```
`estat or` — for logit/probit outcome models the `Y_tM_t′` are probabilities, so
```
NIE^OR  ≡ [Y_1M_1/(1 − Y_1M_1)] / [Y_1M_0/(1 − Y_1M_0)]
NDE^OR  ≡ [Y_1M_0/(1 − Y_1M_0)] / [Y_0M_0/(1 − Y_0M_0)]
PNIE^OR ≡ [Y_0M_1/(1 − Y_0M_1)] / [Y_0M_0/(1 − Y_0M_0)]
TNDE^OR ≡ [Y_1M_1/(1 − Y_1M_1)] / [Y_0M_1/(1 − Y_0M_1)]
TE^OR   ≡ [Y_1M_1/(1 − Y_1M_1)] / [Y_0M_0/(1 − Y_0M_0)]
```
⚠️⚠️ **"Notice that, with all three of these scales, the TOTAL EFFECT IS THE PRODUCT of direct and indirect
effects, rather than their SUM."**

### Controlled direct effects
CDEs "use **only the results of the outcome equation**." Potential outcomes are `Y_i(t | M_i = m)` rather than
`Y_i(t, M_i(t′))`. Writing `Y_tm`:
```
CDE(m)     ≡ Y_1m − Y_0m
CDE(m)^RR  ≡ Y_1m / Y_0m
CDE(m)^IRR ≡ Y_1m / Y_0m
CDE(m)^OR  ≡ [Y_1m/(1 − Y_1m)] / [Y_0m/(1 − Y_0m)]
```

## 25.5 Acknowledgments and references

Community-contributed causal-mediation commands acknowledged by StataCorp: **`paramed`** (Hanhua Liu, Richard
Emsley, Graham Dunn, Tyler VanderWeele, Linda Valeri); **`medeff`** (Raymond Hicks, Dustin Tingley);
**`rwrmed`** (Ariel Linden, Chuck Huber, Geoffrey T. Wodtke). `search causal mediation`.

Baron & Kenny (1986); Holland (1986); **Imai, Keele & Tingley (2010, *Psychological Methods* 15:309–334,
"A general approach to causal mediation analysis")**; **Imbens (2004, *ReStat* 86:4–29)**;
**Nguyen, Schmid, Ogburn & Stuart (2022, *J. Causal Inference* 10:246–279, "Clarifying causal mediation
analysis: Effect identification via three assumptions and five potential outcomes")**;
Nguyen, Schmid & Stuart (2021).

---

# 26. `mediate postestimation`
*(pp. 369–380)*

## 26.1 `predict`

```stata
predict [type] {stub* | newvar | newvars} [if] [in] [, effect_statistic tlevel(treat_level)]
predict [type] {stub* | newvar | newvars} [if] [in] [, po_statistic polevels(t,t′)]
predict [type] newvar [if] [in] [, fitted_statistic]
```

| `effect_statistic` | | | `po_statistic` | | `fitted_statistic` | |
|---|---|---|---|---|---|---|
| `nie` **(default)** | `ite` | | `cmean` | conditional mean at treatment levels | `xb` | linear prediction, outcome model |
| `nde` | `dte` | | | | `medxb` | linear prediction, mediator model |
| `te` | `tte` | | | | `mu` | expected values, outcome model |
| `pnie` | `itec` | | | | `medmu` | expected values, mediator model |
| `tnde` | `dtet` | | | | | |

⚠️ **Variable-count rules:**
- Without `tlevel()` and with only one new variable, effect statistics **assume `tlevel()` is the first
  noncontrol treatment level**. Otherwise specify **`t − 1`** new variables (`t` = number of treatment levels).
- Without `polevels()` and with one new variable, **`polevels(c,c)` is assumed**, `c` = the control group.
  Otherwise specify **`d`** new variables (`d` = number of potential outcomes).
- **One** new variable with a `fitted_statistic`.
- `polevels(t,t′)`: **"The first value, `t`, refers to the value that the treatment is set to in the OUTCOME
  equation; the second value, `t′`, refers to the value of the treatment in the MEDIATOR equation."**

## 26.2 `estat`

| Command | Purpose |
|---|---|
| `estat proportion` | the indirect effect **as a proportion of the total effect** |
| `estat cde` | controlled direct effects |
| `estat or` | effects on the **odds-ratio** scale — after `logit` or `probit` outcome model |
| `estat rr` | effects on the **risk-ratio** scale — after `logit` or `probit` outcome model |
| `estat irr` | effects on the **incidence-rate-ratio** scale — after `poisson` or `expmean` outcome model |
| `estat effectsplot` | plot the estimated effects — "**typically useful if there are more than two treatment groups** in the case of a multivalued treatment or if a continuous treatment is evaluated at more than two points" |

```stata
estat proportion [, level(#) percent force nolegend display_options]
estat cde, mvalue(numlist) [rr or irr level(#) contrast nolegend atmeans display_options]
estat or  [, level(#) nolegend display_options]
estat rr  [, ...]
estat irr [, ...]
estat effectsplot [, effectsplot_options]
```

**`estat proportion` options.** `percent` gives percentages instead of proportions.
⚠️ **`force` — "forces calculations to proceed in case of conflicting signs. By default, `estat proportion`
issues an ERROR MESSAGE if opposite signs among indirect, direct, and total effects are detected. In that case,
the result is typically NOT INTERPRETABLE in a meaningful way."**

**`estat cde` options.** **`mvalue(numlist)` is required**; ⚠️ **"If the causal mediation model contained a
continuous treatment variable, only a SINGLE value may be specified."**
`rr` / `or` (after logit or probit outcome) and `irr` (after poisson or expmean) rescale it.
`contrast` — differences of CDEs across mediator values, with the **base effect defined by the first value in
`mvalue()`**; **requires at least two evaluation points**.
⚠️ **`atmeans` evaluates the CDE at the means of the covariates. "By default, the counterfactual predictions
are AVERAGED OVER the covariates."**

⚠️ **`estat or`, `estat rr`, and `estat irr` REQUIRE estimation of potential-outcome means with `mediate`.
"If no potential-outcome means were estimated, `estat or`, `estat rr`, and `estat irr` will REFIT THE MODEL
IN THE BACKGROUND; the reestimation does not affect the results, but computation takes longer."**

**`estat effectsplot` options.** Effect selectors match the labeling scheme used in `mediate` —
`nie`/`nde`/`te`/`pnie`/`tnde` (Pearl) or `aite`/`adte`/`ate`/`aitec`/`adtet` (ATE). ⚠️ **"For these effects to
be plotted, they must be part of the model estimates. By default, `estat effectsplot` plots the effects
estimated in the previous `mediate` command."**
Plus `noci`, `plot_options`, `plot#opts()`, `recast(plottype)` (`scatter`, `line`, `connected`, `bar`, `area`,
`spike`, `dropline`, `dot`), `ciopts()`, `ci#opts()`, `recastci(plottype)` (`rarea`, `rbar`, `rspike`, `rcap`,
`rcapsym`, `rline`, `rconnected`, `rscatter`), `level(#)`, `addplot()`, `twoway_options`.

---

# 27. `mediate multiple` — Causal mediation analysis (two mediators) ⁺
*(pp. 381–424)*

## 27.1 Description

Two mediators, in one of two forms:
- **Parallel mediation model** — **no causal relationship between the mediators** (the default).
- **Sequential mediation model** — the mediators are **causally ordered, one predicting the other**.

"The natural direct and indirect effects reflect the **finest possible decomposition** of total effects into
their path-specific components. Because the number of effects is potentially large with two mediators,
`mediate` also offers **coarser decompositions**" (mediator-specific effects).

⚠️ **Restriction relative to the one-mediator version:** here **`ovar`, `mvar1`, and `mvar2` must all be
CONTINUOUS**, and `tvar` may be **binary or continuous** only (no multivalued treatment, no `omodel`/`mmodel`
choices).

## 27.2 Syntax

```stata
mediate (ovar  [omvarlist,   noconstant])
        (mvar2 [mmvarlist2,  noconstant])
        (mvar1 [mmvarlist1,  noconstant])
        (tvar  [, continuous(numlist)]) [if] [in] [weight] [, stat options]
```
⚠️ **Order matters: `mvar2` comes FIRST in the syntax and `mvar1` second**, but for sequential models
"**the mediators should be specified such that `mvar1` is assumed to predict `mvar2`**."

**`stat`:** `nie`, `nde`, `te`, `pomeans`. **Default `nie nde te`.**
⚠️ **"You may NOT specify `nie`, `nde`, or `te` in combination with `pomeans`."**

**Options**

| Option | Notes |
|---|---|
| `parallel` | **default** — no causal relationship between mediators |
| `sequential` | causal ordering among mediators |
| `tinteraction[(mvar1\|mvar2)]` | treatment×mediator interactions in the **outcome** model. **Naming one mediator restricts the interaction to that mediator; bare `tinteraction` includes BOTH.** |
| `minteraction` | mediator×mediator interaction in the outcome model. ⚠️ **"When `minteraction` is specified WITH `tinteraction`, the THREE-WAY interaction between the treatment and both mediators is ALSO included in the model for the outcome."** |
| `meqtinteraction` | treatment×first-mediator interaction **in the model for the SECOND mediator**. ⚠️ **Only with `sequential`.** |
| `mseffects(mvar1\|mvar2)` | mediator-specific natural effects. **`mvar1` ⇒ type-1; `mvar2` ⇒ type-2.** ⚠️ **Only with `sequential`.** |
| `control(# \| label)` | default = first treatment level; **not with continuous treatments** |
| `continuous(numlist)` | **first value is the control** |
| `vce()`, `nose`, `level(#)`, `aequations`, `nolegend`, `display_options`, `optimization_options`, `coeflegend` | as for one-mediator `mediate` (`conv_maxiter()` default 300, `conv_ptol()` 1e-6, `conv_vtol()` 1e-7) |

**Remarks headings:** Introduction · Sequential mediators · Modeling and estimation · Mediator-specific natural
effects · Parallel mediators · Identification assumptions · Examples.

**Covariate interactions** are added by hand in the outcome varlist, e.g.
```stata
mediate (y x1 x2 i.t#c.(x1 x2) c.m2#c.(x1 x2) c.m1#c.(x1 x2)) (m2 x1 x3) (m1 x1 x2 x3) (t), ///
        sequential tinteraction minteraction meqtinteraction
```

## 27.3 Methods and formulas

Derivations follow **Daniel et al. (2015)**.

**Potential-outcome means, causally ordered mediators:**
```
E( Y_i[ t, M_{i,1}(t′), M_{i,2}{t″, M_{i,1}(t‴)} ] )
```
— note **four** counterfactual treatment arguments. The identifying integral:
```
E(Y[t, M₁(t′), M₂{t″, M₁(t‴)}])
  = ∫∫∫∫ E(Y | X=x, T=t, M₁=m₁, M₂=m₂) · p(m₂|x,t″,m′₁) · p(m′₁|x,m₁,t″) · p(m₁|x,t′) · p(x) dm₂ dm′₁ dm₁ dx
```
**Without causal ordering** (parallel), it simplifies to `E[Y_i{t, M_{i,1}(t′), M_{i,2}(t″)}]` and
```
E[Y{t, M₁(t′), M₂(t″)}] = ∫∫∫ E[Y | X=x, T=t, M₁=m₁, M₂=m₂] · p(m₂|x,t″) · p(m₁|x,t′) · p(x) dm₂ dm₁ dx
```

⚠️ **"`mediate` uses a SYSTEM OF LINEAR EQUATIONS to approximate these integrals and estimate the
potential-outcome means."** The fully interacted sequential system (covariates suppressed):
```
Y_i    = β₀ + β₁T_i + β₂M_{i,1} + β₃M_{i,2} + β₄T_iM_{i,1} + β₅T_iM_{i,2} + β₆M_{i,1}M_{i,2} + β₇T_iM_{i,1}M_{i,2} + ε_{Y_i}
M_{i,2} = γ₀ + γ₁T_i + γ₂M_{i,1} + γ₃T_iM_{i,1} + ε_{M_{i,2}}
M_{i,1} = α₀ + α₁T_i + ε_{M_{i,1}}
```
Error terms `ε_Y`, `ε_{M₁}`, `ε_{M₂}` are **assumed independent**, mean zero, variances `σ_Y²`, `σ_{M₁}²`,
`σ_{M₂}²`. Substituting gives
```
E(Y[t, M₁(t′), M₂{t″, M₁(t‴)}])
  = β₀ + β₁t + (β₂ + β₄t)(α₀ + α₁t′)
  + (β₃ + β₅t)·[ γ₀ + γ₁t″ + (γ₂ + γ₃t″)(α₀ + α₁t‴) ]
  + (β₆ + β₇t)·[ (α₀ + α₁t′)·{ γ₀ + γ₁t″ + (γ₂ + γ₃t″)(α₀ + α₁t‴) } ]
  + (β₆ + β₇t)·(γ₂ + γ₃t″)·E( ε^{t′}_{M₁} · ε^{t‴}_{M₁} )                                    (2)
```
Estimates of `β`, `γ`, `α` come from **OLS**; `POM̂` is the sample average; effects are differences of POmeans.
Overall estimation is by a **method of moments / estimating equations estimator** (`gmm`).

### ⚠️⚠️ Sequential mediation sensitivity analysis — the ρ assumption

The last term of (2) contains `E(ε^{t′}_{M₁}·ε^{t‴}_{M₁})`, which must be computed **for sequential models
containing treatment–mediator AND mediator–mediator interactions**. Following Daniel et al. (2015), these
errors arise because `M₁(t)` is evaluated at different `t` when `t′ ≠ t‴`. With `t′ = 0`, `t‴ = 1`:
```
M₁(0) = α₀ + ε^{t′}_{M₁}
M₁(1) = α₀ + α₁ + ε^{t‴}_{M₁}
```
⚠️ **"Information about the residual covariance … is NOT AVAILABLE FROM THE DATA. Therefore, this conditional
correlation between `M₁(0)` and `M₁(1)` HAS TO BE SET BY ASSUMPTION."**
```
E(ε^{t′}_{M₁}·ε^{t‴}_{M₁}) = E(ε^{t′}_{M₁})·E(ε^{t‴}_{M₁}) + ρ·σ_{M₁^{t′}}·σ_{M₁^{t‴}}
```
By assumption `σ_{M₁^{t′}} = σ_{M₁^{t‴}}` and both expectations are 0. So
- **`ρ = 1` (perfect correlation)** ⇒ the term becomes **`σ_{M₁}²`**;
- **`ρ = 0` (independence)** ⇒ the term is **0**.

⚠️ **"`mediate` ASSUMES `ρ = 1` and replaces `E(ε^{t′}_{M₁}·ε^{t‴}_{M₁})` with `σ_{M₁}²`. The
`estat smsensitivity` postestimation command can be used to perform a sensitivity analysis where the value of
`ρ` can be varied between 0 and 1."** — *This is a hidden, untestable assumption baked into the default output;
always run the sensitivity analysis for interacted sequential models.*

### CDEs
"differences in potential-outcome means between treatments where the mediators are **fixed at certain values**
… require use of **only the outcome equation**":
```
CDE(m) = Y_i(1 | M_{1i} = m₁, M_{2i} = m₂) − Y_i(0 | M_{1i} = m₁, M_{2i} = m₂)
```
computed "by taking the **linear prediction of the outcome equation** while fixing `T` at 0 and 1 and the
mediator values at `m₁` and `m₂`."

**Reference:** **Daniel, De Stavola, Cousens & Vansteelandt (2015, *Biometrics* 71:1–14, "Causal mediation
analysis with multiple mediators")**. Also see `[SEM] sem`.

---

# 28. `mediate multiple postestimation` ⁺
*(pp. 425–431)*

Of special interest: **`estat cde`** (controlled direct effects) and **`estat smsensitivity`** (sequential
mediation sensitivity analysis). Standard: `estat summarize`, `estat vce`, `estimates`, `etable`, `lincom`,
`nlcom`, `predict`, `predictnl`, `test`, `testnl`.

## 28.1 `predict`

```stata
predict [type] {stub* | newvars} [if] [in] [, effect_statistic]
predict [type] newvar [if] [in] [, fitted_statistic]
```
| `effect_statistic` | | `fitted_statistic` | |
|---|---|---|---|
| `nie` | natural indirect effects — **the default** | `xb` | linear prediction, outcome model |
| `nde` | natural direct effects | `med1xb` | linear prediction, **first** mediator model |
| `te` | total effect | `med2xb` | linear prediction, **second** mediator model |
| `cmean` | conditional mean per potential outcome — `Y[t, M₁(t′), M₂{t″, M₁(t‴)}]` (sequential) or `Y{t, M₁(t′), M₂(t″)}` (parallel) | | |

⚠️ **You must supply one new variable per effect / potential outcome — or use the `stub*` wildcard, which
"will generate as many variables as needed."** One new variable with a `fitted_statistic`.

**Worked example (`qoflife.dta`, artificial quality-of-life data).**
```stata
. mediate (hrqol c.age##c.age) (depress age i.male) (physact age i.male) (arthritis), sequential
Mediation type: Sequential   Mediator 1: physact   Mediator 2: depress   Treatment type: Binary   N = 2,000
```
| Effect | `arthritis` (Yes vs No) | Robust SE | z | 95% CI |
|---|---|---|---|---|
| **NDE** | −2.487514 | .0581771 | −42.76 | −2.601539 – −2.373489 |
| **NIE1** | −2.075981 | .1567195 | −13.25 | −2.383146 – −1.768817 |
| **NIE2** | −.3989949 | .058067 | −6.87 | −.5128041 – −.2851858 |
| **NIE12** | −.5471164 | .060534 | −9.04 | −.6657608 – −.4284719 |
| **TE** | −5.509607 | .2237507 | −24.62 | −5.94815 – −5.071064 |

```stata
. predict nie_*
(option nie assumed; natural indirect effects)
. describe nie_*
   nie_1  NIE1,  arthritis: Yes vs No
   nie_2  NIE2,  arthritis: Yes vs No
   nie_3  NIE12, arthritis: Yes vs No
. predict nde, nde
. predict te, te
. summarize nie_* nde te
```
| Variable | Obs | Mean | Std. dev. | Min | Max |
|---|---|---|---|---|---|
| nie_1 | 2,000 | −2.075981 | 0 | −2.075981 | −2.075981 |
| nie_2 | 2,000 | −.3989949 | 0 | −.3989949 | −.3989949 |
| nie_3 | 2,000 | −.5471163 | 0 | −.5471163 | −.5471163 |
| nde | 2,000 | −2.487514 | 0 | −2.487514 | −2.487514 |
| te | 2,000 | −5.509607 | 0 | −5.509607 | −5.509607 |

The sample averages reproduce the `mediate` estimates exactly. ⚠️ **"In this case, the predictions are CONSTANT
because our model did not include any interactions."**

## 28.2 `estat cde`

```stata
estat cde, mvalue(mvaluespec) [level(#) contrast nolegend display_options]
```
⚠️ **`mvalue()` required.** "If the causal mediation model contained a continuous treatment variable, **only a
single value per mediator may be specified**."

`mvaluespec` may contain `(stat) varlist`, `varname = #`, or `varname = (numlist)`; `varname` must be one of the
mediators in the fitted model. `stat` may be `mean`, `median`, `p1`–`p99` (`p50` = median), `min`, `max`,
`zero`.

`contrast` — differences of CDEs across mediator values, base = **the first value PAIR** in `mvalue()`;
⚠️ **requires at least two evaluation points PER MEDIATOR.**

**Stored results:** `r(N)`; `r(title)`; `r(b)`, `r(V)`, `r(table)`, **`r(mvalues)`** (the mediator values at
which the CDEs were evaluated).

## 28.3 `estat smsensitivity`

```stata
estat smsensitivity [, rho(numlist) format(%fmt) nose]
```
- `rho(numlist)` — **the values of ρ at which to evaluate effects and potential-outcome means** (see the
  ρ-assumption discussion above; the estimation default is ρ = 1).
- `format(%fmt)` — display format for effects and standard errors.
- `nose` — ⚠️ **"`nose` is IMPLIED if the preceding specification of `mediate` was issued with the `nose`
  option."**

**Stored results:** `r(N)`, **`r(k_rho)`** (number of ρ evaluation points), `r(rho_#)`;
matrices `r(b_rho_#)`, `r(V_rho_#)`.

---

# 29–35. The `stteffects` family — Treatment effects for observational survival-time data
*(pp. 432–521)*

# 29. `stteffects` (dispatcher entry, p. 432)

```stata
stteffects subcommand ... [, options]
```
| subcommand | Estimator |
|---|---|
| `ra` | regression adjustment |
| `ipw` | inverse-probability weighting |
| `ipwra` | inverse-probability-weighted regression adjustment |
| `wra` | weighted regression adjustment |

# 30. `stteffects intro` *(pp. 433–452)*

## 30.1 Why ATE rather than hazard ratio

Motivating question: "**Does smoking decrease the time to a second heart attack in the population of women
aged 45–55 who have had one heart attack?**" Three features: (1) **for ethical reasons the data will be
observational**; (2) it is **time-to-event data** — nonnegative and frequently right-censored; (3) practitioners
want the effect **in easy-to-understand units of time**.
```
ATE = E(t₁ − t₀)
```
⚠️ **"The ATE has THREE ADVANTAGES over the hazard ratio as an effect measure:**
1. The ATE measures the effect **in the same time units as the outcome** instead of in relative conditional
   probabilities.
2. The ATE is **much easier to explain to nontechnical audiences**.
3. **The models used to estimate the ATE can be much more flexible.** Hazard ratios are useful for population
   effects **only when they are constant**, which occurs when the treatment enters linearly and the outcome
   distribution has a proportional-hazards form. **Neither linearity in treatment nor proportional hazards form
   is required for the ATE**, and neither is imposed by `stteffects`."

⚠️ **Technical note — hard limits:**
- **"Left-truncation would be another type of missing data. The estimators implemented in `stteffects` do NOT
  adjust for left-truncation, so `stteffects` CANNOT BE USED WITH DELAYED-ENTRY DATA."**
- **"`stteffects` cannot be used with TIME-VARYING COVARIATES or MULTIPLE-RECORD DATA because these add a
  repeated-measure structure that significantly complicates the estimation problem."**

## 30.2 Worked tour (`sheart.dta`, fictional; time to a second heart attack)

```stata
. use https://www.stata-press.com/data/r19/sheart
. stset atime, failure(fail)
⇒ 2,000 observations, 1,208 failures, 3,795.226 total analysis time at risk; last observed exit t = 34.17743
```
Treatment `smoke`; covariates `age`, `exercise`, `diet`, `education` (measured **prior to** the first heart
attack).

| Example | Command | Estimator | Outcome model | Treatment model | Censoring model | **ATE** | **POmean (Nonsmoker)** |
|---|---|---|---|---|---|---|---|
| 1 | `stteffects ra (age exercise diet education) (smoke)` | regression adjustment | Weibull | none | none | **−1.956657** (SE .3331787, z −5.87) | 4.243974 (SE .2620538) |
| 2 | `stteffects ipw (smoke age exercise diet education) (age exercise diet education)` | inverse-probability weights | **weighted mean** | logit | Weibull | **−2.187297** (SE .6319837, z −3.46) | 4.225331 (SE .517501) |
| 3 | `stteffects ipwra (age exercise diet education) (smoke age exercise diet education)` | IPW regression adjustment (**LAC**) | Weibull | logit | **none** | **−1.592494** (SE .4872777, z −3.27) | 4.214523 (SE .2600165) |
| 4 | `stteffects ipwra (...) (...) (age exercise diet)` | IPW regression adjustment (**WAC**) | Weibull | logit | Weibull | **−2.037944** (SE .6032549, z −3.38) | 4.14284 (SE .4811052) |
| 5 | `stteffects wra (age exercise diet education) (smoke) (age exercise diet)` | weighted regression adjustment | Weibull | none | Weibull | **−2.152014** (SE .4986005, z −4.32) | 4.079273 (SE .4379517) |

Reading example 1: "When all women in the population smoke, the average time to a second heart attack is
estimated to be **1.96 years less** than when no women smoke. The estimated average time to a second heart
attack when no women smoke is **4.24 years**." ⚠️ **"The RATIO of the ATE to control-level POM measures the
importance of the effect"** — here, time to a second heart attack falls by an estimated **46%**. (`nlcom` gives
a point estimate and CI for that ratio; see example 3 of `[CAUSAL] stteffects ra`.)

**Terminology introduced:**
- **LAC-IPWRA** = *likelihood-adjusted-censoring* IPWRA — no censoring model; censoring handled by a term in
  the outcome model's **log-likelihood function**.
- **WAC-IPWRA** = *weighted-adjusted-censoring* IPWRA — censoring handled by **weights from a
  time-to-censoring model**.

⚠️ **"The addition of the time-to-censoring model makes the WAC-IPWRA somewhat LESS ROBUST than the LAC-IPWRA
estimator. Weighting methods to control for censoring also place more restrictive assumptions on the censoring
process. For example, the censoring time must be RANDOM, otherwise it would be impossible to construct the
weights. … we believe the LAC-IPWRA estimator is more robust than the WAC-IPWRA estimator."**

Similarly for WRA: **"In many survival-time applications, using weights to adjust for censoring is probably
LESS ROBUST than just including a term in the log-likelihood function for the outcome model. The model used to
construct the weights is just as complicated as the outcome model, and including the term in the log-likelihood
function places fewer restrictions on the censoring process."**

Available outcome distributions: **Weibull (default), exponential, gamma, log normal.**

## 30.3 ATET

```stata
. stteffects ra (age exercise diet education) (smoke), atet
⇒ ATET = −1.527476 (SE .2489203, z −6.14);  POmean Nonsmoker = 3.436937 (SE .2217808)
```
"if we could somehow turn all smokers in the subpopulation into nonsmokers, the average time to a second heart
attack would be **3.44 years instead of 1.91 years (3.44 − 1.53 = 1.91)**." The difference from the ATE
"indicates that this particular health cost of smoking may be **smaller among women who choose to smoke** than
in the full population."

## 30.4 Comparison of estimators — five categories

| # | Models used | Estimator family |
|---|---|---|
| 1 | outcome only (separate model per treatment level; censoring in the log-likelihood) | **RA** |
| 2 | treatment assignment + time to censoring (weights) | **IPW** |
| 3 | outcome + treatment; censoring in the outcome log-likelihood | **LAC-IPWRA** |
| 4 | outcome + treatment; censoring by weights from a time-to-censoring model | **WAC-IPWRA** |
| 5 | outcome + time to censoring (weighting rather than likelihood adjustment) | **WRA** |

⚠️ **Two decisive practical points:** "First, we can adjust for censoring **by weighting only when censoring
time is RANDOM**. Second, **weighting estimators become UNSTABLE if the weights get too large**."

## 30.5 Assumptions and tradeoffs

**Three assumptions required: conditional independence, sufficient overlap, correct adjustment for censoring.**

**(1) Conditional independence.** Two motivating frameworks: randomized experiments, and the **Heckman
selection model** — "The potential outcomes are conditionally independent of the treatment assignment when the
unobservable errors in the treatment-assignment process are independent of the unobservable errors in each of
the potential-outcome processes." **"Both frameworks lead to the same conclusion: we need to observe and to
condition on a sufficient number of covariates."**
⚠️ **"Essentially, ALL the estimators in `stteffects` are EQUALLY SUSCEPTIBLE to violations of the conditional
independence assumption. No one estimator is any more robust … than any other one."**

**(2) Sufficient overlap.** Each individual must have a sufficiently positive probability of each treatment
level. ⚠️ **"We believe that the RA estimator is MORE ROBUST than the other estimators to near violations of
the sufficient overlap condition, under correct model specification."** **"The overlap condition has no
specification test"**, but `teoverlap` + summarizing predicted treatment probabilities are good diagnostics.

**(3) Correct adjustment for censoring — two parts.**
- (a) Either the censoring time is **fixed**, or the process is **conditionally-on-covariates independent** of
  the potential outcomes and the treatment-assignment process (standard in survival analysis).
- (b) The **adjustment method** must be correct. For **RA and LAC-IPWRA** (likelihood adjustment) this is "**no
  more restrictive than assuming correct specification of the outcome model**." For **IPW, WAC-IPWRA, and WRA**
  (weighting), it **requires the censoring to be random and the censoring process to be correctly modeled**.

⚠️ **Three reasons StataCorp believes likelihood adjustment is more robust than weighting:**
1. **"The estimators that use weighting to adjust for censoring cannot handle FIXED censoring processes. If the
   censoring process is not random, the weights are not well defined."**
2. **"…do not allow the random censoring process to VARY BY TREATMENT LEVEL."**
3. **"…require an ADDITIONAL sufficient overlap condition: the probability of not being censored must be
   sufficiently greater than 0 or else the weights that adjust for censoring get too large."**

"While the estimators that use WAC instead of LAC require a few more assumptions, some researchers are more
comfortable modeling the treatment and censoring than the outcome. In this case, the **IPW or WAC-IPWRA
estimator would be the estimator of choice**."

**Assumptions for the ATET — weaker on both counts.**
- CI: **ATE requires both potential outcomes conditionally independent of assignment; ATET requires only the
  NOT-TREATED potential outcome to be.** "This weaker version … allows the **gains from the treatment** to be
  related to treatment assignment, after conditioning on the covariates." Example given: "suppose that smoking
  is an acquired taste and that individuals who acquire the taste for smoking more easily are **less adversely
  affected** by smoking and otherwise similar to everyone else when not smoking. Taste for smoking is
  unobservable… In this case, we could estimate the ATET but not the ATE."
- Overlap: **ATET only requires each individual in the TREATED subpopulation to have a positive probability of
  NOT getting treated.** "we can estimate the ATET, but not the ATE, when **some individuals in the population
  have zero chance of getting the treatment**. For example, … if some women will never smoke for religious
  reasons."
- ⚠️ **"Even when the conditions for ATE estimation hold, the ATE and ATET may differ. Finding that the ATET is
  significantly different from the ATE does NOT mean that the ATE is incorrectly estimated."**

## 30.6 Specification diagnostics and tests

Available after **`stteffects ipw` and `stteffects ipwra`**.
⚠️ **Why balance checks are especially convenient here:** "**One of the nice features of balance checks is that
they do not depend on the outcome or its distribution. This fact is especially useful for survival-time
outcomes because CENSORING OF THE OUTCOME HAS NO EFFECT ON THE BALANCE CHECKS, so the balance checks
implemented in `tebalance` work without modification.**" The same applies to `teoverlap`, which depends only
on the estimated treatment probabilities.

```stata
. quietly stteffects ipwra (age exercise diet education) (smoke age exercise diet education)
. tebalance summarize
```
| | Raw | Weighted |
|---|---|---|
| Number of obs | 2,000 | 2,000.0 |
| Treated obs | 738 | 994.1 |
| Control obs | 1,262 | 1,005.9 |

| Covariate | Std. diff. Raw | Std. diff. Weighted | Var. ratio Raw | Var. ratio Weighted |
|---|---|---|---|---|
| age | −.3122094 | −.0184574 | .8547308 | .9370065 |
| exercise | −.4975269 | −.0458412 | .4966778 | .8342339 |
| diet | −.2479756 | .0021802 | .7937645 | 1.095347 |
| education | −.4801442 | −.0216366 | .6015139 | .978078 |

```stata
. tebalance overid
Overidentification test for covariate balance
H0: Covariates are balanced
    chi2(5) = 3.28142      Prob > chi2 = 0.6567
```
"There is no significant evidence against the null hypothesis. The interpretation is that we **do not reject
the null hypothesis that the treatment-assignment model is well specified**."

```stata
. teoverlap, ptlevel(Smoker)
. predict ps1, ps tlevel(Smoker)
. summarize ps1 if smoke == 0    ⇒ N 1,262, mean .3410001, sd .1381673, min .014819,  max .6161401
. summarize ps1 if smoke == 1    ⇒ N   738, mean .4168805, sd .1107557, min .0454891, max .6216282
```
⚠️ **The decision rule stated plainly:** "**ATE estimation requires that the MINIMUM propensity score for each
treatment level be sufficiently greater than 0 AND that the MAXIMUM propensity score for each treatment level
be sufficiently less than 1. ATET estimation only requires that the MAXIMUM propensity score for each treatment
level be sufficiently less than 1.**" Here only the nonsmokers' minimum (0.015) is a candidate concern for the
ATE, "and 0.015 is probably not too small"; for the ATET neither maximum causes concern.

## 30.7 Multivalued treatments (`sheartm.dta`, N = 10,000, 9,741 failures)

`smoke` has four labelled levels: **N** never smoked (31.67%), **B** quit **before** the first heart attack
(22.63%), **A** quit **after** the first heart attack (19.24%), **S** continued to smoke (26.46%).

```stata
. stteffects ra (age exercise diet education) (smoke)
```
| ATE | Coefficient | Robust SE | z |
|---|---|---|---|
| (B vs N) | −.4129793 | .0317 | −13.03 |
| (A vs N) | −1.281031 | .032866 | −38.98 |
| (S vs N) | −2.167359 | .0338994 | −63.93 |
| POmean N | 3.745919 | .0289014 | 129.61 |

```stata
. stteffects ra (age exercise diet education) (smoke), atet control(A) tlevel(S)
```
| ATET | Coefficient | Robust SE | z |
|---|---|---|---|
| (N vs A) | 1.290123 | .0377552 | 34.17 |
| (B vs A) | .8748349 | .0239595 | 36.51 |
| **(S vs A)** | **−.8869257** | .0272301 | −32.57 |
| POmean A | 2.500108 | .0217833 | 114.77 |

"**The parameter (S vs A) is the one of interest.** The estimate implies that the average time to a second
heart attack among women who continue to smoke is 0.89 years sooner when they all continue to smoke than when
they all quit smoking after their first heart attack."

## 30.8 Acknowledgments and references

StataCorp thanks **Xiaofei Bai** (Servier), **Matias Cattaneo** (Princeton), **Barbara Sianesi** (Institute for
Fiscal Studies), **Jeff Wooldridge** (Michigan State).

**Bai, Tsiatis & O'Brien (2013, *Biometrics* 69:830–839)**; Cameron & Trivedi (2005); Cattaneo (2010);
Cattaneo, Drukker & Holland (2013, *Stata Journal* 13:407–450); Cleves, Gould & Marchenko (2016) *An
Introduction to Survival Analysis Using Stata*; Guo & Fraser (2015); **Heckman (1997, *JHR* 32:441–462)**;
**Hirano, Imbens & Ridder (2003, *Econometrica* 71:1161–1189)**; Holland (1986); Imbens (2000, *Biometrika*
87:706–710); Imbens & Wooldridge (2009); **Kalbfleisch & Prentice (2002) *The Statistical Analysis of Failure
Time Data* 2nd ed.**; **Robins & Rotnitzky (2006, "Inverse probability weighting in survival analysis")**;
**Rosenbaum & Rubin (1983, *Biometrika* 70:41–55)**; Royston (2015, *Stata Journal* 15:1098–1117, difference in
restricted mean survival time); Rubin (1974); Vittinghoff, Glidden, Shiboski & McCulloch (2012);
**Wooldridge (2007, *J. Econometrics* 141:1281–1301, "Inverse probability weighted estimation for general
missing data problems")**; Wooldridge (2010).

# 31–35. Syntax of the four `stteffects` estimators
*(`ipw` pp. 453–462, `ipwra` pp. 463–492, `ra` pp. 503–513, `wra` pp. 514–521)*

⚠️ **You must `stset` your data before using `stteffects`.** `tvar` must contain **integer values representing
the treatment levels**. `bootstrap`, `by`, `collect`, `jackknife`, `statsby` allowed; **`fweights`, `iweights`,
`pweights` are specified via `stset`, not on the command** — and **no weights at all with the `bootstrap`
prefix**.

```stata
stteffects ipw   (tvar tmvarlist [, tmoptions]) (cmvarlist [, cmoptions])                          [if] [in] [, stat options]
stteffects ipwra (omvarlist [, omoptions]) (tvar tmvarlist [, tmoptions]) [(cmvarlist [, cmoptions])] [if] [in] [, stat options]
stteffects ra    (omvarlist [, omoptions]) (tvar)                                                   [if] [in] [, stat options]
stteffects wra   (omvarlist [, omoptions]) (tvar) (cmvarlist [, cmoptions])                         [if] [in] [, stat options]
```
*(For `ipwra`, omitting the third parenthesis gives LAC-IPWRA; supplying it gives WAC-IPWRA.)*

| Model block | Options |
|---|---|
| **`omoptions`** (outcome) and **`cmoptions`** (censoring) | `weibull` (**default**), `exponential`, `gamma` (two-parameter), `lnormal`, **`ancillary(avarlist [, noconstant])`**, `noconstant` |
| **`tmoptions`** (treatment) | `logit` (**default**), `probit`, **`hetprobit(varlist)`** (heteroskedastic probit), `noconstant` |

**`stat`:** `ate` (**default**), `atet`, `pomeans`.

**Common options:** `vce(robust | cluster clustvar | bootstrap | jackknife)`; `level(#)`; `aequations`;
**`noshow`** (do not show `st` setting information); `display_options`; `maximize_options`; **`iterinit(#)`**
(starting-value iterations, "seldom used"); `control(# | label)`; `tlevel(# | label)`; `coeflegend`.
Additionally for `ipw`, `ipwra`, `wra` (i.e. wherever weights are formed): **`pstolerance(#)`** and
**`osample(newvar)`** for the overlap assumption. *(`ra` has neither — it never forms propensity weights.)*

**`ancillary(avarlist [, noconstant])`** — "specifies the variables used to model the ancillary parameter.
**By default, the ancillary parameter does not depend on covariates.**" For `wra`, it "may be specified for the
model for survival-time outcome, for the model for the censoring variable, or for both."

# 33. `stteffects postestimation` *(pp. 493–502)*

Special interest: **`teoverlap`** (overlap plots), **`tebalance`** (check covariate balance).
Standard: `estat summarize`, `estat vce`, `estimates`, `etable`, `hausman`, `lincom`, `nlcom`, `predict`,
`predictnl`, `test`, `testnl`.

**`predict` statistics by estimator**

| statistic | `ipw` | `ipwra` | `ra` | `wra` | Meaning |
|---|---|---|---|---|---|
| `te` | | ✓ default | ✓ default | ✓ default | treatment effect |
| `cmean` | | ✓ | ✓ | ✓ | conditional mean at treatment level |
| `ps` | ✓ default | ✓ | | | propensity score |
| `censurv` | ✓ | ✓ | | ✓ | **censored survival probability** — the survivor probability from the time-to-censoring model |
| `xb` | | ✓ | ✓ | ✓ | linear prediction, outcome model |
| `cxb` | ✓ | ✓ | | ✓ | linear prediction, censoring model |
| `psxb` | ✓ | ✓ | | | linear prediction for the propensity score |
| `lnshape` | | ✓ | ✓ | ✓ | log of conditional latent shape (Weibull, log normal, or gamma **outcome** distribution) at treatment level |
| `clnshape` | ✓ | ✓ | | ✓ | log of conditional latent shape for the **censoring** distribution |
| `pslnsigma` | ✓ | ✓ | | | log square root of latent variance for the treatment model when `hetprobit()` is used |

⚠️ **Variable-count and default-`tlevel()` rules (for `ipwra`; the others are analogous):**
- Without `tlevel()` and with one new variable, **`te` and `psxb` assume the FIRST NONCONTROL treatment level**.
- Without `tlevel()` and with one new variable, **`cmean`, `ps`, `xb`, and `pslnsigma` assume the FIRST
  treatment level**.
- Specify **one or `t`** new variables with `cmean`, `ps`, `xb`, `lnshape` (`t` = number of treatment levels).
- Specify **one or `t − 1`** new variables with `te`, `psxb`, `pslnsigma`.
- Specify **one** new variable with `censurv`, `cxb`, `clnshape`.

---

# 36–40. The `tebalance` family — Check balance after `teffects` or `stteffects`
*(pp. 522–555)*

## 36.1 `tebalance` (overview, pp. 522–534)

```stata
tebalance subcommand ... [, options]
```
| subcommand | Description |
|---|---|
| `summarize` | compare means and variances in raw and balanced data |
| `overid` | overidentification test (**the only formal test**) |
| `density` | kernel density plots for raw and balanced data |
| `box` | box plots for each treatment level for balanced data |

**Which methods work after which estimator** *(the manual's own table)*

| `tebalance` method | `teffects ipw` | `aipw` | `ipwra` | `nnmatch` | `psmatch` | `stteffects ipw` | `stteffects ipwra` |
|---|---|---|---|---|---|---|---|
| `summarize` (standardized differences & variance ratios) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `overid` (χ² test) | ✓ | ✓ | ✓ | — | — | ✓ | ✓ |
| `density` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `box` | — | — | — | ✓ | ✓ | — | — |

⚠️ **"There is NO balance check after `teffects ra`, `stteffects ra`, or `stteffects wra`, because they use
neither a treatment model nor a matching method."**

⚠️⚠️ **Rubin's rule, quoted by StataCorp:** "**Rubin (2008) recommends finding a model that balances the
covariates BEFORE looking at results for the estimated treatment effect.** Thus we do not interpret the above
results, and we note that we could pay closer heed to Rubin's recommendation by preceding the `teffects`
command with `quietly` to suppress the output."

### Example 1 — balance after a weighting estimator (`cattaneo2.dta`)
```stata
. teffects ipw (bweight) (mbsmoke mmarried mage prenatal1 fbaby)
⇒ ATE (Smoker vs Nonsmoker) = −236.1038 (robust SE 23.86187, z −9.89); POmean Nonsmoker = 3402.552
. tebalance overid          // initial model
```
A richer model with `mage` interactions is then fitted:
```stata
. quietly teffects ipw (bweight) (mbsmoke mmarried mage prenatal1 fbaby c.mage#(c.mage i.mmarried prenatal1))
. tebalance summarize
```
| | Raw | Weighted |
|---|---|---|
| Number of obs | 4,642 | 4,642.0 |
| Treated obs | 864 | 2,329.1 |
| Control obs | 3,778 | 2,312.9 |

| Covariate | Std. diff. Raw | Std. diff. Weighted | Var. ratio Raw | Var. ratio Weighted |
|---|---|---|---|---|
| mmarried | −.5953009 | .0053497 | 1.335944 | .9953184 |
| mage | −.300179 | .0410889 | .8818025 | 1.076571 |
| prenatal1 | −.3242695 | .0009807 | 1.496155 | .9985165 |
| fbaby | −.1663271 | −.0130638 | .9430944 | .9965406 |
| mage#mage | −.3028275 | .0477465 | .8274389 | 1.109134 |
| mmarried#mage (Married) | −.6329701 | .0197209 | 1.157026 | 1.034108 |
| prenatal1#mage (Yes) | −.4053969 | .0182109 | 1.226363 | 1.032561 |

```stata
. tebalance overid
Overidentification test for covariate balance
H0: Covariates are balanced
    chi2(8) = 11.8612     Prob > chi2 = 0.1575
```
"We do not reject the null hypothesis that the specified treatment model balances the covariates."

### Example 2 — balance after a matching estimator
```stata
. teffects nnmatch (bweight mmarried mage prenatal1 fbaby) (mbsmoke), bias(mage) ematch(mmarried prenatal1 fbaby)
⇒ ATE = −240.4589 (AI robust SE 28.43008, z −8.46); Distance metric: Mahalanobis; matches min 1, max 139
. tebalance summarize
(refitting the model using the generate() option)
```
⚠️ **Note the console message — `tebalance summarize` after a matching estimator silently refits with
`generate()`. Specify `generate()` at estimation to avoid the cost** (see example 3 in `[CAUSAL] tebalance`).

## 36.2 `tebalance box` *(pp. 535–539)*

```stata
tebalance box [varname] [, options]
```
- **After `teffects nnmatch` and `teffects psmatch`:** `tebalance box varname` checks whether `varname` is
  balanced.
- **After `teffects psmatch` only:** bare `tebalance box` produces box plots **of the propensity score**.

Options are `graph box` option groups: `boxlook_options`, `legending_options`, `axis_options`,
`title_and_other_options`, `by_options`. ⚠️ **"`tebalance box` uses `by()` to differentiate between raw and
matched samples."**

Reading rule: "**If the matched-sample box plots are the same over the treatment levels, the covariate is
balanced in the matched sample.**"

## 36.3 `tebalance density` *(pp. 540–544)*

```stata
tebalance density [varname] [, kernel(kernel) bwidth(*#) line#opts(line_options) twoway_options byopts(by_option)]
```
Bare `tebalance density` plots the **propensity score**. Kernels: `epanechnikov` (**default**), `triangle`,
`epan2`, `biweight`, `cosine`, `gaussian`, `parzen`, `rectangle`. `bwidth(*#)` **rescales** each plot's own
optimal bandwidth. `line#opts()` numbering follows **`e(tlevels)`**. `by()` distinguishes raw vs weighted.

## 36.4 `tebalance overid` *(pp. 545–549)*

```stata
tebalance overid [, bconly nolog iterate(#)]
```
⚠️ **Executable after `teffects ipw`, `teffects aipw`, `teffects ipwra`, `stteffects ipw`, or
`stteffects ipwra`** — the estimators that "use the inverse-probability weights predicted by a treatment model."
"**If the treatment model is well specified, IPW functions of the covariates from the model are balanced.**"

`bconly` — **base covariates only**; ⚠️ "By default, the **powers and interactions specified by factor-variable
notation** in the `teffects` or `stteffects` model **are also included** in the test for balance."

## 36.5 `tebalance summarize` *(pp. 550–555)*

```stata
tebalance summarize [varlist] [, baseline]
```
⚠️ **"can be executed after ALL `teffects` estimators WITH THE EXCEPTION OF `teffects ra`, and executed after
`stteffects ipw` and `stteffects ipwra`."** `baseline` reports **means and variances by treatment level**.

Example after `teffects psmatch` (with `generate(matchv)` at estimation "to speed up the postestimation
commands that compute balance statistics"):

| | Raw | Matched |
|---|---|---|
| Number of obs | 4,642 | **9,284** |
| Treated obs | 864 | 4,642 |
| Control obs | 3,778 | 4,642 |

| Covariate | Std. diff. Raw | Std. diff. Matched | Var. ratio Raw | Var. ratio Matched |
|---|---|---|---|---|
| mmarried | −.5953009 | .0014107 | 1.335944 | .9987659 |
| mage | −.300179 | −.0120277 | .8818025 | .9952916 |
| prenatal1 | −.3242695 | .0333609 | 1.496155 | .9491524 |
| fbaby | −.1663271 | −.0117326 | .9430944 | .9969095 |

*(`teffects psmatch` ATE for that run: −235.1714, AI robust SE 27.74409, z −8.48.)*

**Shared references for the family:** Austin (2009, 2011); Guo & Fraser (2015); **Imai & Ratkovic (2014)** —
the `overid` test; **Rubin (2008)** — check balance before looking at effects. *(Methods and formulas mirror
`latebalance`: standardized differences `δ_x(t)`, variance ratios `ρ_x(t)`, and Hansen's J built from the
propensity-score score equations plus covariate-balancing moment conditions.)*

---

# 41. `teffects` (dispatcher, p. 556)

```stata
teffects subcommand ... [, options]
```
| subcommand | Estimator |
|---|---|
| `aipw` | augmented inverse-probability weighting |
| `ipw` | inverse-probability weighting |
| `ipwra` | inverse-probability-weighted regression adjustment |
| `nnmatch` | nearest-neighbor matching |
| `psmatch` | propensity-score matching |
| `ra` | regression adjustment |

Outcomes: **continuous, binary, count, fractional, or nonnegative.** Treatment: **binary or multivalued**
(via a multinomial treatment model).

---

# 42. `teffects intro` — Introduction to treatment effects for observational data
*(pp. 557–569)*

## 42.1 The core problem, told with two figures

"In an ideal world, we would observe `Y` when a subject is treated (`Y₁`), and we would observe `Y` when the
**same** subject is not treated (`Y₀`) … under identical conditions so that the only difference is the presence
or absence of the treatment." That experiment is unavailable: **"When the outcome is the birthweight of a
specific baby and the treatment is the mother smoking while pregnant, it is impossible to observe the baby's
birthweight under both treatments."** Randomization is often ruled out by cost or ethics — "we could not ask a
random selection of pregnant women to smoke."

⚠️ **"The DEFINING CHARACTERISTIC of observational data is that treatment status is not randomized. Moreover,
that implies that the outcome and treatment are not necessarily independent. The goal of the estimators
implemented by `teffects` is to utilize covariates to make treatment and outcome independent once we condition
on those covariates."**

**Figure 1/2 (blood pressure and weight).** A striking teaching device: the sample mean blood pressure is
**160 for both treated and untreated** patients. "Can we therefore conclude that taking the drug has no impact
on blood pressure? **The answer is no.**" Heavier patients were more likely to be prescribed the medication and
blood pressure correlates with weight. When the counterfactuals are drawn in (figure 2), the true POmeans are
**untreated 182, treated 137**. "Using only the solid red dots **underestimates** the average blood pressure for
untreated individuals, and using only the solid blue dots **overestimates** the average blood pressure for
treated individuals."

⚠️ **"Estimating an ATE is essentially a MISSING-DATA problem. When covariates that affect the potential
outcomes are related to treatment, we cannot use a difference in sample means, because the missing data are
INFORMATIVE."**

**Three estimands:** POMs = the means of `Y₁` and `Y₀` in the population; ATE = mean of `(Y₁ − Y₀)`;
ATET = mean of `(Y₁ − Y₀)` **among the subjects that actually receive the treatment**.

## 42.2 The four strategies, explained by figure

Illustration dataset: `bweightex.dta`, "a hypothetical dataset based on Cattaneo (2010) that we have created to
illustrate treatment-effects estimators using graphs" — smokers tend to be **older** than nonsmokers, and
birthweight depends on smoking (figures 3–6, N = 60).

**Regression adjustment (RA).** Fit a **separate regression line for each treatment level**; predict both
potential outcomes for every subject; average. "The treatment effect of smoking for a mother of a particular
age is the **vertical difference between the red and blue regression lines**." For each mother obtain `bw₀` and
`bw₁`; **POMs = their means; ATE = mean of `(bw₁ − bw₀)`; ATET = the same mean over mothers who did smoke.**

⚠️ **Insight for regression users:** "We clearly see in figure 5 that regression lines for smokers and
nonsmokers have **different slopes** — the effect of age on birthweight is not the same for smokers and
nonsmokers. In regression analysis, we would therefore include an **interaction** term between smoking and age.
**The RA method fits separate regression lines for smokers and nonsmokers, which also handles these
differential effects.**" Also: "if the average age was the same for smokers and nonsmokers, a difference in the
sample means of birthweights could still estimate the true ATE."

**Inverse-probability weighting (IPW).** "IPW estimators view the hollow circles as **missing data** and use
weights to correct the estimates … **apply more weight to the solid red points corresponding to older mothers**
and less weight to those corresponding to younger mothers" (and symmetrically, more weight to **younger**
smoking mothers). Weights = **the reciprocal of the probability of being in the OBSERVED treatment group**:
```stata
. logistic mbsmoke mage            // mage odds ratio 1.631606 (SE .21316, z 3.75); pseudo R² 0.3661; N = 60
. predict ps
. replace ps = 1/ps     if mbsmoke==1
. replace ps = 1/(1-ps) if mbsmoke==0
```
Figure 6 sizes the plotted points by `ps`.

⚠️ **Two limitations spelled out:**
1. **"When we fit our logistic or probit model … it is possible that some of the predictions will be close to
   zero. Because the IPW is the reciprocal of that probability, the weight becomes arbitrarily large as the
   probability goes to zero. In those cases, the IPW can become UNSTABLE."** The remedy is a better treatment
   model (in the example, marital status and the father's education were deliberately omitted for simplicity;
   "in a real analysis, we would want to use all relevant data"). Unstable IPWs are **the overlap problem** —
   "young mothers do not appear to have a positive probability of being smokers."
2. **"unlike the RA estimator, we cannot obtain SUBJECT-LEVEL predictions of the treatment effects or potential
   outcomes, because we do not have the two regression lines."**

**Doubly robust combinations.** "In the case of RA, we built linear regression models to predict the outcomes …
but said nothing about how treatment arises. In the case of IPW, we built a logistic regression model to
predict treatment status but did not build a formal model of the outcome. **Doubly robust estimators combine
the outcome modeling strategy of RA and the treatment modeling strategy of IPW. These estimators have a
remarkable property: although they require us to build TWO models, we only need to specify ONE of the two
models correctly.**"
- **AIPW** — "an IPW estimator that includes an **augmentation term** that corrects the estimator when the
  treatment model is misspecified. When the treatment model is correctly specified, **the augmentation term
  vanishes as the sample size becomes large**." ⚠️ **"Like the IPW, the AIPW does not perform well when the
  predicted treatment probabilities are too close to zero or one."**
- **IPWRA** — "an RA estimator that uses estimated inverse-probability weights to correct the estimator when the
  **regression function** is misspecified. When the regression function is correctly specified, **the weights do
  not affect the consistency** of the estimator."

**Matching.** "comparing the outcomes of subjects that are as similar as possible with the sole exception of
their treatment status … **The data of each mother serve as the potential outcome for the other mother.**"
Exact matching breaks down with continuous covariates, so a **similarity measure** is used.
- **NNM** — distance between pairs over covariates; by default the **Mahalanobis distance**, "which is really
  nothing more than the **Pythagorean theorem adapted to handle the fact that covariates may be correlated and
  measured on different scales**." ⚠️ **"NNM does not use a formal model for either the outcome or the treatment
  status, but this flexibility comes at a price. When matching on MORE THAN ONE CONTINUOUS covariate, the NNM
  estimator MUST be augmented with a bias-correction term"** — `teffects nnmatch` uses a linear function of the
  covariates in `biasadj()` to remove the large-sample bias.
- **PSM** — matches on the estimated propensity scores. **"PSM does not require bias correction, because it uses
  a model for the treatment. If the treatment model is reasonably well specified, PSM will perform AT LEAST AS
  WELL AS NNM."**

## 42.3 Caveats and assumptions — the three

1. **i.i.d. sampling** — "the outcome and treatment status of each individual are unrelated to the outcome and
   treatment status of all the other individuals in the population." ⚠️ **"Correlated data arising from
   HIERARCHICAL or LONGITUDINAL study designs do NOT meet this assumption."**
2. **Conditional independence (CI)** — "once we control for all observable variables, the potential outcomes
   are independent of treatment assignment." Illustrated by violation: **"suppose mothers who did not smoke
   were more health conscious and consumed better prenatal diets… If we did not control for health awareness,
   we would OVERSTATE the negative impact of smoking on birthweight."** Job-training analogue: unobserved
   **ambition or work ethic** influencing both enrolment and post-programme wage.
3. **Overlap** — "each individual have a positive probability of receiving treatment." ⚠️ **"In the context of
   MATCHING estimators, overlap essentially means that we can actually match treated subjects with similar
   nontreated subjects."**

## 42.4 Quick tour — the six commands on `cattaneo2.dta`

```stata
. teffects ra      (bweight mmarried mage prenatal1 fbaby) (mbsmoke)
. teffects ipw     (bweight)                                (mbsmoke mmarried mage prenatal1 fbaby, probit)
. teffects ipwra   (bweight mmarried mage prenatal1 fbaby) (mbsmoke mmarried mage prenatal1 fbaby)
. teffects aipw    (bweight mmarried mage prenatal1 fbaby) (mbsmoke mmarried mage prenatal1 fbaby)
. teffects nnmatch (bweight mage fage) (mbsmoke), ematch(prenatal1 mmarried fbaby) biasadj(mage fage)
. teffects psmatch (bweight)                                (mbsmoke mmarried mage prenatal1 fbaby, probit)
```
⚠️ In the `nnmatch` call: **Mahalanobis matching on the two continuous ages, `ematch()` forcing EXACT matches
on the three indicators, and `biasadj()` on the two continuous covariates** — the canonical pattern.

**Video examples cited:** *Introduction to treatment effects in Stata, part 1* and *part 2*.

**References of note (community-contributed tools listed by StataCorp):** Cattaneo (2010);
Cattaneo, Titiunik & Vazquez-Bare (2020, RD with multiple cutoffs); Cerulli (2017, `ntreatreg` — neighbourhood
interactions), (2020, `npsynth` — nonparametric synthetic control); Cerulli & Ventura (2019, pre/post ATEs with
binary time-varying treatment); Drukker (2016); Galiani & Quistorff (2017, `synth_runner`);
Heß (2017, randomization inference); Linden, Huber & Wodtke (2021, `rwrmed`); Palomba (2024, "Getting away from
the cutoff in RD designs"); Pierce & Emsley (2021, `ptr`); Tübbicke (2023, `ebct` — entropy balancing for
continuous treatments).

---

# 43. `teffects intro advanced` — Advanced introduction
*(pp. 570–583)*

## 43.1 The reference potential-outcome model

```
y  = (1 − t)·y₀ + t·y₁
y₀ = x'β₀ + ε₀                                                     (1)
y₁ = x'β₁ + ε₁                                                     (2)
t  = 1 if w'γ + η > 0, else 0                                      (3)
```
`x` = covariates affecting the outcome; `w` = covariates affecting treatment assignment; **"`x` and `w` may
have elements in common."**

⚠️ **Six points StataCorp emphasizes about this model:**
1. "The observed data contain `y_i`, `t_i`, `w_i`, and `x_i`. **The data do not reveal both `y_0i` and `y_1i`
   for any given `i`.**"
2. **"The model for `t` determines HOW THE DATA ON `y₀` AND `y₁` ARE MISSING."**
3. The model separates potential outcomes and treatment assignment into observable and unobservable
   components.
4. **"Whether `η` is independent of the vector `(ε₀, ε₁)` is essential in specifying the set of available
   estimators."**
5. `β₀`, `β₁`, `γ` are **auxiliary parameters** — used to estimate the ATE, POMs, ATET.
6. Linearity is for notational simplicity only.

Terminology fixed here: the functional forms for the potential outcomes = **"outcome model"**; the treatment
assignment process = **"treatment model"**.

## 43.2 The three assumptions, formally

| | Statement |
|---|---|
| **CI** | restricts the dependence between the treatment model and the potential outcomes |
| **Overlap** | ensures that each individual could receive any treatment level |
| **i.i.d.** | each individual's potential outcomes and treatment status are unrelated to everyone else's |

### The CI assumption — as a covariance restriction

"In **epidemiological** jargon, there are no **unmeasured confounders**. In **econometric** jargon, we have
**selection on observables**." Formally: conditional on `x`, `t` is independent of `(y₀, y₁)'`.

With `(ε₀, ε₁, η)` trivariate normal (variance of `η` **normalized to 1**, "as is standard in the normally
distributed latent-variable specification of a binary-dependent variable"):
```
        ⎡ σ₀²        ρ₀₁σ₀σ₁    ρ_η0·σ₀ ⎤
Var  =  ⎢ ρ₀₁σ₀σ₁    σ₁²        ρ_η1·σ₁ ⎥                          (4)
        ⎣ ρ_η0·σ₀    ρ_η1·σ₁    1       ⎦
```
⚠️ **"CI specifies that `ρ_η0 = ρ_η1 = 0`"**, i.e. the two off-diagonal blocks involving `η` become zero:
**"unobserved shocks that affect whether a subject is treated do not have any effect on the potential outcomes,
and unobserved shocks that affect a potential outcome do not affect treatment."**

Escape hatches from CI: **`etregress` and `etpoisson`** "handle two cases in which the CI assumption is
replaced by **precise specifications of the joint dependence among the unobservables**." Also `itreatreg`
(Brown and Mergoupis 2011).

⚠️⚠️ **Technical note — CI is stronger than needed.** "For the estimators implemented in `teffects`, we only
need a **conditional mean independence (CMI)** assumption … Formally, CMI requires that
`E(y₀|x,t) = E(y₀|x)` and `E(y₁|x,t) = E(y₁|x)`. **The CMI assumption ALLOWS THE CONDITIONAL VARIANCE TO DEPEND
ON THE TREATMENT, while the CI assumption does not. The CI assumption implies the CMI assumption, but not vice
versa.**"

### The overlap assumption
```
0 < Pr(t = t̃ | x) < 1     for each possible x and each treatment level t̃
```
⚠️ **"Rosenbaum and Rubin (1983) call the combination of the CI and overlap assumptions STRONG
IGNORABILITY."**

### The i.i.d. assumption
"I.i.d. sampling **rules out interactions among the individuals**. For instance, models of **vaccinations in
epidemiology** and **general equilibrium effects in economics** violate the independence assumption. This third
assumption is a part of what is known as the **stable unit treatment value assumption (SUTVA)**."

## 43.3 Five categories of estimator

1. a model for the **outcome** (RA);
2. a model for **treatment assignment** (IPW);
3. models for **both** (AIPW, IPWRA);
4. estimators that **match on covariates** (NNM);
5. estimators that **match on predicted probabilities of treatment** (PSM).

⚠️ **"Under correct model specification, using an outcome model AND a model for the probability of treatment
will produce MORE EFFICIENT estimates. Surprisingly, some of the estimators that use both models only require
that ONE of the two be correctly specified to consistently estimate the effects of interest, a property known
as the DOUBLE-ROBUST property."**

On functional form: **"With the exception of using a matching estimator with a single continuous covariate,
some choice of functional forms is required."** Two aspects: (a) the conditional mean/probability form (linear,
binary-choice, exponential); (b) **the appropriate polynomials of the covariates** — "The factor-variable
notation in Stata allows us to easily specify the desired polynomial in the covariates."

## 43.4 Estimator-by-estimator intuition

**RA.** "The CI assumption implies that we can estimate `E(y₀|x)` and `E(y₁|x)` **directly from the observations
for which `t = 0` and `t = 1`**, respectively. Regression adjustment fits **separate regressions for each
treatment level** and uses **averages of the predicted outcomes over ALL the data** to estimate the POMs. …
The estimated **ATETs are averages of the predicted outcomes over the TREATED observations.**"
⚠️ **"RA is a venerable estimator… The usefulness of RA has been periodically questioned in the literature
because it relies on specifying functional forms for the conditional means and because it requires having
sufficient observations of each covariate pattern in each treatment level; see Rubin (1973) for an early salvo.
OUR EXPERIENCE IS THAT RA IS AN EXCEPTIONALLY USEFUL BASE-CASE ESTIMATOR."**

**IPW.** "Each weight is the inverse of the estimated probability that an individual receives a treatment level.
**Outcomes of individuals who receive a LIKELY treatment get a weight close to one. Outcomes of individuals who
receive an UNLIKELY treatment get a weight larger than one, potentially much larger.**"
⚠️ **"IPW estimators become extremely UNSTABLE as the overlap assumption gets close to being violated … IPW
estimators produce erratic estimates, and the large-sample distribution provides a poor approximation to the
finite-sample distribution. THIS INSTABILITY OCCURS EVEN THOUGH THE FUNCTIONAL FORM FOR THE TREATMENT MODEL IS
CORRECTLY SPECIFIED."**
Contrast: "when the overlap assumption is nearly violated … **RA estimators use the model to predict in regions
in which there are very little data.** If the model is well specified and there are 'enough' observations, an RA
estimator will not become unstable as quickly … **However, in real situations in which 'all models are
approximate', relying on a correctly specified outcome model with little data is EXTREMELY RISKY.**"

The IPW intuition in one line — for `E(y₁)`:
```
(1/N)·Σ_i y_i·t_i / p(x_i)
```
"**If `y_1i` were always observed, the weights would all equal 1.** This IPW estimator places a **larger weight
on those observations for which `y_1i` is observed even though its observation was not likely**."
History: **Horvitz and Thompson (1952)**; modern extensions by Robins and Rotnitzky (1995);
Robins, Rotnitzky & Zhao (1994, 1995); Wooldridge (2002, 2007).

**AIPW.** "**A surprising fact is that only ONE of the two models must be correctly specified** … Given that
two models instead of one are used, it is less surprising that the AIPW estimators can be **more efficient**
than either the RA or the IPW estimators, though deriving this result is rather technical and relies on the
theory of semiparametric estimators." AIPW "emerges naturally from a technique of producing more efficient
estimators … **constructs efficient estimating equations for the main parameters that are ORTHOGONAL to the
auxiliary parameters.**"

**NNM.** "NNM is **nonparametric** in that no explicit functional form for either the outcome model or the
treatment model is specified. **This flexibility comes at a price; the estimator needs more data to get to the
true value** … More formally, the NNM estimator **converges to the true value at a rate SLOWER THAN THE
PARAMETRIC RATE** (the square root of the sample size) **when matching on more than one continuous
covariate.**" `teffects nnmatch` fixes this with **bias correction** (Abadie and Imbens 2006, 2011, building
on Rubin 1973, 1977; earlier implementation Abadie et al. 2004).

**PSM.** "**In effect, the PSM estimator PARAMETERIZES THE BIAS-CORRECTION TERM in the treatment probability
model.**" Its practical advantage: **"one can explore the fit of different treatment probability models using
standard methods before performing the nonparametric matching. For example, one can select the treatment
model by minimizing an information criterion under i.i.d. sampling. WE KNOW OF NO COUNTERPART for selecting
the proper order of the bias-correction term for the NNM estimator."** Justified by **Rosenbaum and Rubin
(1983)**: "if adjusting for covariates `x_i` is sufficient to estimate the effects, then one can use the
**probability of treatment** to perform the adjustment." Standard errors from **Abadie and Imbens (2012)**.

## 43.5 Choosing among estimators — the three observations

1. **"If the outcome model is correctly specified, the RA estimator will BREAK DOWN MORE SLOWLY than the IPW,
   AIPW, IPWRA, or PSM estimators as the overlap assumption begins to fail. This result depends critically on
   the ability of the RA estimator to predict into regions in which there are little data."**
2. **"if the overlap assumption holds, the AIPW and IPWRA estimators have the double-robust property FOR SOME
   FUNCTIONAL FORM COMBINATIONS. … The properties of double-robust estimators WHEN BOTH MODELS ARE
   MISSPECIFIED ARE NOT KNOWN"** (see Kang and Schafer 2007; Robins et al. 2007; Tan 2010).
3. **"all the estimators require the same assumptions, so if each is correctly specified, they should all
   produce similar results. OF COURSE, JUST BECAUSE THEY PRODUCE SIMILAR RESULTS DOES NOT MEAN THAT THEY ARE
   CORRECTLY SPECIFIED; it is possible that they are just behaving similarly in response to some underlying
   problem."**

## 43.6 Model choice

⚠️ **"Picking a functional form that RESPECTS THE VALUES OF THE OBSERVED OUTCOMES is usually best. Select
`linear` for continuous outcomes over the real line; `logit`, `probit`, or `hetprobit` for binary outcomes;
and `poisson` for counts or nonnegative outcomes."**
**"For binary treatments, you can select among `logit`, `probit`, or `hetprobit` models. For MULTIVALUED
treatments, ONLY THE MULTINOMIAL LOGIT is available to model the treatment probabilities."**
"Selecting a functional form of a given set of covariates is a famously difficult problem in statistics. In the
treatment-effects context, **Cattaneo, Drukker, and Holland (2013) found that model selection by minimizing an
information criterion worked well**."

## 43.7 Acknowledgments (provenance of the `teffects` implementations)

- **Matias Cattaneo, Guido Imbens, Barbara Sianesi, Jeffrey Wooldridge** — conversations and advice.
- **Cattaneo, Drukker & Holland (2013)** and **Cattaneo (2010)** — "a part of which is **implemented in
  `teffects ipw` and `teffects aipw`**." Ashley Holland for collaboration on the 2013 paper.
- **Abadie, Herr & Imbens** — collaboration on **Abadie et al. (2004), which is implemented in
  `teffects nnmatch`**.
- Matias Cattaneo shared the `cattaneo2` extract; **Barbara Sianesi** shared the extract from Blundell, Dearden
  and Sianesi (2005).
- **Abadie, Imbens & László Sándor** — shared the implementation of the standard errors derived in **Abadie and
  Imbens (2012), which are implemented in `teffects psmatch`**.
- **Edwin Leuven and Barbara Sianesi** — "for their **inspirational command `psmatch2`**, which computes
  several of the estimators in `teffects` and a few more that we have not implemented."

**Key references:** Abadie, Drukker, Herr & Imbens (2004); **Abadie & Imbens (2006, *Econometrica*
74:235–267; 2011, *JBES* 29:1–11; 2012, NBER WP 15301)**; Bang & Robins (2005); Becker & Caliendo (2007);
Blundell, Dearden & Sianesi (2005); Cameron & Trivedi (2005, 2022 *Microeconometrics Using Stata* 2nd ed.);
Cattaneo (2010); Cattaneo, Drukker & Holland (2013); Daniel, De Stavola & Cousens (2011, `gformula`);
Deb, Norton & Manning (2017) *Health Econometrics Using Stata*; Heckman (1997); Heckman & Navarro-Lozano
(2004); Hirano, Imbens & Ridder (2003); **Horvitz & Thompson (1952, JASA 47:663–685)**; Imbens (2000, 2004);
Imbens & Wooldridge (2009); **Kang & Schafer (2007, *Statistical Science* 22:523–539, "Demystifying double
robustness")**; Lane & Nelder (1982); **Robins (1986)**; Robins & Rotnitzky (1995); Robins, Rotnitzky & Zhao
(1994, 1995); Robins, Sued, Lei-Gomez & Rotnitzky (2007); **Rosenbaum & Rubin (1983)**; Rubin (1973, 1974,
1977); Rubin & van der Laan (2008); **Sasaki & Ura (2022, *Stata Journal* 22:344–354, `robustate` — ATE
estimates robust to the "limited overlap" problem)**; Tan (2010); Tsiatis (2006); van der Laan & Robins (2003);
Vittinghoff et al. (2012); Wooldridge (2002, 2007, 2010).

---

# 44–51. The six `teffects` estimators — syntax and options
*(aipw pp. 584–607, ipw pp. 608–616, ipwra pp. 617–626, multivalued pp. 627–636, nnmatch pp. 637–652,
postestimation pp. 653–660, psmatch pp. 661–669, ra pp. 670–681)*

## 44.1 Syntax at a glance

```stata
teffects ra      (ovar omvarlist [, omodel noconstant]) (tvar)                              [if] [in] [weight] [, stat options]
teffects ipw     (ovar)                                 (tvar tmvarlist [, tmodel noconstant]) [if] [in] [weight] [, stat options]
teffects ipwra   (ovar omvarlist [, omodel noconstant]) (tvar tmvarlist [, tmodel noconstant]) [if] [in] [weight] [, stat options]
teffects aipw    (ovar omvarlist [, omodel noconstant]) (tvar tmvarlist [, tmodel noconstant]) [if] [in] [weight] [, stat options]
teffects nnmatch (ovar mvarlist)                        (tvar)                              [if] [in] [weight] [, stat options]
teffects psmatch (ovar)                                 (tvar tmvarlist [, tmodel])          [if] [in] [weight] [, stat options]
```
`ovar` may be **binary, count, continuous, fractional, or nonnegative**. `tvar` **must contain integer values
representing the treatment levels**. ⚠️ **`nnmatch` and `psmatch` allow ONLY TWO treatment levels.**

**`omodel`** (for `ra`, `ipwra`, `aipw`): `linear` (**default**), `logit`, `probit`, `hetprobit(varlist)`,
`poisson` (exponential outcome model), `flogit`, `fprobit`, `fhetprobit(varlist)`.
**`tmodel`** (for `ipw`, `ipwra`, `aipw`, `psmatch`): `logit` (**default**), `probit`, `hetprobit(varlist)`.
⚠️ **"For multivalued treatments, only `logit` is available and MULTINOMIAL LOGIT is used."**

**`stat`:** `ate` (**default**), `atet`, `pomeans` — ⚠️ **but `nnmatch` and `psmatch` offer only `ate` and
`atet`** (no `pomeans`).

**Options common to `ra`/`ipw`/`ipwra`/`aipw`:** `vce(robust | cluster clustvar | bootstrap | jackknife)`,
`level(#)`, `aequations`, `display_options`, `maximize_options`, `control(# | label)`, `tlevel(# | label)`,
`coeflegend`. **`pstolerance(#)` and `osample(newvar)` are present for `ipw`, `ipwra`, `aipw`** (and
`psmatch`) **but NOT for `ra`.**
**`aipw` additionally has `nls` and `wnls`** — estimate conditional means by (weighted) nonlinear least squares.
Prefixes for these four: `bayesboot`, `bootstrap`, `by`, `collect`, `jackknife`, `statsby`;
`fweights`, `iweights`, `pweights` (not with `bootstrap`).

⚠️ **The matching commands are different:** only `by`, `collect`, `statsby` are allowed and **only `fweights`**.

## 44.2 `teffects nnmatch` — the options that matter

| Option | Notes |
|---|---|
| `nneighbor(#)` | matches per observation; **default 1**. "must specify an integer greater than or equal to 1 but **no larger than the number of observations in the smallest treatment group**" |
| **`biasadj(varlist)`** | ⚠️ **"Abadie and Imbens (2006, 2011) show that nearest-neighbor matching estimators are NOT CONSISTENT when matching on TWO OR MORE CONTINUOUS covariates and propose a bias-corrected estimator that is consistent."** **By default, no correction is performed.** |
| `ematch(varlist)` | exact matching. All must be numeric; may be factors. ⚠️ **"`teffects nnmatch` exits with an error if any observations do not have the requested exact match."** |
| `vce(robust [, nn(#)])` / `vce(iid)` | ⚠️ **"By default, `teffects nnmatch` uses ROBUST standard errors estimated using TWO matches."** |
| `dmvariables` | display the matching variables |
| `caliper(#)` | maximum distance for a potential match. **By default, all observations are potential matches regardless of how dissimilar.** If an observation lacks `nneighbor(#)` matches, the command **exits with an error**; use `osample()` to identify the deficient ones. |
| `dtolerance(#)` | tolerance for **exact** matches; default **`sqrt(c(epsdouble))`**. "Integer-valued variables are usually used for exact matching. `dtolerance()` is useful when **continuous** variables are used for exact matching." |
| `osample(newvar)` | flags observations without at least `nneighbor(#)` matches in the opposite treatment group within `caliper(#)` (metric matching) or `dtolerance(#)` (exact matching). ⚠️ **"The `vce(robust, nn(#))` option ALSO requires at least `#` matches in the SAME treatment group"**; **"the ATET using `vce(iid)` requires only `nneighbor(#)` CONTROL group matches for the treated group."** |
| `control()`, `tlevel()` | defaults: **first** and **second** treatment level; **may not specify the same level**; `tlevel()` **only with `atet`** |
| **`generate(stub)`** | store the observation numbers of the nearest neighbors in `stub1`, `stub2`, … ⚠️ **"This option is REQUIRED if you wish to perform postestimation based on the matching results. The number of variables generated may be MORE than `nneighbor(#)` because of tied distances."** |
| `metric(metric)` | `mahalanobis` (**default** — inverse sample covariate covariance), `ivariance` (inverse **diagonal** sample covariate covariance), `euclidean` (identity), `matrix matname` (user-supplied scaling matrix) |

⚠️⚠️ **Two inference warnings:** "**The standard derivative-based standard-error estimators CANNOT be used by
`teffects nnmatch`, because these matching estimators are NOT DIFFERENTIABLE.** The implemented methods were
derived by Abadie and Imbens (2006, 2011, 2012)." And: **"As discussed in Abadie and Imbens (2008), BOOTSTRAP
estimators do NOT provide reliable standard errors for the estimator implemented by `teffects nnmatch`."**

## 44.3 `teffects psmatch`

Options: `nneighbor(#)` (default 1); `vce(robust [, nn(#)])` or `vce(iid)`; `level(#)`; `caliper(#)`;
`pstolerance(#)`; `osample(newvar)`; `control()`, `tlevel()`; **`generate(stub)`**; `coeflegend`.
Only `ate` and `atet`. Matching is on the **estimated propensity score**, i.e. a single continuous covariate,
so **no `biasadj()` is needed**.

## 47. `teffects multivalued` *(pp. 627–636)*

"multivalued treatments refer to cases in which each subject could receive **one of several different
treatments** or else not receive treatment at all." Examples: 10 mg / 20 mg / 30 mg / no dose;
**a comprehensive skills training program, a one-day resumé workshop, or neither**. "We first want to be able
to compare a patient receiving the 10 mg dose with a patient receiving no dose … Once we can make those
comparisons, we can then, for example, compare the efficacy of a 30 mg dose with that of a 20 mg dose."

⚠️⚠️ **"You can use `teffects ra`, `teffects ipw`, `teffects ipwra`, and `teffects aipw` to estimate
multivalued treatment effects. However, the theory developed in Abadie and Imbens (2006, 2012) has NOT been
extended to handle multivalued treatments, so YOU CANNOT USE `teffects nnmatch` OR `teffects psmatch` in these
cases."**

Further reading: Cattaneo (2010); Imbens (2000); Wooldridge (2010, sec. 21.6.3).

## 49. `teffects postestimation` *(pp. 653–660)*

**`predict` statistics, by estimator**

| statistic | after `aipw`/`ipwra` | after `ipw` | after `nnmatch`/`psmatch` | after `ra` |
|---|---|---|---|---|
| `te` treatment effect | ✓ default | — | ✓ default | ✓ default |
| `cmean` conditional mean at treatment level | ✓ | — | — | ✓ |
| `po` potential outcome | — | — | ✓ | — |
| `distance` nearest-neighbor distance | — | — | ✓ | — |
| `ps` propensity score | ✓ | ✓ default | ✓ (**`psmatch` only**) | — |
| `xb` linear prediction | ✓ | ✓ (for the propensity score) | — | ✓ |
| `psxb` linear prediction for the propensity score | ✓ | — | — | — |
| `lnsigma` log √(conditional latent variance) for a `hetprobit()` **outcome** model | ✓ | ✓ (treatment model) | ✓ (treatment model) | ✓ |
| `pslnsigma` log √(latent variance) for a `hetprobit()` **treatment** model | ✓ | — | — | — |

⚠️ **After `nnmatch` and `psmatch`: "These statistics are available for the ESTIMATION SAMPLE ONLY and require
the estimation option `generate(stub)`. This is because of the NONPARAMETRIC NATURE of the matching
estimator."** You specify **one** new variable with `te` and `lnsigma`, and **one or two** with `po` and `ps`.

**Default-`tlevel()` and variable-count rules (aipw/ipwra):**
- one new variable, no `tlevel()` ⇒ **`te` and `psxb` assume the FIRST NONCONTROL level**;
  **`cmean`, `ps`, `xb`, `lnsigma` assume the FIRST level**.
- **one or `t`** new variables with `cmean`, `ps`, `xb`, `lnsigma`; **one or `t − 1`** with `te`, `psxb`,
  `pslnsigma`.
- After `ipw`: **one or `t`** with `ps`; **one or `t − 1`** with `xb` and `lnsigma`.
- After `ra`: **one or `t`** with `cmean`, `xb`, `lnsigma`; **one or `t − 1`** with `te`.

Also of special interest after `teffects`: **`tebalance`** and **`teoverlap`**.

---

# 52. `telasso` — Treatment-effects estimation using lasso
*(pp. 682–703)*

## 52.1 Description

Estimates **ATE, ATET, and POMs by augmented inverse-probability weighting (AIPW) while using lasso methods
to select from potential control variables**. "AIPW estimators combine aspects of regression-adjustment and
inverse-probability-weighted methods. **AIPW estimators have the double-robust property.**"
Outcome: **continuous, binary, count, or nonnegative.** Treatment: **binary.**
See also `[LASSO] Lasso inference intro`.

**Menu:** Statistics ▸ Causal inference/treatment effects ▸ {Continuous | Binary | Count | Nonnegative}
outcomes ▸ **AIPW with lasso covariate selection**.

## 52.2 Syntax

```stata
telasso (ovar omvarlist [, omodel om_options]) (tvar tmvarlist [, tmodel tm_options]) [if] [in] [weight] [, stat options]
```
`omodel`: `linear` (**default**), `logit`, `probit`, `poisson` (exponential-mean).
`tmodel`: `logit` (**default**), `probit`.
`stat`: `ate` (**default**), `atet`, `pomeans`.

**Quick start:** `telasso (y1 x1-x100) (treat w1-w100)` — "use lassos to select variables from `x1–x100` for
the outcome model and from `w1–w100` for the treatment model."

## 52.3 Options

**`om_options` (outcome model)**

| Option | Notes |
|---|---|
| `lasso([#,] lasso_options)` | ⚠️ **"Specify a `#` followed by the options to apply settings to the lasso of `ovar` AT TREATMENT LEVEL `#` ONLY. This option is REPEATABLE as long as a different treatment level is given in each specification."** Without `#`, applies to all treatment levels. `lasso_options` = `selection()`, `grid()`, `stop()`, `cvtolerance()`, `bictolerance()`, `tolerance()`, `dtolerance()`. **`lasso([#,] selection())` overrides any global `selection()` for that treatment level.** |
| `sqrtlasso` / `sqrtlasso([#,] lasso_options)` | square-root lassos instead. ⚠️ **"not allowed if `omodel` is `logit`, `probit`, or `poisson`"** (i.e. **linear only**) |
| `noconstant` | |
| **`ainclude(varlist)`** | variables **always included** in the outcome model; "Lassos will choose to include or exclude other variables in `omvarlist`" |
| `noselection` | **do not perform model selection** in the outcome model |
| `exposure(varname_e)` | ⚠️ **only when `omodel` is `poisson`** |

**`tm_options` (treatment model):** `lasso(lasso_options)`, `noconstant`, `ainclude(varlist)`, `noselection`.

**Selection**

| Option | Notes |
|---|---|
| `selection(plugin)` | **the default** — "selects `λ*` based on a 'plugin' iterative formula dependent on the data" |
| `selection(cv)` | the `λ*` giving the minimum of the CV function |
| `selection(adaptive)` | adaptive lasso. ⚠️ **"cannot be specified when `sqrtlasso()` is specified for the outcome model"** |
| `selection(bic)` | the `λ*` giving the minimum of the BIC function |
| **`xfolds[(#)]`** | ⚠️ **"Not specifying `xfolds` or `xfolds(#)` is equivalent to specifying `xfolds(1)`. In other words, BY DEFAULT NO CROSS-FITTING IS DONE. Specifying `xfolds` ALONE is equivalent to `xfolds(10)`."** |
| **`resample[(#)]`** | "sample splitting be repeated and results averaged. **This reduces the effects of the randomness of sample splitting on the estimated coefficients.**" |

⚠️ **"Separate lassos are estimated for the outcome variable AT EACH TREATMENT LEVEL and for the treatment
variable. Specifying `selection()` changes the selection method for ALL these lassos."**

**Other:** `vce(robust | cluster clustvar)` **only**; `level(#)`; `display_options`; `rseed(#)`; `verbose`;
`[no]log`; `pstolerance(#)`; `osample(newvar)`; `control(# | label)`; **`reestimate`** ("refit the model after
using `lassoselect` to select a different `λ*`"); `noheader`; `coeflegend`. `collect` allowed.

⚠️ **Weights:** "**Default weights are not allowed.** `iweights` are allowed when `selection(plugin)`,
`selection(adaptive)`, `selection(cv)`, or `selection(bic)` is specified. **`fweights` are allowed when
`selection(plugin)` or `selection(bic)` is specified.**"

## 53. `telasso postestimation` *(pp. 704–706)*

Of special interest: **`teoverlap`**, **`tebalance`**, plus the lasso toolkit — **`bicplot`**, `coefpath`\*,
`cvplot`\*, **`lassocoef`** (display selected coefficients), **`lassoinfo`**, **`lassoknots`** (knot table of
coefficient selection and measures of fit), `lassoselect`\*.
\* ⚠️ **`coefpath`, `cvplot`, and `lassoselect` require the lasso selection method to be `selection(cv)`,
`selection(adaptive)`, or `selection(bic)`.**

```stata
predict [type] {stub* | newvar | newvars} [if] [in] [, statistic tlevel(treat_level)]
```
| statistic | Notes |
|---|---|
| `te` | treatment effect — **the default**; **one** new variable; **for the noncontrol treatment level** |
| `cmean` | conditional mean at treatment level |
| `ps` | propensity score |
| `xb` | linear prediction |
| `psxb` | linear prediction for the propensity score; **one** new variable |

⚠️ **"Option `tlevel()` may NOT be combined with `te` or `psxb`."** Without `tlevel()` and with one new
variable, **`cmean`, `ps`, and `xb` assume the CONTROL level**; otherwise specify **two** new variables
(control and noncontrol).

---

# 54. `teoverlap` — Overlap plots
*(pp. 707–713)*

Plots the estimated densities of the probability of getting each treatment level after **`teffects` and
`stteffects`**.

```stata
teoverlap [, treat_options kden_options]
```
| Option | Notes |
|---|---|
| `ptlevel(treat_level)` | which level's predicted probabilities; **default = the first treatment level** |
| `tlevels(treatments)` | conditioning treatment levels; **default all** |
| `nolabel` | use values, not value labels |
| `kernel(kernel)` | **`triangle` is the default**; also `epanechnikov`, `epan2`, `biweight`, `cosine`, `gaussian`, `parzen`, `rectangle` |
| `n(#)` | evaluation points; **default `e(N)`** |
| `bwidth(#)` | half-width of the kernel |
| `at(var_x)` | evaluate the density at the values in `var_x` |
| `line#opts()`, `addplot()`, `twoway_options` | rendering |

**Multivalued example from Quick start:**
```stata
. teoverlap, ptlevel(3) tlevels(2 3)
. teoverlap, ptlevel(3) tlevels(2 3) legend(label(1 "Treated 2") label(2 "Treated 3"))
```
*(Same interpretation guidance as `lateoverlap`: mass piling up near 0 or 1 with little shared support signals
an overlap violation — Busso, DiNardo, and McCrary 2014.)*

---

# 55. `xthdidregress` — Heterogeneous difference in differences for panel data ⁺
*(pp. 714–735)*

## 55.1 What differs from `hdidregress`

Same four estimators (**extended TWFE** per Wooldridge 2021; **RA, IPW, AIPW** per Callaway and Sant'Anna 2021),
same estimand `θ(g,t)`, same estimator-choice logic ("If the model for the outcome is correctly specified, RA
and TWFE are best, **with TWFE being more efficient**. If the treatment model is correctly specified, IPW should
be best. AIPW … **double robustness**").

⚠️ **The differences:**
- **For PANEL data.** "**A panel variable AND a time variable must be specified using `xtset`.**"
- **There is NO `time()` option** — the time variable comes from `xtset`. `group(groupvar)` is the only
  required option.
- **`fweights`, `aweights`, `pweights` allowed, but "Weights must be constant within panel."**

```stata
xthdidregress twfe (ovar [omvarlist]) (tvar)             [if] [in] [weight], group(groupvar) [options]
xthdidregress ra   (ovar [omvarlist]) (tvar)             [if] [in] [weight], group(groupvar) [options]
xthdidregress ipw  (ovar)             (tvar [tmvarlist]) [if] [in] [weight], group(groupvar) [options]
xthdidregress aipw (ovar [omvarlist]) (tvar [tmvarlist]) [if] [in] [weight], group(groupvar) [options]
```
Options are identical to `hdidregress`: `controlgroup(never|notyet)`, `cohortvar(cvar[, replace])`,
`usercohort(varname)`, `basetime(adaptive|common)` †, `hettype(timecohort|time|cohort)` ‡,
`over(cohort|timecohort)` ⁺‡, `noxinteract` ⁺‡, `vce(cluster clustvar | robust | bootstrap | jackknife)`,
`level(#)`, `[no]log`, `nodots`, `display_options`, `coeflegend`.
⚠️ **`vce(cluster clustvar)` is the default, using the `group()` variable; "Specifying `vce(robust)` is
EQUIVALENT to specifying `vce(cluster clustvar)`" with that same variable.**

**Menu:** Statistics ▸ Causal inference/treatment effects ▸ Continuous outcomes ▸ Heterogeneous DID ▸
**Panel-data heterogeneous DID (TWFE / RA / IPW / AIPW)**.

## 55.2 Worked example — AKC dog-breed registrations

Outcome `registered` (American Kennel Club registrations); treatment `movie` (breed featured as a movie
protagonist); covariate `best` (won **Best in Show** at the Westminster Kennel Club in the 10 years before
2034). ⚠️ **"We use simulated data, but there is some evidence of the effect of movies on dog breed
registrations. See, for example, Ghirlanda, Acerbi, and Herzog (2014)."**

Design: **141 breeds, 2031–2040. None treated at the start; 4 breeds featured in 2034; 7 more in 2036;
22 more in 2037; none thereafter.**

## 55.3 Methods and formulas

Data `{y_it, x_it, d_it, z_it}`; `y_it(g)` = potential outcome if first treated at `g`; `y_it(0)` = never
treated; `G_ig = 1` if first treated at `g`; **`G_i0 = 1` for never treated**; **"We assume that once a unit is
treated, it will remain treated."**
```
θ(g,t) = E{ y_t(g) − y_t(0) | G_g = 1 }                                       (ATET)
```
⚠️ **"All the four estimators provided in `xthdidregress` AND `hdidregress` estimate `θ(g,t)`."**

**RA/IPW/AIPW** — same reduction to a two-group two-period DiD; `C^NEV = G_0`;
`C^NY_{g,t} = (1 − G_g)(1 − d_t)`. Callaway and Sant'Anna (2021) prove
`θ(g,t) = θ_RA = θ_IPW = θ_AIPW`, and **"unlike the nonestimable `θ(g,t)`, the estimands … are estimable
because only the observed random variables … are used."**

**Three steps, with the panel-specific twist:**
1. Restrict to times `t` and `t₀`, keeping cohort `g` and control `C*_{g,t}`.
   `basetime(adaptive)`: `t₀ = g − 1` if `t ≥ g`, else `t₀ = t − 1`. `basetime(common)`: `t₀ = g − 1`.
   ⚠️ **"ONLY THE PAIRED OBSERVATIONS ARE USED. In other words, unit `i` will be used if it is observed at BOTH
   times `t` and `t₀`."** *(This is the panel counterpart of the repeated-cross-section `S_i(g,t)` rule.)*
2. Parametric nuisance models, spelled out concretely:
   - **(a) run a LINEAR regression of `y_t − y_{t₀}` on `x` when `C*_{g,t} = 1`** — i.e. on the **first
     difference of the outcome, in the control group**;
   - (b) call the linear predictor `m̂_{g,t}(x)`;
   - **(c) run a LOGIT regression of `G_g` on `z`**;
   - (d) call the fitted probability `p̂_{g,t}(z)`.
3. Plug into the RA / IPW / AIPW estimating equation, replacing `E(·)` by the sample average.

**VCE:** the influence-function approach of **theorem 2 in Callaway and Sant'Anna (2021)** — "numerically
equivalent to the GMM approach … much faster because it avoids computing the covariance matrix for the
parameters in the nuisance functions."

**TWFE.** Base model `y_it = α_i + γ_t + x_it·β + d_it·τ + ε_it`, extended by Wooldridge (2021) to
```
y_it = η + Σ_{g=q}^{T} G_ig·α_g + Σ_{s=q}^{T} f_s·γ_s + Σ_{g=q}^{T} Σ_{s=g}^{T} d_it·G_ig·f_s·τ_gs
         + Σ_{g=q}^{T} G_ig·x_i·α^x_g + Σ_{s=q}^{T} f_s·x_i·γ^x_s
         + Σ_{g=q}^{T} Σ_{s=g}^{T} d_it·G_ig·f_s·x_i·τ^x_gs + x_it·β + ε_it            (TWFE)
```
fitted by the **Mundlak (1978)** pooled-OLS estimator: "**This gives the same point estimates as using the
within estimator of `xtreg …, fe` for the parameters in equation (TWFE) but has DIFFERENT DEGREES OF FREEDOM
because of the additional terms added by the Mundlak approach.**" Same `margins` equivalences, same
**modified Mundlak regression with demeaned covariates** and GMM-style standard errors as in `hdidregress`.

**Additional reference:** Ghirlanda, Acerbi & Herzog (2014) — evidence on movies and dog-breed registrations.

# 56. `xthdidregress postestimation` *(p. 736)*
Shares the entry with `hdidregress postestimation` — see §16 above (`estat ptrends`, `estat atetplot`,
`estat aggregation`, `estat moderation`, `estat sci`).

---

# 57. `xtswitchdid` — DiD with switching treatments for panel data ⁺
*(pp. 737–765)*

## 57.1 Description

Estimates **event-study effects for panel data** using the heterogeneous DiD estimator of **de Chaisemartin
and D'Haultfœuille (2026)**. "These effects are **dynamic** treatment effects that are of interest in event
studies, which explore how treatment effects change over time. **Treatments can be binary or multivalued.
Switching (nonabsorbing) treatments are also allowed — subjects may switch in and out of treatment or to
different levels of treatment.**"

**Menu:** Statistics ▸ Causal inference/treatment effects ▸ Continuous outcomes ▸ Heterogeneous DID ▸
**Panel-data DID with switching treatments**.

## 57.2 Syntax

```stata
xtswitchdid (ovar [omvarlist]) (tvar) [if] [in] [weight], group(groupvar) [options]
```
- `tvar` **indicates the treatment level for each observation and may be binary or multivalued.**
- ⚠️ **"A panel variable and a time variable must be specified using `xtset`."**
- ⚠️ **"If the variable specified by `group()` is COARSER than the panel variable, then `omvarlist` may not
  contain factor variables."**
- ⚠️ **Only `iweights` are allowed, and "Weights must be constant within panels."**
- `by`, `collect`, `statsby` allowed.

| Option | Notes |
|---|---|
| **`group(groupvar)`** required | the group level at which treatment occurs; **also defines the clusters for the default cluster–robust SEs**. "`groupvar` may be the panel variable defined in `xtset`, which **must in any case be NESTED within the levels defined by `groupvar`**." |
| `supergroup(supergroupvar)` | "a supergroup variable **within levels of which groups can be compared with each other**. `groupvar` must be nested in `supergroupvar`. For example, if `groupvar` specifies **counties**, `supergroupvar` may specify **states**." ⚠️ **"If no supergroup variable is specified, switchers are compared with ALL available control groups with the same initial treatment value. If a supergroup variable is specified, switchers are compared with only control groups that are ALSO IN THE SAME SUPERGROUP."** |
| `switchgroup(all\|in\|out)` | **default `all`.** **Switchers-in**: first treatment different from the initial treatment is **greater**. **Switchers-out**: **less**. |
| `controlgroup(all\|never)` | **default `all`.** **Never-switchers** keep the same treatment value until the last period; **not-yet-switchers** keep their initial value up to a specific period. |
| **`path(pathspec)`** | path-specific effects; **only switchers whose path matches are included**. Two forms: a **numlist** starting at the period before treatment — e.g. `0 2 2 2` means "initial treatment value 0 and then stay at the treated value of 2 for at least 3 periods" — or an **indicator variable** (1 or any positive number for the desired path). ⚠️ **"Path variables must indicate only ONE distinct path, which will be TRUNCATED at the length specified by `neffects()` if needed. If multiple groups have the same treatment path, the path variable need not indicate the path in every such group; an indicator for ONE such group is sufficient."** Generate with `estat paths` or manually. |
| `neffects(#)` | maximum number of event-study effects, **starting from exposure ℓ = 1**; default = all available |
| **`commonswitchers`** | ⚠️ **"If `commonswitchers` is not specified, ALL available switchers are used for each effect, which typically means that SHORTER EXPOSURES ARE ESTIMATED USING MUCH MORE DATA THAN LONGER EXPOSURES. Specifying `commonswitchers` ensures that the same set of data is used for all estimated effects."** With `neffects()`, the common set is common **up to** that maximum. |
| **`raw`** | disables normalization. ⚠️ **The default is to normalize the effect at exposure ℓ "by the AVERAGE INCREMENTAL TREATMENT DOSE experienced by switching groups, relative to their baseline treatment, over the ℓ periods starting from when they first switch."** |
| `nolistwise` | "observations where the outcome or covariates are missing **may still be used to infer treatment paths**" |
| `vce(cluster clustvar \| robust \| bootstrap \| jackknife)` | default `vce(cluster groupvar)`. ⚠️ **"If `clustvar` is specified as another variable, it must NEST the variable specified in `group()`."** `vce(robust)` ≡ `vce(cluster groupvar)`. Bootstrap/jackknife sample **at the panel level**. |
| `level(#)`, **`showsupergroups`**, `display_options`, `coeflegend` | `showsupergroups` tabulates the initial-treatment table **by initial treatment AND supergroup**; no effect if `supergroup()` is not given |

## 57.3 Methods and formulas

Data `{y_gt, d_gt}` for groups `g = 1,…,G` at `t = 1,…,T`; `n_gt` = number of panels in each group.
⚠️ **"If `n_gt > 1` so that the dataset is not aggregated to the group level, OUTCOMES ARE TRANSFORMED TO
GROUP-LEVEL MEANS. Treatments are REQUIRED to be constant within group-time cells and are also collapsed to
the group level."**

`y_gt(d)` = potential outcome under the `T`-length treatment path `d`; `D = (d₁,…,d_G)`.
⚠️ **"We do NOT require initial treatment values `d_{g1}` to be zero or any other particular or common
value."** Groups whose treatment changes at least once are **switchers**; `s_g = +1` for switchers-in,
`−1` for switchers-out.
⚠️⚠️ **"In a group for which treatment BOTH rises above AND falls below the group's initial treatment value at
some point … `s_g` is UNDEFINED. SUCH GROUPS ARE EXCLUDED FROM THE ESTIMATION SAMPLE."**

Timing objects:
- `t_g` = **the last period for which group `g`'s treatment has not yet changed** from `d_{g1}`.
- `T_g ≥ t_g` = the last period for which there exists some group `g′` with `d_{g′1} = d_{g1}` and
  `t_g < t_{g′} = T_g`. ⚠️ **"In other words, there exists a group that can serve as a control for group `g`
  IF AND ONLY IF `t_g < T_g`."**
- `ℓ = 1,…,L` indexes periods of exposure **relative to the last untreated period `t_g − 1`**, with `L` the
  maximum of `T_g − t_g` across groups; `n_ℓ` = number of groups with `t_g + ℓ ≤ T_g`.

**Normalized event-study estimand:**
```
δ^n_ℓ = (1/δ^d_ℓ)·Σ_{g: t_g+ℓ ≤ T_g} s_g·n_{g,t_g+ℓ}·E{ y_{g,t_g+ℓ} − y_{g,t_g+ℓ}(d_{g,1},…,d_{g,1}) | D }

δ^d_{g,ℓ} = Σ_{k=0}^{ℓ−1} ( d_{g,t_g+k} − d_{g,1} )        ← the total "DOSE" received from t_g to t_g+ℓ
δ^d_ℓ     = Σ_{g: t_g+ℓ ≤ T_g} | δ^d_{g,ℓ} |               ← total of ABSOLUTE doses across estimable groups
```
"For each group, we are concerned with the difference between the **actual** treatment path the group
experienced up to period `t_g − 1 + ℓ` and a **counterfactual** path where the group remained at their initial
treatment level."

**Estimator:**
```
δ̂^n_ℓ = (1/δ^d_ℓ)·Σ_{g: t_g+ℓ ≤ T_g} s_g·n_{g,t_g+ℓ}·{ (y_{g,t_g+ℓ} − y_{g,t_g})
        − (1/n_{t_g+ℓ})·Σ_{g′: d_{g′1}=d_{g1}, t_{g′} > t_g+ℓ} n_{g′,t_g+ℓ}·(y_{g′,t_g+ℓ} − y_{g′,t_g}) }

with   n_gt = Σ_{g′} 1( d_{g′1} = d_{g1} ,  t_{g′} + 1 > t )
```
⚠️ **"When `controlgroup(never)` is specified, the control groups for group `g` are defined the same way,
except that groups whose treatments EVER change from their initial treatments are excluded as controls."**
⚠️ **"The RAW event-study effect `δ_ℓ` and its estimator are IDENTICAL to their normalized equivalents with
`δ^d_ℓ` replaced by `n_ℓ`."**

**Standard errors.** "By default, the **analytic** standard errors given in de Chaisemartin and D'Haultfœuille
(2026) and its companion technical documentation (**de Chaisemartin et al. 2025**) are computed."
⚠️ **"Note that these standard errors CAN BE CONSERVATIVE, particularly when there are FEW GROUPS ASSOCIATED
WITH EACH INITIAL TREATMENT LEVEL."**

Written as a group-level aggregation, `δ̂^n_ℓ = (1/δ^d_ℓ)·Σ_g 1(ℓ ≤ T_g − 1)·Δ̂_{g,ℓ}` with
```
Δ̂_{g,ℓ} = (1/n_ℓ)·Σ_{t=ℓ+1}^{T_g} { (n^in_{gtℓ} − n^out_{gtℓ})/n_gt · 1(t_g + 1 > t) + s_g·1(t_g + ℓ = t) }·n_gt·(y_gt − y_{g,t−ℓ})
n^in_{gtℓ} = Σ over g′ with s_{g′}=1, t_{g′}+ℓ=t, d_{g′1}=d_{g1}, n_{g′t}>0  of n_{g′t}      (n^out analogously with s_{g′} = −1)
```
Variance and covariance:
```
σ̂²_{ℓ,n}   = (n²_ℓ / (δ^d_ℓ)²) · Σ_g 1(ℓ ≤ T_g − 1)·(Δ̂^V_{g,ℓ})²         with Δ̂^V_{g,ℓ} = Δ̂^V_{g,ℓ,in} + Δ̂^V_{g,ℓ,out}
σ̂^n_{ℓ,ℓ′} = (n_ℓ·n_{ℓ′} / (δ^d_ℓ·δ^d_{ℓ′})) · Σ_g 1(ℓ ≤ T_g − 1)·1(ℓ′ ≤ T_g − 1)·Δ̂^V_{g,ℓ}·Δ̂^V_{g,ℓ′}
```
with `r^in_{gtℓ} = √(n_coh/(n_coh − 1))`, `n_coh` = the number of groups in the cohort used to compute
`m̂^in_{gtℓ}`. ⚠️ **"If CLUSTERED variance–covariance estimators are requested, the size of the cohorts used to
construct `m̂^in`, `m̂^out`, `r^in`, `r^out` is determined by the NUMBER OF CLUSTERS REPRESENTED, rather than
the number of groups in each cohort"**, giving
```
σ̂²_{ℓ,n} = (n²_ℓ/(δ^d_ℓ)²)·Σ_{c=1}^{C} { Σ_{g∈g_c} 1(ℓ ≤ T_g − 1)·Δ̂^V_{c,ℓ} }²
```

**Covariates.** "if covariates are not aggregated up to the group level, **means are taken** so that there is
one observation for each `(g,t)` cell." The estimator is unmodified **except that `y_{g,t_g+ℓ} − y_{g,t_g}` is
replaced by `y_{g,t_g+ℓ} − y_{g,t_g} − (x_{g,t_g+ℓ} − x_{g,t_g})′·π̂_{d_{g1}}`**, where `π̂_{d_{g1}}` comes from
"regression of the **first differences of `y_gt` on first differences of `x_gt`**, entering **both linearly and
interacted with indicator variables corresponding to each distinct value of `d_{g1}`**, after **partialing out
the full set of time fixed effects** (also both linearly and interacted with those indicators), fit on the
subset of group-time cells **where `t_g ≥ t`**, and with **importance weights given by `n_gt`**."
The variance gains an extra term `e_{g,ℓ}` that "**corrects for the fact that the differences were constructed
using the estimated quantities `π̂_{d_{g1}}`.**"

# 58. `xtswitchdid postestimation` *(pp. 766–772)*

| Command | Description |
|---|---|
| **`estat ptrends`** | **parallel-trends and no-anticipation test using PLACEBOS** — "tests whether all available placebos are equal to zero and optionally displays the placebo estimates in a graph" |
| **`estat eventplot`** | plot the event-study effects at each exposure |
| **`estat total`** | **aggregate the event-study effects across exposures to give an AVERAGE TOTAL EFFECT** |
| **`estat paths`** | "tabulates the treatment paths observed in the estimation sample and **generates a variable encoding the relevant treatment path for each group**. It optionally produces **indicator variables for each path, which can be used by the main command to produce path-specific estimates.**" |

Also: `estat summarize`, `estat vce`, `estimates`, `etable`, `lincom`, `nlcom`, `test`, `testnl`.

```stata
estat ptrends   [, level(#) graph[(graph_opts)] alleffects]
estat eventplot [, level(#) graph_opts]
estat total     [, level(#)]
estat paths     [, pathlen(#) freqsort generate(pathstub) pathvar(pvar[, replace])]
```
- `estat ptrends`: **`alleffects` plots the main effects together with the placebo estimates.**
- `estat paths`: `pathlen(#)` sets the path length; **`freqsort`** lists paths in **descending frequency
  order**; **`generate(pathstub)`** creates `pathstub1`, `pathstub2`, … indicator variables (the input to
  `path()`); `pathvar(pvar[, replace])` names the generated path variable.
- `graph_opts`: `noci`, `marker_options`, `connect_options`, `ciopts(area_options)`, `twoway_options`.

⚠️ **The intended workflow:** `xtswitchdid` → `estat paths, generate(p)` → re-run
`xtswitchdid …, path(p1)` for a path-specific estimate; and always `estat ptrends` to test parallel trends
and no anticipation via placebos.

---

# 59. Glossary
*(pp. 773–780 — reproduced in full, condensed)*

**absorbing treatment.** "A binary treatment is said to be absorbing when units that receive the treatment
**remain treated in subsequent periods**. When a treatment variable is **multivalued**, absorbing treatments are
those for which units, **once having switched away from their initial treatment level, do not switch their
treatment level again**." (`nonabsorbing treatment` → see this entry.)

**analysis time.** "like time, except that 0 has a special meaning: `t = 0` is the **time of onset of risk**,
the time when failure first became possible. … The **origin** is the time corresponding to `t = 0`, which can
**vary subject to subject**. Thus `t = time − origin`."

**anticipatory effect.** "In an event study, anticipatory effects … are any observed effects of an event on an
outcome **at time periods before the event actually happens**. Anticipatory effects occur when **units in the
study change their behavior in anticipation of the event**."

**augmented inverse-probability-weighted (AIPW) estimator.** "an IPW estimator that includes an **augmentation
term that corrects the estimator when the treatment model is misspecified**. When the treatment is correctly
specified, the augmentation term **vanishes as the sample size becomes large**. … uses both an outcome model
and a treatment model and is a **doubly robust** estimator."

## The mediation effect family — the exercise/endorphins mnemonic

All five definitions use the same example: **exercise (treatment) → endorphin production (mediator) →
well-being (outcome)**, plus a direct path.

| Term | Pearl name | Definition (in the exercise example) |
|---|---|---|
| **ADTE** = average direct treatment effect | **NDE**, also *pure* natural direct effect | everyone exercised **but with endorphins set to the levels if NO ONE exercised**, vs. no one exercised |
| **ADTET** = average direct treatment effect w.r.t. the treated | **TNDE** = total natural direct effect | everyone exercised, vs. no one exercised **but with endorphins set to the levels if EVERYONE exercised** |
| **AITE** = average indirect treatment effect | **NIE**, also *total* natural indirect effect | everyone exercised, vs. everyone exercised **but with endorphins set to the levels if no one exercised** |
| **AITEC** = average indirect treatment effect w.r.t. controls | **PNIE** = pure natural indirect effect | no one exercised **but with endorphins set to the levels if everyone exercised**, vs. no one exercised |
| **TE** = total effect | **ATE** | everyone treated vs. no one treated; "also referred to as the **total average treatment effect** and the **marginal total effect**" |

**mediator-specific natural effect.** "the direct or indirect effect … in causal mediation models with
**multiple mediators that are causally ordered** and where a focus is put on the causal pathway related to ONE
of the mediators **while paths related to the remaining mediators are combined**. … **type-1** mediator-specific
effects refer to … the mediator that appears **first** in the causal sequence. **Type-2** … the mediator that is
**caused by** the first mediator."

**causal mediation analysis.** "disentangles the causal mechanisms that operate between a cause and an effect
by decomposing causal effects … into direct and indirect effects."
**mediator.** "an **intermediary variable on the causal pathway** between a treatment, or exposure, and an
outcome variable."

## Core causal-inference terms

**ATE / ATET.** ATE = "the average effect of the treatment among **all individuals in a population**."
ATET = "the average effect of the treatment among **those individuals who actually get the treatment**."

**potential outcome.** "the outcome an individual would obtain if given a specific treatment."
**counterfactual.** "an outcome a subject **would have obtained had that subject received a different level of
treatment**."
**POMs.** "the means of the potential outcomes for a specific treatment level. … **The average treatment effect
is the difference between the potential-outcome mean for the treated and the potential-outcome mean for the not
treated.**"
**individual-level treatment effect.** "the difference between **two potential outcomes for an individual**."

**CATE / IATE / GATE / GATES.**
- **CATE** — "the average of the treatment effects **conditional on a set of variables**."
- **IATE** — "conditional on **observation-level characteristics**. There is **one IATE for each observation**."
- **GATE** — "conditional on being in one of the **prespecified** groups. There is a GATE for each group."
- **GATES** (sorted group ATE) — "using a **prespecified NUMBER of groups**. The groups are determined by
  **quantiles of individual-level treatment-effects values**."

**LATE.** "the average of the treatment effect for the **subpopulation of individuals who comply with their
assigned treatments**."
**complier.** "In an **experimental** setting, compliers are units that **adhere to the treatment status they were
assigned**. In an **observational-data** setting, an instrumental variable may **motivate** units to self-select
into a certain treatment status; compliers are then units that **opt for the treatment status they were
motivated into**."

**conditional-independence assumption.** "requires that the **common variables that affect treatment assignment
and treatment-specific outcomes be OBSERVABLE**. … also known as a **selection-on-observables** assumption
because its central tenet is the **observability** of the common variables that generate the dependence."
(`unconfoundedness`, `selection-on-observables`, `CI assumption` → see this entry.)
**overlap assumption.** "requires that each individual have a **positive probability of each possible treatment
level**."
**i.i.d. sampling assumption.** "each observation is **unrelated to (independent of) all the other
observations** and … each observation is a **draw from the same (identical) distribution**."
**observational data.** "treatment assignment is **not controlled by those who collected the data**; thus some
**common variables affect treatment assignment and treatment-specific outcomes**."

**conditional mean.** "the mean of `y` conditional on `x` … `E(y|x)`. A conditional mean is also known as a
**regression** or as a **conditional expectation**."
**outcome model** / **treatment model.** Models used to predict the outcome / the treatment-assignment
probabilities as a function of covariates and parameters.
**propensity score.** "the **probability that an individual receives a treatment**."
**multivalued treatment effect.** "a treatment that has more than two values."

## Estimator terms

**doubly robust estimator.** "only needs **one of two auxiliary models** to be correctly specified … consistent
when **either** the outcome model **or** the treatment model is correctly specified."
**estimating-equation (EE) estimator.** "calculates parameter estimates by solving a system of equations. Each
equation … is the **sample average of a function that has mean zero**. These estimators are also known as
**`M` estimators or `Z` estimators in the statistics literature** and as **generalized method of moments (GMM)
estimators in the econometrics literature**."
**RA estimators.** "use **means of predicted outcomes for each treatment level** to estimate each POM."
**IPW estimators.** "use **weighted averages of the observed outcome** … The weights are the **reciprocals of
the treatment probabilities** estimated by a treatment model."
**IPWRA estimators.** "use the reciprocals of the estimated treatment probability as weights to estimate
**missing-data-corrected regression coefficients** that are subsequently used to compute the POMs."
**WRA estimator.** "use means of predicted outcomes … The weights are used to estimate **censoring-adjusted**
regression coefficients."
**matching estimator.** "compares differences between the outcomes of similar — that is, matched —
individuals." **Nearest-neighbor matching** "uses the distance between **observed variables**";
**propensity-score matching** "uses the distance between **estimated propensity scores**."
⚠️ **smooth treatment-effects estimator.** "a **smooth function of the data** so that standard methods
approximate the distribution of the estimator. **The RA, IPW, AIPW, and IPWRA estimators are all smooth
treatment-effects estimators while the NEAREST-NEIGHBOR MATCHING estimator and the PROPENSITY-SCORE MATCHING
estimator are NOT.**" *(This is why matching needs Abadie–Imbens standard errors and why the bootstrap fails.)*

## Event-study terms

**event study.** "evaluate the impact of an event, such as a **sudden policy change or an intervention**, on an
outcome. Estimates of the impact are called **event-study effects**."
**switcher.** "units or groups that **transition across levels of treatment over time or exit treatment
altogether** rather than remaining at their initial treatment level. **Switchers-in** are those whose first
switch is to a treatment level **higher** than their initial level. **Switchers-out** … **lower**."
**treatment path.** "the **sequence of treatment levels** the unit or group experiences during the observed time
periods."
⚠️ **placebo estimator.** "takes **the same form as the estimator of interest** (such as an event-study effect
estimator) but measures the effect **over a period where NO CHANGE IN TREATMENT has occurred**. … can be used to
estimate or test for the presence of **anticipatory effects**. The name 'placebo' … stems from the fact that
anticipatory effects arise **before a treatment has been applied**; that is, **they arise in the absence of
treatment**."

## Survival-analysis terms

**failure event.** "Survival analysis is really **time-to-failure analysis** … Many authors — including Stata —
write as if the failure event can occur only once per subject, **but when we do, we are being sloppy**. Survival
analysis encompasses **repeated failures**."
**hazard / cumulative hazard / hazard ratio.** `h(t)` = "the **instantaneous rate of failure at time `t`
conditional on survival until time `t`**. ⚠️ **Hazard rates can exceed 1** — 'Say that the hazard rate were 3. If
an individual faced a constant hazard of 3 over a unit interval and if the failure event could be repeated, the
individual would be expected to experience **three failures** during the time span.'" `H(t)` = the integral of
`h(t)` from 0 to `t` = "the total number of failures that would be expected to occur up until time `t`, if the
failure event could be repeated."
```
S(t) = exp{−H(t)}          H(t) = −ln{S(t)}
hazard ratio = h(t|x) / h(t|x₀)      ("relative hazard", esp. when h(t|x₀) is the baseline hazard)
```
**survivor function.** `S(t) = Pr(T > t)` — four equivalent readings: probability of surviving beyond `t`;
probability of no failure prior to `t`; proportion of the population surviving to `t`; **the reverse cumulative
distribution function of `T`**.
**censored / left-censored / right-censored.** Left-censored: "the exact time of failure is not known; it is
merely known that the failure occurred **before** `t_l`" — e.g. "If a subject is **already employed when first
interviewed**, his outcome is left-censored." Right-censored: failure occurred **after** `t_r` — a patient who
survives to the end of the study. ⚠️ **"In common usage, censored without a modifier means RIGHT-censored."**
**truncation / left-truncation / right-truncation.** "**truncation occurs when subjects are OBSERVED ONLY IF
their failure times fall within a certain observational period**. Censoring, on the other hand, occurs when
subjects are observed for the whole duration of a study, but the exact times of their failures are not known."
Left-truncation: subjects enter only if failure times exceed `t_l` — **"It is only because they did not fail
before `t_l` that we even knew about their existence."** The classic case is **"delayed entry"** (patients
cannot enter the sample until they have had a post-surgical test). ⚠️ **"Left-truncation differs from
left-censoring in that, in the censored case, we KNOW that the subject failed before time `t_l`, but we just do
not know exactly when."** Right-truncation: subjects enter only if failure times do **not** exceed `t_r` —
"Right-truncated data typically occur in **registries**. For example, a **cancer registry** includes only subjects
who developed a cancer by a certain time."
**shape parameter.** "governs the shape of a probability distribution. One example is the parameter `p` of the
**Weibull** model."
**st data.** "each observation represents a **span of survival**, recorded in variables `t0` and `t` … the span
would be `(t0, t]`, meaning **from just after `t0` up to and including `t`**." If `t0` is not recorded it is
assumed 0; if the failure variable `d` is not recorded it is assumed 1 (**"all time-span observations would be
assumed to end in failure"**). **Multiple-record st data** = groups of observations record a subject's full
history (requires an ID variable); **single-record st data** = each observation records the entire history
(the ID variable is optional). See `[ST] stset`.

**Abbreviation cross-references in the glossary:** ADTE, ADTET, AIPW estimator, AITE, AITEC, ATE, ATET, CATE,
CI assumption, EE estimator, GATE, GATES, IATE, i.i.d. sampling assumption, IPW estimators, IPWRA estimators,
LATE, left-censored, left-truncation, multiple-record st data, NDE, NIE, nonabsorbing treatment, PNIE, POMs,
right-censored, right-truncation, selection-on-observables, single-record st data, survival-time data, TE,
TNDE, unconfoundedness.

---

# 60. Subject and author index
*(p. 781)* — "See the combined subject index and the combined author index in the **Stata Index**."

---

# Appendix A. Cross-cutting cheat sheets

## A.1 Which command for which design?

| Situation | Command |
|---|---|
| Cross-section, selection on observables, binary/multivalued treatment | `teffects ra / ipw / ipwra / aipw / nnmatch / psmatch` |
| Same, but very many candidate controls | `telasso` |
| Same, but you want heterogeneity, not just the average | `cate po` / `cate aipw` |
| Cross-section, **endogenous** treatment (CI fails) | `eteffects` (control function), `etregress` (linear ML/CF), `etpoisson` (count ML) |
| Cross-section with an **instrument**, complier effect | `lateffects ipwra / kappa / balancing` |
| Survival-time outcome, observational | `stteffects ra / wra / ipw / ipwra` |
| Direct vs indirect mechanism | `mediate` (1 mediator), `mediate` … `sequential` (2 mediators) |
| Before/after with a control group, **one** ATET | `didregress` (repeated cross-sections), `xtdidregress` (panel) |
| Staggered adoption, effects varying by cohort and time | `hdidregress` (repeated cross-sections), `xthdidregress` (panel) |
| Treatment that switches on **and off**, or is multivalued | `xtswitchdid` |
| Endogenous covariates and/or sample selection too | `[ERM] eregress`, `eprobit`, … + `estat teffects` |
| Any ordinary estimator, once identification is established | the command + `margins r.t, vce(unconditional)` |

## A.2 Diagnostic map

| Assumption | Command that checks it |
|---|---|
| Parallel trends (homogeneous DiD) | `estat trendplots`, `estat ptrends`, `estat granger`, `estat grangerplot` |
| Parallel trends (heterogeneous DiD) | `estat ptrends`, `estat atetplot`, `estat sci` |
| Parallel trends + no anticipation (switching DiD) | `estat ptrends` (placebos) |
| Homogeneity of the DiD effect / staggered-timing bias | **`estat bdecomp`** (Goodman-Bacon) |
| Covariate balance after weighting or matching | `tebalance summarize / overid / density / box`; `latebalance …` |
| Overlap | `teoverlap`, `lateoverlap`; `predict …, ps` + `summarize`; `osample()`, `pstolerance()` |
| Endogeneity of the treatment | `estat endogenous` (after `eteffects`); the ρ = 0 Wald/LR tests in `etregress`/`etpoisson` |
| Treatment-effect heterogeneity | `estat heterogeneity`, `estat gatetest`, `estat classification`; `estat aggregation` |
| Untestable ρ in sequential mediation | **`estat smsensitivity`** |

## A.3 Recurring defaults worth memorizing

| Setting | Default |
|---|---|
| `didregress`/`xtdidregress` SEs | **cluster–robust on the first `group()` variable, `t(G − 1)` critical values** |
| `didregress` engine / `xtdidregress` engine | **`areg` (counts groups in df) / `xtreg, fe` (does not)** |
| `hdidregress`/`xthdidregress` control group | **`never`** |
| `hdidregress`/`xthdidregress` base time | **`adaptive`** (posttreatment base is always `g − 1`) |
| `hdidregress` heterogeneity (TWFE) | **`timecohort`**, averaged `over(cohort)` |
| `estat aggregation` weights | **`timecohort`** (Stata) vs `cohort` (Callaway–Sant'Anna) |
| `estat grangerplot` baseline | **the first lead** (period before treatment) |
| `cate` outcome/treatment/CATE methods | **`lasso` / `lasso` / `rforest`**, `xfolds(10)` |
| `cate` random forest | `ntrees(2000)`, `samprate(0.5)`, `honestrate(0.5)`, `splitminobs(6)`, `cintrees(2)` |
| `telasso` cross-fitting | **`xfolds(1)` — NO cross-fitting unless you ask** |
| `telasso` lasso selection | **`selection(plugin)`** |
| `teffects` outcome / treatment model | **`linear` / `logit`** (multivalued ⇒ multinomial logit) |
| `teffects nnmatch` metric / neighbours / SEs | **Mahalanobis / 1 / robust Abadie–Imbens with 2 matches** |
| `stteffects` outcome and censoring distributions | **Weibull** |
| `mediate` | **treatment×mediator interaction INCLUDED**; reports `nie nde te` |
| `mediate multiple` sequential ρ | **ρ = 1 assumed** |
| `pstolerance()` | **`1e-5`** (two-sided for `lateffects`) |
| Wild bootstrap | `reps(1000)`, `errorweight(rademacher)` — use **`webb` below 10 groups** |
| `estat sci` multiplier bootstrap | `reps(999)` |

---

*End of study notes. Every entry (1–58), the Glossary, and the index pointer of the
Stata 19 Causal Inference and Treatment-Effects Estimation Reference Manual are covered above.
For verbatim text, tables, and full worked-example output, consult the three conversion artifacts listed at
the top of this file.*
