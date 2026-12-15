# QuadBot

Version 5 quadruped development: a lighter mechanical design and a custom motion/power PCB alongside a Raspberry Pi 5, replacing the current REV Control Hub + Expansion Hub arrangement.

## Start every session here

1. Read [AGENTS.md](AGENTS.md), [PROJECT_MEMORY.md](PROJECT_MEMORY.md), [task board](coordination/TASKS.md), [workflow](docs/COLLABORATION.md) and [agent selection guide](docs/AGENT_SELECTION.md).
2. Run `git status --short --branch` and `python tools/workspace.py status`.
3. Have the coordinator assign a task and claim its paths before editing. Use the same checkout for local coordination; see [workflow](docs/COLLABORATION.md).

Claude Code starts with [CLAUDE.md](CLAUDE.md), which imports the shared rulebook. ChatGPT should receive the same startup files or repository access; it cannot see another model's chat history. Report current HEAD, session/task/ownership and routing recommendation before editing. Refresh context after commits and protocol changes.

## Enable local checks (each fresh clone)

Requires Git and Python 3.10+; the coordination tool has no third-party dependencies.

```powershell
git config --local core.hooksPath .githooks
git config --local pull.ff only
git config --local fetch.prune true
python tools/workspace.py check
```

Validate collaboration tooling with `python tools/test_workspace.py` and `python tools/test_integration.py`. Tests retain disposable repositories under ignored `tmp/` for inspection.

The hook checks the staged snapshot, source PDF hashes, common secret filenames/content, conflict markers, whitespace, file size and a sealed integration receipt. Every commit requires current handoffs and acknowledgements from all active/blocked owners and other known live sessions; follow the [commit procedure](docs/COLLABORATION.md). It is a cooperative local guardrail, not a complete secret scanner or a substitute for review. Remote branch rules remain separate.

## Project map

| Location | Purpose |
| --- | --- |
| `PROJECT_MEMORY.md` | Current facts, constraints, decisions and next steps |
| `AGENTS.md` | Rules shared by Codex, Claude Code and ChatGPT |
| `coordination/` | Task board, individual task records and handoffs |
| `docs/HARDWARE_BASELINE.md` | Evidence-backed hardware inventory and unknowns |
| `docs/DECISIONS.md` | Recorded engineering/workflow decisions |
| `docs/AGENT_SELECTION.md` | Dated sources and task/model recommendations for both clients |
| `coordination/integrations/` | Versioned commit-readiness receipts |
| `docs/GIT_AND_RECOVERY.md` | Review, push and recovery procedure |
| `docs/KICAD_MCP_PLAN.md` | Prerequisites and bounded KiCad integration plan |
| `OldPaper+Poster/` | Preserved original reference PDFs |
| `PCB Design/` | Future native KiCad projects and project-local libraries |
| `tools/` | Dependency-free coordination and validation utility |

No robot firmware, native CAD or KiCad project was present at initialization. The PDFs document historical prototypes; they are not manufacturing specifications. No license is assigned yet; the owner decides licensing before public distribution.
