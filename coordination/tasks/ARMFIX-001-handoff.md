# ARMFIX-001 report: draft RXZ0016A / RJR0014A footprints

- **Role:** ARMFIX-001 worker (Claude Code). The session ID was not exposed to me. Model: claude-opus-5-5. Task HEAD per the task JSON: `04216e0`.
- **Routing:** Recommended: a capable reasoning model for drawing-to-footprint work, then an independent human or other-agent review. This session can draft; it cannot validate in KiCad (see Checks).
- **Scope:** I worked only in `tmp/armfix-20261217`. I created three new files under `draft/`.
  - The originals in `input/` and the PNGs in `evidence/` were not modified.
  - No task record or handoff was edited. No claim was released. No other agent was started.
  - Nothing touched the live `PCB Design/arm-board`. No layout, purchasing, power-up or fabrication.
- **Status:** DRAFT candidates only. Implemented, but not KiCad-validated and not independently reviewed. Nothing is committed.

## Files

| File | State |
|---|---|
| `draft/DRV8245-Q1_RXZ0016A_VQFN-HR-16_DRAFT.kicad_mod` | New. Replaces `input/VQFN-16_L5.5-W3.5-P0.50-TL.kicad_mod` (LCSC C6602055) for review |
| `draft/LM61460-Q1_RJR0014A_VQFN-HR-14_DRAFT.kicad_mod` | New. Replaces `input/VQFN-14-HR_L4.0-W3.5-TL_LM61460AASQRJRRQ1.kicad_mod` (LCSC C1855832) for review |
| `draft/REPORT.md` | This report |

## Sources

- **DRV8245-Q1 (SLVSFJ1E Rev E):** `evidence/rxzh-80.png` is the RXZ0016A example board layout, 15X, 4226099/D 05/2024. `evidence/rxzh-81.png` is the example stencil (0.1 mm thick), which states "PAD 4: 94%; PAD 7: 88%".
- **LM61460-Q1 (SNVSB70F Rev F):** `evidence/rjr-56.png` is the RJR0014A example board layout, 25X, 4223976/H 06/2026. `evidence/rjr-57.png` is the stencil (0.1 mm), which states "PADS 1, 5, 9 & 11: 90% printed solder coverage by area".
- All TI dimensions are in parentheses, meaning reference values. Where TI gives no number, values are inferred from collinear extension lines and pixel scale; those are marked *(geom)* below.
- **Coordinates:** KiCad convention, mm, +Y down, origin at the package centre (PKG ℄ / SYMM ℄).

## Pin numbering and pin-1 orientation

| Package | Pin 1 location | Numbering | Labels printed on the TI drawing |
|---|---|---|---|
| RXZ0016A | Top-left, left column, top pad (-1.625, -2.375) | Counter-clockwise: 1-3 down the left side, 4 (full-width bar), 5/6 (left halves), 7 (bottom comb bar), 8/9 (right halves, 8 lower), 10-12 up the right side, 13-16 along the top (16 at x = -0.75) | 1, 7, 8, 12, 16 |
| RJR0014A | Top-left L pad, centre (-1.675, -1.45) | Counter-clockwise: 1, 2-4 down the left, 5 (bottom-left L), 6, 7, 8 along the bottom, 9 (bottom-right L), 10 (centre bar), 11 (top-right L), 12, 13, 14 along the top (14 at x = -1.125) | 1, 5, 6, 9, 10, 11, 14 |

- Unlabelled pad numbers were inferred from sequential counter-clockwise order between the printed labels.
- These numbers agree with both originals and with the HW-001 statement that the LCSC numbering matched our symbols.
- The TI pinout figure and Table 5-2 are not in `evidence/`, so I did not re-check pad number against signal here (open item O8).
- The pin-1 corner is the same in the originals and the drafts.

## Origin check

- **RXZ original:** the origin is **not** at the package centre. Every pad is shifted +0.362 mm in Y. For example, original pin 1 is at y = -2.013; TI puts it at -2.375. The draft is re-centred. Relative pad pitch in the original matched TI apart from the differences listed below.
- **RJR original:** the origin is at the package centre in Y, but pads 9, 10 and 11 are shifted +0.05 mm in X (see below). The draft follows TI.

## Changed geometry: RXZ0016A (DRV8245)

**Signal pads** (1-3, 10-16; p80 "10X (0.65)", "10X (0.25)", "(R0.05) TYP"):
- Size 0.65 × 0.25 on the sides and 0.25 × 0.65 on the top.
- Changed from rect to roundrect with r = 0.05 (rratio 0.2).
- Positions:
  - Pins 1-3: x = -1.625, y = -2.375 / -1.875 / -1.375.
  - Pins 12, 11, 10: same Y values at x = +1.625.
  - Pins 16, 15, 14, 13: x = -0.75, -0.25, 0.25, 0.75; y = -2.625.
- Paste is 1:1 (p81, same 10X callouts). Mask uses the board default (O3).

**Large pads (p80): the green outline is the SOLDER MASK OPENING; the blue dashed outline is METAL UNDER SOLDER MASK (SMD).** The draft copper and mask both equal the dimensioned opening, with an explicit `solder_mask_margin 0`. The copper under mask is not drawn (O1).

| Pad | Opening (draft copper = mask) | Original |
|---|---|---|
| 4 | Centre (0, -0.70). Body 3.9 × 0.4, with outer end tabs 0.35 long × 0.25 high at both ends ("2X (3.9)", "8X (0.4) TYP", "8X (0.25)", "(0.35) TYP") | 3.9 × 0.4 plain rectangle |
| 5 / 6 | Centres (-1.0375, +0.2) and (-1.0375, +1.0). 1.825 wide ("4X (1.825)"; centre "(1.0375)"), spanning x -1.95 to -0.125. Outer-end tab 0.35 × 0.25. Inner end square | 1.8 wide at x = ±1.05 |
| 9 / 8 | Mirror of 5 / 6 at x = +1.0375 | Same as above |
| 7 | Bar centre (0, +1.9) shaped like pad 4. Four fingers 0.25 wide at x = ±0.25 and ±0.75; the total opening runs y +1.70 to +2.95 ("(1.25)", centre "(2.325)", "4X (0.25)") | Fingers stopped at y = +2.75 (0.2 short), offset about -0.012 in X, with no end tabs |

- Tab centring on the pad axis is *(geom)*: it is symmetric in the drawing, and both area checks pass whether or not it is centred.
- The gap between pads 5 and 9 is now 0.25 (was 0.30).

**Paste (p81).** Pads 4 and 7 have no paste on the copper pad. Separate F.Paste-only apertures are used instead:
- **Pad 4:** two halves of "2X (1.85)" with a "(0.2)" centre gap, keeping the end tabs.
- **Pad 7:** a bar split the same way, plus four 0.25 × 0.65 finger apertures centred at y = +2.625 ("(2.625)", "4X (0.65)"), leaving a "(0.2)" gap to the bar.
- **Pads 5, 6, 8 and 9:** paste 1:1 with the opening (O2).

**Vias** (p80 "(Ø0.2) TYP VIA"; note 5 says they are optional) are **not** placed. TI positions, for layout reference:
- (-1, -0.7), (0, -0.7), (+1, -0.7)
- (±1, +0.2)
- (±1, +1.0)
- (±1, +2.325): these sit on pad 7 copper *under the mask*, outside the drafted copper (see O1).

## Changed geometry: RJR0014A (LM61460)

All pads are drawn as exposed metal only, i.e. NSMD (p56 "0.07 MAX ALL AROUND"). Draft copper = TI metal. Mask uses the board default (O3).

| Pad | Draft | Original |
|---|---|---|
| 1 / 5 | L shape. Vertical bar x -1.85 to -1.50 ("2X (0.35)"), height 1.0 (y ±0.95 to ±1.95; "4X (1)"; row centre "(2.9)"/2 = 1.45). Outer foot x -2.2 to -1.5 ("2X (0.7)"), 0.4 high ("4X (0.4)") on the side toward the package centre. Inner fillet R0.12 ("4X (R0.12)") as 4 chords | 0.7 × 1.0 rectangle, filling the TI notch (extra copper of about 0.35 × 0.6) |
| 11 / 9 | L shape. Bar x 1.40 to 1.80 ("2X (0.4)"); foot x 1.40 to 2.20 ("2X (0.8)"), 0.4 high; R0.12 fillet | 0.8 × 1.0 rectangle at x = 1.85, i.e. **+0.05 mm X offset** and no notch |
| 10 | 2.4 × 0.4 at (1.0, 0) ("(2.4)", "(0.4)", "(1)"); r 0.05 | At x = 1.05, i.e. **+0.05 mm X offset** |
| 2, 3, 4 | 0.7 × 0.3 at x = -1.85, y = -0.525 / 0 / +0.525 ("7X (0.7)", "(0.3)", "(0.525)", "(1.85)"); r 0.05 | Same position; rect instead of roundrect |
| 6, 7 / 14, 13 | 0.25 × 0.7 at x = -1.125 / -0.625, y = ±1.6 ("(3.2)", "(0.5)", "(0.625)"); r 0.05 | Same; rect |
| 8 / 12 | 0.4 × 1.0 at x = 0.45, y = ±1.45 ("2X (0.4)", "2X (1)", "(0.45)"); r 0.05 | Same; rect |

- The ±2.2 outer edge of pads 9 and 11 is *(geom)*: it is collinear with the pad 10 end (1 + 2.4/2), and the pixel symmetry about ℄ matches pads 1/5 at -2.2.

**Paste (p57):**
- **Pads 1, 5, 9 and 11:** separate apertures. The outer edges are unchanged. The concave-side edges are pulled in by 0.05: bar "2X (0.3)" for pads 1/5, "2X (0.35)" for pads 9/11, and foot "4X (0.35)". The fillet is "4X (R0.17)", concentric with R0.12.
- **Pad 10:** two apertures of 1.1 × 0.4 centred at x = 0.35 and 1.65 ("2X (1.1)", "(0.35)", "(1.65)"), leaving a 0.2 gap.
- **Other pads:** paste 1:1.

## Actual checks performed

These are hand calculations and visual readings of the PNGs only. No KiCad, kicad-cli or shell tool was run.

1. **Pixel scale checks against printed callouts:**
   - RXZ is about 70.7 px/mm.
   - The pad 1 / 2 / 3 rows, the 0.7 / -0.2 / -1.0 / -1.9 rows and the ℄ agree within about 0.04 mm.
   - RJR is about 116 px/mm. Edges at ±2.2 are symmetric within 0.01 mm.
2. **Paste-coverage cross-check:** these confirm the interpretation of the openings and apertures.

   | Pad | Calculated coverage | TI stated |
   |---|---|---|
   | RXZ pad 4 | 1.375 / 1.455 = **94.5%** | 94% |
   | RXZ pad 7 | 2.025 / 2.305 = **87.9%** | 88% |
   | RJR pads 1/5 | 0.446 / 0.493 = **90.5%** | 90% |
   | RJR pads 9/11 | 0.514 / 0.563 = **91.2%** | 90%, small residual; see O6 |
   | RJR pad 10 | 91.7% | Not stated |

   - An alternative reading of pad 7 (1.825 halves with a 0.25 gap) gives 87.0%, so it was rejected.
3. **Copper-to-copper gaps:** the minimums are 0.25 mm on both parts: RXZ 5↔9; RJR 1↔14 and 6↔5 region. Every custom-pad anchor (0.2 × 0.2) lies inside its polygon.
4. **Origin and numbering** were compared with the originals, as described above.

## Open items (numeric, not guessed)

- **O1 (RXZ pads 4-9): copper under solder mask is undimensioned.** TI's only constraint is "SOLDER MASK DEFINED: 0.05 MIN ALL AROUND".
  - The drawing shows pad 7 copper as a solid rectangle enclosing the comb, with copper between the fingers and Ø0.2 vias at (±1, +2.325).
  - Each of pads 4, 5, 6, 8 and 9 is a rectangle enclosing its tabbed opening.
  - Pixel estimate (not a callout): about 0.05-0.065 per side.
  - Needed: a copper extension e ≥ 0.05 mm, chosen with the fab and thermal design and done either in the footprint or by layout pours. Mask openings must stay exactly at the drafted shapes.
  - **Until this is resolved, the RXZ draft is not layout-ready.**
- **O2 (RXZ paste, pads 5/6/8/9):** p81 says "4X (1.83)" while the opening on p80 is "4X (1.825)", a difference of 0.005 mm. The draft uses 1:1 (1.825).
  - I could not tell which end of the pad the 0.005 mm would sit on.
  - Accept 1:1, or confirm with TI or the stencil vendor.
- **O3 (NSMD mask expansion):** RXZ signal pads need 0 < e ≤ 0.05 mm. RJR (all pads) needs ≤ 0.07 mm. The drafts inherit the board setting.
  - Set and check this against the fab's minimum mask web.
  - RXZ webs: 0.25 - 2e between pins at 0.5 pitch.
  - RJR: 0.25 - 2e between 2 and 3.
- **O4 (corners):** the R0.05 outer corners on custom pads and paste (RXZ 4-9, RJR 1/5/9/11) are modelled as sharp. The area difference is about 0.0005 mm² per corner. The R0.12 and R0.17 fillets are 4-chord approximations, with chord sag ≤ 0.003 mm.
  - Option: replace them with true arcs after a KiCad 10 parse test.
- **O5 (body and 3D):** package outline pages were not provided, so the F.Fab bodies (3.5 × 5.5 and 4.0 × 3.5) are carried over from the original names and outlines and are unverified.
  - The RJR STEP reference (z offset 0.12) is copied from the original and its alignment is unchecked. RXZ has no model.
- **O6 (RJR 9/11 paste):** the dimensioned apertures give 91.2% against TI's stated 90%. The draft follows the dimensions.
- **O7 (`solder_mask_margin 0` on RXZ 4-9):** confirm that KiCad 10 keeps it as an explicit local 0 rather than "inherit".
- **O8 (pin functions):** pad number to signal mapping must be checked against DRV8245 Table 5-2 (RXZ, H variant) and the LM61460 pinout table. In particular, confirm that the full-width pad 4 and the comb pad 7 carry the nets the schematic symbol assigns.

## Next validation (for the owner or another reviewer)

1. Open both drafts in KiCad 10's footprint editor. Confirm they parse, then run the footprint checker.
2. Overlay the drafts on the TI PDFs at 1:1, or use the TI/Ultra Librarian CAD file if one is available. Measure each pad against the table above.
3. Decide O1 (RXZ copper extension) and O3 (mask expansion) with the chosen fab. Then add the RXZ copper under mask and re-check the gaps.
4. Re-check O8 against the pin tables and the `quadbot` symbols.
5. Have an independent reviewer sign off. After that, the HW-001 owner, not this task, may copy the footprints into `PCB Design/arm-board` under its claim.

## Coordinator verification and disposition

- Claude Code session `1b21fe6f-8587-4824-8fea-dba3a8d5fd76` produced two disposable draft candidates. The exact files are under `tmp/armfix-20261217/draft`. No real board files changed.
- KiCad 10.0.6 `pcbnew.FootprintLoad` parsed both candidates. The Native pad representation was checked by counting layer membership: RXZ had 16 numbered copper, 16 mask and 22 paste objects. RJR had 14 numbered copper, 14 mask and 15 paste objects. There was one numbered copper object per TI pin. Count checks are not an artwork, clearance or stencil sign-off.
- Compared the original schematic symbol-library pin names exported in `tmp/hw001-review-b56ee305/schematic.xml` to TI DRV8245H Table 5-2 and LM61460 Table 7-1. Both names/number mappings matched. Physical land alignment, mask expansion, power-pad copper and Gerber/stencil checks remain to verify. [TI DRV8245-Q1 Table 5-2](https://www.ti.com/lit/ds/symlink/drv8245-q1.pdf#page=7) and [TI LM61460-Q1 Table 7-1](https://www.ti.com/lit/ds/symlink/lm61460-q1.pdf#page=4).
- Keep the drafts out of the native library until the owner and qualified reviewer disposition the report's remaining items. RXZ omits under-mask copper extensions on pads 4–9. RJR approximates corner fillets, and final board mask rules have not been verified. No native adoption, fabrication, Git commit or push.
