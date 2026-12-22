# Collaboration workflow

## Start, assign, claim

Coordinator reads current Git status and active task records, assigns one objective, disjoint paths, dependencies and acceptance criteria to a named session (for example `claude-hardware-20261214`). Agent names alone are insufficient when several sessions use the same model.

At intake, both clients read `docs/AGENT_SELECTION.md` and tell Andrew which client/model class fits and why. Continue suitable authorized work; recommend a handoff only when useful. No automatic delegation or model switching. At startup/resumption report session, role, task, HEAD and ownership; after rereading shared records, record `context: {"head": "<actual HEAD>", "summary": "<records/diffs read and relevant changes>"}` in the owned task JSON. This records an acknowledgement, not proof of comprehension.

```powershell
python tools/workspace.py status
python tools/workspace.py claim HW-001 --owner claude-hardware-20261214 --scope docs/hardware-inventory.csv --objective "Capture verified actuator specifications"
```

The tool atomically serializes local claim changes and refuses equal or ancestor/descendant scopes, case-insensitively for Windows. It adds ownership of the task's own JSON record automatically. Update acceptance criteria and dependencies there before implementation. Record proposals for shared files in your own handoff; coordinator applies them.

Claims are cooperative reservations, not file permissions. They work only in this checkout. The tool rejects linked worktrees because independent task files would provide false locking guarantees. Do not split into clones/worktrees without agreeing a shared coordinator authority first. Each remote worker must receive a published assignment and return a branch/handoff; the coordinator serializes assignments and merges. No distributed lock is claimed.

## Shared checkout rules

- Workers edit only claimed paths. Readers can inspect any project file without claiming it.
- One coordinator owns Git writes and global project documents. Workers do not stage, commit, stash, checkout, merge or push.
- Coordinator announces an integration freeze, waits for workers to stop edits, checks diffs and stages exact paths. A Git commit records the shared worktree/index, not an agent's private view.
- Use a task branch when beginning new implementation between freezes, e.g. `codex/HW-001-inventory` for Codex-created branches. Only switch when every worker is stopped and existing changes are accounted for. Never force a switch or discard changes.
- For native KiCad edits, one owner claims the entire project directory including `.kicad_pro`, schematic, PCB and project-local symbols/footprints. Another agent reviews exported copies. Avoid concurrent GUI/MCP edits, including an unattended open editor saving stale state.
- Existing files remain where they are; no automatic formatting/conversion of unrelated binary/CAD files.

## Report and release

Workers add evidence and validation to their record and a handoff based on `coordination/HANDOFF_TEMPLATE.md`. Coordinator reviews acceptance and integrates the exact paths. Then:

```powershell
python tools/workspace.py finish HW-001 --owner claude-hardware-20261214 --state done --summary "Inventory reviewed and integrated; see handoff for evidence"
```

`done`/`cancelled` release claims; `blocked` retains them. Reassignment needs acknowledgement from the previous owner and coordinator; record it, release the old claim, and create a new task. Never silently steal a blocked/stale claim. Interrupted tasks remain reserved. If `.coordination/gate.lock` survives a crash, verify no command is running and have the coordinator remove only that exact lock file after inspecting it; no automatic stale-lock expiry.

The claim gate only serializes claim/finish commands. It does not serialize manual JSON edits, Git operations or editors. Never start a second operation on the same task while updating its record. Keep records valid JSON.

## Review and handoff contract

Use facts + sources, commands + results, known limitations + next action. Report electrical values with units, minimum/typical/maximum and measurement conditions. Reviews distinguish blocking findings from suggestions. No review silently modifies the author's work.

Every task maintains `coordination/tasks/TASK-ID-handoff.md`, linked by `handoff` in its JSON. Update both before blocking, interruption, commit readiness and completion, including partial work and a concrete restart step. Validation must contain actual results, including failures or checks not run. The coordinator consolidates accepted decisions in `PROJECT_MEMORY.md` / `docs/DECISIONS.md` before acknowledgements. Task status is not a substitute for a handoff; an author check is not independent review.

## Commit synchronization (every commit)

This is a cooperative integration barrier: one coordinator, a declared roster, current handoffs, acknowledgements, a frozen staged snapshot and a versioned receipt. It does not send messages to other chats or force editors to stop. The coordinator contacts sessions through the available channel or Andrew; nobody acknowledges on someone else's behalf. No active sessions is a valid roster, but the coordinator still acknowledges. Blocked tasks remain on the roster until explicitly handed off/released. A disconnected owner blocks integration; time passing never substitutes for acknowledgement.

1. Ask all writers to finish their checkpoint/handoff and stop. Identify every active/blocked task owner and other live reader/reviewer. Finalize memory, decisions, task board and all task handoffs; list unfinished paths so the coordinator can exclude them. Do not mark work done before acceptance and integration. Record any independent review limitations.
2. Coordinator runs a new unique integration ID. Active/blocked owners are discovered automatically; include other live sessions using repeated `--reader SESSION` options. The coordinator must confirm the roster covers all known sessions. Read-only sessions need no path claim.

```powershell
python tools/integration.py freeze INT-001 --coordinator COORDINATOR --reader OTHER-LIVE-SESSION
```

3. Each listed session rereads final shared records, relevant handoffs and diff, confirms its context is current and stops edits. Its owner runs the acknowledgement under its own session name. All active tasks owned by that session require acceptance criteria, validation entries and an existing handoff linked from JSON. Acknowledgements bind to HEAD and a hash of the entire nonignored workspace, including untracked work. Any subsequent edit requires fresh acknowledgements from everyone. Claims/finishes are refused while frozen.

```powershell
python tools/integration.py ack --owner SESSION --summary "Read final memory, protocols, task handoffs and relevant diff; writes stopped"
```

4. Coordinator stages explicit reviewed paths, runs required tests and `python tools/workspace.py check --staged`, inspects staged diff/ownership, then seals. Stage changes before sealing; staged paths must have no unstaged edits. Shared rules/memory/decisions and every active task JSON/handoff must be current in the index so the committed records match the acknowledged context. Seal records acknowledgements and a digest of the index. Tests that change nonignored files invalidate acknowledgements. Do not alter tasks, memory, handoffs or source after acknowledgements.

```powershell
python tools/integration.py seal --coordinator COORDINATOR --roster-confirmed
git add -- coordination/integrations/INT-001.json
python tools/integration.py verify
git commit -m "TASK-ID: describe the reviewed change"
```

The pre-commit hook checks source integrity/other guardrails and the sealed receipt. Only the receipt may be added after sealing. Receipt excludes its own hash to avoid circularity; all other workspace and index content is bound. Old receipts remain historical evidence and cannot authorize another HEAD. Local `.coordination/integration.json` is ignored; the versioned receipt preserves the integration record. Fresh clones must enable hooks; missing local freeze state fails closed.

5. After success, coordinator reports actual commit hash, changed interfaces/decisions and whether pushed/verified. Then thaw and tell continuing sessions to reread current rules/memory, relevant handoffs and `git show HEAD` before edits. Each updates its owned task `context.head` / `context.summary` after reading. These updates belong to its next checkpoint, not an endless immediate bookkeeping commit. Claims are retained until proper release. No session resumes solely because another agent says it is up to date.

```powershell
python tools/integration.py thaw --coordinator COORDINATOR --reason "Commit succeeded; announce hash and refresh before resuming"
```

For an abandoned/failed integration, the same coordinator thaws with an explicit reason; it does not delete receipts, unstage files or discard work. Correct the problem, use a new integration ID and repeat acknowledgements. Never reuse a sealed receipt. If HEAD changes unexpectedly, stop for investigation. Freeze state has no timeout. Hooks and JSON are cooperative safeguards, not authentication or an enforced distributed lock; manual writes and bypassed hooks remain possible. A gate cannot verify that an agent understood what it read.

## Verify both clients load shared guidance

Codex discovers root `AGENTS.md` at session startup; `CLAUDE.md` uses a real `@AGENTS.md` import, not merely a Markdown link. Start clients in this checkout, inspect any parent/global or nested instruction overrides, and require the startup report above. In Claude Code use `/memory` to check the imported file; ask both clients to summarize coordinator-only Git, claims, handoffs and the integration barrier. After changing instructions, start a fresh session or explicitly reread them before proceeding. This repository review verifies file wiring and the hook, not a live Claude session's configuration or compliance.

Sources checked 2026-12-14: [OpenAI AGENTS.md documentation](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [Claude Code memory/import documentation](https://code.claude.com/docs/en/memory).

For a ChatGPT conversation without repository access, paste `AGENTS.md`, memory, task record and relevant evidence. Return findings as a task handoff or proposed diff. The coordinator imports and verifies it; no model should assume it knows another chat's decisions.

## Session end

Record changed paths, unfinished work, active claims and whether a commit/push actually occurred. Coordinator updates memory only for accepted facts/decisions. Consult `docs/GIT_AND_RECOVERY.md` for integration and incident handling.
