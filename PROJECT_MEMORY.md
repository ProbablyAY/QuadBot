# QuadBot central memory

Updated: 2026-12-14. Maintainer: current coordinator (initially Codex).

## Mission and current request

Andrew is designing mechanical version 5 for lower weight and better packaging. Develop a custom PCB to take over motion/power duties currently handled by a REV Control Hub and Expansion Hub, with Raspberry Pi 5 compute. First establish safe collaboration and Git, then consider repository-local KiCad MCP connections for Codex and Claude Code.

## Known state and confidence

- **User-confirmed, 2026-12-14:** current actuation uses REV Control + Expansion Hub; custom PCB + Raspberry Pi 5 is the intended direction; Andrew owns mechanical V5; all work stays in this folder.
- **Historical PDFs, visually checked:** eight goBILDA 12 V DC motors, four servos labeled "20kg", Raspberry Pi 5, one REV Control Hub, one Expansion Hub, REV distance sensor, MLX90640 thermal camera, LiDAR, dual-band Wi-Fi dongle. See `docs/HARDWARE_BASELINE.md` for page references and gaps.
- **Historical design:** four differential leg modules; two motor inputs per leg; worm gearing/counterbalancing; prior printed drivetrain failures at hex bores/teeth; spring-supported wheels used during development. These observations do not certify V5 dimensions or load capacity.
- **At workspace intake:** only two reference PDFs and an empty `PCB Design/` directory. No firmware, native CAD, schematics, PCB, BOM, part numbers or measured electrical budgets were supplied.
- Exact actuator SKUs, motor gearing/encoders/stall currents, servo voltage/current, battery pack and connector pinouts remain **unverified**. An old "12 V battery" description is not a complete supply specification. The poster's 15 A experiment is not a verified per-motor stall rating.

## Collaboration and decisions

- Protocol: `AGENTS.md`; entry point for Claude: `CLAUDE.md`; practical workflow: `docs/COLLABORATION.md`.
- Task authority: `coordination/TASKS.md` + individual JSON records. Same-checkout claims are enforced by the local coordination tool; remote clones need coordinator serialization. Claims do not prevent arbitrary manual writes.
- One coordinator integrates Git and maintains shared memory; workers own disjoint paths. Andrew remains mechanical/product owner. Handoffs are files, not assumptions about shared chat memory.
- 2026-12-14, Andrew requested post-setup review and improvements. `codex-protocol-review-20261214` coordinates PROTOCOL-001. Claude's entry point now imports `AGENTS.md`; both clients read the same workflow and `docs/AGENT_SELECTION.md` at intake and report a task/model recommendation.
- Every task keeps a linked handoff at `coordination/tasks/TASK-ID-handoff.md`. Every commit uses a freeze, current shared records, acknowledgements from all active/blocked owners and other known sessions, and a sealed versioned integration receipt. Continuing sessions reread current records/diffs after commit before resuming; private chat memory is not synchronization.
- Model split is provisional: Codex maintains repository/software integration continuity; either capable model can research/design, with Claude useful as a separately assigned independent reviewer. No evidence establishes either client as a QuadBot hardware specialist. KiCad edits depend on validated tool access. See the dated sources/refresh rules in the selection guide.
- PROTOCOL-001 validation: six workspace guardrail tests and nine integration tests passed, including real hook rejection/success in scratch repos. Original source hashes and whitespace checks passed. Live Claude loading/compliance and hosted enforcement were not tested. Consult its task record for actual local commit/publication status.
- Protect original references using `docs/SOURCE_MANIFEST.json` hashes. Keep native source and project-local libraries versioned; ignore generated/private state.
- No driver IC, regulator, MCU, communications bus or manufacturing stack has been selected. No energized hardware work is authorized by workspace setup.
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
- The architecture/power-review checkpoint remains uncommitted, with the DRV8245 output/thermal wording corrected and architecture/HW/MCP handoffs refreshed. Integration acknowledgements are pending. No local MCP settings or credentials belong in Git.

## KiCad MCP setup milestone | 2026-12-14

Andrew authorized setup for both clients. Session codex-mcp-20261214 owns MCP-001/MCP-002 on codex/kicad-mcp-setup. Installed reviewed lucatib/kicad-mcp commit 9455a323c61d0675b49eb97f0e5294d19b97786f (MIT; qbtapp-kicad-mcp 0.4.1) into an ignored local KiCad-Python venv. Native KiCad is 10.0.6; Python 3.11.5; mcp SDK 2.3.0; kicad-python 0.9.3; Codex CLI 0.174.0-alpha.17. Claude Desktop 19.9903.1.0 is installed; standalone Claude CLI was not found.

Repository-local .codex/config.toml and .mcp.json are installed. Actual-user Codex config/read loads the kicad project entry. Both launch configurations completed MCP protocol checks, scoped reads, path refusal and script absence; both read the live disposable PCB after Andrew completed the local KiCad wizard and the editor was restarted. A reversible file edit/native reload/exact restoration and native ERC/DRC passed on a blank scratch design. These are setup checks, not validation of QuadBot circuitry or independent review.

Next: Andrew restarts Codex and starts Claude Desktop Code in a local session using the original QuadBot folder, approves project MCP trust if prompted, and checks kicad_status in each. Normal Claude Desktop chat AppData configuration was not changed. Scope remains tmp/mcp-001/smoke-test; the launcher there preserves the per-process local KiCad/IPC environment. No global Git/profile/app configuration, real CAD, firmware or live hardware was changed. Native tool nonfatal cache warnings and limitations are documented. Ignored configs/dependencies/scratch artifacts are machine-local and not backed up by Git. See docs/KICAD_MCP_PLAN.md and task handoffs. Checkpoint publication status: no remote push; consult current task records/receipt for local integration.
