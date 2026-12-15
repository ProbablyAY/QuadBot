# Decision log

Append accepted decisions with date, owner, evidence and consequences. Proposals belong in task handoffs until accepted.

## D-001 | 2026-12-14 | Shared project memory and one integrator

Owner: Codex, implementing Andrew's workspace request. One shared `AGENTS.md`, central memory and per-task records serve all models. Codex is the initial coordinator and Git integrator; Andrew owns product/mechanical decisions. Disjoint claims allow cooperative parallel edits; shared checkout Git writes are serialized. Consequence: workers communicate through files/handoffs and cannot silently edit central state.

## D-002 | 2026-12-14 | Preserve evidence; do not guess electrical ratings

Owner: Codex. The two original PDFs remain in place and are SHA-256 protected by a manifest. Image labels establish quantities but not exact actuator SKUs or electrical limits. Consequence: verified inventory and a mechanical/electrical interface agreement precede architecture selection and layout.

## D-003 | 2026-12-14 | Local tooling and deferred MCP selection

Owner: Codex, honoring the folder-only constraint. Dependencies, temporary files and future MCP configuration stay project-local. No global agent configuration changes. No MCP implementation selected without inspecting supported versions, implementation source/permissions and behavior on a scratch design. Consequence: MCP configuration is a separate tracked task after Git setup.
