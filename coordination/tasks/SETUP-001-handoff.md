# SETUP-001 handoff

- Owner/session: codex-coordinator-20261214.
- Objective: establish shared workspace safety, ownership, memory, hardware baseline and Git; push to the owner's remote.
- Changed paths: see SETUP-001.json scopes and initial commit diff. Original PDFs preserved in place; manifest records their initial hashes.
- Evidence: both PDFs' extracted text (12 pages total), visual checks of paper page 2 Figure 3 and the poster; hardware source references recorded in docs/HARDWARE_BASELINE.md.
- Validation: six focused guardrail tests passed; workspace check passed. Staged check and initial commit verification pending in this record until performed.
- Limitations: cooperative claims cannot stop arbitrary manual/editor writes or coordinate separate clones. Hooks require enablement per clone and are bypassable; no hosted protection or CI exists yet. Secret-pattern checks are limited, not exhaustive.
- Bootstrap: claim tool and protocols were created together before the tool could create its own task reservation; the initial coordinator had exclusive workspace ownership.
- Local-only dependencies: PDF extraction/rendering packages installed under ignored .tools/python; rendered/extracted files and test fixtures under ignored tmp/. No global package install or agent settings changes.
- Git/remote: initial commit pending verification. No remote URL supplied; nothing pushed or remotely backed up yet. Existing owner Git identity used without global changes.
- Next action: finish local commit, then obtain owner remote URL, inspect remote refs, push without force and verify remote hash. MCP remains planned, with no implementation or external configuration selected.
