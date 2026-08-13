# Session Log: Fix `my-academic-tools` embedded-repository defect
Date: 2026-08-13
Plan: none (diagnosis-then-fix, direction chosen interactively)

## Goal
Resolve the permanently-dirty `my-academic-tools` path that made `git submodule`
fatal, left a fresh clone with an empty directory, and kept `git status --porcelain`
non-empty forever.

## Diagnosis
`my-academic-tools` was committed as a **gitlink** (mode `160000`, commit `189f318`)
with **no `.gitmodules` entry** and no `submodule.*` key in `.git/config`. Its `.git`
was a real directory, not an absorbed submodule gitdir. That is an *embedded
repository*, not a submodule — the result of `git add`-ing a directory containing its
own `.git`.

Consequences confirmed:
1. Every `git submodule` subcommand exited 128.
2. A fresh clone would produce an empty directory here (replication-package failure).
3. The dirty flag could never clear, so the hourly auto-commit trigger always fired.
4. Five modified `SKILL.md` files (dated 2026-06-22) and an untracked
   `andrej-karpathy-skills/` existed **only on disk** — not in the parent (which
   stores only a hash) and not pushed to the nested origin (0 commits ahead).

A **second embedded repository** was found nested one level down
(`andrej-karpathy-skills/`, upstream `forrestchang/andrej-karpathy-skills`), clean and
unmodified. Staging the parent initially just recreated the same defect there.

## Approach
Absorb both into the parent repo as ordinary tracked files.

Alternatives rejected:
- **Proper submodule** (write `.gitmodules`, `absorbgitdirs`) — rejected because the
  upstream is `aspi6246/...`, not the user's account, so the seven-week-old local
  `SKILL.md` edits would stay permanently uncommittable.
- **Untrack + gitignore** — rejected because it would leave those same local edits
  unversioned and at risk.

## Decisions Log
- [17:48] Backed up both nested `.git` dirs and the full worktree to the scratchpad
  before any `rm -rf`. Reversible by construction.
- [17:49] **The hourly auto-committer fired mid-operation** and committed the
  half-finished state as `2a0e838` — top-level files correct, `andrej-karpathy-skills`
  frozen as a still-broken gitlink. Nothing lost, but the fix ended up split across
  two commits, one with a fabricated auto-generated message.
- [17:50] Verified no file loss by diffing the on-disk tree against the pre-change
  backup tarball: 25 real files before, 26 after (delta = `PROVENANCE.md`). An earlier
  "34 files" count was inflated by `.git/**` internals.
- [17:51] Wrote `my-academic-tools/PROVENANCE.md` recording both upstream URLs,
  branches, and absorbed commits, since absorbing severs the upstream link.
- [17:52] Untracked `auto_commit.log` (920K of repeated push-failure text that a broad
  `git add` had been committing hourly) and added a `.gitignore` rule.

## Collateral findings (not fixed — user deferred)
- `auto_commit.sh` (cron `0 * * * *`) has a **dead push**: every run ends in
  `fatal: could not read Username for 'https://github.com': Device not configured`.
  Local `main` currently equals `origin/main`, so nothing is lost yet, but the hourly
  backup has not actually reached GitHub in some time.
- **An unidentified process commits hourly at :06** with LLM-written messages that
  describe work the commit did not do — e.g. `5b4c881`, `08581cf`, `1e5bf08` all claim
  to "Update subproject commit in my-academic-tools" while touching only
  `auto_commit.log` and one `.do` file. The gitlink hash never moved after 2026-04-14.
  It is not `auto_commit.sh` (unchanged since Apr 10, writes `auto: sync`), not the
  `.claude` hooks (reminder scripts only), and not a routine registered in this
  session. It uses a broad `git add`, and it raced this session's work at 17:49.

## Verification
- `git submodule status` → exit 0 (was 128)
- `git ls-files -s | grep '^160000'` → no matches (no gitlinks anywhere)
- `find my-academic-tools -name .git` → no matches
- `git ls-files my-academic-tools | wc -l` → 26 (all real files tracked)
- `git check-ignore -v auto_commit.log` → `.gitignore:108`
- No file loss vs pre-change backup (see 17:50 entry)

## Session End
Status: Done, pending commit of the staged remainder.

Open questions:
- Identify and stop the :06 committer. It fabricates commit messages and races
  concurrent git work — a provenance problem in a dissertation repo.
- Repair the push credentials so the hourly backup actually reaches GitHub.

LEARN tags:
- [LEARN:git] A dirty submodule that never clears is the signature of an **embedded
  repository** — gitlink in the index with no `.gitmodules`. Diagnose with
  `git ls-files -s <path>` (expect `160000`) plus absence of `.gitmodules`. Absorbing
  it requires `git rm --cached` (add `-f` once content is staged), `rm -rf <path>/.git`,
  then re-add — and **re-scan for nested `.git` dirs afterwards**, because staging the
  parent recreates the identical defect for any repo nested inside it.
- [LEARN:workflow] Never run multi-step git surgery in this repo without first
  neutralising the hourly auto-committer; it committed a half-finished index state
  mid-operation on 2026-08-13.
