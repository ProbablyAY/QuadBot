# PARTS-003 handoff — breaker and pack sourcing

- Owner/session: `codex-integration-20261214` (coordinator and follow-up parts researcher).
- Client/model/routing: Codex, `gpt-6-luna`. Recommended a capable reasoning model with manufacturer and live retailer access for current sourcing and architecture fit. This session can perform the work.
- Context: HEAD `ee8fd06a35ebe583f59972a4bf09df51d5dffdf8`, branch `main`; repository rules, memory, task board, selection guide, collaboration protocol, PARTS-002 records and architecture v0.6 reviewed. Workspace clean before this transfer. MCP smoke-test scope remains `tmp/mcp-001/smoke-test`.
- Objective: refresh the shortlist with suitable breaker and 3S pack options, including DC rating, interrupt rating where applicable, current price, stock and architecture fit.
- Ownership transfer: Andrew authorized transfer in chat. PARTS-002's original research record is retained as cancelled historical scope; its broader architecture/procurement dependencies remain documented. Only `docs/architecture/PARTS-001_parts-shortlist.md` is claimed by PARTS-003 (`codex-integration-20261214`).
- Changed paths so far: `coordination/tasks/PARTS-002.json`, `coordination/tasks/PARTS-003.json`, this handoff. Shortlist not yet edited.
- Initial research leads (15 Dec 2026): Blue Sea 187-series 40 A breaker, manufacturer specifies 48 VDC max and interrupt capacity 5,000 A at 14 VDC; current seller listing $97.66/in stock. PowerHobby 3S 11.1 V 5200 mAh 50C XT90 pack, manufacturer listing $54.99/in stock; approximate hard-case size 138 x 46 x 27.5 mm. Another seller listing $56.99 is out of stock. Sources and any further candidates must be captured in the shortlist with access date and links.
- Risks/limits: breaker maker says not to use as a switch with high inrush; advertised RC battery C rating is not a verified sustained robot-load rating. Validate pack voltage envelope and prospective fault current against system requirements; do not infer safety or fit from marketing claims.
- Validation: task claim release/reclaim confirmed by `python tools/workspace.py status`; no list changes or checks yet.
- Purchases, powered tests, fabrication and architecture edits are outside scope.
- Next: complete source checks, write the current options/fit/limitations into the shortlist, validate paths and report results here. Integration/commit requires coordinator freeze, real acknowledgements, seal and receipt.

## Completion update — 2026-12-15

- Changed paths: shortlist, PARTS-002 JSON/handoff (release record), PARTS-003 JSON/handoff.
- Evidence: manufacturer Blue Sea 7038 40 A, 48 VDC max, 5 kA at 14 VDC interrupt rating; Fisheries Supply $109.14 / 4 listed in stock and PKYS $97.95 with conflicting page stock indication. TE W23-X1A1G-40 40 A/50 VDC part active but exact interrupt rating/live stock unverified; old Mouser catalog $25.17. PowerHobby PHB3S520050CXT90 $54.99/in stock at maker, same UPC out of stock at RPP Hobby, nominal 3S 5200 mAh, seller C-rate and dimensions caveats recorded. PowerHobby 75C XT90 variant listed $64.99/in stock with exact dimensions unverified; Helios RC alternative $69 sold out.
- Recommendation: Blue Sea 7038 is the clearest current 40 A breaker candidate, not an approved routine high-inrush switch. PowerHobby 5200 XT90 remains a conditional fit/price lead only. Peak current/fault current, breaker/fuse curves, sustained pack load, charge limits and mechanical envelope remain dependencies.
- Validation: `python tools/workspace.py check` PASS; `git diff --check` PASS (line-ending warning only). No hardware, purchase or architecture action.
- State: active; shortlist edit complete and awaiting coordinator review/integration. Not independently reviewed, committed or pushed.
