# Decision log

Append accepted decisions with date, owner, evidence and consequences. Proposals belong in task handoffs until accepted.

## D-001 | 2026-12-14 | Shared project memory and one integrator

Owner: Codex, implementing Andrew's workspace request. One shared `AGENTS.md`, central memory and per-task records serve all models. Codex is the initial coordinator and Git integrator; Andrew owns product/mechanical decisions. Disjoint claims allow cooperative parallel edits; shared checkout Git writes are serialized. Consequence: workers communicate through files/handoffs and cannot silently edit central state.

## D-002 | 2026-12-14 | Preserve evidence; do not guess electrical ratings

Owner: Codex. The two original PDFs remain in place and are SHA-256 protected by a manifest. Image labels establish quantities but not exact actuator SKUs or electrical limits. Consequence: verified inventory and a mechanical/electrical interface agreement precede architecture selection and layout.

## D-003 | 2026-12-14 | Local tooling and deferred MCP selection

Owner: Codex, honoring the folder-only constraint. Dependencies, temporary files and future MCP configuration stay project-local. No global agent configuration changes. No MCP implementation selected without inspecting supported versions, implementation source/permissions and behavior on a scratch design. Consequence: MCP configuration is a separate tracked task after Git setup.

## D-004 | 2026-12-14 | Shared imports, explicit handoffs and commit acknowledgements

Owner: Codex protocol-review coordinator, implementing Andrew's explicit post-setup request. `CLAUDE.md` imports the single shared `AGENTS.md`; startup/resumption reads are explicit. Each task has a linked written handoff. The coordinator freezes all known sessions, requires current-state acknowledgements, seals the staged content and commits a versioned receipt. The local hook rejects missing/stale receipts. Sessions reread current context after commits before resuming. Evidence: `docs/COLLABORATION.md`, `tools/integration.py`, `tools/test_integration.py`. Limits: cooperative acknowledgements cannot prove comprehension, discover unreported sessions or replace hosted protections.

## D-005 | 2026-12-14 | Evidence-based task routing, without a claimed hardware winner

Owner: Codex protocol-review coordinator, implementing Andrew's model-routing request. Both clients consult `docs/AGENT_SELECTION.md` and state a recommendation at task intake. Preserve Codex integration continuity; use separately assigned Claude review/research where helpful. Actual model, tools and project results decide task suitability; neither client is certified for robotics/electrical safety. Evidence: official vendor sources dated in the guide. Consequence: no automatic model switch/delegation, no invented benchmark superiority; update guidance with dated project evidence and recheck sources when stale.

## D-006 | 2026-12-15 | Claude is sole KiCad owner for now

Owner: Andrew. Codex's project KiCad MCP entry is disabled, and Claude's project MCP is scoped to `PCB Design/arm-board`. MCP-001/MCP-002 were cancelled and MCP-003 records the configuration. Consequence: Claude owns all KiCad edits; actual Claude restart/trust and live connection confirmation are still pending. Configuration files are local/private and are not committed.
