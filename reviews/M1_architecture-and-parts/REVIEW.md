# M1 review: architecture and part selection

| | |
| --- | --- |
| Design revision | commit `75898d9`, branch `claude/project-thread-tcki6p`; arm board schematic draft 0.2; architecture v0.7 |
| Date | 2026-12-22 |
| Built and checked by | Claude. Author checks only; no independent review has happened yet |
| Asked of ChatGPT | One read-only review of this revision: pass, conditional pass or blocked, with ranked findings and margin graphs |

## Scope

The robot has one hub board and four identical arm boards. This milestone covers the arm board in full: every part is chosen and the schematic is attached as evidence. The hub is covered only where it meets the arm board and where power enters. The charge module is a concept and is not up for approval.

Nothing here is measured or simulated. Values are manufacturer data, inputs Andrew accepted, estimates or arithmetic, and each CSV row names which.

## Requirements and limits

The full list with sources is in `data/requirements.csv`. The ones that drive the design:

- 3S LiPo, 12.6 V full. The motor bus is cut at 9.6 V.
- Eight goBILDA motors, 9.2 A stall at 12 V. Hardware current regulation at about 7.4 A.
- Four DS3235 servos on a 6.8 to 7.0 V rail that never exceeds 7.4 V.
- 65 A design target for total battery current.
- The emergency stop works in hardware. Outputs default to off.

## Lowest margins

From `data/margins.csv`. Please recompute these independently.

| Item | Load | Limit | Result |
| --- | --- | --- | --- |
| Every limit at once, robot total | 67 A typical to 81 A worst corner | 65 A target | Exceeded; the hub must cap the total |
| All motors at a 4 A average, servos stalled, 9.6 V | 43 A | 40 A XT90 planning value | Exceeded by 7 % |
| Motor driver, 10 s, worst regulation corner | 8.6 A | 7.7 A at 85 C ambient | Exceeded; needs the 1 s stall timeout |
| Motor driver, 10 s, typical | 7.4 A | 7.7 A | 4 % |
| Motor driver, continuous | 4.0 A firmware average | 4.8 A | 17 %, and only while firmware holds the average |
| Servo rail maximum | 7.05 V | 7.4 V | 5 % |
| Clamp turn-on, highest | 14.73 V | 15 V TVS standoff | 0.27 V |
| Clamp turn-off, lowest | 13.50 V | 13.05 V if the pack is LiHV | 0.45 V |
| Bus clamp against 25 V capacitors | 24.4 V at 61.5 A | 25 V | 2 %, only at the full TVS surge |

## Changes since the last review

There has been no earlier ChatGPT milestone review. Changes since schematic draft 0.1:

- Part numbers on all fitted parts. The undecided parts are now chosen: Q1, L2, L3, R42, bulk capacitors and the motor terminal.
- Servo buck changed to the forced-PWM version of the same chip, which costs $1.83 instead of $11.39.
- Servo buck output changed from 3 x 47 uF, which could not be sourced, to 3 x 22 uF plus C55, 470 uF.
- C56 added: TI asks for a 100 nF capacitor at each of the two input pin pairs, and there was only one.
- The clamp label said 14.1 V. The circuit's real thresholds are 14.4 V on and 13.9 V off.
- Architecture v0.7: breaker used under load, separate pack fuse, 20 A arm fuse candidate and a hub limit on total current. Section 0 lists every change.

## Questions for the reviewer

1. Is 7.4 A regulation acceptable when the driver's safe continuous current depends on a firmware average limit and a stall timeout? The alternative is a larger R11 and R29.
2. Is a hub cap of 40 A sustained and 65 A for short peaks the right answer to the 65 A conflict?
3. Are the clamp thresholds safe for both pack types, and will four clamps on one bus share the load well enough? They can turn on up to 0.7 V apart, and one clamp cannot absorb all four arms (221 W against 94 W).
4. Is the output capacitor choice stable? C55 follows TI's 5 V row in Table 10-4, but this rail is 6.92 V.
5. Does the arm board fail safe with any one cable, supply or MCU signal missing?

## Open decisions

| Decision | Owner | Blocks |
| --- | --- | --- |
| Battery pack, and standard LiPo or LiHV | Andrew | Final clamp threshold, main fuse, breaker |
| Robot mass and largest leg drop | Andrew | Brake resistor freeze |
| Hub cap on total current | Claude, after this review | Hub schematic |

## Known issues and missing evidence

- The DRV8245 and LM61460 footprints in the schematic are vendor imports known to be wrong. Draft replacements exist in the repository and go in before layout.
- No thermal estimate exists for two drivers and a buck on this board shape. The heat table uses TI's own test boards.
- The braking-energy table covers a range of masses and drops because the real values are unknown. The brake resistor takes 250 J in a 5 s event; repeated events are not covered.
- The servo connector's contact rating, the servo's signal threshold and the encoder output type are not confirmed.
- The XT90 and polymer capacitor ratings come from distributor listings, not manufacturer files.
- The motor driver and some other parts are not sold by LCSC. Several BOM lines have no price, and resistor codes marked "stock not checked" follow Yageo's numbering but were not looked up. The known prices total about $34 per arm board, which is not the full cost.
- A qualified human electrical review is still required for braking energy, breaker and fuse coordination, heat, the stop chain and charging. This review does not replace it.

## Checks run

| Check | Result |
| --- | --- |
| KiCad 10.0.6 electrical rules check on draft 0.2 | 0 errors, 16 warnings. Four checks are switched off in the project and listed at the end of the report: single-use global labels, four-way junctions, SPICE models and footprint filters |
| Netlist compared with draft 0.1 | Only C55 and C56 were added; no other net changed |
| Every fitted part has a part number | Yes. C14, C21 and C43 are deliberately not fitted |
| Budget script rerun from the exported netlist | Done |

**Waiver:** the 16 warnings are all "endpoint off grid", a drawing-grid matter. The netlist shows those pins connected. They will be cleaned up in the schematic milestone.

## Files

| File | Content |
| --- | --- |
| `architecture_v0.7.md` | Architecture; section 0 lists what changed and wins over older text |
| `block-diagram_v0.7.svg`, `.png` | Block diagram |
| `schematic/arm-board_draft-0.2.pdf`, `.net` | Schematic and netlist, as evidence for the part choices |
| `schematic/erc_draft-0.2.rpt` | Electrical rules check output |
| `data/requirements.csv` | Requirements, limits, sources and status |
| `data/bom_arm-board_draft-0.2.csv` | Selected arm board parts, prices and sourcing notes |
| `data/hub_and_system_candidates.csv` | Hub, battery and breaker candidates |
| `data/interfaces.csv` | Interface levels and limits |
| `data/thresholds.csv` | Tolerance results for each set point |
| `data/current_budget.csv` | Battery current by case and battery voltage |
| `data/logic_rail_budget.csv` | 3.3 V and 5 V loads |
| `data/heat_budget.csv` | Losses and estimated temperatures |
| `data/braking_power.csv`, `data/braking_energy.csv` | Braking power bound and energy table |
| `data/margins.csv` | Load, limit and margin for each item |
| `data/datasheet-evidence.md` | Datasheet values with page numbers and links |
| `data/m1_budgets.py`, `data/arm_board_parts.py` | The scripts behind the CSVs |
