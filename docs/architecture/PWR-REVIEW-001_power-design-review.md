---
name: PWR-REVIEW-001 power design review
description: Claude's review of arch v0.6 power/E-stop/charging after Andrew's 2026-12-15 answers
---
# PWR-REVIEW-001: power design review of ARCH-001 v0.6

Date 2026-12-15. Reviewer: Claude (Sonnet 5.5). Author of v0.6 was also Claude, so this is NOT an independent review. A qualified human electrical review is still needed before any power schematic is frozen. Paper review only. No tests, no power, no purchases.

## Andrew's answers (2026-12-15) and effect
| Answer | Effect on design |
| --- | --- |
| Main switch = FRC-style breaker/switch | Changes sec 2.0 (see F1, F2) |
| Charge through board, pack stays in robot | Keeps sec 2.7; adds F3, F4 |
| Encoder: 4-pos JST XH, quadrature, pin order unverified (black in middle) | Arm board cannot freeze encoder connector (F6) |
| Servo DS3235 270 non-PRO | Closes servo label question |
| Board: cross corners inside 9x9 in; arm ends may be T-shaped | Layout input (F7) |
| Battery: "is nice" (no spec) | Still open (F8) |

## Findings
**F1 (high). v0.6 assumed the switch is a no-load isolator; a breaker is used under load.** Sec 2.0 says normal shutdown is soft-power first, then switch. People flip FRC breakers with motors running. Design must survive power cut at any moment: hub keeps working on bulk hold-up long enough to brake/disable arms, signal Pi power-fail, and stay safe. Pi should run read-only or overlay root file system so a hard cut cannot corrupt the SD/SSD. Brake-clamp footprint (2.3) should be populated by default, not optional, because a breaker opening under regen load isolates arm buses.

**F2 (high). Breaker is not a short-circuit fuse.** A 5 Ah 50C pack can source roughly 250 A. Verify the chosen breaker's DC voltage and interrupt rating at 12.6 V; keep a fast pack-side fuse close to the pack as well. Also check the breaker's trip curve against the 57-65 A all-limits peak and the planned ~40 A continuous limit. Do not size the breaker from marketing amp labels alone. Breaker has no auxiliary contact, so the charge interlock "main switch OFF" must be sensed electrically (no VBAT downstream of breaker) rather than via an aux contact.

**F3 (high). Charge tap is always live with pack plugged in.** With a breaker, the pack stays connected through the charge tap and balance lead even when the robot is off. Needs: own fuse at the tap point, near the pack; quiescent drain budget stated in microamps; storage rule (unplug pack for storage or long idle); no unattended charging. Consider a pack-side removable link or loop-key so the tap can be physically broken.

**F4 (medium). Charging while robot on.** Recommend charging inhibited whenever downstream VBAT is present (hardware AND already proposed). Keep it. Andrew gets "charge without removing pack" with the breaker off.

**F5 (medium). Servo rail regulation.** DS3235 non-PRO max is 7.4 V. A 7.4 V buck set point plus tolerance can exceed the servo's rating. Target 6.8-7.0 V (servo still full-speed class) and check dropout at ~9 V pack sag. Buck >= 3.5 A stays.

**F6 (high, blocks arm connector). Encoder pinout unverified.** Wire color is not pin order. Wrong order could put 3.3 V on a signal or ground pin and damage encoders. Before freezing: get goBILDA's connector drawing, or photo of connector (latch side up, colors pin 1 to 4). Mitigation if still unknown at layout: 0 ohm / solder-jumper selectable mapping plus series resistors, first power-up current-limited and only with Andrew's authorization.

**F7 (low). Board outline.** Cross corners within 9x9 in (228.6 mm). Interpretation to confirm: arm tip-to-tip along axes <= ~9 in. T-ends help side-by-side motor and servo drivers. Cost note: fabs often price-jump above 100 x 100 mm; keeping each arm board under 100 x 100 mm keeps cost low (confirm at purchase time). Hub + Pi stack outline is separate from the arm outlines.

**F8 (open). Battery pack.** No spec given. Design placeholder: 3S, XT90, about 5.2 Ah, 50C. Final pack decides main fuse, breaker size, wire gauge, runtime (~8 min at 30 A estimated).

## Items that look right (unchanged)
- Hardware E-stop loop with delayed latched disconnect and manual re-arm; Pi cannot arm alone.
- 100 ms arm-side freshness timeout disables outputs; Pi/cloud never the only stop path.
- Separate VLOGIC and VMOTOR; >=36 V converters only; independent 3S over-voltage protection on charger; charging default inhibited.

## Still needs a human qualified reviewer
Charging (fire risk), breaker/fuse coordination, regeneration energy, thermal estimate of two DRV8245 plus buck per arm.

## Next actions
1. Andrew: encoder pin photo/doc; battery pack choice; confirm 9x9 interpretation.
2. Codex/coordinator: integrate this file via the task protocol (this file sits in project files, not in the repo).
3. Claude: update arch to v0.7 for F1-F5 once integration claim is available.
4. ChatGPT: verify breaker candidates (DC rating, interrupt rating, trip curve, price) and pack options before Andrew's shopping list.
