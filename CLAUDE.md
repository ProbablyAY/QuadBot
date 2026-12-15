# Claude Code entry point

Read and follow [AGENTS.md](AGENTS.md), then [PROJECT_MEMORY.md](PROJECT_MEMORY.md), [coordination/TASKS.md](coordination/TASKS.md) and [docs/COLLABORATION.md](docs/COLLABORATION.md).

These are the shared source of truth for Codex, Claude Code and ChatGPT. Follow the user's instructions first. Do not create a separate Claude-only project memory or duplicate shared protocols. Claude Code is initially an unassigned worker/reviewer; claim the assigned paths before editing. It must not commit or switch branches in this shared checkout while Codex is coordinator.

Keep MCP credentials and machine-local configuration out of Git. Repository-local KiCad integration remains pending the prerequisites in `docs/KICAD_MCP_PLAN.md`.
