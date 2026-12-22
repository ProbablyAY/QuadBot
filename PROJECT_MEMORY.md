# QuadBot central memory

Updated: 2026-12-22. Maintainer: Claude. Where sections disagree, the newest dated section wins.

## Mission and current request

Andrew is designing mechanical version 5 for lower weight and better packaging. Develop a custom PCB to take over motion/power duties currently handled by a REV Control Hub and Expansion Hub, with Raspberry Pi 5 compute. First establish safe collaboration and Git, then consider repository-local KiCad MCP connections for Codex and Claude Code.

## Known state and confidence

- **User-confirmed, 2026-12-14:** current actuation uses REV Control + Expansion Hub; custom PCB + Raspberry Pi 5 is the intended direction; Andrew owns mechanical V5; all work stays in this folder.
- **Historical PDFs, visually checked:** eight goBILDA 12 V DC motors, four servos labeled "20kg", Raspberry Pi 5, one REV Control Hub, one Expansion Hub, REV distance sensor, MLX90640 thermal camera, LiDAR, dual-band Wi-Fi dongle. See `docs/HARDWARE_BASELINE.md` for page references and gaps.
- **Historical design:** four differential leg modules; two motor inputs per leg; worm gearing/counterbalancing; prior printed drivetrain failures at hex bores/teeth; spring-supported wheels used during development. These observations do not certify V5 dimensions or load capacity.
- **At workspace intake:** only two reference PDFs and an empty `PCB Design/` directory. No firmware, native CAD, schematics, PCB, BOM, part numbers or measured electrical budgets were supplied.
- Current motor, battery and connector decisions are recorded in the 2026-12-15 section below. Servo electrical limits, exact pack specification, measured loads and encoder output type remain unverified. Historical ratings do not establish current hardware limits.

## Collaboration and decisions (historical, replaced by the 2026-12-22 section)

- Protocol: `AGENTS.md`; entry point for Claude: `CLAUDE.md`; practical workflow: `docs/COLLABORATION.md`.
- Task authority: `coordination/TASKS.md` + individual JSON records. Same-checkout claims are enforced by the local coordination tool; remote clones need coordinator serialization. Claims do not prevent arbitrary manual writes.
- One coordinator integrates Git and maintains shared memory; workers own disjoint paths. Andrew remains mechanical/product owner. Handoffs are files, not assumptions about shared chat memory.
- 2026-12-14, Andrew requested post-setup review and improvements. `codex-protocol-review-20261214` coordinates PROTOCOL-001. Claude's entry point now imports `AGENTS.md`; both clients read the same workflow and `docs/AGENT_SELECTION.md` at intake and report a task/model recommendation.
- Every task keeps a linked handoff at `coordination/tasks/TASK-ID-handoff.md`. Every commit uses a freeze, current shared records, acknowledgements from all active/blocked owners and other known sessions, and a sealed versioned integration receipt. Continuing sessions reread current records/diffs after commit before resuming; private chat memory is not synchronization.
- Model split is provisional: Codex maintains repository/software integration continuity; either capable model can research/design, with Claude useful as a separately assigned independent reviewer. No evidence establishes either client as a QuadBot hardware specialist. KiCad edits depend on validated tool access. See the dated sources/refresh rules in the selection guide.
- PROTOCOL-001 validation: six workspace guardrail tests and nine integration tests passed, including real hook rejection/success in scratch repos. Original source hashes and whitespace checks passed. Live Claude loading/compliance and hosted enforcement were not tested. Consult its task record for actual local commit/publication status.
- Protect original references using `docs/SOURCE_MANIFEST.json` hashes. Keep native source and project-local libraries versioned; ignore generated/private state.
- Draft component/control choices now exist in HW-001; they are not independently reviewed or approved for manufacture. No energized hardware work is authorized.
- Design/workflow decision history: `docs/DECISIONS.md`.

## Git and recovery

Local repository initialized on `main`; local checks configured and pre-commit hook verified. Initial setup commit: `2d4be27368ba48166ac43f2fd80ba5528126acaa`; six guardrail tests passed and the initial working tree was clean. Origin is `https://github.com/ProbablyAY/QuadBot.git`, supplied by Andrew. Initial publication succeeded; remote `refs/heads/main` matched local commit `5d0c9744e6733876b4afdec5a6143f3712c7a2f2` by `git ls-remote`. Local main tracks origin/main. SETUP-001 is complete; consult Git refs for the newest commit. Hosted branch protection and CI remain unconfigured.

PROTOCOL-001 implementation is `d429c1fb05bf3e315d77e7bf27f481800fcc9e75`, finalized at `6de0ed7ae716c7c3b0e06faee81637c3c9219996` with INT-001/INT-002 receipts. On 2026-12-14 Andrew explicitly authorized merging and publishing. PUBLISH-001 fast-forwarded local `main` from `237361c` to `6de0ed7`, pushed to `origin/main`, and verified GitHub `refs/heads/main` equals that full reviewed-tip hash. This supersedes PROTOCOL-001's historical local-only publication status. The publication record is committed afterward using INT-003; consult current Git refs for the latest hash. Same-checkout agents now have the shared files on main; other clones must pull, and running sessions must reread current instructions before work.

## Next work in order

1. SETUP-001 complete: shared workspace committed, pushed and remote hash verified.
2. HW-001: confirm exact actuator models and electrical data; capture battery, feedback and connector inventory with evidence.
3. IFACE-001: agree V5 board envelope/mounting/keepouts, harness routing, power and control requirements with Andrew.
4. MCP-001: inspect available KiCad/Codex/Claude versions and a suitable MCP implementation; review permissions; configure project-local integrations and test on a disposable copy before real design edits.
5. ARCH-001: compare controller/power architectures against verified loads; review a proposed block diagram and protection behavior before schematic/layout.

## Unresolved questions

Repository visibility/hosted branch rules; exact motor and servo SKUs; battery chemistry/cell count/full-charge voltage and BMS; measured peak/sustained loads; encoder signal levels and resolution; mass/torque/speed targets; PCB envelope/layer and assembly constraints; installed KiCad and agent versions; appropriate supported MCP implementation.

## 2026-12-15 | KiCad ownership and DRV8245 verification

- Andrew directed that Claude Code be the sole KiCad owner for now. MCP-001/MCP-002 are historical/cancelled; MCP-003 owns the project configuration. The Codex project KiCad entry is disabled, and Claude's project MCP root is `PCB Design/arm-board`. Claude restart/trust and live connection confirmation are still pending; this is not yet a verified active client connection.
- DRV-001 verified the shortlist orderable `DRV8245HQRXZRQ1` as the hardware-interface H variant. TI DRV8245-Q1 Rev E (June 2026), Table 7-4: nSLEEP=1, DRVOFF=0, EN/IN1=0 yields both outputs high, PH/IN2 don't-care; nSLEEP=0 forces both outputs Hi-Z. Table 9-1 classifies PH/EN motor recirculation as high-side. See `coordination/tasks/DRV-001-handoff.md`. This corrects a datasheet interpretation only; brake energy, thermal suitability, MODE strap, DRVOFF circuit, and independent E-stop review remain open. No hardware test or safety approval is implied.
- The architecture/power-review checkpoint was integrated locally at `80a3dfcb562992ba3705131e027b63684d219e90` (INT-009). This intake does not establish its remote publication status. No local MCP settings or credentials belong in Git.

## KiCad MCP setup milestone | 2026-12-14

Andrew authorized setup for both clients. Session codex-mcp-20261214 owns MCP-001/MCP-002 on codex/kicad-mcp-setup. Installed reviewed lucatib/kicad-mcp commit 9455a323c61d0675b49eb97f0e5294d19b97786f (MIT; qbtapp-kicad-mcp 0.4.1) into an ignored local KiCad-Python venv. Native KiCad is 10.0.6; Python 3.11.5; mcp SDK 2.3.0; kicad-python 0.9.3; Codex CLI 0.174.0-alpha.17. Claude Desktop 19.9903.1.0 is installed; standalone Claude CLI was not found.

Repository-local .codex/config.toml and .mcp.json are installed. Actual-user Codex config/read loads the kicad project entry. Both launch configurations completed MCP protocol checks, scoped reads, path refusal and script absence; both read the live disposable PCB after Andrew completed the local KiCad wizard and the editor was restarted. A reversible file edit/native reload/exact restoration and native ERC/DRC passed on a blank scratch design. These are setup checks, not validation of QuadBot circuitry or independent review.

Next: Andrew restarts Codex and starts Claude Desktop Code in a local session using the original QuadBot folder, approves project MCP trust if prompted, and checks kicad_status in each. Normal Claude Desktop chat AppData configuration was not changed. Scope remains tmp/mcp-001/smoke-test; the launcher there preserves the per-process local KiCad/IPC environment. No global Git/profile/app configuration, real CAD, firmware or live hardware was changed. Native tool nonfatal cache warnings and limitations are documented. Ignored configs/dependencies/scratch artifacts are machine-local and not backed up by Git. See docs/KICAD_MCP_PLAN.md and task handoffs. Checkpoint publication status: no remote push; consult current task records/receipt for local integration.

## 2026-12-15 | HW-001 draft 0.1 decisions and integration checkpoint

Authority: Andrew's integration request dated 2026-12-15 and `coordination/tasks/HW-001-handoff.md`; accepted design inputs, not independent electrical verification. This section supersedes earlier unresolved-input and withdrawn 2S statements.

- Battery: **3S LiPo**, not the withdrawn Zeee 2S option; draft assumes standard LiPo 11.1 V nominal / 12.6 V full charge. Exact pack and standard LiPo versus LiHV must be confirmed before protection thresholds are frozen.
- Motor: **goBILDA 5000-0002-4008**, with Andrew's external **1:84** gearing. The HW-001 handoff cites the goBILDA product page for 12 V nominal and 9.2 A stall at 12 V; these are documented ratings, not measured combined robot loads.
- Encoder JST-XH: **1 VCC red, 2 GND black, 3 A blue, 4 B white**, per Andrew. Real-cable pin-1 orientation and encoder output type still require verification before first power.
- Accepted hub 10-pin JST-GH pinout v0.1: **1-2 VLOGIC_IN; 3 GND; 4 LINK_Y; 5 LINK_Z; 6 GND; 7 LINK_A; 8 LINK_B; 9 ENABLE_IN; 10 SPARE_IN**. ENABLE_IN is **3.3 V logic**. See HW-001 comms sheet/handoff; the corresponding hub implementation still needs interface verification.
- Other accepted inputs: servo rail **6.92 V**, **XT90**, **65 A design target**, ITRIP about **7.4 A** with RIPROPI **2.0k**, unidirectional motor-rail **SMCJ15A**, coast on MCU reset, servo PWM enable requires **ARM_EN AND VSERVO present**. These targets do not prove continuous current capability, thermal margin or protection adequacy.
- HW-001 draft 0.1 includes native schematic, blank 4-layer PCB and project-local vendor libraries. Author-reported final ERC: **0 errors, 116 warnings** (headless library-table warnings plus 16 off-grid stubs). Codex has not rerun ERC or independently reviewed the circuitry. No routed layout or DRC validation exists.
- Vendor source files are retained for reproducibility: LCSC symbols, two footprints and one STEP model; project-relative library/model links checked. TI RXZ/RJR land-pattern checks remain required. No explicit redistribution license was found in these files; no license clearance is claimed. Local `*.kicad_prl` view state is already ignored.
- Integration task `INTEGRATE-001`, receipt planned as `INT-010`: staged local checkpoint pending final real-owner acknowledgement/seal/commit. No push requested or performed. HW-001 stays blocked for independent electrical review, footprint checks, energy/thermal sizing and TBD parts; integration freeze is not design/fabrication approval.

2026-12-15 publication outcome: INT-010 committed HW-001 draft 0.1 and accepted inputs at `46271ef3fb1ed75b2da1a26ccf35d67c99934149` on main. Nonforce push succeeded; remote refs/heads/main matched the full hash by git ls-remote. Freeze thawed. Source/staged/receipt hooks passed; independent electrical and footprint review still pending. This post-publication bookkeeping awaits the next acknowledged checkpoint.

## 2026-12-22 | Claude is the only builder; ChatGPT reviews milestones

- Andrew's instruction of 2026-12-22 (now the first part of `CLAUDE.md`): Claude owns architecture, parts, schematic, layout, checks, exports and revisions, and is the only KiCad MCP client. ChatGPT reviews one exported bundle per milestone and has no KiCad connection. Andrew carries bundles and findings and authorizes ordering, fabrication and physical testing.
- This replaces every earlier statement here about a Codex coordinator, task claims, freezes, acknowledgements, model routing and the agent mail relay. Thirteen open task records were closed by the takeover; each has a `retired` note with its previous state.
- KiCad check on 2026-12-22: KiCad 10.0.6, MCP root `PCB Design/arm-board`, file access works; the live editor connection was not tested because KiCad was closed. The only project KiCad MCP entry is Claude's `.mcp.json`.
- Next unfinished milestone: architecture and part selection for the arm board, with the hub at interface level. See `coordination/TASKS.md`.

## 2026-12-22, later | Claude owns the checks; ChatGPT keeps the notebook

- Andrew withdrew the ChatGPT milestone review the same day. Claude owns everything in engineering, including the checks. This replaces the reviewer role in the section above; the rest of it stands. See D-009.
- ChatGPT keeps the Drive notebook, Tracker and folders, and makes graphics. Its instructions: `docs/notebook/CHATGPT.md`. Claude writes reflections in `docs/notebook/reflections/`; Andrew passes them on.
