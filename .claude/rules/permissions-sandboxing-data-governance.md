---
paths:
  - "**/.claude/settings*.json"
  - "**/00. rawdata/**"
  - "**/0. dataset/**"
  - "**/3. temp/**"
  - "**/4. cleandata/**"
  - "**/5. output/**"
  - "**/1. dofiles/**"
---

# Permissions, Sandboxing, and Data Governance

Treat AI agents with tools as research assistants operating inside a defined
environment. Safety comes primarily from the environment boundary, not from
clicking "yes" to many individual prompts.

## Two Separate Permissions

Always distinguish:

- **Folder access:** what files/folders the agent can read or write.
- **Tool access:** what actions the agent can take, such as shell, Python,
  Stata, git, package installation, browser, network, or MCP servers.

Broad tool access is only acceptable when folder access and data exposure are
appropriately constrained.

## Data Governance Is Separate from Sandboxing

Sandboxing limits what the agent can reach or damage. It does **not** make
confidential data safe to send to a remote model.

For Paper 1:

- Do not expose confidential raw SUSENAS/PODES/IFLS microdata, BPS village-ID
  files, household/person identifiers, or precise confidential geocodes to
  non-restricted agent workflows.
- Do not copy confidential raw data into `3. temp/markitdown/`,
  `3. temp/research_database/`, public output folders, Git, or PDF/Markdown
  reports.
- Restricted microdata workflows must produce only documented aggregate,
  anonymized, or analysis-ready outputs needed for estimation.
- If exact confidential identifiers are needed, keep the work local/restricted
  and avoid unnecessary text extraction or remote summarization.

## Approval Modes

Use this hierarchy:

- **Manual / ask-first:** default for destructive actions, package installs,
  raw-data processing, confidential-data access, or unfamiliar scripts.
- **Auto / routine approval:** acceptable for reading project code,
  non-confidential documentation, running established diagnostics, and writing
  ordinary source files inside the project.
- **YOLO / skip permissions:** do not use on the live PhD project or any folder
  containing confidential data. Only consider inside an isolated throwaway
  container/sandbox with narrow mounts and no sensitive data.

## Sandbox Boundary

Before granting broad autonomy, define:

- mounted folders;
- read-only vs read-write mounts;
- whether network is allowed;
- whether secrets/API keys are visible;
- whether raw confidential data are visible;
- what output folder is allowed to persist.

The safest pattern for autonomous work:

```text
minimal project copy or scratch folder
read-only source docs if needed
writeable scratch/output folder
no confidential raw data
no credentials/secrets
network off unless explicitly needed
git-backed source files
```

## Project-Specific Defaults

For this project:

- Non-confidential questionnaires/layouts/literature can be processed by
  MarkItDown and included in the audit database.
- Confidential raw microdata and BPS ID-desa files should stay out of
  MarkItDown, source-text databases, and shareable outputs.
- Stata/Python scripts may operate on restricted data only when the resulting
  outputs are aggregate or analysis-ready and do not reveal confidential IDs.
- All destructive commands, broad deletes, permission changes, and package
  installation should remain ask-first.

## Backups and Recovery

- Keep source code and paper text under git.
- Do not commit raw restricted data, logs with confidential paths/IDs, or large
  generated outputs.
- Before broad automated edits, inspect `git status` and keep a clear diff.
- Prefer additive outputs and reversible changes over overwriting source files.

## Sub-Agent Prompt Requirement

When dispatching sub-agents, explicitly pass these constraints:

- stay within the relevant project/data paths;
- do not inspect unrelated parent folders;
- do not process confidential raw microdata into non-restricted outputs;
- do not use network access unless necessary;
- label unverifiable claims `BELUM TERVERIFIKASI`.
