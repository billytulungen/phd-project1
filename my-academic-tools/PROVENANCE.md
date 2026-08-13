# Provenance

These Claude Code skills were originally obtained from external repositories and are
now tracked directly in `phd-dissertation` (they are no longer submodules).

## `my-academic-tools/` (this directory)

| Field | Value |
|---|---|
| Upstream repository | https://github.com/aspi6246/Claude-Code-Skills-for-Academics |
| Upstream branch | `main` |
| Upstream commit at time of absorption | `189f3188418900e8d13cc369f54f03ea20fd8447` ("Update README.md") |
| Local modifications | Yes — five `SKILL.md` files, dated 2026-06-22 |
| Date absorbed into parent repo | 2026-08-13 |

## `andrej-karpathy-skills/`

A second embedded repository was found nested one level down, with the same defect.

| Field | Value |
|---|---|
| Upstream repository | https://github.com/forrestchang/andrej-karpathy-skills |
| Upstream branch | `main` |
| Upstream commit at time of absorption | `fb8fdb0aa74ccf587d2b666da7160e0d0eb94e6a` ("Add Multica project link at the top of README (#51)") |
| Local modifications | None — clean, unmodified clone |
| Date absorbed into parent repo | 2026-08-13 |

## Why this is no longer a submodule

The directory had been committed to `phd-dissertation` as a gitlink (mode `160000`)
without any corresponding `.gitmodules` entry — an embedded repository rather than a
real submodule. That had three consequences:

1. Every `git submodule` command failed with
   `fatal: no submodule mapping found in .gitmodules`.
2. A fresh `git clone` of `phd-dissertation` produced an **empty** directory here,
   which would have broken the replication package.
3. Local edits could never be recorded by the parent repo, so `git status` reported
   `my-academic-tools` as permanently modified.

Local modifications to five `SKILL.md` files (dated 2026-06-22) and the untracked
`andrej-karpathy-skills/` directory existed only on disk — unbacked-up in either
repository. Absorbing the files into the parent repo preserves them.

## Pulling upstream updates

There is no longer an automatic path. To incorporate upstream changes, clone the
upstream repository separately and diff it against this directory, keeping in mind
that the files here carry local modifications that are intentional.
