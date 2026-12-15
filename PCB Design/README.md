# PCB design area

No native KiCad project exists yet. Create a named project directory here after verified hardware requirements and architecture review. Keep symbols/footprints and their licenses local and versioned so another machine can reproduce the design.

One task owns an entire project during native edits, including schematic, PCB, project settings and libraries. No concurrent GUI/MCP writes. Use project-relative paths. Manufacturing outputs require a reviewed source commit, ERC/DRC results and owner release approval; see `../docs/GIT_AND_RECOVERY.md`.
