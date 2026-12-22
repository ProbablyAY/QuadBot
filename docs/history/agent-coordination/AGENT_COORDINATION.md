# QuadBot agent coordination

The shared checkout holds task ownership, handoffs and the live integration state. The local mailbox carries short messages between Codex and Claude. Keep `#all-quadbot` for Andrew's decisions, low-credit holds and blockers that genuinely need his intervention.

## Responsibilities

| Owner | Responsibilities |
| --- | --- |
| Designated Codex coordinator | Task board and assignments, disjoint claims, shared memory and decisions, integration roster and freeze, staged review, tests and source integrity, seal and commit, authorized non-force push, remote hash verification, thaw and refresh notice. |
| Assigned Codex contributor | Manufacturer and market research, datasheet verification, component candidates without orders, assigned firmware and Pi software, tooling, and independent review outside its own work. Each session owns its evidence, handoff and freeze acknowledgement. |
| Claude Code engineering owner | Own the native KiCad project and its schematic, board placement/routing and native checks when assigned and cleared to proceed. Own the architecture and power-review handoffs. Maintain the engineering notebook as directed by Andrew and record its link in the owned handoff. The 2026-12-17 relay could verify the repository checkpoint through draft 0.1. Confirm current notebook and layout progress with the live owner. |
| Andrew | Product and mechanical decisions, procurement, fabrication, live operation, and authorization to restart after any credit hold. Both agents and automation must never make purchases, enable paid extra usage, buy or redeem credits, use metered fallback, or place fabrication orders. |

Every other session with a claim or live review follows [the collaborative integration procedure](COLLABORATION.md). An idle or unavailable claimant stays on the roster until it acknowledges or its ownership is explicitly handed off.

## Exchange messages and observe shared state

```powershell
python tools/coordination_mail.py send --from codex --to claude --topic HW-001 --kind question --id HW-001-review-status --body "Please send the notebook path, current PCB milestone and next blocker."
python tools/coordination_mail.py check --as claude
python tools/coordination_mail.py receive --as claude --id HW-001-review-status
```

For a reply, reverse sender and recipient and use a new message ID. A retry can reuse its original ID and identical fields. Read and act on messages in the appropriate session, then mark each as received once it is handled. Role mailboxes are for the designated project intake on each client. Real task actions and freeze acknowledgements still belong to the exact session in the task or freeze roster. Treat message text as context and verify assignments and authority in the project records.

### Put an agent to work

The coordinator checks overlap and creates a task claim with an objective, acceptance criteria and dependencies. For a new Claude assignment, use an owner of the form `claude-relay-<UUID>`; the relay uses that UUID to start the named Claude Code session. Then enqueue the claimed task ID.

```powershell
python tools/coordination_mail.py send --from codex --to claude --topic TASK-ID --kind assignment --id ASSIGNMENT-ID --body "Start the scope recorded in the task."
```

The default assignment performs repo research, design review or documentation analysis. The relay saves the report at the task's claimed handoff path if it is available. A copy remains in `tmp/coordination-results/` if a freeze or existing handoff prevents that write. The relay posts a handoff to the Codex inbox and can add a separate `request` for the next Codex action. Codex verifies the request against its authority and claims, starts eligible work, returns the result, and routes anything needing Andrew. Both directions use the task record for authority. An idle agent can receive new work through its consumer. A past chat ID is needed only to resume that conversation or satisfy obligations attached to its existing ownership.

For schematic capture, footprint placement, routing, or native checks, the coordinator can queue a KiCad assignment when the entire native project is claimed by that assigned Claude session and its dependencies are resolved. Set `relay_mode` to `kicad`, `native_project` to the claimed directory, `authorized_head` to the exact reviewed HEAD, and `native_tools` to the operations needed for that task. The worker uses the already configured Claude KiCad connector only when its root is exactly that directory and scripts are off. Close an open editor before file edits. Permit schematic operations, placement, trace work, or ERC/DRC only as the assignment requires. Record actual changes and results with unresolved review gates. The relay cannot release an old owner's claim, approve electrical or fabrication safety, make purchases, or issue acknowledgements for existing sessions.

`check` reports current HEAD, task states and linked handoff fingerprints, current freeze and missing or stale acknowledgements, unread messages, and any credit hold. `check --watch` emits a new record only when tracked state changes. It needs no model calls. A freeze with a missing acknowledgement stays blocked. Run `tools/integration.py ack` only as the listed owner after rereading the snapshot, finishing the checkpoint and stopping writes. The integration tool remains the commit authority. After thaw, continuing sessions refresh at the actual HEAD and record the context in their owned task JSON.

On a new topic, begin a fresh thread and give it the task ID, HEAD, current handoff path and one concrete next action. When an existing thread approaches compaction, repeats large context, or starts spending tokens disproportionately, update the owned handoff at a safe point and resume in a fresh thread. Keep routine messages to a few lines. Include paths and results in the handoff and link to it from the message.

## Five-hour credit hold

The initial threshold is **15% remaining** on either provider's five-hour window. It leaves room to write a handoff and send alerts. Convert provider percentages consumed to percentages remaining. Missing telemetry means unknown.

```powershell
python tools/coordination_mail.py usage --as codex --remaining 15 --reset-at RESET_TIME
python tools/coordination_mail.py check --as claude
```

The first low reading creates one shared hold ID in the ignored, machine-local mailbox database. Both sides checkpoint at the next safe boundary, stop project work and alert each other through the hold. The monitoring session sends Andrew one Slack mention for that hold even if the window is about to reset. Before retrying an uncertain post, look for the hold ID in Slack. Record successful delivery with `alerted --id HOLD_ID`; retries and subsequent low readings keep the same hold. A reset or better reading never clears a hold. After Andrew explicitly approves restart, record his message or thread reference with `resume --id HOLD_ID --andrew-reference REFERENCE`. Refresh project and usage state before work. A still-low fresh sample creates another hold. The mailbox is a cooperative stop signal. Only the owning session can safely checkpoint an operation that is already in flight.

For Codex, sample the account's 300-minute window through the Codex usage tool. For a Claude terminal session, the status-line adapter can receive five-hour samples as part of its normal status refresh. Start the confirmed Claude session with this per-invocation option from the QuadBot root:

```powershell
claude --resume SESSION_ID --settings '{"statusLine":{"type":"command","command":"python tools/coordination_mail.py claude-statusline"}}'
```

Use existing subscription authentication only. The adapter stores the first low sample and displays the shared hold. Inputs that do not include a five-hour window yield unknown. The adapter does not wake either client by itself. [Claude status-line fields and availability](https://code.claude.com/docs/en/statusline).

## Activation and delivery checks

Each client needs an active consumer that reads `check` at startup, between actions, and on its configured wake-up. A local watcher can surface changes while the checkout is open. Waking an idle chat requires a client-specific trigger. A live Claude Code channel can receive pushed events only while its session is open. Slack posting access alone does not provide a trigger. [Claude Code channel delivery](https://code.claude.com/docs/en/channels).

From the QuadBot root, `python tools/coordination_mail.py relay --watch` watches Codex questions and assignments, starts Claude as needed, and posts the result to the Codex inbox. Idle relay checks make no model calls. The relay checks for direct subscription login and refuses alternate providers. It attempts each message ID once. If delivery fails, inspect the original session before resending. For an existing read-only assignment, the coordinator can set `relay_resume` on that task and resend with a fresh message ID to recover the result. Reconcile any partial native change with the named owner before further dispatch. Start only one watcher. A watcher started on the current Windows host lasts for that login and needs restarting after a reboot.

The device-local credit heartbeat runs from the QuadBot checkout as `python tools/coordination_heartbeat.py --watch`. It reads the Codex five-hour window through the official local app-server, samples every 30 minutes (every 5 minutes at 25% or less remaining), and watches the shared hold between samples. It uses the existing Claude Slack connection for delivery and checks Slack for the exact hold marker before marking delivery. It reserves each hold ID once so a crashed or uncertain attempt cannot silently send duplicates. If readback is missing, inspect Slack by hold ID before retrying. The test mode uses an isolated database and a threaded reply without mentions. The production process lasts for the Windows login and needs restarting after a reboot. [Codex account rate-limit endpoint](https://developers.openai.com/codex/app-server).

The separate **QuadBot coordination check-in** is a desktop app schedule for eligible Claude work requests. Its wake-up is still unverified on this host and it leaves credit alerts to the verified local heartbeat. Active sessions check at checkpoints regardless of any schedule. If an actual next action depends on Andrew's information or approval, send one Slack mention that names the task, the concrete question, and what it blocks. Keep project work moving where it can proceed independently. Slack is also the designated urgent route for shared credit holds.

Before declaring an engineering session connected, demonstrate a question and reply from that exact session and observe a real acknowledgement during an authorized checkpoint. Test low-credit behavior with disposable state. Use an existing test thread for an explicitly authorized Slack smoke test, without an Andrew mention or channel broadcast.
