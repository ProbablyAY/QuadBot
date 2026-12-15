# Collaboration workflow

## Start, assign, claim

Coordinator reads current Git status and active task records, assigns one objective, disjoint paths, dependencies and acceptance criteria to a named session (for example `claude-hardware-20261214`). Agent names alone are insufficient when several sessions use the same model.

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
- Use a task branch when beginning new implementation between freezes, e.g. `task/HW-001-inventory`. Only switch when every worker is stopped and existing changes are accounted for. Never force a switch or discard changes.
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

For a ChatGPT conversation without repository access, paste `AGENTS.md`, memory, task record and relevant evidence. Return findings as a task handoff or proposed diff. The coordinator imports and verifies it; no model should assume it knows another chat's decisions.

## Session end

Record changed paths, unfinished work, active claims and whether a commit/push actually occurred. Coordinator updates memory only for accepted facts/decisions. Consult `docs/GIT_AND_RECOVERY.md` for integration and incident handling.
