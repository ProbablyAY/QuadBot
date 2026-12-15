# Claude Code entry point

The shared rules are imported below using Claude Code's file-import syntax:

@AGENTS.md

Read the current shared records named there before acting. Use `/memory` to verify this import loaded in your installed Claude Code version. Do not rely on this chat's previous context after a commit or protocol change.

These are the shared source of truth for Codex, Claude Code and ChatGPT. Follow the user's instructions first. Do not create a separate Claude-only project memory or duplicate shared protocols. Claude Code is initially an unassigned worker/reviewer; claim the assigned paths before editing. It must not commit or switch branches in this shared checkout while Codex is coordinator.

Keep MCP credentials and machine-local configuration out of Git. Repository-local KiCad integration remains pending the prerequisites in `docs/KICAD_MCP_PLAN.md`.
