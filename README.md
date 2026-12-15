# QuadBot

Version 5 quadruped development: a lighter mechanical design and a custom motion/power PCB alongside a Raspberry Pi 5, replacing the current REV Control Hub + Expansion Hub arrangement.

## Start every session here

1. Read [AGENTS.md](AGENTS.md), [PROJECT_MEMORY.md](PROJECT_MEMORY.md), and [task board](coordination/TASKS.md).
2. Run `git status --short --branch` and `python tools/workspace.py status`.
3. Have the coordinator assign a task and claim its paths before editing. Use the same checkout for local coordination; see [workflow](docs/COLLABORATION.md).

Claude Code starts with [CLAUDE.md](CLAUDE.md). ChatGPT should receive the same four startup files or repository access; it cannot see another model's chat history.

## Enable local checks (each fresh clone)

Requires Git and Python 3.10+; the coordination tool has no third-party dependencies.

```powershell
git config --local core.hooksPath .githooks
git config --local pull.ff only
git config --local fetch.prune true
python tools/workspace.py check
```

The hook checks the staged snapshot, source PDF hashes, common secret filenames/content, conflict markers, whitespace and file size. It is a local guardrail, not a complete secret scanner or a substitute for review. Remote branch rules must be configured at the host after a remote exists.

## Project map

| Location | Purpose |
| --- | --- |
| `PROJECT_MEMORY.md` | Current facts, constraints, decisions and next steps |
| `AGENTS.md` | Rules shared by Codex, Claude Code and ChatGPT |
| `coordination/` | Task board, individual task records and handoffs |
| `docs/HARDWARE_BASELINE.md` | Evidence-backed hardware inventory and unknowns |
| `docs/DECISIONS.md` | Recorded engineering/workflow decisions |
| `docs/GIT_AND_RECOVERY.md` | Review, push and recovery procedure |
| `docs/KICAD_MCP_PLAN.md` | Prerequisites and bounded KiCad integration plan |
| `OldPaper+Poster/` | Preserved original reference PDFs |
| `PCB Design/` | Future native KiCad projects and project-local libraries |
| `tools/` | Dependency-free coordination and validation utility |

No robot firmware, native CAD or KiCad project was present at initialization. The PDFs document historical prototypes; they are not manufacturing specifications. No license is assigned yet; the owner decides licensing before public distribution.
