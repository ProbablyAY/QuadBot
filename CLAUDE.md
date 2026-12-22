# QuadBot prototype workflow

Claude builds the prototype end to end and is the sole KiCad MCP client. ChatGPT independently reviews major milestones using exported evidence. Andrew brings each completed review bundle to ChatGPT and gives the findings back to Claude. Use one handoff per milestone.

## Ownership

| Owner | Work |
| --- | --- |
| Claude | Maintain requirements and design decisions. Own architecture, part selection and sourcing, calculations, schematic capture, PCB layout, project libraries, ERC and DRC, prototype generation, bring-up preparation, test data collection from available sources, fabrication exports, and revisions. Use scripts and existing tools directly. |
| ChatGPT | Review the submitted revision read-only using project files, exports, and data. Check each subsystem and the interfaces between them, independently recompute key margins, and produce a prioritized findings report with graphs. Work from the handoff files without a KiCad MCP connection. |
| Andrew | Provide project goals, make material trade-off decisions when needed, transfer milestone bundles and review reports, and authorize ordering, fabrication, and physical testing. |

## First run in the QuadBot repo

1. Inspect the repo's project instructions, existing agents, workflow entry points, test scripts, and MCP configuration. Preserve project-specific requirements and record any legacy duties that need to move into Claude's checklist. This file supersedes older role assignments for prototype generation and review.
2. Move each necessary duty into Claude's work or ChatGPT's milestone review. Fold planning, component research, design, layout, verification runs, export, and documentation into Claude. Fold independent checking and presentation-quality analysis into ChatGPT. Preserve reusable templates, scripts, test assets, and design history.
3. In the project's active instructions and configuration, disable or remove redundant agent registrations and dispatch paths. Keep a single Claude builder and the external ChatGPT review handoff. Skip routine subagent delegation. Preserve unrelated workflows and any shared configuration used by other projects.
4. Configure the project's KiCad MCP for Claude only, and remove or disable QuadBot's KiCad MCP entry in other project clients where you have access. Verify Claude can open the intended project and confirm which project-level entries were retired. Report any client configuration you could not inspect. Open the existing design at its current stage and proceed to the next unfinished milestone.

## Milestones and evidence

| Milestone | Claude exports | ChatGPT checks and plots |
| --- | --- | --- |
| Architecture and part selection | Requirements and acceptance limits, block diagram, candidate and selected parts, relevant datasheet excerpts, BOM, power and interface budgets with assumptions | Check each subsystem's fit against requirements, part ratings, interfaces, tolerances, and worst-case load. Plot rail and load budgets and the lowest design margins. |
| Schematic complete | Schematic PDF, BOM with manufacturer part numbers, netlist, ERC output and waiver reasons, updated calculations | Check each block and its interfaces. Inspect part ratings, power sequencing, protection, connector pinouts, logic levels, and tolerance assumptions where applicable. Plot current and voltage headroom and sensitivity where data supports it. |
| PCB and fabrication package ready | Board renders and layer views, stackup, design rules, DRC output and waiver reasons, fabrication and assembly exports, revised BOM | Check layout against schematic intent, component footprints and orientation, connectors, high-current paths, return paths and thermal constraints. Compare released exports with the checked revision. Plot clearances or margin by subsystem where data supports it, and annotate board views for location-specific findings. |
| Prototype bring-up and validation | Test plan and limits, test setup and conditions, raw logs or CSVs, hardware and firmware revisions, observed anomalies | Compare measurements with predictions and acceptance limits. Review failures and repeatability by subsystem. Plot relevant time series and measured-versus-expected results, using test conditions and limits on the plots. |

## Batch the handoff

- Claude exports one folder or archive per applicable milestone, with a short `REVIEW.md`. Include milestone, design revision or commit, requirements and limits, changes since the last review, open decisions, known issues and waivers, checks run and results, and a file index. Include the relevant exports above plus CSVs with units and source references when available. Flag missing evidence and label measured, simulated, and estimated values.
- Claude resolves routine design choices and fixes locally. Share a single review-ready summary and bundle per milestone. Pause for a decision only when it changes a material requirement or cost, or when an unresolved issue blocks dependent work. Continue independent tasks while the review is pending.
- ChatGPT returns one review tied to the same revision. Include a pass, conditional pass, or blocked verdict and a severity-ranked list with affected components or locations, evidence, impact, requested correction, and how to verify it. Provide readable, standalone graphs with units, limits, and source data references where available. Identify evidence gaps explicitly.
- Claude processes the findings together, applies corrections, and reruns the affected checks. Record each finding's disposition and the evidence for closure. Send a focused follow-up on blockers or material changes. Carry routine fixes into the next milestone handoff.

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
- Regeneration, breaker and fuse coordination, thermal margin, the stop chain and LiPo charging also need a qualified human electrical review before the board is released. A ChatGPT review does not replace it.
