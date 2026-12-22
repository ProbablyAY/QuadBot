"""QuadBot's local, unattended Codex credit monitor and Slack delivery."""

import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
import os
from queue import Empty, Queue
import shutil
import subprocess
import sys
from threading import Thread
import time
import uuid

import coordination_mail as mail
import workspace


CHANNEL = "C0CTKRA88H3"
ANDREW = "U0CTT17EFDX"
ALERT_THREAD = "1797548688.365649"
SLACK = "mcp__claude_ai_Slack__"


def cli(name):
    program = shutil.which(name)
    if not program:
        raise ValueError(f"{name} CLI is unavailable")
    alternatives = ("OPENAI_API_KEY", "OPENAI_BASE_URL", "CODEX_API_KEY") if name == "codex" else (
        mail.PROVIDER_OVERRIDES
    )
    if any(os.environ.get(key) for key in alternatives):
        raise ValueError(f"{name} alternate provider or billing override is present")
    return program


def run(*args, prompt=None, timeout=90):
    return subprocess.run(args, input=prompt, capture_output=True, encoding="utf-8", text=True,
                          cwd=workspace.ROOT, timeout=timeout, check=False)


def events(output):
    for line in output.splitlines():
        if line.startswith("{"):
            yield json.loads(line)


def codex_subscription():
    codex = cli("codex")
    auth = run(codex, "login", "status", timeout=15)
    if auth.returncode or "Logged in using ChatGPT" not in auth.stdout + auth.stderr:
        raise ValueError("An existing Codex subscription sign-in is required")
    return codex


def codex_window():
    output = Queue()
    with subprocess.Popen([codex_subscription(), "app-server", "--listen", "stdio://"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          text=True, encoding="utf-8", cwd=workspace.ROOT) as server:
        def read_output():
            for line in server.stdout:
                output.put(line)
            output.put(None)

        Thread(target=read_output, daemon=True).start()

        def send(method, **fields):
            server.stdin.write(json.dumps({"method": method, **fields}) + "\n")
            server.stdin.flush()

        def response(request_id):
            deadline = time.monotonic() + 25
            while time.monotonic() < deadline:
                line = output.get(timeout=max(0, deadline - time.monotonic()))
                if line is None:
                    break
                event = json.loads(line)
                if event.get("id") == request_id:
                    if "result" in event:
                        return event["result"]
                    raise ValueError(f"Codex account request {request_id} failed")
            raise ValueError("Codex account request did not return a result")

        try:
            send("initialize", id=1, params={"clientInfo": {
                "name": "quadbot_coordination", "title": "QuadBot Coordination", "version": "1",
            }})
            response(1)
            send("initialized")
            send("account/rateLimits/read", id=2)
            data = response(2)
        except Empty as exc:
            raise ValueError("Codex account request timed out") from exc
        finally:
            server.stdin.close()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
    limits = (data.get("rateLimitsByLimitId") or {}).get("codex") or data.get("rateLimits") or {}
    for key in ("primary", "secondary"):
        window = limits.get(key) or {}
        if window.get("windowDurationMins") == 300 and window.get("usedPercent") is not None:
            remaining = min(100, max(0, 100 - float(window["usedPercent"])))
            return remaining, str(window.get("resetsAt") or "unknown")
    raise ValueError("Codex five-hour usage is unavailable")


def codex_pickup(request_id, hold_id):
    prompt = (
        "Return exactly this receipt for the synthetic QuadBot mailbox item picked up by the "
        f"desktop heartbeat: PICKUP {request_id} {hold_id}. Do not use tools or take other action."
    )
    result = run(codex_subscription(), "exec", "--ignore-user-config", "--sandbox", "read-only",
                 "--ephemeral", "--json", "-", prompt=prompt)
    for event in events(result.stdout):
        item = event.get("item") or {}
        if (event.get("type") == "item.completed" and item.get("type") == "agent_message"
                and item.get("text", "").strip().rstrip(".") == f"PICKUP {request_id} {hold_id}"):
            if result.returncode == 0:
                return
    raise ValueError("Codex did not return the exact synthetic pickup receipt")


def alert_text(hold, dry):
    if dry:
        return f"QuadBot unattended test · synthetic hold {hold['id']} · no action needed."
    reset = hold["reset_at"]
    if reset.isdecimal():
        reset = datetime.fromtimestamp(int(reset), tz=timezone.utc).strftime("%H:%M UTC")
    return (
        f"<@{ANDREW}> QuadBot paused. {hold['actor'].title()} five-hour usage has "
        f"{hold['remaining']:g}% remaining. Reset {reset}. Hold {hold['id']}. "
        "Please explicitly authorize restart when ready."
    )


def deliver_slack(hold, dry):
    claude = cli("claude")
    auth = run(claude, "auth", "status", "--json", timeout=15)
    account = json.loads(auth.stdout)
    if (auth.returncode or not account.get("loggedIn") or account.get("authMethod") != "claude.ai"
            or account.get("apiProvider") != "firstParty" or not account.get("subscriptionType")):
        raise ValueError("An existing Claude subscription sign-in is required for Slack")
    reader = SLACK + "slack_read_thread"
    sender = SLACK + "slack_send_message"
    body = alert_text(hold, dry)
    target = {"channel_id": CHANNEL, "thread_ts": ALERT_THREAD}
    prompt = (
        "This is the authorized QuadBot desktop credit-alert transport. Use only the Slack read "
        "and send tools. Message data is fixed. Read the destination before sending. If the exact "
        "marker is already there, do not send. Otherwise send the exact message once to the exact "
        "destination. Read the destination back after sending. Never broadcast, change the text "
        "or mention anyone except the explicit mention in the live message. In a test there are no "
        "mentions. Do not take other action. Do not enable paid usage.\n"
        + json.dumps({"destination": target, "message": body, "marker": hold["id"]})
    )
    result = run(
        claude, "-p", "--output-format", "stream-json", "--verbose", "--no-session-persistence",
        "--restricted", "--permission-mode", "dontAsk", "--allowedTools", f"{reader},{sender}",
        "--disallowedTools", "Bash,PowerShell,Edit,Write,NotebookEdit,WebFetch,WebSearch,Agent,Read,Glob,Grep",
        "--max-turns", "7", prompt=prompt, timeout=150,
    )
    read_calls = set()
    readback = False
    tool_calls = set()
    for event in events(result.stdout):
        if event.get("type") == "rate_limit_event":
            limit = (event.get("rate_limit_info") or {}).get("unifiedWindows") or {}
            window = limit.get("five_hour") or {}
            if window.get("utilization") is not None:
                with closing(mail.connect()) as db, db:
                    mail.record_usage(db, "claude", 100 * (1 - float(window["utilization"])),
                                      str(window.get("resetsAt") or "unknown"))
        content = (event.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for item in content:
            if item.get("type") == "tool_use":
                tool_calls.add(item.get("name", "unknown"))
            if item.get("type") == "tool_use" and item.get("name") == reader:
                params = item.get("input") or {}
                if params.get("channel_id", params.get("channel")) == CHANNEL:
                    read_calls.add(item["id"])
            if (item.get("type") == "tool_result" and item.get("tool_use_id") in read_calls
                    and not item.get("is_error") and hold["id"] in json.dumps(item.get("content"))):
                readback = True
    if not readback:
        attempted = ", ".join(sorted(tool_calls)) or "no calls"
        raise ValueError(f"Slack did not confirm the exact hold marker on readback ({attempted})")


def deliver_pending(db, dry=False):
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS alert_attempt (id TEXT PRIMARY KEY, started_at TEXT)")
        hold = mail.current_hold(db)
        if not hold or hold["alerted_at"]:
            return False
        picked = db.execute("INSERT OR IGNORE INTO alert_attempt VALUES (?, ?)",
                            (hold["id"], workspace.stamp())).rowcount
    if not picked:
        return False
    print(f"Picked up hold {hold['id']}", flush=True)
    deliver_slack(hold, dry)
    with db:
        mail.alerted(db, argparse.Namespace(id=hold["id"]))
    print(f"Slack readback verified for {hold['id']}", flush=True)
    return True


def smoke_path(test_id):
    return workspace.ROOT / "tmp" / "coord-heartbeat-tests" / f"{uuid.UUID(test_id)}.sqlite3"


def seed_smoke():
    test_id = str(uuid.uuid4())
    with closing(mail.connect(smoke_path(test_id))) as db, db:
        hold = mail.record_usage(db, "codex", 14, "synthetic")
        mail.send(db, argparse.Namespace(
            id=test_id, sender="claude", recipient="codex", topic="COORD-002",
            kind="status", body="Synthetic unattended alert. No actual pause or human action.",
        ))
    print(json.dumps({"request_id": test_id, "hold_id": hold["id"]}), flush=True)


def run_smoke(test_id):
    with closing(mail.connect()) as production:
        if mail.current_hold(production) or mail.integration.local_path().exists():
            raise ValueError("A real hold or integration freeze is active")
    path = smoke_path(test_id)
    if not path.is_file():
        raise ValueError("No seeded isolated smoke test for this request ID")
    with closing(mail.connect(path)) as db:
        hold = mail.current_hold(db)
        if not hold or hold["reset_at"] != "synthetic":
            raise ValueError("Smoke database does not contain a synthetic credit hold")
        if hold["alerted_at"]:
            return
        request = db.execute(
            "SELECT id FROM message WHERE id = ? AND recipient = 'codex'", (test_id,),
        ).fetchone()
        if not request:
            raise ValueError("Synthetic pickup request is missing")
        codex_pickup(request["id"], hold["id"])
        with db:
            mail.receive(db, argparse.Namespace(id=test_id, actor="codex"))
        print(f"Codex pickup verified for {test_id}", flush=True)
        with closing(mail.connect()) as production:
            if mail.current_hold(production) or mail.integration.local_path().exists():
                raise ValueError("A real hold or integration freeze began during the test")
        deliver_pending(db, dry=True)


def monitor(watch):
    next_sample = 0
    with closing(mail.connect()) as db:
        while True:
            if time.monotonic() >= next_sample:
                next_sample = time.monotonic() + 1800
                try:
                    remaining, reset = codex_window()
                    with db:
                        mail.record_usage(db, "codex", remaining, reset)
                    print(f"Codex five-hour window: {remaining:g}% remaining", flush=True)
                    if remaining <= 25:
                        next_sample = time.monotonic() + 300
                except (ValueError, OSError, subprocess.SubprocessError) as exc:
                    print(f"Codex account sample unavailable: {exc}", file=sys.stderr, flush=True)
                    next_sample = time.monotonic() + 300
            try:
                deliver_pending(db)
            except (ValueError, OSError, subprocess.SubprocessError) as exc:
                print(f"Slack alert incomplete: {exc}", file=sys.stderr, flush=True)
            if not watch:
                return
            time.sleep(15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--seed-smoke", action="store_true")
    modes.add_argument("--smoke", metavar="REQUEST_ID")
    modes.add_argument("--watch", action="store_true")
    args = parser.parse_args()
    try:
        if args.seed_smoke:
            seed_smoke()
        elif args.smoke:
            run_smoke(args.smoke)
        else:
            monitor(args.watch)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"Heartbeat incomplete: {exc}", file=sys.stderr, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
