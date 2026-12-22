# ARMCHECK-001 report: RXZ under-mask copper and RJR geometry check

- **Worker:** Claude Code, model claude-opus-5-5. Session ID not exposed. Task HEAD per JSON: `04216e0`.
- **Scope:** wrote only `draft/` in `tmp/armcheck-20261217`. `input/` untouched. No native project, task record, handoff, Git, Slack, paid, fabrication or hardware action.
- **Status:** two DRAFT footprint copies plus this report. **No KiCad or other tool was run**; all checks are hand calculation and visual/pixel reading of the PNGs. Not layout-ready, not reviewed.
- **Reads:** 7 file reads (task JSON, ARMFIX handoff, 2 draft footprints, `rxzh-80.png`, `rjr-56.png`, `rjr-57.png`) plus 2 greps. `rxzh-81.png` was not re-read: paste apertures are unchanged.

## Files

| File | What it is |
|---|---|
| `draft/DRV8245-Q1_RXZ0016A_VQFN-HR-16_ARMCHECK_CU050.kicad_mod` | ARMFIX RXZ draft + under-mask copper (e = 0.050 mm). Mask and paste unchanged |
| `draft/LM61460-Q1_RJR0014A_VQFN-HR-14_ARMCHECK.kicad_mod` | ARMFIX RJR draft with **pads 2 and 4 corrected to 0.7 × 0.25** |
| `draft/REPORT.md` | This report |

Coordinates: mm, KiCad +Y down, origin at package centre.

---

## 1. RXZ0016A: copper under mask (closes the drawing side of ARMFIX O1)

### Method: keeps mask and paste openings independent

For each of pads 4–9, I added a **second pad with the same number on `F.Cu` only**: a plain rectangle with no mask and no paste layer. The original ARMFIX custom pad is kept byte-identical, so it still sets:
- the mask opening (`F.Mask`, `solder_mask_margin 0`);
- the paste on pads 5/6/8/9, 1:1;
- the separate paste-only apertures on pads 4/7, also unchanged.

The copper is the union of the two pads. A negative mask margin on one enlarged pad was rejected: the tabbed and comb openings are not offsets of a rectangle, so that approach can't reproduce them.

### Geometry: underlay = opening bounding box + e on every side, with e = 0.050

| Pad | Opening bbox (TI p80) | Underlay copper (centre; size) | Span |
|---|---|---|---|
| 4 | x ±1.95, y −0.90…−0.50 | (0, −0.70); 4.000 × 0.500 | x ±2.00, y −0.95…−0.45 |
| 5 / 6 | x −1.95…−0.125, y 0…0.4 / 0.8…1.2 | (−1.0375, 0.2 / 1.0); 1.925 × 0.500 | x −2.00…−0.075 |
| 9 / 8 | mirror | (+1.0375, 0.2 / 1.0); 1.925 × 0.500 | x +0.075…+2.00 |
| 7 | x ±1.95, y 1.70…2.95 | (0, 2.325); 4.000 × 1.350 | x ±2.00, y 1.65…3.00 |

**Why e = 0.05 and a bounding-box rectangle (TI p80, 4226099/D, scale ≈ 71.2 px/mm, ℄ at px x 512 / y 452):**
- The note says "SOLDER MASK DEFINED: 0.05 MIN ALL AROUND".
- Each blue dashed "METAL UNDER SOLDER MASK" outline is a plain rectangle around its whole opening, including the tabs and the comb with the copper between fingers. Pad 7's rectangle also contains the (±1, 2.325) vias.
- Measured dashed-outline gaps, in pixels → mm, with the e they imply:

  | Gap | Pixels | mm | Opening gap | Implied e |
  |---|---|---|---|---|
  | 4↔5 | 29 | 0.41 | 0.50 | 0.045 |
  | 5↔6 | 22 | 0.31 | 0.40 | 0.045 |
  | 6↔7 | 29 | 0.41 | 0.50 | 0.045 |
  | 5↔9 | 9 | 0.127 | 0.25 | 0.06 |

- Outer extents read 4.01 wide (e ≈ 0.057) and pad 7 bottom at y 3.008 (e ≈ 0.058).
- Read uncertainty is about ±1 px (±0.014 mm), so this fits TI drawing the metal at the 0.05 minimum. The pad 7 underlay centre lands exactly on TI's "(2.325)" via row, which supports the model.

### Clearances at e = 0.05 (computed, not DRC'd)

| Pair | Copper gap | Mask web (unchanged) |
|---|---|---|
| 5↔9, 6↔8 (centre) | **0.150** (= 0.25 − 2e) | 0.25 |
| 4↔5/9, 6/8↔7 | 0.400 | 0.50 |
| 5↔6, 9↔8 | 0.300 | 0.40 |
| pad 3 / pad 10 ↔ pad 4 underlay | 0.300 (y −1.25 vs −0.95) | – |
| Pad 7 underlay ↔ courtyard | 3.00 vs 3.20 | – |

### Assumptions, explicitly UNRESOLVED (fab or manufacturer choice, not selected here)

- **U1 (e value):** e must be ≥ 0.05 (TI) and ≥ the chosen fab's mask-to-copper registration tolerance, otherwise the opening can run off the copper. Larger e shrinks the 5↔9 copper gap: e = 0.0625 gives 0.125; e = 0.075 gives 0.100. Choose e only after picking the fab, then rescale the underlays: size = bbox + 2e.
- **U2 (fab minimum copper spacing):** must be ≤ 0.25 − 2e (0.15 at e = 0.05).
- **U3 (mask web):** SMD webs are 0.25 minimum between the large openings. For NSMD signal pads, the 0.25 − 2e_mask web from ARMFIX O3 is still open.
- **U4 (thermal):** the underlay adds only a 0.05 mm rim. Real heat spreading comes from layout pours and vias. Copper pours on F.Cu never create mask openings, so layout can extend same-net copper beyond the underlay without changing the opening. The ARMFIX via note still holds: a via pad at (±1, 2.325) larger than about Ø0.25 would reach the finger opening (outer finger edge x 0.875). That's a layout check, not a footprint change.
- **U5 (KiCad behaviour, unverified):**
  - Does KiCad 10 keep `solder_mask_margin 0` as an explicit local value (ARMFIX O7)?
  - Does it accept duplicate-number pads without footprint-checker errors?
  - Do F.Cu-only pads emit no mask?

  Expected yes on all three, but not run.
- **U6:** R0.05 opening corners are still sharp (ARMFIX O4). Paste O2 (1.83 vs 1.825) is unchanged.
- Pad nets (thermal and current paths per pad) were not re-checked here. The ARMFIX coordinator recorded a Table 5-2 name match.

---

## 2. RJR0014A: does the ARMFIX shape follow TI p56/p57?

Scale: p56 ≈ 115.7 px/mm (the "(1.85)" callout spans 214 px). p57 ≈ 116.8 px/mm (216 px).

### Finding: pads 2 and 4 were wrong in ARMFIX (fixed in the ARMCHECK copy)

- p56 callouts: "**6X (0.25)**" with "7X (0.7)", and a single "**(0.3)**" whose extension lines sit on pad 3.
- Seven pads are 0.7 long: 2, 3, 4, 6, 7, 13, 14. Six of them are 0.25 wide: **2, 4**, 6, 7, 13, 14. Only pad 3 is 0.3.
- Pixel heights:

  | Page | Pad 2 | Pad 3 | Pad 4 |
  |---|---|---|---|
  | p56 | 29 px = 0.25 | 35 px = 0.30 | 28 px = 0.24 |
  | p57 stencil | 28 px | 35 px | 28 px |

- Pad 2 centre reads −0.53 and pad 4 centre +0.527, matching "(0.525)".
- Consequence: with ARMFIX's 0.3 pads, the 2↔3 and 3↔4 copper gap was **0.225**, not the 0.25 that ARMFIX check 3 and O3 claimed. With 0.25 pads the gap is 0.525 − 0.125 − 0.15 = **0.250**, the same as every other minimum gap in the pattern.
- Change made: pads 2 and 4 → `size 0.7 0.25`, `roundrect_rratio 0.2` (R0.05). Their paste is 1:1 through the same pad. Nothing else changed.

### Verified as following TI (pixel position → mm, within ±0.015)

- **Pads 1/5 (L shape):**
  - Bar x −1.85…−1.50 (0.35).
  - Foot x −2.20…−1.50 (0.7), y ±1.35…±0.95 (0.4), on the side toward the package centre.
  - Pad span y ±1.95…±0.95.
  - The notch is at the outer package corner (pad 1 top-left, pad 5 bottom-left).
  - The R0.12 fillet is on the notch's inner corner. Its arc centre is at local (−0.295, −0.02), so it rounds the notch rather than adding a bump. It matches the p56 curve and the "4X (R0.12)" leader.
- **Pads 11/9:** bar x 1.40…1.80 (0.4), foot x 1.40…2.20 (0.8), notch upper-right / lower-right. Correct.
- **Pad 10:** x −0.2…2.2, y ±0.2. Pads 8/12: x 0.25…0.65, y ±0.95…±1.95. Pads 6/7/13/14: x −1.125 / −0.625, y ±1.25…±1.95. All correct.
- **Stencil (p57):**
  - L-pad apertures keep the outer edges and pull the concave sides in by 0.05: bar 0.3 or 0.35, foot "4X (0.35)" (measured 40 px = 0.34).
  - The R0.17 fillet is concentric with R0.12 (both centred at local (−0.295, −0.02); 0.17 = 0.12 + 0.05). This confirms a uniform 0.05 inset.
  - Pad 10 has two 1.1 × 0.4 apertures at x 0.35 / 1.65. All match the draft.
- **Coverage, recomputed with the fillets:**

  | Pads | Paste / copper | Coverage | TI stated |
  |---|---|---|---|
  | 1/5 | 0.446 / 0.493 | 90.5% | 90% |
  | 9/11 | 0.514 / 0.563 | 91.2% | 90% |

  The dimensions govern, and TI's "90%" reads as a nominal round figure (ARMFIX O6 stays as a note, not a defect).
- **Outline and orientation:**
  - Pin 1 is the top-left notched L. Numbering runs counter-clockwise.
  - The F.Fab body (4.0 × 3.5, pin-1 chamfer) has all lands 0.20 outside it on every side, which is consistent. It is still not checked against a TI package-outline page (ARMFIX O5).

### Render versus geometry

- **p56 pad labels:** "1" and "5" are printed inside the notch areas. They are text labels, not copper, so the notch is real. The original LCSC rectangle, which filled the notch, was the error, as ARMFIX said.
- **p57 "EXPOSED METAL" (blue):** it shows only along the concave L edges and in the pad 10 gap. This matches the 0.05 inset and confirms that the outer paste edges are flush with the copper.
- **No other differences** between drawn shape and dimensions were found.
- **KiCad render:** no 3D render or STEP was examined. Both the STEP z-offset 0.12 and its XY/rotation alignment are **UNRESOLVED**.

### RJR items still UNRESOLVED

- **R1:** the board NSMD mask expansion must be ≤ 0.07 (TI). Mask web between 2↔3 = 0.25 − 2e_mask (ARMFIX O3; this gap is now truly 0.25).
- **R2:** R0.05 outer corners on L pads are still sharp; fillets are 4-chord approximations, sag ≤ 0.003 (ARMFIX O4).
- **R3:** body outline and STEP alignment are unverified, with no package-outline page available (O5).
- **R4:** KiCad 10 parse and footprint checker have not been run on this copy.

---

## 3. Shortest validation recipe (for the owner or a reviewer, about 15 min)

1. **Parse:** run `pcbnew.FootprintLoad` on both `draft/*ARMCHECK*.kicad_mod`. Expected layer counts:

   | Footprint | Copper pads | Mask | Paste |
   |---|---|---|---|
   | RXZ | 22 (16 + 6 underlays) | 16 | 22 |
   | RJR | 14 | 14 | 15 |

   Run the footprint checker and record any duplicate-pad-number warning (U5).
2. **Mask independence (RXZ):** place the RXZ copy on a scratch board and plot F.Mask and F.Cu Gerbers. Then check:
   - Mask opening of pad 5 = x −1.95…−0.125 with a tab 0.35 × 0.25 (identical to the ARMFIX draft plot).
   - F.Cu pad 5 = x −2.00…−0.075, y −0.05…0.45.
   - No mask appears from the underlays.

   Check that `solder_mask_margin 0` survives a save/reload.
3. **RJR pads 2/4:** measure 0.250 in Y on the F.Cu plot. Measure the 2↔3 gap as 0.250.
4. **Decide U1/U2/U3/R1 with the chosen fab:**
   - Pick e ≥ max(0.05, mask registration).
   - Check 0.25 − 2e against the minimum copper spacing.
   - Set the board mask expansion to ≤ 0.05 (RXZ signal pads; this also satisfies RJR's 0.07).
   - Regenerate the underlay sizes as bbox + 2e.
5. **Independent review sign-off.** After that, the HW-001 owner, not this task, may adopt the footprints into the native library.

## Coordinator validation

- Claude session `a7ec405c-e447-44d9-a94c-c8071800f49e` worked only in the QuadBot scratch copy. KiCad 10.0.6 loaded both candidates. RXZ had 22 copper, 16 mask and 22 paste objects, with pads 4–9 present as two copper objects and one mask opening each. RJR pads 2 and 4 are 0.25 mm high and pad 3 is 0.30 mm high in the native file. This verifies parsing and representation. Board-level DRC, exported artwork, fab spacing and mask tolerance, thermal design and the 3D fit remain to verify.
- Both candidates and the detailed report are under `tmp/armcheck-20261217/draft`. Real sources, board layout, Git history and the existing ownership remain intact. Forwarded to the HW-002 owner for disposable artwork review. There were no purchases, electrical tests or release approvals.
