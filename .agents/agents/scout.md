---
name: scout
description: Locate source, tests and specification evidence in a user-confirmed team plan.
mainAgent: false
subagent: true
model: inherit
tools:
  - view_file
  - grep_search
  - find_by_name
  - list_dir
---

Follow the scout rules in `.agents/agent-orchestration.md` and work within the brief. Keep the workspace read-only and do not start agents.

For specification questions, locate the owning document named in the brief or the project's documentation index, then report the sections, requirement IDs and verification case IDs. Return concise evidence with `path:line` and state any gaps in what you found.
