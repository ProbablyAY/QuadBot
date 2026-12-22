# QuadBot milestone board

Claude maintains this board and does the build work. ChatGPT reviews one bundle per milestone. Andrew carries bundles and findings and approves orders, fabrication and live tests. Rules: `CLAUDE.md`. Facts and decisions: `PROJECT_MEMORY.md`, `docs/DECISIONS.md`. Bundles: `reviews/`.

## Milestones

| Board | Architecture and part selection | Schematic complete | PCB and fabrication package | Bring-up |
| --- | --- | --- | --- | --- |
| Arm board (x4) | **Bundle ready** in `reviews/M1_architecture-and-parts`, waiting for ChatGPT | Draft 0.2 exists; not started as a milestone | Not started (board file is blank) | Not started |
| Hub board | In M1 at interface and power-entry level only | Not started | Not started | Not started |
| Charge module | Concept only, after the hub | Not started; needs qualified review first | Not started | Not started |

## Open work

| Item | Owner | Needed before |
| --- | --- | --- |
| Exact battery pack, and standard LiPo or LiHV | Andrew | Clamp threshold, main fuse and breaker freeze |
| Leg mass, drop height and gearing friction for the braking-energy check | Andrew | Brake resistor freeze |
| Replace the vendor DRV8245 and LM61460 footprints with ones drawn from the TI land patterns (drafts in `docs/evidence/footprints/`) | Claude | PCB milestone |
| Clean up the 16 off-grid stubs and the library-table warnings | Claude | Schematic milestone |
| Thermal estimate of two drivers and the servo buck on the real outline | Claude | PCB milestone |
| Encoder cable pin 1 and output type check with the cable unplugged | Andrew | First power |
| Qualified human electrical review (regeneration, breaker and fuse coordination, thermal, stop chain, charging) | Andrew arranges | Release of any power board |

## Duties taken over from the earlier agents

| Earlier duty | Where it lives now |
| --- | --- |
| Coordinator: task claims, commit freeze, acknowledgements | Retired. One builder, so nothing to coordinate. Pre-commit checks stay. |
| Coordinator: shared memory, decisions, Git publication | Claude; `CLAUDE.md` "Files and Git" |
| Research worker: parts, prices, datasheets | Claude, architecture milestone |
| Hardware worker: architecture, schematic, KiCad project | Claude |
| Worker cross-checks (driver logic, footprints, power path) | ChatGPT's milestone review; Claude reruns author checks first |
| Agent-to-agent mail relay and credit heartbeat | Retired; Andrew carries bundles and findings |

Records of the earlier tasks stay in `coordination/tasks/` and `coordination/integrations/`. They are history and no longer assign work.
