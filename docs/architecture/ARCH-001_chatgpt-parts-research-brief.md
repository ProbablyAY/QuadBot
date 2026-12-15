# ARCH-001 brief for ChatGPT: parts, availability, pricing and datasheet check

Written by Claude (Opus 5.5) for Andrew, 2026-12-14. Read with `docs/architecture/ARCH-001_pi5-controller-architecture.md` (the architecture, v0.3), which is the source of truth for requirements.

## Your job
Turn the architecture's requirements into a concrete, sourced parts shortlist. Research only: do not buy anything, do not edit the architecture file, do not start KiCad. Andrew approves every selection.

Follow the repository protocol in `AGENTS.md` (read `PROJECT_MEMORY.md`, `coordination/TASKS.md`, `docs/COLLABORATION.md`, `docs/HARDWARE_BASELINE.md` first). This brief belongs to task ARCH-001 (owner `claude-arch-20261214`); put your output in a new file and claim it before writing, e.g. task `PARTS-001` scoped to `docs/architecture/PARTS-001_parts-shortlist.md` plus its handoff. Do not edit files owned by other tasks.

## Fixed inputs (confirmed by Andrew)
- Motors: 8 x goBILDA 5000-0002-4008 (bare 12 V brushed, 9.2 A stall, 0.25 A no-load, Hall quadrature encoder 3.3-5 V, JST-XH 4-pin, 3.5 mm bullets). Spec sheet: https://www.gobilda.com/content/spec_sheets/5000-0002-4008_spec-sheet.pdf
- Servos: 4 x DSSERVO 35 kg coreless, 270 degree. Regular DS3235 (2.3 A stall @7.4 V) vs PRO (5.2 A stall, up to 8.4 V) still unknown: design for PRO.
- Compute: Raspberry Pi 5, stacked directly on the hub board via the 40-pin header (cable fallback).
- Boards: 1 hub board + 4 identical arm boards (cost minimized). Chassis ~11-12 in square.
- Battery: NOT chosen yet. Assume a 12 V-class pack (max ~14.5-16.8 V) for ratings, and flag anything that depends on the choice.

## Find for each block (2-3 candidates each, one recommended)
For every candidate give: manufacturer part number, key specs with units and test conditions, package, datasheet URL + revision/date, current price at qty 10 and stock at 2+ distributors (DigiKey, Mouser, LCSC/JLCPCB if assembled there), lifecycle status, and why it fits or not.

1. Motor driver IC (8 needed, 2 per arm): >= 30-40 V abs max, >= 10 A peak, >= 5 A continuous on a 2-layer 2 oz board, current-sense output, adjustable current limit, fault, sleep, thermal shutdown, PWM ~20 kHz. Compare integrated H-bridges (DRV8243/DRV8245 class, Infineon BTN99x0 pairs) with gate driver + MOSFETs (DRV8701/DRV8706 class). Estimate per-driver heat at 3 A, 5 A and 9.2 A stall.
2. Arm MCU (4): RP2040 vs RP2350A vs STM32G0/G4. Need ~20 GPIO, hardware quadrature counting for 2 encoders (~2,700 counts/s each), 3 PWM, 2 ADC, UART. Include required support parts (flash, crystal) and total cost per arm.
3. Servo buck regulator per arm: VIN up to battery max + margin, 7.4 V out (6 V option), >= 6 A peak. Include recommended inductor and caps from the datasheet.
4. Pi 5 buck on hub: 5.1 V, >= 5 A continuous. Compare a discrete IC (TPS56637 class) with a pre-built module.
5. 3.3 V supply on each arm (~500 mA from VBAT).
6. Reverse-polarity ideal-diode controller + MOSFET (LM74700 class), TVS diode, bulk capacitors (35 V low-ESR).
7. E-stop high-side switch for the motor bus (~40-60 A peak, sized after battery choice) and a suitable latching E-stop button.
8. Backfeed protection on the Pi 5 V feed (ideal diode at 5 A).
9. RS-485 transceiver (3.3 V, >= 2 Mbaud, ESD-rated). Also give a one-paragraph RS-485 vs CAN comparison for star wiring of 4 short cables (< 30 cm).
10. Battery current/voltage monitor (INA228/INA238 class) + shunt.
11. Connectors: battery (XT60 likely), hub-to-arm power (XT30 vs XT60, check continuous ratings), hub-to-arm signal (6-pin locking: JST-GH/PH), encoder JST-XH B4B-XH-A (confirm goBILDA pin order from spec sheet), servo 3-pin header, motor outputs, 2x20 female stacking header + M2.5 standoff height for the Pi 5.
12. Fuses: main fuse/breaker holder type and per-arm fuses (values TBD after battery).

## Checks to run and report
- Copper sizing: trace/pour width for 20 A per arm on 2 oz outer copper (IPC-2152, 20-30 C rise), 2-layer vs 4-layer for hub and arm.
- Arm worst-case and typical current budget, and the main fuse implied.
- Confirm Pi 5 GPIO-header powering at 5 A and `usb_max_current_enable` behavior from Raspberry Pi docs.
- Fab cost estimate: 5 arm boards (~60 x 80 mm) and 5 hub boards (~100 x 100 mm), 2-layer 2 oz vs 4-layer, at JLCPCB/PCBWay; optional assembly cost.
- Flag every place where the architecture's assumptions look wrong, with evidence.

## Output format
A Markdown file with: summary table (block, recommended part, price, stock, datasheet link), detailed candidate tables per block, the checks above, open risks, and a list of questions for Andrew. Mark every number as datasheet, distributor, calculated, or estimate, with the source and access date.

## Refresh for architecture v0.5 (added 2026-12-14 by ARCH-001)
Read `docs/architecture/ARCH-001_pi5-controller-architecture.md` v0.5 and `coordination/tasks/ARCH-001-handoff.md` (disposition of your PARTS-002 findings) first. Andrew has now decided: 3S LiPo, regular DS3235 servo (2.3 A stall at 7.4 V), mechanical main power switch, limp servos on E-stop OK, hub mounted above the Pi as a Power HAT+ (16 mm spacing), and on-board charging with a full indication. Update the shortlist (in a file you claim) for these changes:
1. 3S LiPo pack options: capacity and C-rating for ~30 A typical / ~60 A peak robot load [EST], size/weight, connector (XT60 vs XT90), balance lead type. Main fuse value and holder for that pack.
2. Mechanical main power switch: panel-mount, DC-rated >= 12.6 V and >= main-fuse continuous current, rated DC break under load; ideally with an auxiliary contact for the charge interlock.
3. Charging: USB-C PD sink controller (TPS25750 class or simpler fixed-profile sink), BQ25798-class 3S charger (verify 3S settings, termination, timer, input protection), BQ76920-class cell monitor with balancing (balance resistor sizing), charge-supervisor MCU, pack NTC, tri-color LED, balance-lead connector. Confirm whether BQ25798 or an alternative offers built-in cell balancing.
4. Hub under-voltage lockout parts (staged warn / motor cutoff / full cutoff).
5. TVS re-selection for 12.6 V max (SMCJ15A class): clamp, leakage at 12.6 V, pulse rating.
6. Servo buck re-sized to >= 3.5 A (lower-cost part may now fit), check dropout at 9 V input.
7. Four full-duplex RS-422/RS-485 transceivers on hub + one per arm (8 total); 8-10 pin locking signal connector carrying TX+/-, RX+/-, VLOGIC x2, GND x2, ENABLE.
8. Arm logic: 65 V-class buck to 5 V + 3.3 V LDO; 5 V servo-signal buffer with output enable.
9. Extended/stacking 2x20 female header and 16 mm M2.5 standoffs for hub-above-Pi.
10. Reverse-polarity element that conducts bidirectionally when the battery is correct.
11. Re-run the one-robot budget with these changes and 4-layer arm boards.
Same limits as before: research only, no purchasing, no KiCad, no flashing, no powered tests; keep ARCH-001 files read-only.
