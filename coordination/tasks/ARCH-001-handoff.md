# ARCH-001 handoff

- Owner/session: claude-arch-20261214 (Claude Code project thread "Design Pi 5 motor-driver PCB architecture").
- Client, actual model/version, routing: Claude Code, Opus 5.5 (claude-opus-5-5). Recommended: strong reasoning model for architecture and review; ChatGPT/Codex for parts sourcing per Andrew. This session can perform the review; it is not a qualified human electrical review.
- Context read (2026-12-14 21:06 America/Chicago refresh): HEAD f4bbda977431e6ec35e088867bb9cb72ba450941 on branch codex/kicad-mcp-setup; `python tools/workspace.py status` (ARCH-001 active; PARTS-002 blocked, codex-parts-20261214; PARTS-001 cancelled; MCP-001/MCP-002 blocked); AGENTS.md, CLAUDE.md, PROJECT_MEMORY.md, coordination/TASKS.md, docs/AGENT_SELECTION.md, docs/HARDWARE_BASELINE.md; PARTS-002.json, PARTS-002-handoff.md, docs/architecture/PARTS-001_parts-shortlist.md (all read-only). ARCH-001 files unchanged by others since last write (v0.3 hash matched PARTS-002's recorded 7b9066...).
- Objective and acceptance: propose controller/power/protection architecture with Andrew; produce the ChatGPT parts brief; review PARTS-002. Accepted when Andrew approves the direction and the shortlist review is reconciled.
- State: active (review delivered; awaiting Andrew's decisions and coordinator reconciliation).
- Claimed paths: docs/architecture/ARCH-001_pi5-controller-architecture.md, docs/architecture/ARCH-001_chatgpt-parts-research-brief.md, docs/architecture/ARCH-001_resume-here.md (added 2026-12-14 21:45 CT, no other claim covers it), coordination/tasks/ARCH-001.json, coordination/tasks/ARCH-001-handoff.md. PARTS-002 files not touched.
- Changed this session: architecture v0.3 -> v0.4 -> v0.5 -> v0.6 (v0.6 dispositions PARTS-002 V05-01..V05-11 and sets the design-start plan); new resume file docs/architecture/ARCH-001_resume-here.md (scope added to ARCH-001.json); (v0.5 records Andrew's 21:15 CT decisions and adds proposed on-board charging section 2.7; brief gains a PARTS refresh section) (proposals only, labelled [APPROVED]/[PROPOSED]/[OPEN]); this handoff; ARCH-001.json review record. Brief unchanged.
- Work completed / unfinished: review of PARTS-002 budget, Check E, Checks A-D and key datasheets complete. Unfinished: Andrew's open decisions; qualified independent electrical review; parts list refresh for v0.4 changes. All files uncommitted.

## Andrew-approved decisions (as of 2026-12-14)
Motors goBILDA 5000-0002-4008 x8; servos DSSERVO DS3235 regular (not PRO), 35 kg coreless 270 deg x4; Pi 5 stacked directly with the hub, hub ABOVE the Pi (approved 2026-12-14 21:15 CT); 1 hub + 4 identical arm boards to minimize cost; chassis ~11-12 in square, structure follows PCB; battery 3S LiPo (21:15 CT); mechanical main power switch (21:15 CT); servos may go limp on E-stop (21:15 CT); Andrew requested on-board charging with a full indication (21:15 CT). Everything else in v0.5 is a proposal.

## Review of PARTS-002 (docs/architecture/PARTS-001_parts-shortlist.md)

Independent checks performed by this session:
- DRV8245-Q1 datasheet (https://www.ti.com/lit/ds/symlink/drv8245-q1.pdf, Rev E, accessed 2026-12-14): VM 4.5-35 V, 40 V abs; RDS(on) VQFN-HR HS 15.6 + LS 15.2 mOhm at 25 C, ~30.4 each at 150 C (Table 6.5.5); Table 6-1 transient capability at 85 C ambient: 15.8 A 0.1 s, 10.8 A 1 s, 8.9 A 10 s, 5.9 A DC, 4.8 A DC with PWM, measured on 40x40 mm 4-layer 2 oz/1 oz board; RthJA 41.3 C/W VQFN-HR; ITRIP via IPROPI resistor, 30 us off-time (HW); outputs Hi-Z in sleep and below UVLO; OCP for output shorts not supported above 28 V.
- Raspberry Pi HAT+ specification RP-008281-DS-1 (accessed 2026-12-14): >=15 mm spacers, 16 mm ideal, for Active Cooler clearance; Power HAT+ must supply >=3 A at 5.1 V (5 A strongly recommended), only source current, tolerate USB-C connected.
- Pi 5 UARTs: UART0-4 on header via `uart0-pi5`..`uart4-pi5` overlays (https://github.com/Felipegalind0/RPI5.pinout, community source, accessed 2026-12-14; official overlay README still to confirm).
- Arithmetic re-run by hand: 12 V/9.2 A = 1.304 Ohm, 16.8 V -> 12.88 A; DRV8245 I2R at 5 A with 32 mOhm = 0.80 W; 4 x 120 Ohm parallel = 30 Ohm. All match PARTS-002.

| # | PARTS-002 finding | Disposition | Evidence / action |
| --- | --- | --- | --- |
| E1 | 28 V buck vs TVS clamp | **Accepted** | SMCJ18A 29.2 V clamp. v0.4 2.3: only >=36 V-input converters on VBAT/VMOTOR (LM61460, LMR36510). |
| E2 | Regeneration stranded by reverse blocking / E-stop | **Accepted, partly resolved** | v0.4 2.2-2.3: bidirectional reverse-polarity element on motor path, brake-then-delayed-disconnect sequence, TVS + bulk on each arm. Brake-clamp sizing **deferred** to battery choice and authorized measurement. |
| E3 | Continuous 5 A on 2-layer arm unproven | **Accepted** | DRV8245 Table 6-1 is 4-layer data (4.8 A DC with PWM at 85 C). v0.4 proposes 4-layer arm boards, ITRIP ~6 A, firmware average ~4 A, stall >1 s disable. Board thermal model/test still needed. |
| E4 | 9.2 A stall reused at higher battery voltage | **Accepted** | 12.88 A at 16.8 V confirmed. v0.4: firmware duty cap to ~12 V equivalent plus hardware ITRIP; suggests a pack near 12 V full charge (decision is Andrew's). |
| E5 | Servo PRO 5.2 A figure from a 180 deg listing | **Accepted; resolved** | Andrew: regular DS3235. Allowance now 2.3 A stall at 7.4 V. |
| E6 | Arm MCU loses power on E-stop | **Accepted, resolved in proposal** | v0.4 2.1: unswitched VLOGIC per arm via signal cable, separate from VMOTOR. |
| E7 | No 5 V rail for servo buffer | **Accepted, resolved in proposal** | v0.4 2.6: arm logic buck -> 5 V -> 3.3 V LDO; buffer output disabled when ENABLE low (prevents driving unpowered servo). |
| E8 | De-pulsing is not isolation; leg fall | **Accepted; resolved** | E-stop removes servo power; Andrew accepts limp servos. |
| E9 | Single EN line; fail-short | **Accepted** | Open-wire = disabled, hardware AND on driver enables, delayed latching disconnect, physical manual re-arm. Andrew chose a mechanical main power switch. Fault-path review still required. |
| E10 | Passive RS-485 star invalid | **Accepted; alternative chosen** | Four point-to-point full-duplex links on Pi 5 UART0/2/3/4. No shared bus, no stubs, one terminator per receiver. Replaces RS-485 vs CAN question. |
| E11 | Main connector vs 57-71 A envelope | **Accepted, deferred** | XT60 insufficient above 30 A sustained. Proposed whole-robot current governor via INA238. Connector/fuse after battery. |
| E12 | Servo header at 5.2 A | **Accepted; resolved** | Regular DS3235 (2.3 A); standard servo header acceptable pending contact-rating check. |
| E13 | Pi under hub cannot mate | **Accepted; corrected** | v0.4 2.5: hub above Pi as Power HAT+, 16 mm spacing, female header on hub underside. Meets Andrew's "stack directly" preference; orientation is a proposal. |
| E14 | Tall bulk caps under Pi | **Accepted** | Hub underside over the Pi kept clear; tall parts on hub top. |
| E15 | Motor torque 1.74 vs 1.47 kg-cm | **Deferred** | Mechanical only; does not affect electrical stall datum. Andrew/goBILDA. |
| E16 | Current-sense sampling, encoder RC, pinout | **Accepted, deferred** | Encoder pinout must come from goBILDA or an unpowered continuity check; RC values to verify against encoder output type. |
| A | Copper sizing (2152 fit, extrapolated) | **Accepted as estimate** | Agree it is not IPC-chart validated. Supports 4-layer arm/hub and splitting current into fused branches early. |
| B | Current envelopes; "no battery supplies 74 A" | **Accepted; my v0.3 statement rejected** | Packs can supply it; the issue is safety/harness/fault limits. Removed from v0.4. |
| C | Pi GPIO powering | **Accepted** | Plus HAT+ spec: must only source current, tolerate USB-C. LM73100 at 5 A drops ~0.14 V typ: set buck so Pi sees 5.0-5.2 V. |
| D | Fab/assembly cost ranges | **Accepted as planning estimate** | 4-layer arms and 3 extra transceivers add roughly USD 20-50 [EST] to the USD 400-660 budget. Needs real quotes after layout. |
| Budget | One-robot USD 400-660 | **Accepted as estimate** | Arithmetic consistent. E-stop button (~USD 52) is the largest single item; a cheaper rated latching button is acceptable if it has NC contacts and manual reset. |
| Parts | DRV8245, RP2040, LM61460, LMR36510, INA238, THVD-class, XT60, JST-GH, MIDI/ATOF fuses | **Accepted as research direction** | v0.4 changes needed: full-duplex RS-422/485 transceivers x8 (4 hub, 4 arm); arm 5 V->3.3 V LDO; extended female header for 16 mm HAT gap; 8-10 pin GH signal connector; bidirectional reverse-polarity element. Not approved for purchase. |

## Dependencies, risks, next actions
- Unresolved decisions for Andrew: battery capacity/C-rating/connector; accept on-board charging design (2.7) vs standalone balance charger; encoder pin order; qualified independent review.
- New proposed scope from Andrew's charging request (v0.5 2.7): USB-C PD sink controller, BQ25798-class 3S charger on the battery tap before the main switch, BQ76920-class cell monitor/balancer on the pack balance lead, small hub supervisor MCU powered with the main switch off, tri-color charge LED (amber charging, green full, red fault), main-switch interlock, pack NTC. TVS for 3S: SMCJ15A-class starting point. Hub UVLO staged ~10.5/9.6/9.0 V [EST].
- Risks: no thermal model of arm board; brake-energy path unsized; E-stop circuit not designed in detail; UART overlay availability from a community source.
- Validation: datasheet reads and hand arithmetic only. No ERC/DRC, schematic, firmware or energized tests.
- Commit: uncommitted. Claude does not commit in the shared checkout; coordinator integrates via freeze/ack/seal.
- Remote push verified: no.
- Next owner/action: Andrew answers section 5 of the architecture; PARTS-002 owner (or a new PARTS task) refreshes the shortlist per the brief's "Refresh for architecture v0.5" section (read-only handoff of this disposition); coordinator reconciles ARCH-001 and PARTS-002.
- Note (earlier): the claim tool could not remove .coordination/gate.lock from the device VM; Claude removed that stale lock after the claim JSON was written, with Andrew's delete permission. Claim later narrowed to two literal files at ChatGPT's request.

## Review of PARTS-002 v0.5 refresh (2026-12-14 ~21:40 CT)

Context: HEAD f4bbda9 (branch codex/kicad-mcp-setup), workspace status rechecked; shortlist top section "current refresh for architecture v0.5" read in full (read-only). Independent checks: re-derived Check B arm envelope at 11.1 V (2 x 6 A + 7.4 x 2.3 / (0.9 x 11.1) = 1.70 A servo + ~0.13 A logic = 13.84 A; x4 + 25.5/(0.9 x 11.1) = 2.55 A Pi -> ~57.9 A) and 12.6/1.304 = 9.66 A stall: both match. Balance current 4.2/94 ohm = 44.7 mA matches. Runtime 60 x 0.8 x 5.2 / 30 = 8.3 min matches. TPS3710 18 V supply limit vs 24.4 V SMCJ15A clamp: accepted. Other datasheet claims taken from the cited sources without re-download this round (limitation).

| ID | Disposition | Resolution in v0.6 / remaining |
| --- | --- | --- |
| V05-01 charger isolation, main switch not full isolation | **Accepted** | Robot current never through BQ25798; charge branch has own fuse, polarity protection and USB-C OVP; storage/service = unplug pack (2.0, 2.7). Charge module moved to its own board, designed after arm + hub. |
| V05-02 independent cell protection, low-side bypass | **Accepted** | No low-side pack FETs. Monitor/balancer for measurement only; independent 3S secondary OVP IC hard-inhibits charge and opens a series high-side charge switch; discharge UV via hub staged UVLO + high-side disconnect. Exact parts [OPEN]. |
| V05-03 hardware default inhibit, STAT not "full" | **Accepted** | Charger enable = hardware AND of supervisor heartbeat, secondary OVP, NTC, balance lead, main switch OFF, PD valid; STOP_WD_CHG set. |
| V05-04 balancing/full criteria/standby | **Accepted** | Green requires termination + per-cell 4.15-4.20 V + spread < ~20 mV + temp OK; charge throttles near top; quiescent budget and storage rule required. |
| V05-05 ED125A-2 not for routine load switching | **Accepted** | Soft-power sequence makes the main switch a no-load isolator in normal use (emergency break allowed). FRC-style manual breaker compared as cheaper fuse+switch option. Andrew to choose. |
| V05-06 60 A vs 40 A path | **Accepted** | Section 5: hardware aggregate limit via TPS48111 shunt/timer + software governor; fuse time-current coordination pending pack choice. |
| V05-07 brake vs nSLEEP sequencing | **Accepted** | ENABLE gates EN (brake) while nSLEEP held high until the hardware delay ends; verify HW-variant truth table in schematic; brake heat into thermal budget. |
| V05-08 full-battery/protection-open regen | **Accepted, deferred** | Brake-clamp footprint on every arm, populate after energy study/authorized measurement. |
| V05-09 UART overlays, grounds, fault containment | **Accepted** | Plain UART, no CTS/RTS/RS485 mode; common ground reference wording fixed; "cannot affect others" softened. |
| V05-10 LDO heat, 5 A header, buffer backfeed | **Accepted** | Real 3.3 V load ~100-150 mA [EST] -> <0.3 W; extended header/standoffs adopted, 5 A contact check open; HAT ID EEPROM added; buffer /OE default-off + pull-down at servo pin. |
| V05-11 thermal margin wording | **Accepted** | "Limits leave margin" replaced with board-specific thermal estimate requirement before layout freeze. |
| Check D budget USD 670-1,160 (+pack/adapter) | **Accepted as estimate** | Flagged to Andrew as conflicting with his cost goal; cost-down levers: cheaper rated E-stop, FRC-style breaker, charge module deferred, assembly choices. Do not remove protection. |
| Pack PowerHobby 5.2 Ah XT90 | **Accepted as research direction** | Andrew chooses; runtime ~8 min at 30 A [CALC] may argue for more capacity. |

Validation this round: hand/Python-free arithmetic re-derivations above; `python tools/workspace.py check` after edits (see JSON). No schematic, ERC/DRC, firmware or energized tests.

Commit readiness: ARCH-001 files are final for this checkpoint; writes stopped after this update. Ready for coordinator freeze; Claude will acknowledge with `python tools/integration.py ack --owner claude-arch-20261214 ...` when Andrew relays the freeze (no acknowledgement given in advance).

## Update 2026-12-15 (claude-arch-20261214): DRV8245 brake wording

- Source: DRV-001 (Codex) and TI DRV8245-Q1 datasheet Rev E, Tables 7-4 and 9-1 (https://www.ti.com/lit/ds/symlink/drv8245-q1.pdf).
- `ARCH-001_pi5-controller-architecture.md` E-stop bullet corrected: PH/EN with nSLEEP=1, DRVOFF=0, EN=0 drives both outputs HIGH; recirculation is high-side. Removed "both low-side FETs on" and the low-side brake-heat statement. nSLEEP stays high through the brake interval (nSLEEP=0 = Hi-Z).
- Open: encoder pinout, PH/EN MODE strap, DRVOFF wiring, brake duration, motor energy, VM rise, driver/board heating. Not independently reviewed.
- Related: PWR-001 (power review in repo), HW-001 (arm board), MCP-003 (KiCad MCP root). Uncommitted.
