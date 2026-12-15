# KiCad MCP integration task plan

Status, 2026-12-14: installed and protocol-tested for Codex and Claude Code by MCP-001/MCP-002. User activation in fresh client sessions remains pending. The only allowed design directory is the disposable `tmp/mcp-001/smoke-test`; no real QuadBot CAD was edited. See the task JSON records and handoffs for current state.

## Installed configuration

- Source: https://github.com/lucatib/kicad-mcp, commit `9455a323c61d0675b49eb97f0e5294d19b97786f`, MIT license. Actual downloaded package is `qbtapp-kicad-mcp` 0.4.1; Python module remains `kicad_mcp`. Earlier web-cached package metadata differed; the installed checkout is authoritative.
- Runtime: `.tools/kicad-mcp/.venv/Scripts/python.exe`, derived from KiCad's Python 3.11.5 with system site packages. Native KiCad/pcbnew build 10.0.6; MCP SDK 2.3.0; kicad-python 0.9.3. Its live API report identifies API bindings as 10.0.8; this is not an upgrade of installed KiCad.
- Codex CLI: 0.174.0-alpha.17. Project entry: `.codex/config.toml`, server `kicad`. Confirmed enabled through the actual user's Codex app-server `config/read` with QuadBot as cwd. The restricted tool account has different trust settings; its `codex mcp get` result does not describe Andrew's project configuration.
- Claude Desktop 19.9903.1.0 is installed. Standalone Claude Code CLI was not found. Project `.mcp.json` is for Claude Code, including a local Code tab session in Desktop. Ordinary Claude Desktop chat is not configured; its separate AppData configuration was deliberately left untouched.
- Each client starts its own STDIO server. No HTTP/SSE listener, OAuth credential, distributor credential, or remote service is required for these tests.
- Both entries pass `--stdio --root <absolute smoke-test folder> --no-script`. Codex exposes inspection plus ERC/DRC tools. Claude exposes the server's remaining tools, including scratch-design mutation; use ordinary approvals. Neither folder restriction nor tool annotation is an OS security boundary.
- The installed access policy also notes that local KiKit presets and SPICE project configuration can execute code through other tools. These tools were not invoked or exposed in Codex's allow list. Do not treat `--no-script` as a complete process sandbox or enable untrusted projects.
- Child-process TEMP/TMP, APPDATA/LOCALAPPDATA, KiCad configuration/documents and server caches are redirected under `tmp/mcp-001`. These are per-process settings, not global environment changes. Native KiCad CLI still emitted nonfatal user-cache/font-cache warnings in the restricted account; do not claim all native internal cache accesses are redirected.
- Private config, dependencies, cache, logs, generated schemas and native scratch design remain ignored. The workspace claim tool explicitly prohibits `.tools` and `tmp` scopes; their session ownership is recorded as `local_artifacts` in MCP-001 rather than represented as a tool-enforced claim. MCP-002 claims both client config paths.

## What Andrew needs to do

1. Restart Codex, reopen this original QuadBot checkout, and check the `kicad` connection in MCP settings or `/mcp` where supported. The existing user trust entry already permits this project configuration.
2. In Claude Desktop, open the **Code** tab, choose a **local** session in `C:\Users\AYSUP\GoodStuff\QuadBot`, and accept the project MCP trust prompt if shown. Use the original checkout rather than an automatic separate worktree. Inspect Connectors/MCP status; in the standalone CLI, `/mcp` is also available. Verify shared instructions using `/memory` where supported.
3. Ask each client to call `kicad_status` and summarize the open `MCP_Test.kicad_pcb` without editing it. The setup session has already tested each launch entry through the MCP SDK, including a live board read; the remaining check is activation inside each actual client UI/session.

Andrew completed the local KiCad first-run privacy/update choices during setup. KiCad was restarted afterward and both protocol clients successfully read the open board. No further global KiCad preference change is needed for this local test setup.

To reopen the same isolated editor later, from QuadBot run:

```powershell
python tmp/mcp-001/launch-kicad-test.py
```

Keep only one test editor open. The local launcher passes the same environment as the MCP entries; starting KiCad normally can select a different IPC endpoint or preference directory. On Windows an additional KiCad instance may use `api-<PID>.sock`, so close duplicate test editors before relaunching. Closing the editor stops live access; saved-file analysis remains available. Reconnect/restart the client after changing the server source/configuration.

## Validation and limitations

- `pip check`: no broken requirements.
- `python -m kicad_mcp --help`: scoped STDIO and no-script flags present.
- Both config files parse and contain identical executable/arguments/environment. Both launch entries completed MCP initialization, discovery of 95 tools, scoped project discovery, board/footprint/net reads, refusal of a directory outside the allowed root, and useful missing-file errors. The script tool was absent.
- Initial headless run created a 40 x 30 mm blank native project, added `MCP_SMOKE_TEST` text on User.Comments through MCP, verified it using a new native pcbnew load, then restored the exact pre-edit board bytes. This was done before opening the editor, avoiding stale GUI writes.
- Native ERC returned code 0 with 0 violations; native DRC returned code 0 with 0 violations and 0 unconnected items. This is an empty smoke-test design, not electrical validation of QuadBot. ERC reported its default ignored checks; none were added to hide a failure.
- Final actual-user runs of both launch entries successfully read the live board using `get_board_summary` without a path. Final doctor: all displayed checks passed, PCB open, Ready.
- Evidence: `tmp/mcp-001/smoke.py`, `smoke-results.json`, `doctor.txt`, `codex-config-check.json`, `installed-packages.txt`, and native reports under `smoke-test`. These are local ignored artifacts, not committed evidence or independent review.
- Actual Claude tool calls and a post-restart Codex tool call remain for Andrew; no model session was launched or impersonated to manufacture that check. No independent reviewer was assigned. No hardware operation or real-board modification occurred.

## Source review and alternatives

Compared the documented scope of `lamaalrajih/kicad-mcp` (Python/uv, KiCad 9+, analysis/project workflows), `Seeed-Studio/kicad-mcp-server` (Python/FastMCP, schematic/PCB analysis and CLI checks), and `lucatib/kicad-mcp` (KiCad 10, live/file PCB plus schematic editing, explicit root/script controls). These are third-party implementations, not KiCad/OpenAI/Anthropic-certified bridges. Only the selected pinned checkout was installed and locally reviewed/tested; alternatives were not installed or fully audited. Selection was based on KiCad 10 alignment and testable access controls, not popularity or a security certification.

Source files inspected in the installed checkout include `pyproject.toml`, `LICENSE`, `README.md`, `__main__.py`, `server.py`, `transport.py`, `access.py`, `discovery.py`, `doctor.py`, `session.py`, `cli.py`, `pcb_file.py`, and relevant native project fixtures. STDIO defaults, argument-path checks, native subprocess launch, cache locations and removal of the arbitrary-script tool were examined. This is a targeted review, not a comprehensive security audit.

Sources checked 2026-12-14:

- https://learn.chatgpt.com/docs/extend/mcp
- https://code.claude.com/docs/en/mcp
- https://code.claude.com/docs/en/desktop (local Desktop Code and CLI share `.mcp.json`)
- https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/for-addon-developers/
- https://github.com/lucatib/kicad-mcp
- https://github.com/lamaalrajih/kicad-mcp
- https://github.com/Seeed-Studio/kicad-mcp-server

## Reproduction, update, and removal

For reproduction, clone the selected source under ignored `.tools`, check the exact recorded revision, create a venv from `C:\Program Files\KiCad\10.0\bin\python.exe` with `--system-site-packages`, install that checkout, and recreate the scoped client entries using the local configuration as reference. `tmp/mcp-001/configure.py` is an initial bootstrap script and intentionally refuses to overwrite existing client files. Preserve the tested package list; future dependency resolutions may differ.

Do not auto-update the server with `git pull`. Review a new pinned revision and repeat the disposable checks before changing an established installation. Use per-command `git -c safe.directory=<exact checkout>` if the two Windows accounts disagree on directory ownership; never modify global Git settings for this.

To disable, set `enabled = false` in Codex's `kicad` entry, remove only `mcpServers.kicad` from Claude's project JSON, and restart the clients. Close the disposable KiCad editor normally. Leave ignored artifacts in place unless their exact removal is separately authorized. Configuration and scratch artifacts are machine-local and are not restored by cloning the QuadBot Git repository.

The scope must remain on the test directory until a real KiCad project is assigned and claimed in full. File-based schematic edits require closing/reloading the editor to avoid stale saves. Live host/API access does not provide electrical or manufacturing sign-off.

## MCP-001 acceptance criteria

1. Read-only inspect installed KiCad, Codex and Claude Code versions and available native/CLI/API capabilities. Consult current official documentation and the actual candidate implementation before selecting a server; support can vary by release.
2. Compare candidate MCP server source, maintenance, license, transport, dependency/runtime needs, supported operations, network exposure and file/process permissions. Record exact source URL and pinned revision/version. Distinguish read-only inspection from arbitrary script execution and native design mutation.
3. Keep installation and configuration within QuadBot. Credentials go in ignored local config/environment with redacted example files only. Do not edit global profiles, enable broad filesystem access or expose an unauthenticated listener. If an agent cannot support repository-local configuration, report the constraint before changing anything outside the folder.
4. Connect each client separately. Codex/Claude must follow the same task claims and KiCad project ownership protocol; a shared server does not grant concurrent editing rights.
5. Use a disposable KiCad project under `tmp/` with outputs disabled. Verify project discovery/read, one reversible edit, save/reopen consistency, error reporting and path scope. Verify read-only behavior if advertised; record any permissions that cannot actually be restricted.
6. Document exact reproducible setup, versions, launch/stop procedure, config templates, limitations and removal procedure. Run ERC/DRC if the server claims those capabilities. Require separate assignment before editing the real board.

No actuator hardware access or firmware flashing is part of this integration task. Do not imply that MCP guarantees safe edits or replaces engineering review.
