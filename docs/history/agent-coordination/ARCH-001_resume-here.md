# Resume here: QuadBot controller PCB (written 2026-12-14 ~21:45 America/Chicago)

Owner of this note: ARCH-001 (`claude-arch-20261214`). Read with `AGENTS.md` protocol first.

## Where things stand
- Architecture: `docs/architecture/ARCH-001_pi5-controller-architecture.md` **v0.6** = baseline for starting schematics. Labels show what Andrew approved vs what is proposed.
- Parts research: `docs/architecture/PARTS-001_parts-shortlist.md` (PARTS-002, Codex; top section is current v0.5 refresh). Reviewed by Claude: dispositions in `coordination/tasks/ARCH-001-handoff.md`.
- Approved by Andrew: 8 x goBILDA 5000-0002-4008 motors; 4 x DS3235 (regular) 35 kg 270 deg servos; Pi 5 with hub board mounted ABOVE it (HAT+ style, 16 mm gap); 1 hub + 4 identical arm boards; 3S LiPo; mechanical main power switch; limp servos on E-stop OK; on-board charging with a "full" LED requested.
- Commit status at time of writing: all ARCH-001 / PARTS-001/002 files uncommitted on branch `codex/kicad-mcp-setup` (HEAD f4bbda9). Check `git log` for whether the coordinator committed/pushed them.

## Tomorrow: start PCB design in this order
1. **Arm board** (4 identical): DRV8245 x2, RP2040, THVD1451, LMR36510 (5 V) + TLV755 (3.3 V), LM61460 servo buck (7.4 V), SN74AHCT1G125 servo buffer, JST-XH encoder x2, XT60 power in, 10-pin JST-GH signal, motor outputs, servo header, TVS/bulk, brake-clamp footprint. 4 layers, 2 oz outer.
   - Before freezing its schematic: confirm DRV8245 HW-variant PH/EN brake and nSLEEP behaviour; get the encoder 4-pin order (goBILDA doc or unpowered continuity check); fix the 10-pin signal pinout; rough thermal estimate for two drivers + buck.
2. **Hub board**: XT90/main input from switch, LM74502 reverse protection, TPS48111 motor disconnect with E-stop latch, delay and re-arm button, soft-power button sequence, 3 x TPS3710 UVLO, LM61460 Pi buck + LM73100 + extended 2x20 header + HAT ID EEPROM, 4 x THVD1451, INA238, 4 arm outputs with fuses.
   - Needs Andrew: main-switch type and battery pack choice (fuse coordination).
3. **Charge module** (separate small board, later): USB-C PD (TPS25730), BQ25798, cell monitor/balancer, independent 3S over-voltage protector, supervisor MCU, NTC, amber/green/red LED. Needs qualified review first.

## Decisions still open for Andrew
1. Battery pack capacity/case (5.2 Ah ~ 8 min at 30 A estimated).
2. Charging placement (separate charge board recommended) vs external balance charger.
3. Main switch type (no-load isolator + soft power vs FRC-style breaker) and budget (estimate rose to USD 670-1,160 controller electronics).
4. Encoder pin order; servo label.
5. Who does the qualified electrical review.

## Process reminders
- KiCad: claim the whole native project directory before editing (one owner). MCP setup status: see `coordination/tasks/MCP-001-handoff.md` / `MCP-002-handoff.md`.
- No purchasing, fabrication, flashing or powered tests without Andrew's explicit approval.
- Reread `PROJECT_MEMORY.md`, `coordination/TASKS.md` and `git log` before resuming; chat history is not project authority.
