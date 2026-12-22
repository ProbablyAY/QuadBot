# Retired multi-agent coordination files

Archived on 2026-12-22, when Andrew made Claude the only builder (D-008). Nothing here is active and none of it should be run or followed.

| File | What it was |
| --- | --- |
| `COLLABORATION.md`, `AGENT_COORDINATION.md`, `AGENT_SELECTION.md`, `HANDOFF_TEMPLATE.md` | Claim, freeze, handoff and model-routing rules |
| `integration.py`, `test_integration.py` | Commit freeze and acknowledgement receipts |
| `coordination_mail.py` | Mail relay that could start Claude sessions |
| `coordination_heartbeat.py` | Codex credit sampling and Slack alerts |
| `ARCH-001_resume-here.md`, `ARCH-001_chatgpt-parts-research-brief.md` | One-time session handoffs |

The scripts import modules from `tools/` as they were at commit `a275446`. To run the old workflow again, check out that commit in a separate copy; do not restore single files.
