# HW-001 handoff: arm board schematic draft 0.1

- Owner/session: `claude-arch-20261214` (Claude Code desktop, on Andrew's device).
- Client, actual model/version, routing and reason: Claude Code. This session started on claude-sonnet-5-5 and finished on claude-opus-5-5. Routing: capable model with the KiCad MCP (file-based; live KiCad IPC not connected, not needed for schematic files). Schematic capture is in scope for this session; layout is not started.
- Context read (2026-12-15, HEAD `80a3dfc`): AGENTS.md, HW-001.json and the previous handoff, `docs/architecture/ARCH-001_resume-here.md`, ARCH-001 v0.6, DRV-001 handoff, PWR-REVIEW-001, TASKS.md, AGENT_SELECTION.md. `kicad_status` confirmed the MCP root is `PCB Design/arm-board`.
- Objective (Andrew, 2026-12-15): draft the arm board schematic in `PCB Design/arm-board`. Constraints: 6.8–7 V servo rail, XT90 power in, design to 65 A, PH/EN MODE strap, explicit DRVOFF control, encoder JST-XH left unfrozen with a note that pin order is unverified. No energizing, flashing or buying. Stay inside `PCB Design/arm-board`. Only Codex commits.
- State: **blocked** (schematic draft 0.1 done; waiting on review, F6 encoder pinout, hub pinout agreement, footprints and the brake energy review). Claim kept.
- Claimed/changed paths: `PCB Design/arm-board/` (all files new, untracked), `coordination/tasks/HW-001.json`, this handoff.

## What was implemented

New KiCad 10 project, `PCB Design/arm-board/`:

| File | Content |
|---|---|
| `arm-board.kicad_pro`, `arm-board.kicad_sch` | Root sheet (A2): RP2040 with flash, 12 MHz crystal, BOOTSEL, RESET, SWD header, status LED; six sheet symbols |
| `motor_channel.kicad_sch` | Used twice (Motor channel 1/2). DRV8245H-Q1, EN AND gate, straps, IPROPI filter/clamp, motor terminal, encoder connector with ESD and filters |
| `power.kicad_sch` | XT90 in, TVS, bulk, VLOGIC path (Schottky, LMR36510 5 V, TLV75533 3.3 V), VMOTOR sense, brake/regen clamp |
| `servo.kicad_sch` | LM61460 servo buck (6.92 V), servo PWM buffer gated by ARM_EN, servo header, VSERVO sense |
| `comms.kicad_sch` | 10-pin JST-GH hub link, THVD1451, ESD, ENABLE_IN to ARM_EN |
| `quadbot.kicad_sym`, `sym-lib-table` | Project symbols `DRV8245H-Q1_RXZ` and `LM61460-Q1_RJR`, drawn from the TI pin tables |
| `arm-board.kicad_pcb` | Blank 4-layer board. No layout yet |

Key design choices (each sheet also has a note block with these points):

- **MODE strap:** DRV8245 MODE tied to GND, which is level 1 = PH/EN mode (TI SLVSFJ1E Rev E, Table 7-3). It is latched at power-up or wake.
- **DRVOFF:** one RP2040 GPIO per driver (GPIO8/9) with a 10k pull-up. Default is outputs off.
  - The pull-up means outputs are Hi-Z (coast) during MCU reset, not braked.
  - Active brake is nSLEEP=1, DRVOFF=0, EN=0 (Table 7-4, as DRV-001 corrected).
- **Driver EN:** the AND (74LVC1G08) of MCU PWM and hub ARM_EN, with a 100k pull-down. nSLEEP also has a 100k pull-down.
- **ARM_EN also gates the servo PWM buffer** (74AHCT1G125 /OE through Q2). The MCU alone cannot enable actuators.
- **Driver settings:**
  - ITRIP 47k (level 4) with RIPROPI 2.49k gave about 5.9 A typical. Superseded: now 2.0k, about 7.4 A (see the update below).
  - SR 0R (level 1, 26 V/µs).
  - DIAG 100k (level 5: OLP off, latch).
  - All three are placeholders until verified motor stall and continuous data exists.
- **Encoder:** J (JST-XH 4) is UNFROZEN. Its value field and the sheet note say "pin order unverified (F6)".
  - Four 0R MAP-TBD links are DNP, so nothing reaches the encoder pins until the pinout is confirmed.
  - ESD (TPD4E05), 10k pull-ups, 100R + 1 nF filters.
  - ENC_VCC comes through 10R + 1 µF.
- **Servo rail:**
  - LM61460: FB 100k/16.9k gives 6.92 V nominal (VREF 1 V), inside the Andrew-approved 6.8–7.0 V.
  - Switching frequency 400 kHz (RT 33.2k).
  - EN UVLO divider 100k/17.4k: about 8.5 V rising, 6.1 V falling.
  - L 6.8 µH, Isat ≥ 11.5 A (LM61460 IL-HS max). Part TBD.
- **Power in:** XT90 direct to VMOTOR, design target 65 A. TVS, 2× bulk polymer capacitors (values TBD), 10 µF ceramics.
- **Brake/regen clamp (populated by default):**
  - TLV7031 compares VMOTOR × 21.5/121.5 against an LM4040-2.5 reference. Trip is about 14.1 V, with 1M hysteresis.
  - The comparator runs from a 5.1 V zener + 2.2k supply off VMOTOR, with a PWR_FLAG.
  - Q1 NMOS (≥30 V, part TBD) and R42 (2.2 Ω pulse-rated placeholder) form the dump load.
- **Logic power:** VLOGIC_IN from the hub through SS24 (backfeed block), then LMR36510 5 V, then TLV75533 3.3 V. PG is left unused.
- **Hub link:** 10-pin JST-GH, pinout PROPOSED only:

  | Pin | Signal |
  |---|---|
  | 1–2 | VLOGIC_IN |
  | 3 | GND |
  | 4 / 5 | LINK_Y / LINK_Z |
  | 6 | GND |
  | 7 / 8 | LINK_A / LINK_B |
  | 9 | ENABLE_IN |
  | 10 | SPARE_IN |

  - THVD1451 full duplex at 3.3 V, 120R on the receive pair.
  - ENABLE_IN goes through 1k to ARM_EN, which has a 100k pull-down. ENABLE_IN is assumed to be 3.3 V logic.
- **RP2040 GPIO map:**

  | GPIO | Signal |
  |---|---|
  | 0 / 1 | UART TX / RX |
  | 2 / 3 | M1 PWM / PH |
  | 4 / 5 | M2 PWM / PH |
  | 6 / 7 | M1 / M2 nSLEEP |
  | 8 / 9 | M1 / M2 DRVOFF |
  | 10 / 11 | M1 / M2 nFAULT |
  | 12–15 | Encoders |
  | 16 | SERVO_PWM |
  | 17 | ARM_EN sense |
  | 18 | SERVO_PG |
  | 22 | SPARE |
  | 25 | LED |
  | ADC0 / ADC1 | M1 / M2 IPROPI |
  | ADC2 | VSERVO_SENSE |
  | ADC3 | VMOT_SENSE |

  GPIO 19–21, 23, 24 and USB are unused and no-connected.
- **References** were annotated across the whole hierarchy: U1–U17, R1–R70, C1–C54, D1–D8, J1–J8, L1–L3, Q1–Q2. Motor channel 2's driver and AND gate were fixed by hand to U16/U17.

## Evidence

- TI DRV8245-Q1 datasheet SLVSFJ1E (Rev E, June 2026), used for:
  - Table 5-2 pinout
  - Table 7-3 MODE levels
  - Table 7-4 PH/EN truth table
  - ITRIP, SR and DIAG level tables
  - Recommended external components
- TI LM61460-Q1 SNVSB70F: pinout, VREF, RT formula, EN thresholds, IL-HS, CBOOT and VCC/BIAS.
- TI LMR36510 SNVSBD7B: 5 V reference design values.
- Text was extracted with pdftotext into the session scratchpad. That is not a repo artifact, and the original PDFs were not modified.

## Validation

- `run_erc` on `arm-board.kicad_sch` (kicad-cli, KiCad 10), 2026-12-15:
  - First run: 10 errors.
    - 8 dangling hierarchical labels in `motor_channel`: fixed with wire stubs + same-name local labels.
    - LMR36510 PG not connected: no-connected.
    - TLV7031 V+ not driven: PWR_FLAG added on CLAMP_VDD.
  - **Final run: 0 errors, 114 warnings.** The report file was deleted, not kept in the tree.
- Warnings, not hidden:
  - 98 are "configuration does not include library X". The headless kicad-cli has no global sym/fp lib tables. This is an environment issue, not a design issue. Re-check in the KiCad GUI.
  - 16 are `endpoint_off_grid` on the root sheet at x=330 mm (RP2040 decoupling wire stubs). Cosmetic. Fix during the tidy pass.
  - Ignored check classes, per the project defaults: single-use global labels, four-way junctions, SPICE, footprint filters.
- `schematic_netlist` check: cross-sheet nets are connected as intended:
  - ARM_EN reaches both AND gates, the servo /OE gate, the 100k pull-down and GPIO17.
  - M1/M2 PH, PWM, nSLEEP, DRVOFF and nFAULT reach their GPIOs and drivers.
  - VMOT_SENSE reaches ADC3 and VSERVO_SENSE reaches ADC2.
  - UART reaches the THVD1451. SERVO_PG reaches GPIO18.
  - MODE pin 16 is on GND for both drivers.
- DRC: not applicable (no layout). No simulation run.
- **Not independently reviewed.** Electrical review by another agent or Andrew is required before any freeze.

## Open risks and unknowns

1. **Encoder pin order (F6):** resolved by Andrew 2026-12-15 (see update above). Verify pin 1 on the real cable before first power.
2. **Hub link:** the 10-pin GH pinout and the ENABLE logic level must be agreed with the hub board.
3. **Brake clamp:**
   - R42 energy and thermal sizing, Q1 part, and the trip point against the battery full-charge voltage are all open.
   - The ~14.1 V trip needs checking against the 3S pack (PARTS-003) full-charge voltage and TVS standoff.
4. **DRVOFF reset behaviour:** a pull-up gives coast during MCU reset. Decide whether that is acceptable or whether a hardware brake default is wanted.
5. **Servo phantom power:** the servo may be back-powered through its signal pin if ARM_EN is high while the servo buck is off (UVLO). Consider gating the buffer on SERVO_PG too.
6. **TVS D6:** the symbol is bidirectional; the value now reads "SMCJ15CA (uni vs bi TBD)". Choose one.
7. **Footprints and parts missing or TBD:**
   - Footprints: DRV8245 RXZ (VQFN-HR16) and LM61460 RJR. XT90 footprint gender.
   - Parts: motor terminal (≥10 A), servo connector rating, inductors, bulk capacitors, Q1.
8. **Driver settings:** ITRIP, SR and DIAG are placeholders. Motor SKU and stall current are still unverified, so none were invented.
9. **Termination:** THVD1451 multi-drop termination policy is TBD.
10. **Uncommitted local files:** `arm-board.kicad_prl` holds local view state. The coordinator should decide whether to ignore it rather than commit it.

## Update, Andrew 2026-12-15: four decisions applied, footprints added

Andrew said "go ahead" with these recommendations:
1. **Motor-rail TVS D6 is unidirectional SMCJ15A.** D_TVS replaced with a D_Zener-style symbol, K to VMOTOR and A to GND, footprint Diode_SMD:D_SMC (pad 1 = cathode). D5 on VLOGIC_IN is still the bidirectional SMAJ15CA; it was not part of this decision.
2. **Coast during MCU reset is accepted.** The DRVOFF 10k pull-up is unchanged. Revisit if an arm back-drives under gravity.
3. **Servo PWM enable now needs ARM_EN AND VSERVO present.**
   - Q2 (gate = ARM_EN) and the new Q3 are in series pulling /OE low. Q3's gate = VSERVO/2 through R71/R72 (100k/100k), about 3.46 V at 6.92 V.
   - With VSERVO absent, the buffer stays tri-stated, so no phantom powering through the signal pin.
   - Not a precise UVLO: Q3 turns on somewhere around 2-5 V on VSERVO (2N7002 Vth spread).
4. **Hub link pinout v0.1 accepted; ENABLE_IN is 3.3 V logic.** The hub board matches it. J8 value and sheet note updated.

**Footprints (from the JLCEDA/EasyEDA official library via import_lcsc_part, in project library `LCSC`):**
- DRV8245 -> `LCSC:VQFN-16_L5.5-W3.5-P0.50-TL`. Taken from LCSC C6602055 (DRV8245SQRXZRQ1, the SPI variant in the same RXZ package; the H variant is not on LCSC). 16 pads, numbered 1-16. Pins 1-12 match TI Table 5-2 for the H variant. No 3D model.
- LM61460 -> `LCSC:VQFN-14-HR_L4.0-W3.5-TL_LM61460AASQRJRRQ1` (LCSC C1855832). 14 pads; the pin numbers and names match our symbol exactly. A STEP model was included.
- **Not yet checked against TI's RXZ/RJR land-pattern drawings** (HotRod pad geometry). This must be done before layout is frozen; it is a review item.
- The import also added the LCSC symbols (LCSC.kicad_sym) and registered LCSC in sym-lib-table and fp-lib-table. The schematic still uses our quadbot symbols.

**Validation:** run_erc gives 0 errors, 116 warnings. The two new warnings are the library-table class, for Q3. circuit_around confirms SERVO_OE_N -> Q2 -> SERVO_OE_MID -> Q3 -> GND, and D6 K=VMOTOR, A=GND.

## Update, Andrew 2026-12-15: motor and encoder pinout (F6 resolved in the schematic)

- **Motor (user-stated SKU, confirmed on the goBILDA page):** 5000-0002-4008, "5000 Series 12VDC Motor with 8mm REX Pinion Shaft". Source: https://www.gobilda.com/5000-series-12vdc-motor-with-8mm-rex-pinion-shaft/, read 2026-12-15.
  - Brushed DC, 12 V nominal.
  - No-load 6000 RPM (5800 tested), no-load current 0.25 A.
  - **Stall 9.2 A at 12 V**, stall torque 1.47 kg.cm.
  - Encoder: 3.3-5 V, quadrature Hall, 28 counts per motor revolution, 4-pos JST XH (FH-MC). Output type not stated.
  - Andrew gears it externally at **1:84**. That gives about 71 RPM no-load at the output and 2352 counts per output revolution. Stall torque before gear losses is about 123 kg.cm. These three figures are derived, not measured.
- **Encoder pinout (user-stated, Andrew 2026-12-15):** pin 1 VCC (red), pin 2 GND (black), pin 3 Channel A (blue), pin 4 Channel B (white); colours per Andrew 2026-12-15. The goBILDA page has no pinout in text.
- **Schematic changes (motor_channel.kicad_sch, both channels):**
  - Map links swapped so connector pin 1 goes to ENC_VCC (R19/R37) and pin 2 goes to GND (R18/R36). Pins 3 and 4 go to A and B as before.
  - The "MAP-TBD/DNP" values were replaced. Note: they were DNP in the value text only; the KiCad DNP flag was never set.
  - The connector value now states the pinout.
  - The encoder supply link changed from 10R to 0R (R17/R35), so a 3.3 V encoder supply does not fall below goBILDA's 3.3 V minimum.
  - Sheet note updated.
  - ERC after the change: 0 errors, 114 warnings (same classes as before). The netlist confirms J2/J4 pin 1 to ENC_VCC (+3V3) and pin 2 to GND.
- **Before first power:** check connector pin 1 against the JST XH housing pin-1 mark on the real cable (red wire on pin 1). The 0R map links are kept so a swap is a rework, not a respin.
- **Decided, Andrew 2026-12-15: ITRIP raised to about 7.4 A.** RIPROPI changed from 2.49k to 2.0k (R11 in channel 1, R29 in channel 2; one symbol on the shared sheet).
  - ITRIP = 2.31 V / 2.0k x 6400 = 7.4 A typical. The 2.08-2.54 V threshold spread gives 6.7-8.1 A.
  - Eight motors at the worst-case 8.1 A total 65 A, matching the design target. Still below the 9.2 A stall at 12 V.
  - IPROPI is 2.31 V at the trip point; ADC full scale is about 10.5 A.
  - ERC after the change: 0 errors, 114 warnings (unchanged classes). The sheet note is updated.

## Decision, Andrew 2026-12-15: stay on 3S (2S Zeee pack below is withdrawn)

- Draft 0.1 already targets 3S LiPo (11.1 V nominal, 12.6 V full charge; PARTS-003 candidate is the PowerHobby 3S 5200 mAh 50C XT90). No schematic change is needed.
- Checked against 12.6 V full charge:
  - Brake clamp trip of about 14.1 V gives about 1.5 V of margin.
  - TVS SMCJ15 standoff is 15 V, above both.
  - Servo buck UVLO is about 8.5 V on and 6.1 V off, below a 3S pack's ~9 V floor.
  - The 6.92 V servo rail keeps more than 2 V of headroom.
- Still to do: confirm the exact pack is standard LiPo, not LiHV (13.05 V full), before the clamp trip is frozen.

## Inputs from Andrew, 2026-12-15 (after draft 0.1)

- **Battery (user-stated):** Zeee 2S 5200 mAh 7.4 V 50C hard-case LiPo. Full charge is 8.4 V.
  - Amazon listing B06ZYRCPS3 says "T connector". XT90 on the arm boards is unchanged.
  - **This conflicts with the 3S options in PARTS-003 and with the 12 V draft.** Andrew must confirm before the redesign.
- **Servo (user-stated):** DS3235 non-PRO. The manufacturer site (dsservo.com, checked 2026-12-15) has no DS3235 page or datasheet, so its electrical limits are still unverified. The 7.4 V max comes only from PWR-REVIEW-001 F5.
- **Encoder cable (user-stated):** goBILDA 5000-0002-4008.
  - Andrew's image: 4-pos JST XH extension, MH-FC to FH-MC, 300 mm, 24 AWG. Wires are black, red, white and blue.
  - That SKU was not found by goBILDA site search. The pin-to-signal mapping is **not stated** on any goBILDA page read, so **F6 is still open**.
- **goBILDA 5203-2402-0019 (19.2:1) page, 2026-12-15:**
  - Motor: RS-555, 12 V nominal, stall 9.2 A at 12 V, no-load 0.25 A.
  - Encoder: 3.3–5 V supply, quadrature, Hall effect, encoder connector 4-pos JST XH (FH-MC). Output type not stated.
  - Andrew's actual motor SKU and ratio are still unconfirmed.
- **Layout:** Andrew lets the arm board choose connector and mounting-hole positions. He will match his CAD to them.
- **Effects if 2S is confirmed (draft 0.1 needs these changes):**
  - Servo buck UVLO (about 8.5 V on) would never enable. The 6.92 V target has too little headroom from a 6.6–8.4 V pack.
  - The brake clamp trip (about 14.1 V) is far too high.
  - TVS standoff (15 V) should drop.
  - Motors would run at about 60–70% of their 12 V speed and torque.

## Commit status

- Uncommitted, untracked: `PCB Design/arm-board/` plus these HW-001 records.
- Not staged. Not pushed. Only Codex (coordinator) commits.

## Next owner and next action

- Coordinator: integrate under the freeze/acknowledge/seal procedure.
- Reviewer (another agent or Andrew): electrical review of draft 0.1 against PWR-REVIEW-001.
- Then HW-001, in order:
  1. Resolve F6, the hub pinout and the brake energy review.
  2. Create the RXZ/RJR footprints.
  3. Select the TBD parts.
  4. Do a schematic tidy pass (off-grid stubs) and re-run ERC in the KiCad GUI.
  5. Only then start layout.
- Resume command: `run_erc` on `PCB Design/arm-board/arm-board.kicad_sch`, then read the sheet notes.
- Pre-commit readiness: handoff current; writes stopped at handoff time. Acknowledge only through the integration tool when Codex freezes.
