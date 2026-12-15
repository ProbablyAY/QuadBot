# PROTOCOL-001 handoff

- Owner/session: `codex-protocol-review-20261214`, current coordinator for this assigned review.
- Client/model/routing: Codex; exact running model unknown. Codex recommended for repository protocol/tooling continuity; Claude can independently review. No delegation occurred.
- Objective: implement Andrew's post-setup review request: shared Codex/Claude protocols, durable task handoffs, current agent context before commits, and a maintained task/model routing guide.
- Acceptance: see task JSON; implementation and checks complete, integrated locally at `d429c1fb05bf3e315d77e7bf27f481800fcc9e75` with receipt INT-001 and successful actual pre-commit hook.
- State: done after coordinator integration; task claims released through the coordination tool. Final status/handoff bookkeeping uses its own INT-002 receipt.
- Context: read `AGENTS.md`, `CLAUDE.md`, memory, task board, SETUP-001 JSON, collaboration/handoff/Git documents, hook and both existing tooling files. Starting HEAD `237361ca2ae2a51377b8a415610203965477ee01`. Andrew reported setup finished; task claims show no other active owner. No additional live readers/reviewers are known.

## Changed paths and behavior

- `AGENTS.md`, `CLAUDE.md`: one authoritative rulebook, real Claude import, task-intake routing, startup/resume reports, durable handoffs and commit barrier requirements.
- `docs/COLLABORATION.md`, `docs/GIT_AND_RECOVERY.md`, `README.md`: complete freeze/acknowledge/seal/commit/thaw/refresh sequence; known-session roster, no fabricated acknowledgements, no stale-context assumptions, compatible branch naming and fresh-clone hook setup.
- `coordination/HANDOFF_TEMPLATE.md`: what/why, partial work, actual model, context revision, restart instructions and before/after-commit context fields.
- `tools/integration.py`, `.githooks/pre-commit`: require all active/blocked owners plus declared readers/coordinator to acknowledge the current workspace/HEAD; require shared records and handoffs in the index; seal and verify exact staged content with a versioned receipt. Manual edits invalidate acknowledgements; new claim/finish operations stop while frozen. Thaw preserves work and checks unexpected HEAD changes.
- `tools/workspace.py`, `tools/test_workspace.py`: freeze-aware claim/finish, done requires handoff/acceptance/validation/integration; done-task handoffs must exist in the checked snapshot.
- `tools/test_integration.py`: real Git-hook regressions in ignored `tmp/` fixtures; no changes to global settings or external repos.
- `docs/AGENT_SELECTION.md`: dated official sources, provisional task split, actual-model reporting, task-intake recommendations, unknowns and evidence-based update rules. Neither client is declared a verified electronics/robotics specialist.
- `PROJECT_MEMORY.md`, `docs/DECISIONS.md`, `coordination/TASKS.md`, own task JSON/handoff: accepted workflow, ownership, evidence and current state.
- `coordination/integrations/README.md`: purpose/lifecycle of versioned integration receipts. Actual receipt added at integration.

## Evidence and validation

- `python tools/test_workspace.py`: 6 passed, including ownership, retained blocked claims, premature completion, scope collisions, source integrity and staged snapshot checks.
- `python tools/test_integration.py`: 9 passed, including real pre-commit failure with missing freeze and successful sealed commit; required owners/readers/blocked sessions; stale workspace/index rejection; unstaged handoff rejection; frozen claim/finish; missing handoff/foreign owner; abandon/reuse behavior.
- `python tools/workspace.py check`: passed; both original PDFs remain hash-identical.
- `git diff --check`: passed.
- Official docs opened/read 2026-12-14: OpenAI instruction/model documentation and Claude Code memory/import/model configuration, linked in the workflow and routing guide.
- Review: coordinator inspected changes and tests. No independent agent review or live Claude launch/configuration test performed. No electrical/manufacturing change requiring sign-off made.

## Decisions, risks and continuation

- Accepted by implementing Andrew's explicit request: D-004 and D-005 in `docs/DECISIONS.md`. Existing hardware unknowns and safety boundaries remain unchanged.
- Limits: hooks are local and bypassable; fresh clones must enable them. Acknowledgements are cooperative and cannot prove comprehension or discover unreported sessions. Hosted branch rules/CI remain unconfigured. Native KiCad access and installed Claude model remain unverified. No benchmark proves a model winner for QuadBot.
- Implementation commit: `d429c1fb05bf3e315d77e7bf27f481800fcc9e75` on `codex/protocol-handoff-review`; actual hook verified source integrity and INT-001 acknowledgement/sealed index. Not pushed or merged into main. Final bookkeeping is a subsequent commit on this branch with INT-002; resolve branch HEAD for its hash.
- Context refresh: after implementation commit/thaw, reread rules, memory, task board, routing guide and actual committed changes; recorded new HEAD in owned task JSON before finalization.
- Next action: current coordinator may review/publish this local branch and use the same shared rules for HW-001/MCP-001 assignments. Every future commit requires a fresh integration ID and acknowledgements. No implementation work remains for this task.
- Next owner after completion: Andrew/current coordinator. Optional live-client check: start each client in QuadBot, ask for session/task/HEAD/ownership/routing report and a summary of coordinator-only Git, handoffs and commit synchronization; check Claude `/memory` for imported `AGENTS.md`. This can verify a live client's configuration, beyond repository wiring.
- Remote publication: not requested in this review; local branch changes are not remotely backed up unless a later verified push is recorded.
