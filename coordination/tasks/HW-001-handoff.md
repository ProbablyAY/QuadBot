# HW-001 handoff: arm board design inputs

- Owner/session: `claude-arch-20261214` (Claude Code, Opus 5.5, on Andrew's device).
- Client, actual model/version, routing and reason: Claude Code, claude-opus-5-5. Routing: capable model; KiCad MCP needs a manual activation check in the client, so schematic work is not started here.
- Context read: HEAD `0411b3b` (PARTS-003 commit); ARCH-001 resume-here; PWR-REVIEW-001; PARTS-003 shortlist; `docs/KICAD_MCP_PLAN.md`; `PCB Design/README.md`; task board.
- Objective: prototype the 4 identical arm boards, arm board first, as a KiCad 10 project in `PCB Design/arm-board`.
- State: active. Only design inputs and open blockers are recorded. No KiCad project files written yet.
- Claimed/changed paths: `PCB Design/arm-board` (folder, empty), `coordination/tasks/HW-001.json`, this handoff.

## Why no schematic yet

1. KiCad MCP root: now set to `PCB Design/arm-board` in `.mcp.json` under MCP-003 (Claude-owned; Codex KiCad entry disabled). Live connection pending Claude Code restart/trust approval.
2. Encoder connector pinout is unverified (F6). Keep the encoder connector unfrozen.
3. DRV8245 PH/EN brake truth table: verified from TI datasheet via DRV-001 (Codex). Still to confirm in schematic: PH/EN MODE strap, explicit DRVOFF control, brake interval, energy and thermal review.
4. The 10-pin signal header pinout is not fixed.

## Conflicts to resolve before schematic

- **Servo buck set point.** ARCH-001 v0.6 uses LM61460 at 7.4 V. PWR-REVIEW-001 F5 says the DS3235 non-PRO max is 7.4 V, so the target is 6.8â€“7.0 V with dropout checked at about 9 V pack sag. Andrew-approved 2026-12-15: 6.8â€“7.0 V.
- **Arm power input: resolved by Andrew 2026-12-15 â€” XT90 on arm boards.** Replaces the XT60 in ARCH-001 v0.6.
- **Breaker under load.** The main switch is FRC-style, so it is switched under load (F1). Hub needs bulk hold-up and brake-clamp parts on every arm (PWR-REVIEW-001).
- **Fast fuse near pack** (F2) belongs on the hub/pack side, not the arm board.
- **Peak envelope.** 57â€“60 A in PARTS-003, 57â€“65 A in PWR-REVIEW-001. Andrew-approved: design to 65 A.

## Arm board inputs (from ARCH-001 v0.6, unchanged unless noted)

DRV8245 x2, RP2040, THVD1451, LMR36510 (5 V) + TLV755 (3.3 V), LM61460 servo buck (6.8â€“7.0 V, Andrew-approved), SN74AHCT1G125 servo buffer, JST-XH 4-pos encoder x2 (unfrozen), XT90 power in (Andrew-approved), 10-pin JST-GH signal, motor outputs, servo header, TVS/bulk, brake-clamp footprint (populated by default). 4 layers, 2 oz outer. Board ideally under 100 x 100 mm; each arm end may be T-shaped; cross within 9 x 9 in (228.6 mm).

## Next step

1. Restart Claude Code so the arm-board MCP root loads; run `kicad_status`.
2. Encoder pin order (goBILDA drawing or photo, latch up, pins 1â€“4).
3. Then draft the schematic in KiCad under this claim.

## Commit status

Uncommitted. Only Codex commits as coordinator. Nothing pushed.

## Update: DRV-001 (Codex) DRV8245 check

- Brake state corrected: with nSLEEP=1, DRVOFF=0, EN=0, both outputs are driven HIGH (TI Table 7-4); TI classifies PH/EN recirculation as high-side (Table 9-1). Not "both low-side FETs on".
- nSLEEP must stay high through the brake interval; nSLEEP=0 forces Hi-Z.
- ARCH-001 pi5-controller-architecture section corrected accordingly.
- Still open: brake duration, motor energy, VM rise, driver/board heating, PH/EN MODE strap, DRVOFF circuit.
