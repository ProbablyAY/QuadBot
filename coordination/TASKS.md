# Task board

Coordinator owns this index. Read individual JSON records for authoritative active ownership and current status; run `python tools/workspace.py status` before edits. Planned rows are not assignments or permission to edit.

| ID | Objective | Initial owner | Dependencies | State |
| --- | --- | --- | --- | --- |
| SETUP-001 | Shared protocols, source baseline, Git guardrails, initial commit and remote push | codex-coordinator-20261214 | Owner-provided remote for push | See task record |
| HW-001 | Verify actuator/battery/feedback inventory | Unassigned | Owner labels/datasheets | Planned |
| IFACE-001 | Agree V5 mechanical/electrical envelope and requirements | Unassigned; Andrew supplies CAD constraints | HW-001 as needed | Planned |
| MCP-001 | Configure and validate project-local KiCad MCP for both clients | Unassigned | SETUP-001; installed tools and reviewed server | Planned |
| ARCH-001 | Propose controller, power and protection architecture | Unassigned | HW-001, IFACE-001 | Planned |

Initial role split: Andrew owns mechanical V5 and product decisions; Codex coordinates workspace/integration; Claude Code is available for a separately assigned hardware research or independent review task; ChatGPT can review architecture/evidence through the same handoff process. No model is currently assumed to be running another session.

Use unique IDs and session owner names. Task records/handoffs live in `coordination/tasks/`. Create claims via the tool; do not manually invent concurrent active claims. Coordinator reconciles planned tasks into assignments without duplicating work.
