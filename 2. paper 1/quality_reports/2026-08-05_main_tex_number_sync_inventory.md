# main.tex Number-Sync Inventory

Date: 2026-08-05
Status: READ-ONLY audit. No file was modified.

## Scope and method

`main.tex` is dated **30 July 2026 16:01**. The analysis pipeline was rebuilt and
re-run five times between 3 and 5 August (latest clean master run:
`2. log/00_master_paper1_nb2005__4_Aug_2026_21-06-47.log`, ending
`All steps completed with rc=0.`). Every prose number in `main.tex` therefore
predates the current output.

The 25 tables pulled in with `\input{tables/...}` re-sync automatically when the
do-files are re-run. **Prose numbers do not.** Neither do the 12 hand-written
`tabular` blocks inside `main.tex` (L614-647, L2402-2446, L2697-2735, L2748-2780,
L3000-3019, L3045-3064, L3244-3270, L3398-3451, L3478-3496, L3520-3549,
L3598-3627, L3819-3838).

`sections/*.tex` are 261-byte stubs and carry no prose. `main.tex` is the whole paper.

Current values below are read directly from the regenerated `.tex` tables in
`5. output/tables/` (mtimes 4 Aug 21:28-22:24), not from memory.

---

## A. Pre-trend evidence — SUBSTANTIVE FLIP, fix first

The paper's central identification defence is that the definition-stable *warga*
outcome **passes** the pre-trend test while the composite fails. That is no longer
true: both now reject.

| Line | Current text | Regenerated value |
|---|---|---|
| L1158 | *warga* pre-trend "does not reject ($p = 0.15$ versus $p = 0.007$)" | *warga* joint Wald $\chi^2(10) = 29.0$, **$p = 0.016$ — rejects** |
| L928, L946, L1150, L1193, L1718 | composite joint Wald $\chi^2(10) = 22.9$, $p = 0.007$ | $\chi^2(10) = 42.6$, $p = 0.000$ |
| L1148, L1194 | lead two waves before exposure $+0.029$, $p = 0.001$ | composite $t_{-2} = +0.0144^{**}$; *warga* $t_{-2} = +0.0071$ |
| L1166 | average lead $+0.004$ per wave | *warga* $0.0112$ ($p = 0.00$); composite $0.0154$ ($p = 0.00$) |

Source: `tab_staggered_windowed_nb2005.tex`.

This is not a number swap. The argument in §Identification Assumptions,
§Event Study and §Taking Stock is built on the asymmetry between the two outcomes,
and the asymmetry is gone. Decide the framing before editing any number.

---

## B. Headline magnitude — abstract, introduction, conclusion

| Line | Current text | Regenerated value |
|---|---|---|
| L84 (abstract) | "approximately 1.1 percentage points against a 4.8 percent pre-exposure mean" | CS composite ATT $-0.0122^{***}$ = **1.2 pp**; pre-treatment mean, ever-treated = **0.060 = 6.0%** |
| L145-147 (intro) | "1.1 percentage points"; "4.8 percent"; "about 22 percent of the treated counterfactual" | 1.2 pp; 6.0%; ratio = **20.3%** |
| L2261-2262 (conclusion) | same triple | same |

Caveat: confirm which baseline the 4.8% was drawn from before replacing it.
`tab_staggered_windowed_nb2005.tex` now reports two candidates — pooled baseline
mean 0.026 and pre-treatment mean for ever-treated villages 0.060. The 22% ratio
implies the paper used a base near 4.9%, which matches neither.

| L157 (intro) | dCdH "similar fresh-exposure effect of $-1.7$ percentage points" | dCdH Effect$_1$ absorbing $-0.0173^{***}$ (0.0047) — **still holds**; switching variant $-0.0150^{***}$ |

---

## C. CS(2021) primary estimate — §Results

| Line | Current text | Regenerated value |
|---|---|---|
| L921-922 | composite ATT $-0.0108^{**}$, SE $= 0.0055$, $z = -1.96$, $p = 0.049$, $N = 217{,}506$ | $-0.0122^{***}$, SE $= 0.0041$, $N = 236{,}005$ |
| L950 | "($-0.0108$), the more precise but less definition-stable reading" | $-0.0122$ |
| L971 | CI "$[-2.15,\, -0.003]$, $p = 0.049$" — "only just excludes zero" | must be recomputed; **at $p<0.01$ the "only just excludes zero" framing no longer describes the estimate** |
| L924 | *warga* $-0.0028$ (SE 0.0045, $p = 0.54$) | $-0.0041$ |
| L925 | *warga* $t_{+1} = -0.0084^{**}$, $p = 0.039$ | $t_{+1} = -0.0047$, **not significant** |
| L934 | $t_0 = -0.0174^{***}$ composite; $-0.0072^{**}$ *warga* | $-0.0173^{***}$; $-0.0066^{*}$ (star level drops) |
| L1012 | $t_{+1}$ $-0.0167$, $p = 0.002$ | composite $t_{+1} = -0.0154^{***}$ |
| L1032 | "$-0.0189^{***}$ dropping G6" | re-read from the G6/Aceh appendix table |

Sources: `tab_staggered_windowed_nb2005.tex`, `tab_estimator_comparison.tex`.

Note the significance of the primary estimate strengthens (** to ***) at the same
time the pre-trend defence weakens. Both moves need to land in the prose together.

---

## D. TWFE, episodic estimand, estimator comparison

| Line | Current text | Regenerated value |
|---|---|---|
| L1070 | TWFE $-0.017^{***}$ (SE $= 0.004$) | $-0.0172^{***}$ (SE $= 0.0032$) — point fine, SE stale |
| L1074 | "$-0.019$, pooled CS ATT $-0.011$" | $-0.0172$ and $-0.0122$ |
| L1089 | "ranging from $-0.011$ to $-0.020$" | range is now $-0.0105$ (BJS) to $-0.0173$ (SA / dCdH) |
| L1094 | "$-0.0152$, $p < 0.01$" | verify against the balanced-panel row ($-0.0145^{***}$, 0.0031) |
| L1044 | episodic, exposure window itself $-0.0121^{**}$ (SE $= 0.0050$) | main table contemporaneous MMI$\geq$VI $= -0.0012$ (0.0017), **insignificant** |
| L1045 | "deepens to $-0.0339^{***}$ (SE $= 0.0048$) two windows later" | window $t{-}2 = -0.0229^{***}$ (0.0035) |

Source: `tab_main_windowed_nb2005.tex`, `tab_estimator_comparison.tex`.

The episodic profile changed shape, not just scale: the contemporaneous effect is
now essentially zero and the $t{-}1$ coefficient is $-0.0056^{**}$ (0.0026). The
sentence at L1044-1045 describing a deepening path needs rewriting from the table.

---

## E. Intensity gradient — §Results

| Line | Current text | Regenerated value (TWFE / CS) |
|---|---|---|
| L1112 | $-0.0075^{***}$ (0.0021) at MMI$\geq$V | $-0.0041^{**}$ / $-0.0072^{***}$ |
| L1112 | $-0.0211^{***}$ (0.0035) at MMI$\geq$VI | $-0.0132^{***}$ / $-0.0123^{***}$ |
| L1113 | $-0.0311^{***}$ (0.0056) at MMI$\geq$VII | $-0.0204^{***}$ / **CS $-0.0072$, not significant** |
| L1121 | "138,580 village-event observations" | recheck against the current exposure file |
| L1131-1132 | $-0.0100$ (SE 0.0069) vs $-0.0118$ | recheck |

Source: `tab_robust_mmi_nb2005.tex`. Ever-treated counts are now 10,585 / 3,689 / 1,045.

Magnitudes roughly halve and the CS estimate at MMI$\geq$VII loses significance, so
the monotone dose-response claim is weaker than the text asserts.

---

## F. Spatial displacement — §Results

| Line | Current text | Regenerated value (col 1, village cl.) |
|---|---|---|
| L1220 | conflict nearby "falls, by $-0.008$" | $-0.0077^{***}$ — holds |
| L1222 | $-0.0076$ within 25 km | $-0.0077^{***}$ (0.0028) |
| L1223 | $-0.0037$ at 25-50 km | $-0.0030$ (0.0023) |
| L1223 | $-0.0082$ at 50-100 km | $-0.0078^{***}$ (0.0017) |
| L1211 | "the 35,112 [villages]" | $N = 220{,}059$; recheck the village count |

Source: `tab_displacement_nb2005.tex`.

New and not yet addressed in the prose: column 3 adds province $\times$ wave fixed
effects with kabupaten clustering, and **all three rings go insignificant**
($-0.0016$, $+0.0025$, $-0.0036$). The displacement argument should say what it
concludes under that specification rather than leaving it in the table only.

---

## G. Event-level inference — §Taking Stock

| Line | Current text | Regenerated value |
|---|---|---|
| L1710 | "$-0.017$ (marginal at 10 percent under event clustering)" | treated-village-weighted ATT composite $-0.0214$, event block-bootstrap SE 0.0106, $p = 0.041$ |
| L1711 | "equal-weighted mean of the **26** event-specific effects is $-0.007$ ($p = 0.58$), with 15 of 26..." | **22 earthquake events**; equal-event mean composite $-0.0012$ [$p=0.94$], *warga* $+0.0036$ [$p=0.77$] |
| L1704-1706 | composite $-0.011$; *warga* $-0.003$ ($p=0.54$); absorbing TWFE $-0.009^{***}$; SA onset $-0.007^{**}$ | $-0.0122$; $-0.0041$; SA $t_0 = -0.0173^{***}$; re-read the absorbing-TWFE *warga* row |

Source: `tab_staggered_windowed_nb2005.tex`.

The event count moved 26 to 22, so every "of 26" statement and the sign-count
("15 of 26") must be recomputed, not just rescaled.

---

## H. Sample sizes to replace throughout

| Quantity | Old in prose | Current |
|---|---|---|
| CS / absorbing estimation sample | 217,506 | 236,005 |
| Balanced panel | — | 244,076 |
| Episodic ($D_{\text{interval}}$) main table | — | 292,712 |
| dCdH absorbing / switching | — | 198,335 / 249,237 |
| Displacement | — | 220,059 |
| Ever-treated (absorbing, estimable) | — | 3,431 |
| Switcher villages (episodic) | — | 3,868 |

---

## I. Internal inconsistency to resolve

The note just added to `tab_main_windowed_nb2005.tex` states kabupaten clustering
uses **350 clusters**, while `tab_robust_cluster_nb2005.tex` reports **324**
kabupaten clusters. The samples differ (292,712 vs 236,005), so both can be
correct, but the paper should not quote two cluster counts for the same
geography without saying why.

Also pending: that note reports $d6\_w1$ kabupaten SE $= 0.0034$, $t = -1.64$,
$p = 0.102$. If the main table is restructured, the note has to be regenerated
with it.

---

## Suggested order of work

1. Settle the pre-trend framing (section A). It governs how §Results and
   §Taking Stock are written, so editing numbers first would waste the pass.
2. Fix the headline triple (B) once the baseline definition is confirmed.
3. Sweep C-H mechanically against the regenerated tables.
4. Resolve the cluster-count inconsistency (I).
5. Re-read the abstract and conclusion last, since both restate C-G.
