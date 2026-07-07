# Session Log: Alt-MMI with Controls + Author-Voice Prose Review Support
Date: 2026-07-08
Plan: approved via user selection (background session, AskUserQuestion)

## Goal
Close two open threads from 2026-07-07 JDE push: (1) re-run the 5 alternative
MMI constructions WITH the headline control set ($ctrl_base) so the altmmi
table is apples-to-apples with the headline csdid −0.029; (2) pre-flag all new
prose (reframe, eq:production, G6-Aceh, conditional-PT, external validity,
title) via proofreader + AI-pattern detection so the author-voice review is fast.

## Approach
- New do-file `08_altmmi_ctrl_nb2005.do`: identical to `08_altmmi_nb2005.do`
  but adds `$ctrl_base` (9 lagged controls, exactly as in
  `08_analysis_csdid_nb2005.do` line 35) to every reghdfe and csdid call.
  Outcome conflict_any (matches existing altmmi table). Run via Stata MCP,
  read log, extract verified numbers.
- Prose: git-diff main.tex against pre-session commit to isolate new prose;
  proofreader agent + /avoid-ai-writing detection-only; deliver flagged list.
- Expect Pre_avg ≈ cleaner with controls (conditional PT); no-controls runs
  show +0.011 drift (known, disclosed — do not panic).

## Decisions Log
- [start] Controls version added as NEW do-file (not edit in place) so the
  no-controls log/results remain reproducible as committed.
- [--:--] Proofreader subagent FAILED (Claude session limit); prose review
  done inline instead. AI-pattern detect + number verification completed.
- [--:--] FACTUAL FIX in main.tex ~415: "native 2005 village boundaries /
  constant-boundary 2005 village" was WRONG — 02_build_crosswalk_nb2005.do
  filters chain_crosswalk_to_2003 to waves>=2005, so the unit is the constant
  2003 parent in BOTH baselines; nb2005 = wave window, not boundary vintage.
  Fig captions + app:boundary were already correct. Paragraph rewritten.
- [--:--] FALSE ALARM resolved: theft "+0.062" (main.tex ~1566) is the
  WITH-CONTROLS run (0.0622, se .0163, 11_export_mechanism_windowed log),
  distinct from 6.1pp = 0.0608 no-controls. No edit. BUT with-controls theft
  Pre_avg = +0.108 p=0.01 — disclosure gap flagged for author (item 2 of
  quality_reports/2026-07-08_prose_flags_author_review.md).
- [--:--] Alt-MMI+controls partial results: mean rebuild csdid −0.0288
  p=0.0009 Pre_avg p=0.64 = EXACT headline reproduction (sanity mismatch 0);
  max csdid −0.0146 p=0.039 (weaker, 5% level); TWFE mean −0.0266 / max
  −0.0246 / med −0.0264, all t>7.7.
- Prose flag report written: quality_reports/2026-07-08_prose_flags_author_review.md
