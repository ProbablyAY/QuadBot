# Task board

Coordinator owns this index. Read individual JSON records for authoritative active ownership and current status; run `python tools/workspace.py status` before edits. Planned rows are not assignments or permission to edit.

| ID | Objective | Initial owner | Dependencies | State |
| --- | --- | --- | --- | --- |
| SETUP-001 | Shared protocols, source baseline, Git guardrails, initial commit and remote push | codex-coordinator-20261214 | None remaining | Done; pushed and verified |
| PROTOCOL-001 | Review shared agent instructions, task handoffs, commit synchronization and model routing | codex-protocol-review-20261214 | SETUP-001 | Done; merged/published by PUBLISH-001 |
| PUBLISH-001 | Merge reviewed protocols into main and verify GitHub publication | codex-protocol-review-20261214 | PROTOCOL-001 | Done; reviewed tip pushed and verified; see task record |
| HW-001 | Verify actuator/battery/feedback inventory | Unassigned | Owner labels/datasheets | Planned |
| IFACE-001 | Agree V5 mechanical/electrical envelope and requirements | Unassigned; Andrew supplies CAD constraints | HW-001 as needed | Planned |
| MCP-001 | Install and validate project-local KiCad MCP | codex-mcp-20261214 | Andrew activates fresh client sessions | Installed; protocol/native/live tested; waiting for user activation |
| MCP-002 | Configure Codex and Claude Code project MCP entries | codex-mcp-20261214 | MCP-001; client restart/trust | Configured; actual-client activation pending |
| ARCH-001 | Propose controller, power and protection architecture | Unassigned | HW-001, IFACE-001 | Planned |

Initial role split: Andrew owns mechanical V5 and product decisions; Codex coordinates workspace/integration; Claude Code is available for a separately assigned hardware research or independent review task; ChatGPT can review architecture/evidence through the same handoff process. Read `docs/AGENT_SELECTION.md` for provisional task/model recommendations; the role split is not a benchmark ranking. Current protocol-review coordinator: `codex-protocol-review-20261214`, assigned by Andrew after SETUP-001 finished. No other session is currently assigned active work; report any live reader/reviewer to the coordinator before integration.

Use unique IDs and session owner names. Task records/handoffs live in `coordination/tasks/`. Create claims via the tool; do not manually invent concurrent active claims. Coordinator reconciles planned tasks into assignments without duplicating work.

2026-12-14: Andrew assigned KiCad MCP setup to `codex-mcp-20261214`, current coordinator for MCP-001/MCP-002. No parallel agent assignments were created. Both client launch entries passed protocol checks and live PCB reads; actual Codex/Claude session activation is pending. Installation/configuration/scratch files are ignored local state; see task handoffs. Claims stay reserved while awaiting activation.
