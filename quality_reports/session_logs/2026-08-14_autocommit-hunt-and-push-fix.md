# Session Log: Trace the phantom auto-committer; repair the backup path
Date: 2026-08-14
Follows: quality_reports/session_logs/2026-08-13_submodule-defect-fix.md

## Goal
Identify the process that had been committing hourly with fabricated messages, stop it,
and restore a backup path that actually reaches GitHub.

## Findings

### The committer
`carlocardella.vscode-autogit` v1.1.0, enabled globally via
`"vscode-autoGit.enabled": true` in VS Code **user** settings (no workspace override, so
it was armed in every repo). VS Code had been running since Thu 09:00, matching the
commit series.

Behaviour confirmed against its decompiled `out/extension.js`:

| Symptom | Mechanism |
|---|---|
| 10-minute cadence, phase shifting on restart | `syncInterval` default `10` min |
| Extra commits while editing | `debounceIntervalSeconds` default `30` |
| Swept in unrelated files | literally `git add -A` |
| Prose commit messages | `vscode.lm.selectChatModels()` → `sendRequest()` |
| `Auto-commit: <files> at 8/13/2026, 4:16:36 PM` | fallback `` `Auto-commit: ${h} at ${g}` `` when the model call fails |

Two message styles, one extension — it alternates when the AI call fails.

### Why the messages were false (not plain hallucination)
The extension prompts the model with `git diff HEAD -- <path>` per file. For the broken
gitlink that diff read:

```
-Subproject commit 189f3188418900e8d13cc369f54f03ea20fd8447
+Subproject commit 189f3188418900e8d13cc369f54f03ea20fd8447-dirty
```

The model described that accurately. The *diff* was misleading. The embedded-repository
defect manufactured a phantom change every hour and the AI messager turned it into eight
commits describing work that never happened. **The two bugs compounded.** Fixing the
gitlink on 2026-08-13 already killed that message class.

### The backup path was never working
`auto_commit.sh` ran under cron (`0 * * * *`) since 2026-04-10 and its push failed
**1,598 times with 0 successes** — from log line 10 (first run) to line 20,690 (last).
Cause: cron cannot reach the login keychain, so git fell through to prompting for a
username on a nonexistent terminal (`Device not configured`).

Corollary, and the reason this mattered urgently: **the VS Code extension was the only
thing actually pushing to GitHub.** Disabling it removed the sole working offsite backup
until the launchd migration below landed.

## Decisions Log
- [20:05] Disabled `vscode-autoGit.enabled` (→ `false`) in VS Code user settings rather
  than uninstalling, so the status-bar toggle remains for deliberate per-project use.
  `zeitnergmbh.auto-git` v1.1.4 is also installed but dormant (no state file; needs an
  explicit `Auto-Git: Init`/`Start`). Left installed, flagged as a second loaded gun.
- [20:12] **Retracted my own test.** An `env -i` "cron simulation" passed, but it only
  stripped environment variables while still running inside the logged-in security
  session — the very thing cron lacks. It never reproduced the failure. The
  1,598-vs-0 log tally is what settled it.
- [20:15] Rewrote `auto_commit.sh`: single `PATHS` array drives both the trigger and the
  staging (previously the guard tested the whole tree while only an allowlist was
  staged, so it fired on unrelated noise then failed with "no changes added to commit");
  commit only when something is actually staged; push moved outside the `if` and gated
  on `origin/main..main` so commits stranded by past push failures still get sent.
- [20:20] Migrated cron → launchd (`~/Library/LaunchAgents/com.phd.autocommit.plist`,
  `StartInterval` 3600, `RunAtLoad`). Removed the crontab entry; backup of the original
  crontab is in the session scratchpad.
- [20:25] Verified keychain-from-launchd with a throwaway agent running `git ls-remote`
  against the **private** origin: `LS_REMOTE: OK`. This is the check that distinguishes
  launchd from cron. Test agent unloaded and deleted.

## Verification
- `plutil -lint com.phd.autocommit.plist` → OK
- `launchctl list | grep autocommit` → `21532  0  com.phd.autocommit` (exit 0)
- `bash -n auto_commit.sh` → OK; live run exits 0 and correctly stays silent when only
  non-allowlisted files are dirty
- Throwaway launchd agent: `git ls-remote` on the private repo → **OK** (cron equivalent
  had failed 1,598/1,598)
- `crontab -l` → empty; only `com.phd.autocommit` and the pre-existing
  `com.phd.traveltime` LaunchAgents remain

## Session End
Status: Done.

Not done (deliberately, per user selection):
- `auto_commit.log` not truncated — still 920K on disk. Now untracked, and the rewritten
  script writes only on real events rather than every run, so growth is largely stopped.

LEARN tags:
- [LEARN:infra] **cron on macOS cannot reach the login keychain; launchd LaunchAgents
  can.** Any `git push` to a private repo from cron will fail with
  `could not read Username ... Device not configured`. Test the distinction with a
  throwaway LaunchAgent running `git ls-remote` against a private remote — and note that
  `env -i` does **not** simulate cron, because it preserves the security session.
- [LEARN:infra] A guard must test the same scope it acts on. `git status --porcelain`
  over the whole tree guarding an allowlist-only `git add` fires forever on unrelated
  noise. Drive both from one path list.
- [LEARN:tooling] AI-generated commit messages are only as truthful as the diff they are
  shown. A defect that fabricates a diff will produce commits that confidently describe
  work that never happened — a provenance hazard in a dissertation repo.
