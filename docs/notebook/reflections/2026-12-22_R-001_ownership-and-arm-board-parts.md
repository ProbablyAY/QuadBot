# Reflection R-001: ownership change, arm board parts and power budget

| | |
| --- | --- |
| Covers | 2026-12-17 and 2026-12-22 (US Central) |
| Work by | Claude, except where noted |
| Design state | Arm board schematic draft 0.2, architecture v0.7, commit `75898d9` on branch `claude/project-thread-tcki6p`, not merged to `main` |
| Evidence level | Calculations and datasheet values only. Nothing was built, powered or measured |

Suggested entries: one for 2026-12-17 (footprints and power check) and one for 2026-12-22 (ownership, parts and budgets).

## 2026-12-17: footprint and brake clamp checks

**Objective.** Check two risky chip footprints and the brake circuit before layout.

**Work done**
- The downloaded footprints for the motor driver (DRV8245) and servo regulator (LM61460) were compared with Texas Instruments' drawings. The copper, mask and solder paste areas did not match.
- Replacement drafts were drawn from the TI drawings. They are not in the schematic yet.
- A paper check of the brake clamp found that its label was wrong. The circuit turns on at about 14.4 V and off at about 13.9 V, not at 14.1 V. One feedback resistor had been left out of the first calculation.

**What it taught us.** An imported footprint is a starting point, not evidence. A schematic note can also be wrong while the circuit is right, so thresholds need to be worked out from the parts.

## 2026-12-22: ownership change

- Andrew retired the setup in which several AI agents claimed tasks and froze commits. The old tools are archived in `docs/history/agent-coordination/`.
- Claude became the only builder and the only KiCad user in the project setup.
- Andrew first planned for ChatGPT to review each milestone, then changed that the same day. Claude now does the checks as well, and ChatGPT keeps this notebook.
- The trade-off is that no other AI checks the design now. Claude's own check is not independent, so a qualified human electrical review matters more.

## 2026-12-22: arm board parts and budgets

**Objective.** Finish choosing the arm board parts, and find out whether the power design holds up.

**Work done**
- Every fitted part on the arm board now has a manufacturer part number. Three optional capacitors are deliberately left off.
- Main choices: CSD18563Q5A brake transistor, Bourns SRP1265A 6.8 uH servo inductor, Vishay CW005 2.2 ohm brake resistor, Phoenix MKDS motor terminals and an XT90 power connector.
- The servo regulator changed to a forced-PWM version of the same chip, so energy pushed back by the servo reaches the brake clamp. The listed price also fell from $11.39 to $1.83.
- The servo output capacitors changed from three 47 uF parts, which could not be sourced, to three 22 uF parts plus one 470 uF part. A missing 100 nF input capacitor was added.
- Architecture v0.7 was issued with these changes.

**Results (calculated unless marked)**

| Result | Value |
| --- | --- |
| Motor current limit | 7.4 A typical, 6.3 to 8.6 A at the extremes |
| Servo supply | 6.79 to 7.05 V, below the servo's 7.4 V maximum (datasheet) |
| Brake clamp | On at 14.0 to 14.7 V, off at 13.5 to 14.2 V |
| Whole robot, every limit at once | 67 to 81 A, against a 65 A target |
| Motor driver heat | About 100 C chip temperature at 4 A in 40 C air (estimated, on TI's test board) |
| Known part cost per arm board | About $34, with several parts still unpriced |
| KiCad electrical rules check, draft 0.2 | 0 errors, 16 drawing-grid warnings |

**The main problem found.** The 65 A target counted only the motors. Adding the servos and part tolerances gives 67 to 81 A if everything hits its limit together. The proposed fix is for the hub board to cap the total at 40 A sustained, with short peaks to 65 A. That circuit is not designed yet.

**A second limit.** The motor driver cannot carry 7.4 A continuously. TI lists 4.8 A continuous and 7.7 A for 10 seconds in hot air. The proposed firmware rules are a 4 A long-term average and a stall cutoff after about one second.

**What it taught us.** Limits that each look safe can still add up to an unsafe total. The budget has to cover the whole robot, not one motor at a time.

**Next steps**
1. Claude runs a separate check pass on the parts and budgets.
2. Then the arm board schematic is completed, followed by layout.

**Needed from Andrew:** the exact battery pack and its type (standard LiPo or LiHV), the robot's weight, and the largest drop a leg could take.

## Proposed Tracker rows

Continue the numbering from the last ID in the sheet.

**Change Log**

| Date | Subsystem | Type | Summary |
| --- | --- | --- | --- |
| 2026-12-17 | Electrical/PCB | Test | Motor driver and servo regulator footprints checked against TI drawings; mismatches found, replacements drafted |
| 2026-12-17 | Power | Test | Brake clamp thresholds corrected on paper to about 14.4 V on, 13.9 V off |
| 2026-12-22 | Project | Process | Multi-agent coordination retired; Claude owns engineering and checks, ChatGPT keeps the notebook |
| 2026-12-22 | Electrical/PCB | Design | Arm board schematic draft 0.2 with part numbers on every fitted part |
| 2026-12-22 | Power | Design | Architecture v0.7: 4 A average motor limit, 20 A arm fuse candidate, proposed hub current cap |

**Decisions**

| Date | Decision | Decided by | Status |
| --- | --- | --- | --- |
| 2026-12-22 | Claude owns all engineering and its checks; ChatGPT keeps the notebook. Mark DEC-002 as Superseded. DEC-012 changes in part: Claude now checks parts and prices, and Andrew still buys | Andrew | Accepted |
| 2026-12-22 | Hub caps total current at 40 A sustained, 65 A short peak | Claude | Proposed |
| 2026-12-22 | Firmware limits each motor to a 4 A average and stops a stall after about 1 s | Claude | Proposed |

**Tests**

| Date | Objective | Result | Outcome |
| --- | --- | --- | --- |
| 2026-12-22 | KiCad electrical rules check of draft 0.2 | 0 errors, 16 off-grid drawing warnings; four check types are switched off in the project | Pass |

**Issues & To-Do**

| Item | Change |
| --- | --- |
| ISS-009 | Owner is now Claude; still open |
| ISS-013 | Still open. Footprints were checked and need replacing; the human electrical review has not happened |
| ISS-014 | In progress. Parts and thresholds are chosen; battery type and robot weight are still needed |
| ISS-015 | Done 2026-12-22; all parts selected. The servo connector's current rating is still to be confirmed |
| New, Power, High, Claude | Design the hub's total current cap |
| New, Electrical/PCB, High, Claude | Replace the two imported footprints before layout |
| New, Electrical/PCB, Medium, Claude | Estimate the arm board's heat on its real outline |

**Parts & BOM.** Add the main parts from `data/bom_arm-board_draft-0.2.csv` with status Proposed. Leave a price blank where the file has none.

## Graphics to make

1. **Total battery current against the target.** Use `data/current_budget.csv`. Mark the 65 A target and label the chart "calculated".
2. **Design margins.** Use `data/margins.csv`. Show each item's margin in percent, with the exceeded ones clearly marked.
3. **Voltage ladder for the motor supply.** Full battery 12.6 V, clamp off 13.9 V, clamp on 14.4 V, surge protector standoff 15 V. Use `data/thresholds.csv` for the ranges.
4. **Place as supplied:** the block diagram and the six schematic sheets in `images/`.
