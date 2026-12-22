# QuadBot

Version 5 quadruped development: a lighter mechanical design and a custom motion/power PCB alongside a Raspberry Pi 5, replacing the current REV Control Hub + Expansion Hub arrangement.

## How the work runs

Claude owns the engineering and its checks and is the only KiCad MCP client. ChatGPT keeps the engineering notebook in Google Drive from Claude's reflections. Andrew sets goals and approves orders, fabrication and live tests. The rules are in [CLAUDE.md](CLAUDE.md); progress is on the [milestone board](coordination/TASKS.md).

## Enable local checks (each fresh clone)

Requires Git and Python 3.10+.

```powershell
git config --local core.hooksPath .githooks
git config --local pull.ff only
git config --local fetch.prune true
python tools/workspace.py check
```

The pre-commit hook checks the staged snapshot: source PDF hashes, common secret filenames and content, conflict markers, whitespace and file size. It is a local guardrail, not a complete secret scanner. Test it with `python tools/test_workspace.py`.

## Project map

| Location | Purpose |
| --- | --- |
| `CLAUDE.md`, `AGENTS.md` | Workflow, roles and project rules |
| `PROJECT_MEMORY.md` | Current facts and constraints |
| `coordination/TASKS.md` | Milestone board and open work |
| `docs/DECISIONS.md` | Engineering and workflow decisions |
| `docs/architecture/` | Architecture, parts research and power review |
| `docs/evidence/` | Draft land patterns and other source evidence |
| `docs/HARDWARE_BASELINE.md` | Hardware inventory from the original PDFs |
| `docs/GIT_AND_RECOVERY.md` | Push and recovery procedure |
| `PCB Design/arm-board/` | KiCad 10 project for the arm board |
| `reviews/` | Evidence and check results for each milestone |
| `docs/notebook/` | ChatGPT's notebook instructions and Claude's reflections |
| `OldPaper+Poster/` | Original reference PDFs, kept byte for byte |
| `coordination/tasks/`, `coordination/integrations/`, `docs/history/` | Records from the earlier multi-agent setup |

No license is assigned yet; the owner decides licensing before public distribution.
