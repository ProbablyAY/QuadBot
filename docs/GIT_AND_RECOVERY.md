# Git, publication and recovery

## Local setup and integration

Git identity uses the existing configured owner identity; no global settings are changed. Local hooks and fast-forward-only pulls are configured for this checkout. Each fresh clone must enable `.githooks` using README instructions. Hooks can be bypassed and do not protect the server; configure remote protections separately.

At the initial commit the coordinator may commit to `main`. Later implementation uses task branches (`codex/<ID>-<description>` when created by Codex). Follow the full freeze/acknowledge/seal/refresh procedure in `COLLABORATION.md` for every commit, including bookkeeping commits. Account for every dirty path and task owner. Stage explicit paths, inspect `git diff --cached --stat` and `git diff --cached`, run `python tools/workspace.py check --staged`, seal and stage the integration receipt, then commit with a descriptive message containing task ID. Do not include another worker's unfinished task. Publish task branches for review; integrate into main through a PR when a host is available. Do not self-approve electrical/fabrication changes as independently reviewed.

## First remote push

The owner supplies the intended remote URL. Prefer a private repository while publication/licensing is undecided; do not create or publish a public repository by assumption. Confirm the URL and destination, then inspect it before push:

```powershell
git remote add origin <owner-provided-url>
git ls-remote origin
```

If empty, use `git push -u origin main`. If it already contains commits, fetch and inspect them before choosing integration; never force-push or overwrite remote content. If authentication fails, request the owner's normal sign-in method; never ask for tokens in a tracked file or chat. A local commit is not off-machine backup. Verify remote main matches local HEAD using `git ls-remote origin refs/heads/main` after push.

Once hosted, configure main to require PR review and passing checks, prevent force-push/deletion, and limit bypasses as the account/plan allows. These server settings are pending until remote access exists. The owner should maintain an additional backup of irreplaceable CAD and references.

## Incident response

1. Stop writers and capture `git status`, affected paths, active task IDs and recent commits. Do not clean/reset/stash unknown changes.
2. Preserve a copy of affected uncommitted files inside ignored `tmp/recovery/<timestamp>/`, including binary files and untracked work. A patch alone does not preserve untracked/binary contents. Use explicit verified paths; do not blindly copy credentials.
3. Compare working tree, index and known good commits. `git log`/`git reflog` help locate commits but do not back up uncommitted edits.
4. For a bad published commit, propose `git revert <commit>` and review its diff; avoid history rewriting. For overwritten local files, recover to a separate path for inspection before replacing anything. Destructive restoration requires the user's authorization.
5. Check original PDF hashes with `python tools/workspace.py check`, rerun affected checks and record the cause/remedy in the task handoff. Treat a committed credential as compromised: owner revokes it; deleting it in a later commit alone is insufficient.

## Native design releases

Track native KiCad/CAD sources and required local libraries. A manufacturing release records source commit, tool versions, ERC/DRC reports/waivers, BOM, fabrication outputs and approval. Keep generated output out of routine commits; add an approved frozen release deliberately. No fabrication or purchase follows automatically from Git push.
