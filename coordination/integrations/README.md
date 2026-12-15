# Integration receipts

`tools/integration.py seal` creates one JSON receipt per integration attempt. The coordinator stages it after sealing and commits it alongside the reviewed changes. Use unique IDs such as `INT-001`; never rewrite old receipts to authorize a new commit. See `docs/COLLABORATION.md` for the complete process and its limits. Machine-local freeze state belongs in ignored `.coordination/`, not this directory.
