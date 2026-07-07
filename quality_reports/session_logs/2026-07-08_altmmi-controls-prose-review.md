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
