# ARMPWR-001 handoff: arm-board brake, current, servo and stop-chain review

**This is a paper review only. It does not release anything for build.** I edited no files, ran no Git commands, operated no hardware and made no purchases. I am not the HW-001 author, but I am an agent, so this is still not an independent review. The coordinator should store this text as `coordination/tasks/ARMPWR-001-handoff.md`.

## Summary (≤520 chars)
The brake clamp trips higher than the label says. The 1M hysteresis resistor moves the rising trip to about 14.38 V (falling about 13.87 V), not "~14.1 V". That leaves only about 0.4 V below the 15 V TVS standoff, before counting the reference and comparator errors. R42 sinks only about 6.5 A. The bulk capacitors absorb only about 23 mJ. Regen energy is unknown. The 65 A budget leaves out the servos. The hardware stop does not turn off servo power. Human review is required.

## What I checked
- `coordination/tasks/ARMPWR-001.json`, `HW-001-handoff.md`, `docs/COLLABORATION.md` and `docs/architecture/PWR-REVIEW-001_power-design-review.md`.
- `PCB Design/arm-board/power.kicad_sch`: part values (lines 7534–9644) and the sheet note (line 9571).
- `tmp/hw001-review-b56ee305/schematic.xml`: the clamp nets (lines 5302–5333 and 5636–5643).
- **Not read:** the TI PDFs. Page rendering failed because `pdftoppm` is not installed. Any TI value below comes from the HW-001 handoff, not from my own reading, and I give no TI page numbers.

## 1. Brake/regen clamp (U10, R50–R52, U7, Q1, R42)

**Circuit, confirmed from the netlist:**
- CLAMP_SNS (U10 + input) = VMOTOR × R51/(R50+R51), with R50 = 100k 1% and R51 = 21.5k 1%.
- R52 (1M) runs from the U10 output (CLAMP_DRV) back to CLAMP_SNS.
- The reference is the U7 LM4040 at 2.5 V. U10 is powered from CLAMP_VDD (D8 5.1 V zener fed through R48 2.2k).

**Thresholds (my arithmetic):**

| Case | VMOTOR |
|---|---|
| Divider only, no R52 | 2.5 / 0.17695 = **14.13 V** (this is where "~14.1 V" comes from) |
| Rising trip, output low (R52 acts as a load to ground) | **≈14.38 V** |
| Falling release, output high at about 5.1 V | **≈13.87 V** (about 0.51 V hysteresis) |
| Error from 1% resistors only | about ±1.7% → rising trip ≈14.13–14.63 V |

**Not included in those numbers:**
- The LM4040 grade. The value field `LM4040DBZ-2.5` does not say which grade.
- The TLV7031 offset.
- The D8 zener tolerance, which sets the output-high level and therefore the hysteresis.
- The tolerance of R52, which is not stated.

**Margins:**

| Pack voltage | Margin to the 13.87 V release (clamp lets go) | Margin to the 14.38 V trip |
|---|---|---|
| 12.6 V (standard LiPo, full charge) | 1.27 V | 1.78 V |
| 13.05 V (LiHV, if used) | 0.82 V | 1.33 V |

- The upper trip (about 14.6 V) is only about 0.4 V below the **15 V TVS standoff**, before adding the reference and offset errors.
- The SMCJ15A breakdown and clamp voltages are not in the repo. The bulk capacitors are rated 25 V (C33/C35 470 µF polymer, C34/C37 10 µF X7R), so I cannot confirm the TVS clamps below 25 V.

**Dissipation (instantaneous power while Q1 is on; this is not regen energy):**
- R42 = 2.2 Ω. At 14.38 V that is about 6.5 A and about **94 W**. At 13.87 V it is about 87 W.
- If regen current into the bus is above about 6.5 A at the trip point, the bus keeps rising toward the TVS.
- Q1's on-resistance is unknown. The gate drive is only about 5 V (from CLAMP_VDD), so Q1 must be specified at a gate voltage of 4.5 V or less.

**Energy the bulk capacitance can absorb (about 0.96 mF):**

| Bus rise | Energy |
|---|---|
| 12.6 → 14.38 V | ≈ **23 mJ** |
| 12.6 → 15 V | ≈ 32 mJ |
| 12.6 → 25 V | ≈ 0.22 J |

**Continuous drain on the pack per arm board (always on while the breaker is closed):**
- R48 path: about 3.4 mA at 12.6 V. R48 dissipates about 26 mW, or about 39 mW at 14.4 V.
- Each resistor divider adds about 0.1 mA.
- Total is roughly **3.6 mA per arm board**. This belongs in the quiescent-drain budget from PWR-REVIEW-001 F3.

**Missing inputs (none were invented):**
- Arm and load inertia, peak motor speed, and gravity back-drive height or mass. Together these give the actual regen energy and current.
- Pack charge-acceptance rating and internal resistance, which set how much regen the pack absorbs when the breaker is closed.
- The clamp case with the breaker open (PWR-REVIEW F1), where the pack cannot absorb anything.
- R42's pulse-energy curve, Q1's part number (on-resistance and safe operating area), the LM4040 grade, the TLV7031 offset and response time, and the SMCJ15A clamp voltage at the expected current.
- Hub-side bulk capacitance on the shared VMOTOR bus.

## 2. Motor current: winding versus bus
- **ITRIP (recorded in HW-001):** 2.31 V / 2.0 kΩ × 6400 = 7.39 A typical. The 2.08–2.54 V threshold spread gives **6.66–8.13 A**; I re-checked this arithmetic.
- **Not covered by that range:**
  - The tolerance of the 6400 current-mirror ratio.
  - The tolerance of R11/R29, which is not stated.
  - Overshoot during blanking and off-time.
  - Which bridge states IPROPI actually senses.
  - Whether DIAG level 5 ("latch") makes ITRIP latch the output off instead of regulating it. This changes how re-arm works.
- **ITRIP limits winding current, not bus current.** Average bus current is roughly duty × winding current. So "8 × 8.13 A = 65 A" is the worst-case **motor-only** total, reached at stall with full duty.
- **Per arm board:** 2 × 8.13 A = 16.3 A for the motors. The XT90 sized for 65 A has a large margin.
- **System:** the 65 A target **leaves out the 4 servos (one per arm board) and logic power**.
  - Servo buck input current per arm ≈ 6.92 V × I_servo / (η × V_in).
  - Even in the ideal case (η = 1, 6 A at a 9 V input) that is about 4.6 A per arm, so the system total is ≥ 83 A.
  - Compare that with the planned ~40 A continuous breaker limit (PWR-REVIEW F2).
- The motor's 9.2 A stall at 12 V implies about 1.30 Ω winding resistance (derived). Driver thermal performance at about 8 A continuous has not been reviewed.

## 3. Servo supply and enable
- **Output voltage:** 1 V × (1 + 100k/16.9k) = **6.92 V**. If the feedback resistors are 1%, the range is 6.80–7.04 V **before** the VREF tolerance. That can already go above Andrew's 7.0 V limit.
- **Servo limit:** the 7.4 V maximum for the DS3235 is unverified (PWR-REVIEW F5 only).
- **UVLO:** about 8.5 V on / 6.1 V off (HW-001 values, not re-checked). Between about 7 V and 6.1 V the buck is in dropout and the servo sees the sagging input voltage.
- **Q3 is not a UVLO.** Its VSERVO gating switches somewhere between about 2 and 5 V.
- **Open:** the DS3235's stall current and voltage rating (no manufacturer datasheet found), and how it behaves when the PWM signal is removed (holds position or goes limp).

## 4. Hardware stop, watchdog and re-arm
**Good:**
- If ENABLE_IN floats, the 100k pull-down on ARM_EN keeps everything disabled.
- When ARM_EN is low, both driver EN AND-gates output 0 and the servo buffer is tri-stated (off).
- nSLEEP has a pull-down. GPIO17 senses ARM_EN.

**Gaps:**
- (a) ARM_EN does **not** turn off servo *power*. The LM61460 EN pin is driven only by the VMOTOR divider.
- (b) Stop behaviour depends on the MCU. With nSLEEP=1 and DRVOFF=0 the motor brakes; after an MCU reset it coasts (Andrew accepted coast).
- (c) Each driver has a single AND gate. There is no redundant hardware path.
- (d) The arm board has **no independent watchdog or local latch**. The 100 ms freshness timeout is RP2040 firmware. Latching and manual re-arm exist only in the hub architecture.
- (e) When ARM_EN returns high, the drivers re-enable immediately if PWM is still being commanded. Safe re-arm depends on the hub latch plus firmware.

## Smallest prerequisite questions (for Andrew)
1. The exact pack: standard LiPo or LiHV? What are its charge rating and internal resistance?
2. Arm payload mass, moment arm and peak joint speed (needed for regen energy).
3. Should ARM_EN or the E-stop also cut servo power?
4. A DS3235 stall current and voltage source: either a datasheet or a bench measurement Andrew authorizes.
5. The LM4040 grade and the feedback resistor tolerance.

## Verification sequence
Each step depends on the one before it.
1. Correct the clamp threshold record and tighten the tolerance stack: reference grade, comparator offset, R52 effect.
2. Read from TI SLVSFJ1E: the IPROPI ratio tolerance, which states IPROPI senses, and the DIAG level 5 behaviour.
3. Read from TI SNVSB70F: VREF and EN tolerances.
4. Estimate regen energy and current from the answers to question 2.
5. Choose Q1 and R42 and check them against that energy. Check the SMCJ15A clamp voltage against the 25 V capacitor rating.
6. Do the system current budget: motors, servos, logic, breaker and fuse.
7. Decide on the stop-chain changes (servo power, redundancy).
8. Get an **independent qualified human review** of regen, breaker/fuse, thermal and stop chain (required by PWR-REVIEW-001).

## Remaining risks
- I did not read the TI PDFs myself.
- The HW-001 handoff contradicts itself on F6: one section says resolved, an older section says open.
- Nothing here approves the design as safe or allows a freeze.

## Codex request (≤520 chars)
Codex: without editing the schematic, add these to the HW-001 open risks:
- The R52 1M moves the clamp trip to ≈14.38 V rising / 13.87 V falling (the 14.1 V label is wrong).
- 0.4 V margin to the TVS standoff.
- The 65 A budget excludes the servos.
- ARM_EN does not cut servo power.

Then ask Andrew the 5 prerequisite questions, and install poppler so the TI page checks can be done.

## Coordinator verification

- TI DRV8245-Q1 Rev E §6.5.8 gives ±5% IPROPI error in the relevant current range. With an assumed 1% RIPROPI tolerance, 2.54 V and the upper gain bound imply about 8.6 A per channel as a static illustration. It is not a whole-robot supply bound. Model motor and servo loads at the same bus voltage and operating state. [TI §6.5.8](https://www.ti.com/lit/ds/symlink/drv8245-q1.pdf#page=17).
- Normal ITRIP regulation and the DIAG level 5 fault latch are distinct. TI §7.3.3.3 describes timed high-side recirculation for normal PH/EN ITRIP. Table 7-11 sets a latched response for a qualifying fault. [TI §§7.3.3.3 and 7.3.3.4](https://www.ti.com/lit/ds/symlink/drv8245-q1.pdf#page=39).
- With 1% feedback resistors, the LM61460 reference's ±1% initial accuracy in FPWM makes the simple servo setpoint range about 6.73–7.11 V. Recheck the as-built tolerance/operating mode and load/transient limits. [TI §7.5](https://www.ti.com/lit/ds/symlink/lm61460-q1.pdf#page=7).
- SMCJ15A 15 V is working standoff. The cited vendor specifies 16.7–18.5 V breakdown at its test current and 24.4 V clamp at its stated 61.5 A pulse condition. Compare transient stress at actual current, pulse and layout against the capacitor rating. Do not use the standoff number as the protection ceiling. [Littelfuse SMCJ datasheet](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1#page=2).
- Confirmed and preserved the worker report. Numerical results are paper estimates. No actual pack charging, actuator test, component selection, or release is authorized. Route the remaining gates into the successor task HW-002.
