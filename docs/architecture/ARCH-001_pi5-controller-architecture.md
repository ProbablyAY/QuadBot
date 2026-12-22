# QuadBot V5 controller electronics: architecture (v0.7)

Status: DRAFT, in milestone M1, author check pass pending. v0.7, 2026-12-22 (America/Chicago). Not independently reviewed by a qualified electrical reviewer; nothing selected, purchased, fabricated, flashed or powered.
Owner: Claude (sole builder, D-008).
Labels: **[APPROVED]** decided by Andrew. **[PROPOSED]** this author's proposal, awaiting Andrew. **[WEB]/[DS]** vendor page / datasheet. **[EST]** estimate. **[OPEN]** unresolved.

Change log: v0.1 single cross board. v0.2 confirmed motor/servo, Pi stacking. v0.3 hub + 4 arm boards, MCU per arm, RS-485. **v0.4 incorporates the ARCH-001 review of PARTS-002 (`docs/architecture/PARTS-001_parts-shortlist.md`)**: arm logic on an unswitched supply, Pi below the hub (HAT+ orientation), four point-to-point serial links instead of a passive star, 4-layer arm boards, regeneration/E-stop sequence, >=36 V converters only, motor voltage/current limits, servo signal supply. Finding-by-finding disposition is in `coordination/tasks/ARCH-001-handoff.md`. **v0.5 records Andrew's decisions of 2026-12-14 21:15 CT**: 3S LiPo battery, on-board charging with a "full" indication, regular (non-PRO) DS3235 servo, mechanical main power switch, servos may go limp on E-stop, hub above the Pi. **v0.6 dispositions PARTS-002's v0.5 findings V05-01..V05-11** (see handoff): charging moved to its own charge-module section with independent cell protection, soft power-off sequence so the main switch normally breaks no load, brake-then-sleep driver sequencing, per-arm brake-clamp footprint, hardware aggregate current limit, common ground wording. Design-start order and remaining blockers: section 6.

## 0. What v0.7 changes

These rows win over older text below. Numbers come from `tools/m1_budgets.py`; the CSVs are in `reviews/M1_architecture-and-parts/data/`.

| Topic | v0.7 |
| --- | --- |
| Main switch (F1, F2) | FRC-style panel breaker, used under load [APPROVED]. The design must survive power loss at any moment: arms brake or coast without firmware help, the Pi runs from a read-only or overlay root file system, and the hub gives the Pi a power-fail signal. A separate fast fuse sits close to the pack because the breaker is not a short-circuit fuse. Breaker and fuse parts stay open until the pack is chosen. |
| Charge tap (F3, F4) | Own fuse at the tap, near the pack. Charging is inhibited whenever voltage is present after the breaker; this is sensed electrically because the breaker has no auxiliary contact. A pack-side link or unplugging is the storage isolation. |
| Servo rail (F5) | 6.92 V nominal [APPROVED], 6.79 to 7.05 V over tolerance. Replaces the 7.4 V set point. The servo's maximum is 7.4 V. |
| Arm power connector | XT90 [APPROVED]. Replaces XT60. |
| Motor current limit | Hardware regulation about 7.4 A typical, 6.3 to 8.6 A worst corner [APPROVED target]. Replaces 6 A. This is above what the driver can carry continuously (4.8 A DC with PWM at 85 C) and above its 7.7 A ten-second rating at the worst corner. Firmware must hold a 4 A long-term average per motor and stop a stalled motor after about 1 s. The driver's thermal shutdown is the backstop. |
| Arm fuse | 20 A candidate. The 15 A study value is below the 16 to 19 A an arm can draw at the current limit. Time-current check open. |
| Robot current | Every limit at once is 67 to 81 A, more than the 65 A design target, which counted motors only at 8.1 A each. The hub disconnect must cap the total: 40 A sustained and 65 A for short peaks [PROPOSED]. |
| Brake clamp | Fitted on every arm board. Turns on at 14.4 V (14.0 to 14.7) and off at 13.9 V (13.5 to 14.2). 2.2 ohm load sinks 6.5 A at 14.4 V; one arm can return at most 3.8 A. The resistor takes 250 J in a 5 s event. |
| E-stop and the servo | ENABLE low brakes the motors and stops the servo signal at once. Servo power goes away only when the hub opens VMOTOR 50 to 100 ms later, so the hub delay circuit is part of the stop function. |
| Servo buck | Forced-PWM LM61460 version, so servo back-drive returns to the motor bus and its clamp. |

## 1. Decisions and inputs

| Item | Status | Detail |
| --- | --- | --- |
| Motors | [APPROVED] | 8 x goBILDA 5000-0002-4008, bare 12 V brushed, 1:1. 0.25 A no-load, **9.2 A stall at 12 V** (1.304 ohm implied), Hall quadrature 3.3-5 V, 28 counts/motor rev, JST-XH 4-pin encoder, 3.5 mm bullets [WEB: gobilda.com product page and spec sheet 5000-0002-4008]. Spec sheet torque 1.74 vs 1.47 kg-cm discrepancy: mechanical, [OPEN]. Encoder 4-pin order [OPEN]: obtain from goBILDA or an unpowered continuity check. |
| Servos | [APPROVED] | DSSERVO DS3235 (regular, **not PRO**), 35 kg coreless, 270 deg. 5-7.4 V; stall 1.9 A @5 V, 2.1 A @6 V, **2.3 A @7.4 V** [DS: DS3235 datasheet]. The 5.2 A PRO allowance is dropped. Exact 270 deg variant electrical data still to confirm from the servo's own label/datasheet. |
| Compute | [APPROVED] | Raspberry Pi 5, stacked directly with the hub (no cable) preferred; cable is the fallback. |
| Board split | [APPROVED] | 1 hub + 4 identical arm boards, to minimize cost. |
| Battery | [APPROVED] 3S LiPo | 11.1 V nominal, **12.6 V full**, ~9.0 V (3.0 V/cell) absolute minimum. Motor stall at 12.6 V ~9.7 A. Capacity, C-rating, connector and size [OPEN; PARTS refresh]. Hobby LiPo packs have no internal protection: the board must provide over-discharge cutoff, fusing, and balanced charging. |
| Main power switch | [APPROVED] | Mechanical, panel-mounted, DC-rated main switch between main fuse and hub (section 2.0). |
| On-board charging | [APPROVED] request; design [PROPOSED] | Charge the 3S LiPo from the hub and show when it is full (section 2.7). |
| Chassis | [APPROVED] | ~11-12 in square; structure will be designed around the PCBs. |

## 2. Architecture [PROPOSED unless marked]

### 2.0 Power entry order
```
 3S LiPo -> main fuse (close to pack) -> +--> charge tap (always connected; charger section, 2.7)
                                         +--> MAIN POWER SWITCH (mechanical, [APPROVED]) -> hub VBAT input
 Pack balance lead (JST-XH 4-pin) -> hub cell monitor/balancer (2.7)
```
Main switch requirements [PROPOSED]: DC-rated at >= 12.6 V and >= the main fuse's continuous current (~40 A class [EST]), panel-mounted and reachable. **Normal use is a no-load isolator**: a hub soft-power button (or Pi command) runs the shutdown sequence (motors disabled, motor disconnect open, Pi shutdown) before the switch is turned off, so the switch normally breaks only ~1 A of idle current; it must still be rated for emergency DC break under full load (PARTS-002 V05-05: Albright ED125A-2 permits emergency break, forbids routine load switching; this sequence satisfies that). Candidates to compare: ED125A-2 (auxiliary contact for charge interlock) and a manual-reset/manual-trip DC thermal breaker that combines main fuse and switch (FRC-style) [OPEN: PARTS refresh, cost].
**The main switch OFF does not isolate the battery**: the charge tap and balance lead stay connected. For storage/service, unplug the pack's main connector; label this on the robot. With the switch OFF everything downstream (Pi, arms, motors) is unpowered except the charger/cell-monitor section, which is fed from USB-C or from the battery tap at microamp-level standby.

```
 Hub VBAT input -> reverse-polarity FET (bidirectional when correctly connected) -> TVS + bulk -> VBAT
   VBAT (unswitched) -> 5.1 V buck -> backfeed-blocking switch -> Pi 5 via GPIO 5 V pins
   VBAT (unswitched) -> per-arm 0.5 A polyfuse -> VLOGIC to each arm (in signal cable)
   VBAT -> motor-bus disconnect (latched off by E-stop loop, manual re-arm) -> VMOTOR -> per-arm fuse -> arm power cable
   Pi 5 UART0/2/3/4 -> 4 full-duplex RS-485/RS-422 transceivers -> 4 point-to-point arm links
   E-stop loop + Pi permit -> ENABLE line to each arm; delayed hardware cutoff of VMOTOR
   INA238 battery monitor on Pi I2C; cell monitor (2.7) also readable by the Pi
   VBAT under-voltage lockout: warn Pi ~10.5 V, open motor disconnect ~9.6 V, cut all hub loads ~9.0 V [EST]

 ARM BOARD x4 (identical, 4-layer)
   VLOGIC -> 65 V-rated buck (LMR36510-class) -> 5 V -> 3.3 V LDO (TLV755-class; ~100-150 mA real load [EST], <0.3 W): RP2040, encoders, transceiver, servo-signal buffer
   VMOTOR -> arm TVS + bulk -> 2 x DRV8245-class H-bridge (hardware ITRIP current regulation) -> 2 motors
          -> 36 V-input buck, 6.92 V -> servo (switched with VMOTOR, so E-stop removes servo power)
   RP2040: PIO quadrature for 2 encoders, PWM to 2 drivers and 1 servo, IPROPI ADC, watchdog
```

### 2.1 Arm logic stays powered through E-stop
v0.3 fed arm logic from VMOTOR, so E-stop cold-reset every arm MCU (PARTS-002 Check E). Now each arm gets **VLOGIC**, unswitched battery through a small polyfuse on the hub, on two contacts of the signal cable. The MCU, encoders and transceiver stay alive, keep counting position and report status during E-stop. VMOTOR and VLOGIC are separate nets with separate returns at the connector; no logic pin may be powered from a motor-side net.

### 2.2 E-stop, default-off and manual re-arm
- Latching mushroom E-stop drives a normally-closed permit loop (open wire = stop). Loop opening: (1) immediately drops ENABLE to all arms. On each arm, ENABLE is ANDed in hardware with the MCU's EN signal for each DRV8245 (PH/EN mode), so EN goes low = **brake** while nSLEEP stays high and DRVOFF is explicitly low. Per DRV-001 (TI Rev E Table 7-4, Table 9-1): with nSLEEP=1, DRVOFF=0, EN/IN1=0, both outputs are driven **high** (PH/IN2 is don't-care), and TI classifies the PH/EN recirculation path as high-side. Do not describe this state as both low-side FETs on. nSLEEP=0 forces both outputs Hi-Z, so nSLEEP must stay high through the brake interval. nSLEEP is released only after a hardware delay, so pulling ENABLE does not jump straight to coast/Hi-Z (V05-07). (2) After a fixed hardware delay (~50-100 ms [EST], RC/timer, not firmware) the hub disconnect opens VMOTOR and the drivers sleep. DRV8245HQRXZRQ1 PH/EN truth table verified from TI datasheet (DRV-001); still confirm the PH/EN MODE strap and explicit DRVOFF control in schematic; dynamic-brake heat is dissipated in the motor winding and the DRV8245 high-side FETs (the PH/EN recirculation path per TI Table 9-1, not the low-side FETs) and must be included in the arm thermal budget.
- The main switch can open with no delay; then the arm TVS, bulk and optional brake clamp take the energy. Normal shutdown uses the soft-power sequence first.
- Disconnect latches off. Re-energizing needs E-stop released **and** a physical re-arm button on the hub; the Pi can refuse to arm but can never arm by itself.
- Drivers default off: pull-downs on nSLEEP/EN/PH, ENABLE pulled low on the arm, buffer outputs disabled when ENABLE is low.
- Semiconductor disconnects can fail short; the mechanical main switch covers full isolation.
- Servo stop behavior: E-stop removes servo power and servos go limp [APPROVED by Andrew].
- Mechanical main power switch [APPROVED] is in addition to the electronic E-stop disconnect; it is the means of full isolation (2.0).

### 2.3 Regeneration and transient energy
- Reverse-polarity element must conduct in both directions when the battery is correct (no ideal-diode reverse blocking on the motor path), so braking energy returns to the battery. PARTS-002's LM74800 direction is acceptable only if configured that way; otherwise use a high-side N-FET with charge pump or low-side N-FET.
- Each arm gets its own TVS on VMOTOR plus bulk capacitance, because after disconnect the arm is isolated and motor back-EMF flows through the driver body diodes into the arm bus.
- **Every arm board carries a footprint for a bus over-voltage brake clamp** (comparator + logic-level FET + power resistor, trip ~14 V [EST]), populated only if the energy study or later authorized measurement shows it is needed (V05-08). A full LiPo may refuse regen; TVS is pulse protection only.
- Reverse-polarity controller: LM74502-class with back-to-back N-FETs (no reverse-current blocking, suits regenerative loads) [DS per PARTS-002 Refresh 10]; replaces the LM74800/LM74700 ideal-diode direction.
- [OPEN] Size a bus over-voltage brake clamp (comparator + FET + resistor) only if analysis or later authorized measurement shows the battery + TVS path is insufficient. TVS pulse rating is not a continuous dump rating.
- TVS for a 3S pack: 15 V-standoff class (e.g. SMCJ15A) is the starting point instead of SMCJ18A [PROPOSED; PARTS refresh to verify clamp and leakage at 12.6 V].
- Every converter on VBAT/VMOTOR must be rated >= 36 V input; under-voltage detectors (TPS3710-class, 18 V max) are powered from regulated logic, never directly from the TVS-clamped bus (LM61460 36 V/42 V transient, LMR36510 65 V) [DS per PARTS-002]. **No 28 V-input regulators** on these nets: an SMCJ18A clamps up to 29.2 V [DS].

### 2.4 Hub-to-arm links: four point-to-point serial links
A passive four-way RS-485 star with end terminators is not valid (PARTS-002 section 9). The Pi 5 provides UART0-UART4 on the 40-pin header (UART0 GPIO14/15, UART2 GPIO4/5, UART3 GPIO8/9, UART4 GPIO12/13; overlays `uart*-pi5`) [WEB: community pinout github.com/Felipegalind0/RPI5.pinout; verify against official Raspberry Pi overlay README]. Use **four independent full-duplex RS-422/RS-485 links**, one per arm:
- Each link is two twisted pairs, terminated at the receiving end only, no stubs, no direction-control pin.
- Avoid UART1 (GPIO0/1 are the HAT ID EEPROM pins). UART3 uses SPI0 pins, so SPI0 is unavailable.
- A fault or cable break on one arm cannot take down the others.
- Protocol: addressed frames with CRC, sequence counter, ~100 ms freshness timeout; arm disables outputs on timeout.

Signal cable per arm: **10-pin JST-GH** (BM10B-GHS-TBT / GHR-10V-S, 1 A/contact [DS per PARTS-002]): TX+, TX-, RX+, RX-, VLOGIC x2, GND x2, ENABLE, spare. Allocation proposed; numbered pinout set in schematic. Unplugged cable = ENABLE low = disabled. Transceivers THVD1451-class full duplex, no direction pins; Pi overlays `uart0-pi5`, `uart2-pi5`, `uart3-pi5`, `uart4-pi5` in plain UART mode, **no CTS/RTS and no RS485-mode overlay** (pin conflicts) [DS: official Raspberry Pi overlay README, per PARTS-002 V05-09].
Grounds are **not isolated**: VLOGIC and VMOTOR are separate positive nets, but all returns share one ground reference joined at the hub's star point; "separate returns" means separate return pins sized for each current, not floating grounds. A short in one arm's branch is contained by its VLOGIC polyfuse and arm fuse, but can still disturb the hub briefly; "cannot affect others" is too strong (V05-09).

### 2.5 Pi 5 mounting: hub above the Pi (HAT+ orientation) [APPROVED by Andrew]
v0.3 had the Pi sitting on top of the hub. That does not mate: the Pi's male GPIO pins point up from its component side (PARTS-002, confirmed). Revised:
- The Pi mounts to the chassis; the **hub sits above it like a Power HAT+**, with a 2x20 female header on the hub's underside: extended 16 mm-body female header (SparkFun PRT-16763 class) and 4 x M2.5 16 mm standoffs (Wurth 970160144 class) [DIST per PARTS-002 Refresh 9]; 5 A contact capability through two 5 V pins still to be verified. Include the HAT ID EEPROM on GPIO0/1 (ID_SD/ID_SC) for HAT+ identity.
- Raspberry Pi HAT+ specification: at least 15 mm board-to-board spacers, 16 mm ideal, to clear the Active Cooler; a powering HAT must supply at least 3 A at 5.1 V (5 A strongly recommended), only source current, and tolerate USB-C being connected [DS: Raspberry Pi HAT+ specification RP-008281-DS-1]. A 16 mm gap needs an extended/stacking female header; exact part [OPEN].
- Hub underside over the Pi stays clear of components; tall bulk caps, fuse holders and connectors go on the hub's top side.
- Power: buck output -> LM73100-class backfeed-blocking switch -> pins 2 and 4, several grounds. Set the buck so the Pi sees 5.0-5.2 V after the switch drop. Declare `PSU_MAX_CURRENT=5000` in the bootloader only after the 5 A path is verified [DS: Raspberry Pi configuration docs, per PARTS-002 Check C].

### 2.6 Arm board
- **4 layers, 2 oz outer** [PROPOSED]. DRV8245 VQFN-HR continuous ratings (5.9 A DC without PWM, 4.8 A with PWM, at 85 C ambient) are characterized on a 40 x 40 mm 4-layer board with 2 oz outer / 1 oz inner copper [DS: DRV8245-Q1 Table 6-1]. A 2-layer arm holding two drivers and a servo buck has no supporting data.
- Motor current: hardware ITRIP regulation at ~7.4 A [APPROVED, see section 0], firmware long-term average limit ~4 A per motor, and stall > ~1 s -> disable and report. DRV8245 reference-board transient data (10.8 A for 1 s, 8.9 A for 10 s at 85 C) [DS Table 6-1] is encouraging but does **not** validate two drivers plus a buck on this arm layout: a board-specific thermal estimate is required before layout freeze, and measurement later under separate authorization (V05-11). Motor cold stall at 12.6 V ~9.7 A.
- Motor voltage: firmware caps PWM duty to ~12 V / VBAT so the motors are not over-driven on a higher-voltage pack.
- Servo: buck at 6.92 V from VMOTOR side, >= 36 V input, **>= 3.5 A** (DS3235 stalls at 2.3 A; margin for inrush). Needs >= ~8.5 V input, so it stays in regulation down to the 3S LiPo's low end only marginally: at ~9 V input check dropout. Servo signal from a 5 V buffer (SN74AHCT1G125 class) powered from the arm's 5 V logic rail, /OE pulled high (disabled) by default and enabled only by hardware permit, 220 ohm series, 10 k pull-down at the servo pin so a de-powered servo is not phantom-powered from logic (V05-10). Standard 3-pin servo header is acceptable at 2.3 A [EST, verify contact rating]. Servos go limp on E-stop [APPROVED].
- Encoders: 3.3 V supply, 100 ohm + 1 nF filter, pull-ups, ESD; confirm encoder output type and pin order before schematic [OPEN].

### 2.7 On-board 3S LiPo charging and "full" indication [PROPOSED design for Andrew's request; v0.6 revisions below take precedence]
v0.6 changes after PARTS-002 V05-01..V05-04:
- **Charge module is its own block** (recommended: its own small board, the third board type, mounted next to the hub and connected to the pack's main lead via the charge tap and to the balance lead), so it can be designed and reviewed after the arm and hub boards. Hub keeps only connector + I2C status link.
- **Robot power never flows through the charger.** BQ25798 SYS/BATFET supplies only the charge supervisor; the 60 A robot path is the separate fused pack -> main switch -> hub path (V05-01).
- **Charge branch has its own fuse** (a few amps above max charge current), its own reverse-polarity protection, and USB-C input OVP/TVS sized for 20 V VBUS (the motor-bus SMCJ15A must not sit on VBUS).
- **Independent cell protection, no low-side pack FETs:** cell monitor/balancer (BQ76920/BQ76905 class) used for measurement and balancing only, plus an **independent 3S secondary over-voltage protector IC** whose output hard-inhibits charging and opens a series high-side charge switch. Discharge under-voltage is handled by the hub's staged UVLO and high-side motor disconnect, not by low-side FETs, avoiding ground-bypass problems (V05-02).
- **Hardware default = charging inhibited.** Charger enable is a hardware AND of: supervisor heartbeat OK, secondary OVP OK, NTC present and in range, balance lead present, main switch OFF (aux contact or sensed), valid PD contract. MCU reset, missing NTC or balance lead all inhibit. Set STOP_WD_CHG so charger watchdog expiry stops charging (V05-03).
- **Truthful "full":** green only when charger reports termination AND every cell 4.15-4.20 V AND spread < ~20 mV AND temperature OK; otherwise amber. Balancing at ~40 mA needs charge pause/throttle near the top (V05-04).
- **Standby drain:** supervisor sleeps when no USB-C is attached; measured quiescent budget and a storage rule (unplug pack) are required (V05-04).
Purpose: charge the robot's 3S LiPo from a USB-C PD power adapter through the hub, balanced, and show clearly when it is full.
- **Input:** USB-C receptacle on the hub edge + USB PD sink controller (TPS25750 class, or a simpler fixed-profile sink) requesting 15 V or 20 V at up to 3 A (45-60 W adapter).
- **Charger:** TI BQ25798 class buck-boost charger [WEB: ti.com/product/BQ25798, accessed 2026-12-14: 1-4 cells, 3.6-24 V input (30 V abs), up to 5 A, I2C, JEITA NTC monitoring; TI reference design TIDA-050047 pairs it with TPS25750]. Set 3 cells, 4.20 V/cell (12.60 V), charge current ~1C or less, 2-3 A [EST] (limited by adapter power), termination and safety timer on. Charger BAT pin connects to the **battery tap before the main switch**, so charging works with the robot switched off.
- **Balancing and per-cell protection:** the BQ25798 regulates only total pack voltage and has no cell balancing [WEB: product page lists none]. The pack's balance lead plugs into the hub; a 3-5S cell monitor with integrated balancing FETs (TI BQ76920 class [WEB: ti.com/product/bq76920: 3-5 cells, integrated balancing, OV/UV/OCD/SCD detection, I2C]) measures each cell. Charging stops if any cell reaches 4.20 V or the cells differ by more than ~30 mV until balancing catches up [EST thresholds].
- **Supervisor:** both charger and cell monitor need a host. Add a small charge-supervisor MCU on the hub (RP2040 or smaller), powered from the charger's system output so it runs with the main switch OFF. It enables/disables charging, runs balancing, reads the pack NTC and exposes status to the Pi over I2C when the robot is on.
- **"Full" indication:** tri-color status LED next to the USB-C port: amber = charging, green = full (charge terminated and every cell within balance tolerance), red blinking = fault (cell over/under-voltage, temperature, timer). Optional 4-LED fuel gauge on a button press. The Pi also reports cell voltages and state of charge.
- **Interlocks:** charging allowed only with the main switch OFF (switch has an auxiliary sense contact or the supervisor senses the switched side); pack NTC required (charge refused if missing or outside 0-45 C [EST]); charger input protected against reverse/over-voltage.
- **Safety note:** LiPo charging carries fire risk. Charge on a non-flammable surface, never unattended, and never a puffed/damaged pack. A standalone hobby balance charger remains a valid alternative through the same balance lead. This section needs qualified review before schematic.
- **Over-discharge:** the same cell monitor flags any cell below ~3.3 V (warn) / 3.0 V (cut). Hub UVLO opens the motor bus, then all hub loads, so the Pi gets a shutdown warning first.

## 3. Current and fuse envelope [EST, battery-dependent]
- Per arm at the current limit: 2 x 7.4 A motors + servo (~1.4 to 2.0 A from the battery) = 16 to 17 A typical, 19 A worst corner. Arm fuse 20 A candidate, final after battery and wiring.
- Whole robot: all limits at once 67 to 81 A (section 0); realistic gait current unknown. [PROPOSED] Pi computes a whole-robot current budget from the INA238 and lowers per-arm limits if total exceeds the main-fuse/connector rating. Hardware per-arm limits remain the backstop.
- Battery connector: XT60 (30 A continuous) is insufficient if the budget allows > 30 A sustained; XT90 (40 A) or larger [OPEN after battery].
- Arm power connector: XT90 per arm [APPROVED]; the board part is listed at 30 A.

## 4. Layout guidance
Hub: power entry, main fuse/disconnect and bulk on one side of the top layer; four arm connector groups on the four edges; female Pi header on the underside, mounting holes on the Pi 5's 58 x 49 mm pattern. Split current into fused arm branches immediately after the disconnect. Hub is 4-layer, 2 oz outer; high-current paths may need wider pours or busbar/wiring than a 100 x 100 mm board can carry (PARTS-002 Check A).
Arm: power and signal in at the hub end, drivers next to the power input with local bulk/TVS, connectors for motors/encoders/servo at the leg end, drivers on large copper with thermal vias into inner planes, logic and encoder routing over unbroken ground away from switch nodes.

## 5. Aggregate current and pack [PROPOSED, V05-06]
The 67 to 81 A all-limits envelope is a peak, not a continuous rating. Hardware aggregate limit: TPS48111-class disconnect with shunt sensing set to trip on sustained total current above the main fuse/connector continuous rating (~40 A [EST]) with a timer allowing short peaks; Pi/INA238 software governor lowers per-arm limits first. Main fuse 40 A MIDI-class slow-blow [EST]; peak duration and time-current coordination to be checked against the chosen pack and wire. Battery pack recommendation from PARTS-002: ~5.2 Ah 3S 50C with XT90 [DIST, Andrew to choose]. Estimated runtime only ~8 min at a 30 A average [CALC, unmeasured gait current]: a larger pack may be wanted.

## 6. Order of work
Arm board, then hub board, then charge module. The live plan is `coordination/TASKS.md`.

## 7. Open items for Andrew
1. Exact battery pack, and whether it is standard LiPo (12.6 V) or LiHV (13.05 V).
2. Robot mass and the largest drop or fast lowering of a leg, for the braking-energy check.
3. Encoder cable check with the cable unplugged: pin 1 end, and whether the outputs are push-pull or open drain.
4. A qualified human electrical review before any power board is released.
