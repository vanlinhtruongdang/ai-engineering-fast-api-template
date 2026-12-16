# Working checklist

Use this sequence for implementation and final handoff. Subject-specific rules live in the other `.agents/` guides; this checklist ties them to the task flow.

## Before editing

1. Follow the startup in `AGENTS.md`: read the guide map and GitNexus rules, run `git status --short`, then read the matching guides.
2. Define the requested outcome, acceptance condition, and affected files. Identify the source of truth for each public contract. Separate verified facts from assumptions and decisions.
   When a specification owns the behavior, read it with its verification cases and diagram guide, list the requirement IDs in scope, and note any open point before planning code.
3. Trace the current flow through entry point, callers, schemas, settings, tests, and deployment configuration as needed. Before editing an existing function, class, or method, refresh a stale GitNexus index and run upstream impact analysis.
4. Confirm that new infrastructure, dependencies, options, or extension code have a current consumer. Preserve out-of-scope work and secret-bearing files.
5. For L3, use [agent orchestration](agent-orchestration.md#l3-planning-and-review) to record 2–4 high-consequence cases and get the user's confirmation of the build plan and both review assignments.
6. For L2–L3, write the [context pack](agent-orchestration.md#decomposition) and the slice plan with owned files before the first build brief. When the workflow has a tests phase, read each test's assertions against its case and record its expected failure before the implement phase starts; other workflows use the evidence named in [Decomposition](agent-orchestration.md#decomposition).

## While editing

- Change the layer that owns the invariant. Keep validation, authorization, errors, and data-loss protection intact.
- Update affected callers, tests, fixtures, configuration, documentation, and examples as one contract change. Avoid broad formatting or unrelated cleanup.
- For agent work, define input, output, failure, permission, and audit contracts before prompt text. For diagrams, deliver the editable source, reading guide, screenshot, and references together.
- When a specification owns the behavior, use its names for tables, columns, states, roles, error codes and fields. Stop and ask when the code needs a decision the specification does not make. Do not invent a rule, simplify an invariant or change the specification to fit the code.
- If a new finding expands the task, explain the reason and recheck scope and impact before editing more files.

## Before finishing

1. Review the working-tree diff and `git status --short`. Before relying on a subagent's claim, open its `path:line` or rerun its command. Check links, commands, examples, and claims in changed documentation against their sources.
2. Run the smallest checks that cover the actual change. For Python changes, `scripts/verify.sh` is the default gate; use the lane-specific scripts when the feature requires more. Documentation-only edits need link/claim review and `git diff --check`; do not describe them as runtime-tested.
3. Record any relevant benchmark with its workload if performance was changed. Recheck public docs when API or settings contracts changed.
4. Report the completed artifact or behavior, evidence, and material unverified boundary. Do not claim broader verification than was run. For specification-owned work, also list the requirement IDs implemented and deferred, and any gap between the specification and the code.
5. If committing, stage only task files, inspect the staged diff, run `gitnexus detect_changes --repo fastapi_template --scope staged`, then refresh the index after the commit.

## Before merging

Steps 1 and 2 do not apply to the promotion from `dev` to `main`, which the [pull request review loop](agent-orchestration.md#pull-request-review-loop) exempts.

1. Run the [pull request review loop](agent-orchestration.md#pull-request-review-loop), up to three rounds with one pull request comment per round. Give the two independent reviewers, on two providers other than the lead, the same base, candidate commit, acceptance cases and test results, with one reviewing the contract and one reviewing runtime behavior or its verification cases.
2. Confirm both reviews are in, P0/P1 closure is verified on the merge candidate, and affected risk paths were rechecked after fixes. List unfixed P2 notes in the round comment; they do not block the merge. See [L3 planning and review](agent-orchestration.md#l3-planning-and-review).
3. For user-visible behavior, record the [demo clips](demo-clips.md) on the merge candidate and attach them to the pull request.

For container changes, preserve non-root runtime, avoid baking secrets into images, and review the affected development, staging, and production Compose files. Add an environment-specific value only when the runtime contract needs it.
