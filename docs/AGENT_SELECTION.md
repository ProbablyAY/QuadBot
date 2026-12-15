# Choosing an agent for QuadBot

Research checked: 2026-12-14. Maintainer: current coordinator. Both Codex and Claude Code must consult this guide at every task intake. Recheck official sources when available models/tools change, guidance conflicts, or this review is over 30 days old; no background updates are scheduled. Do not silently overwrite project results with vendor marketing.

## Recommendation to give Andrew

Use one short statement: "Recommended: <client and model class> for <reason>. This session: <actual model or unknown>; <can proceed / suggest a handoff and why>." Avoid repeating a long comparison on routine follow-ups. Record this in task JSON under `routing` (client, actual_model, recommendation, reason, checked_date). Do not guess another session's model or availability. Recommendation does not authorize launching agents, spending, changing a selected model or transferring an existing claim. Honor Andrew's chosen client unless a real capability or safety constraint blocks it.

Codex and Claude Code are agent clients, not single fixed models. Model, reasoning effort, repository context, tools, verification and the particular task all matter. The sources below describe each vendor's own tools; they do not establish a controlled head-to-head winner for this robot. We have no QuadBot comparison results yet. The split below is a provisional workflow choice, not a claim that Claude is an electronics specialist or that Codex alone can write firmware.

## Practical project split

| Work | Default lead | Why / second check |
| --- | --- | --- |
| Shared protocols, task integration, Git and coordination tooling | Codex coordinator | Continuity with the existing repository coordinator; Claude can review. Coordinator role can transfer explicitly. |
| Firmware, Pi services, communication protocols, build tools, tests and debugging | Codex; everyday coding model for bounded changes, stronger reasoning model for difficult multi-file failures | Fits software engineering workflows; validate with meaningful tests. Claude is also suitable when it has the needed tools/context; independent review is useful for watchdogs and actuator-disable paths. |
| Datasheet comparison, requirements synthesis, architecture alternatives and failure-mode review | Either capable reasoning model; provisionally Claude as a separately assigned researcher/reviewer when Codex implements | Diversity of review and disjoint ownership, not proven Claude hardware superiority. Cite manufacturer sources, units and operating conditions; coordinator integrates accepted findings. |
| Circuit calculations, power budgets, regulator/driver selection | Either capable reasoning model with source access and reproducible calculations | Exact components and measured loads govern correctness. Have the other client check assumptions/calculations when available; Andrew/qualified reviewer approves safety-critical conclusions. |
| KiCad schematic/PCB edits and ERC/DRC | Whichever client has the validated KiCad integration and task claim | Tool access and native-file validation decide readiness. One owner for the entire native project. Neither model currently has a validated project-local KiCad connection; MCP-001 is pending. |
| Mechanical V5 CAD, envelope and manufacturing decisions | Andrew | Either agent may assist calculations/documentation within an assigned scope; mechanical ownership stays with Andrew. |
| Electrical/manufacturing sign-off, purchases, flashing and live operation | Andrew / appropriately qualified human reviewer | Neither model substitutes for verification or owner authorization. Cross-model review does not certify safety. |
| Simple documentation or repetitive extraction | Either available client with an efficient model | Prefer continuity, complete evidence and low overhead; do not transfer tasks just for branding. |

## Model class within each client

- OpenAI's current model guide recommends GPT-6.2 Sol for everyday coding/work and GPT-6.3 Astra for demanding code/research when available. These are dated vendor recommendations, not verification of Andrew's installed models or account access. Start at the model's default effort and increase for difficult analysis as appropriate.
- Claude Code's model guide describes Opus for complex multi-step work, Sonnet for lighter bounded tasks, and Haiku for simple fast tasks. Aliases resolve differently across providers and over time. Inspect `/model` and record the actual resolved model if available; otherwise record unknown. Do not pin a guessed version here.
- For a difficult architecture or safety analysis, choose an available strong reasoning model in either client and obtain independent evidence-based review. For a narrow verified edit, an efficient coding model is generally appropriate. A specific user model choice takes precedence.

## Improve these defaults with project evidence

When the choice matters, compare independent outputs against the same frozen inputs and acceptance criteria, without overlapping edits. Record exact models/effort, source/tool access, correctness, defects found by review, test/ERC/DRC results, owner corrections, elapsed time and cost if actually known in the task handoff. Never invent measurements. Change this table only after coordinator review of recorded results. Availability or the ability to run a real check outweighs an unsupported brand preference.

## Sources and limits

1. [OpenAI model guidance](https://developers.openai.com/codex/models), accessed 2026-12-14: supports the OpenAI model-class guidance above, not a Claude comparison.
2. [Claude Code model configuration](https://code.claude.com/docs/en/model-config), accessed 2026-12-14: supports model aliases and task-complexity guidance, not a Codex comparison.
3. [OpenAI shared instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) and [Claude Code memory/imports](https://code.claude.com/docs/en/memory), accessed 2026-12-14: support shared project guidance loading. Instruction files guide behavior; they do not guarantee compliance.

Unknown: installed Claude model/version and account limits, comparative QuadBot task performance, and validated KiCad tool availability. No source reviewed establishes a best model for QuadBot motor electronics, deterministic control or PCB manufacturing.
