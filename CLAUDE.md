# QuadBot prototype workflow

Claude owns the engineering end to end, including the checks, and is the sole KiCad MCP client. ChatGPT keeps the engineering notebook in Google Drive from written reflections that Claude supplies. Andrew sets goals, approves the steps listed at the end, and carries reflections to ChatGPT. (Andrew, 2026-12-22; replaces the ChatGPT milestone review set earlier that day.)

## Ownership

| Owner | Work |
| --- | --- |
| Claude | Requirements, architecture, part selection, sourcing and price checks, calculations, schematic, PCB layout, libraries, ERC and DRC, design checks, test plans, fabrication exports, revisions, the repo and Git. Writes a reflection for the notebook after each milestone or major change. |
| ChatGPT | The notebook Doc, the Tracker Sheet and the Drive folders: entries, rows, charts, graphics, images and filing. Its instructions are `docs/notebook/CHATGPT.md`. It makes no engineering decisions and does not change this repo. |
| Andrew | Goals and material trade-offs, V5 mechanical CAD, purchases, fabrication and physical testing, and passing reflections to ChatGPT. |

Do the work directly with scripts and existing tools. Skip routine subagent delegation.

## Milestones

Work through these in order for each board. Export the evidence to `reviews/<milestone>/` with a short `REVIEW.md`, run the check pass, fix what it finds, then move on without waiting for an outside review.

| Milestone | Evidence to export | Check pass |
| --- | --- | --- |
| Architecture and part selection | Requirements and limits, block diagram, selected parts, datasheet values with pages, BOM, power and interface budgets | Fit against requirements, part ratings, interfaces, tolerances, worst-case load |
| Schematic complete | Schematic PDF, BOM with part numbers, netlist, ERC output with waiver reasons, updated calculations | Every block and interface: ratings, sequencing, protection, pinouts, logic levels, tolerances |
| PCB and fabrication package | Board renders and layers, stackup, design rules, DRC output with waiver reasons, fabrication and assembly exports, revised BOM | Layout against schematic, footprints and orientation, high-current and return paths, heat, exports match the checked revision |
| Bring-up and validation | Test plan and limits, setup, raw logs or CSVs, hardware and firmware revisions, anomalies | Measurements against predictions and limits, repeatability |

### The check pass

- Start it as a separate step after the design work is committed, tied to that commit. Work from the exported files and the datasheets, not from memory of the design.
- Recompute the key margins by a second route, not by rerunning the same script. Trace nets from the netlist.
- Record each finding in `REVIEW.md` with severity, location, evidence, fix and proof of closure. Report failures and gaps plainly.
- Call it an author's check. It is not an independent review, and it does not replace the human electrical review below.

Pause for Andrew only when a choice changes a requirement or cost, or needs approval from the list at the end.

## Reflections for the notebook

- After each milestone or major change, write `docs/notebook/reflections/YYYY-MM-DD_R-nnn_short-name.md`. Cover what was done and why, results, problems and fixes, decisions and who made them, next steps, and proposed Tracker rows. Label values as measured, calculated, estimated or from a datasheet.
- Export a zip to `output/` with the reflection, its images and its data CSVs. Send it to Andrew for ChatGPT.
- Claude does not edit the notebook or Tracker unless Andrew asks. The repo is the authority for engineering facts; the notebook is the record.

## Project rules kept from the earlier instructions

These came from the Dec 14 `CLAUDE.md` / `AGENTS.md` and still apply. Andrew's current instructions come first.

### Start of a session

- Read `PROJECT_MEMORY.md` (facts and decisions), `coordination/TASKS.md` (milestone board) and the newest bundle in `reviews/`. Check `git status` before editing. Chat history is not project authority.
- Work only inside the QuadBot folder. Dependencies go in `.tools/`, scratch files in `tmp/`; both are ignored. Do not change global Git settings, user profiles or other projects' configuration.

### Files and Git

- Claude commits its own work on a task branch, staging explicit paths. The pre-commit hook runs `python tools/workspace.py check --staged` (source hashes, private paths, credential patterns, conflicts, whitespace). Never bypass it. No force-push, history rewrite or destructive reset without Andrew's approval for that action. Andrew approves merges to `main`.
- Keep the original PDFs in `OldPaper+Poster/` byte for byte (`docs/SOURCE_MANIFEST.json`). Never commit credentials, `.mcp.json` or other local configuration.
- Only one writer at a time in this checkout. Close a KiCad editor before file-based edits. Preserve changes you did not make.

### Engineering evidence

- Separate user-confirmed facts, manufacturer data, estimates and unknowns. Cite the source and page or table. Never invent a part number, rating, current or pinout, and do not size power rails from marketing labels.
- Host, cloud or AI commands are never the only emergency-stop or actuator-disable path. Outputs default to disabled.
- Record ERC and DRC findings with a reason for each waiver. Never hide a violation. A check by the author is not an independent review.

### Needs Andrew's explicit approval

- Buying, ordering or fabricating anything; energizing hardware, flashing firmware or moving the robot; paid extra usage. Mechanical V5 CAD is Andrew's.
- Regeneration, breaker and fuse coordination, thermal margin, the stop chain and LiPo charging also need a qualified human electrical review before the board is released. No AI check replaces it.
