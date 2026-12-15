# KiCad MCP integration task plan

Status: planned, not configured. No native KiCad project or known installed KiCad/agent versions were supplied at intake. Do not invent an MCP server name or install an unreviewed bridge.

## MCP-001 acceptance criteria

1. Read-only inspect installed KiCad, Codex and Claude Code versions and available native/CLI/API capabilities. Consult current official documentation and the actual candidate implementation before selecting a server; support can vary by release.
2. Compare candidate MCP server source, maintenance, license, transport, dependency/runtime needs, supported operations, network exposure and file/process permissions. Record exact source URL and pinned revision/version. Distinguish read-only inspection from arbitrary script execution and native design mutation.
3. Keep installation and configuration within QuadBot. Credentials go in ignored local config/environment with redacted example files only. Do not edit global profiles, enable broad filesystem access or expose an unauthenticated listener. If an agent cannot support repository-local configuration, report the constraint before changing anything outside the folder.
4. Connect each client separately. Codex/Claude must follow the same task claims and KiCad project ownership protocol; a shared server does not grant concurrent editing rights.
5. Use a disposable KiCad project under `tmp/` with outputs disabled. Verify project discovery/read, one reversible edit, save/reopen consistency, error reporting and path scope. Verify read-only behavior if advertised; record any permissions that cannot actually be restricted.
6. Document exact reproducible setup, versions, launch/stop procedure, config templates, limitations and removal procedure. Run ERC/DRC if the server claims those capabilities. Require separate assignment before editing the real board.

No actuator hardware access or firmware flashing is part of this integration task. Do not imply that MCP guarantees safe edits or replaces engineering review.
