# Task board

Coordinator owns this index. Read individual JSON records for authoritative active ownership and current status; run `python tools/workspace.py status` before edits. Planned rows are not assignments or permission to edit.

| ID | Objective | Initial owner | Dependencies | State |
| --- | --- | --- | --- | --- |
| SETUP-001 | Shared protocols, source baseline, Git guardrails, initial commit and remote push | codex-coordinator-20261214 | None remaining | Done; pushed and verified |
| PROTOCOL-001 | Review shared agent instructions, task handoffs, commit synchronization and model routing | codex-protocol-review-20261214 | SETUP-001 | Done; merged/published by PUBLISH-001 |
| PUBLISH-001 | Merge reviewed protocols into main and verify GitHub publication | codex-protocol-review-20261214 | PROTOCOL-001 | Done; reviewed tip pushed and verified; see task record |
| HW-001 | Draft arm-board KiCad prototype and record electrical inputs | claude-arch-20261214 | Independent electrical review; TI footprint checks; brake energy/thermal sizing; TBD parts | Blocked; draft 0.1 ready for integration, author ERC 0 errors / 116 warnings; no layout |
| IFACE-001 | Agree V5 mechanical/electrical envelope and requirements | Unassigned; Andrew supplies CAD constraints | HW-001 as needed | Planned |
| MCP-001 | Install and validate project-local KiCad MCP | codex-mcp-20261214 | Historical setup task | Cancelled after handoff; runtime remains local |
| MCP-002 | Configure Codex and Claude Code project MCP entries | codex-mcp-20261214 | Superseded by MCP-003 | Cancelled; Codex KiCad entry disabled, Claude scope moved to MCP-003 |
| MCP-003 | Disable Codex KiCad MCP and scope Claude MCP to arm-board | claude-arch-20261214 | Claude restart/trust and live connection check | Active; config prepared, activation pending |
| ARCH-001 | Propose Pi 5 controller/power/protection architecture | claude-arch-20261214 | IFACE-001, battery selection; coordinator integration | Active; architecture update pending final owner checkpoint |
| DRV-001 | Verify DRV8245H PH/EN brake and nSLEEP behavior | codex-integration-20261214 | Coordinator integration | Active; datasheet finding complete, integration pending |
| PARTS-003 | Source breaker and 3S battery candidates | codex-integration-20261214 | Current market evidence and architecture fit | Active; research recorded, integration pending |
| PWR-001 | Bring power design review into the repository | claude-arch-20261214 | Coordinator integration | Active; copy and hash verified, integration pending |
| PUBLISH-002 | Publish the reviewed KiCad setup checkpoint | codex-integration-20261214 | Historical INT-006 acknowledgement/push completion | Blocked; see task record |

Initial role split: Andrew owns mechanical V5 and product decisions; Codex coordinates workspace/integration; Claude Code is available for a separately assigned hardware research or independent review task; ChatGPT can review architecture/evidence through the same handoff process. Read `docs/AGENT_SELECTION.md` for provisional task/model recommendations; the role split is not a benchmark ranking. Current coordinator: `codex-integration-20261214`, assigned by Andrew. Active task owners are Claude (`claude-arch-20261214`) and Codex (`codex-integration-20261214`); include any additional live reader/reviewer in each integration roster.

Use unique IDs and session owner names. Task records/handoffs live in `coordination/tasks/`. Create claims via the tool; do not manually invent concurrent active claims. Coordinator reconciles planned tasks into assignments without duplicating work.

2026-12-14: Andrew assigned KiCad MCP setup to `codex-mcp-20261214`, current coordinator for MCP-001/MCP-002. No parallel agent assignments were created. Both client launch entries passed protocol checks and live PCB reads; actual Codex/Claude session activation is pending. Installation/configuration/scratch files are ignored local state; see task handoffs. Claims stay reserved while awaiting activation.

## HW-001 integration checkpoint | 2026-12-15

- `INTEGRATE-001`, owner/coordinator `codex-integration-20261214`: integrate native draft and shared decisions using INT-010; pending final digest acknowledgement, seal and local commit. No push requested. Claude retains HW-001 and native KiCad ownership.
- Andrew confirmed **3S LiPo** (2S withdrawn), motor **5000-0002-4008** with external **1:84**, encoder JST-XH **1 VCC red / 2 GND black / 3 A blue / 4 B white**, and hub JST-GH v0.1 **1-2 VLOGIC_IN / 3 GND / 4 Y / 5 Z / 6 GND / 7 A / 8 B / 9 ENABLE_IN (3.3 V) / 10 SPARE_IN**. Detailed authority, limits and remaining checks: PROJECT_MEMORY.md, D-007 and HW-001 handoff.
- Historical rows/handoffs above may describe prior checkpoints. HW-001 confirms Claude file-based MCP operation for this draft; independent electrical/manufacturing review and RXZ/RJR land-pattern verification remain pending. A source checkpoint grants no fabrication or live-operation approval.

INTEGRATE-001 outcome (2026-12-15): integration acceptance met at `46271ef3fb1ed75b2da1a26ccf35d67c99934149`; origin/main push and exact remote hash verified; INT-010 thawed. HW-001 remains blocked for engineering review. Completion bookkeeping is reserved for the next acknowledged checkpoint.
