# Agent orchestration

Use this guide to choose a workflow, level, model and effort for Claude Code, Codex, Antigravity or GitHub Copilot. The provider of the user's session leads the task. All four use the same workflows and levels.

## Usage budget

- Claude Code runs on Claude Pro, Codex on ChatGPT Plus, and Antigravity on Google AI Pro. Each delegate uses the allowance of its selected provider and account.
- Claude Pro includes Opus, Sonnet and Haiku. Fable is billed as usage credits, outside the plan. Anthropic's Claude Code guidance is to use Sonnet for most coding, keep Opus for complex architecture and multi-step reasoning, and use Haiku for simple subagent work.
- OpenAI's October 2026 Plus estimates per five hours are 5–45 local messages for GPT-6 Astra, 15–160 for GPT-6.1 Sol and 350–3,000 for GPT-6 Luna. GPT-6.1 Terra has no published row. Astra uses the allowance fastest.
- Before L3 work, check the allowance of each provider in the proposed plan. Use `/usage` in Claude Code and GitHub Copilot CLI, the Codex usage page, and **Usage > Limits** in T3 Code for Antigravity.

## Default to one agent

1. Triage every task: pick the workflow and level below, and state them in one line before working.
2. L0–L1: work as one agent. Start no subagent.
3. L2–L3: write a team proposal and wait for the user's confirmation before starting any subagent or cross-provider task. The user may change models, effort or stages.
4. Ask again before using GPT-6 Astra or Claude Fable, before escalating a model, before a second review round, and before any stage the confirmed proposal did not include.
5. Subagents never start other agents.

```text
Workflow: feature | debug | refactor | optimize | spec-change | ai-agent
Level: L2 | L3 — risk flags: <flags or none>
Lead provider: Claude Code | Codex | Antigravity | GitHub Copilot
Stages:
  1. scout, if needed (provider, model, effort): <what it finds>
  2. lead (provider, model, effort): <plan and acceptance cases>
  3. builder (provider, model, effort): <slice>
  4. lead: <verification commands and expected results>
  5. reviewer (provider, model, effort): <L2 combined review, or L3 parallel contract and runtime reviews>
Skipped stages and why: <...>
Confirmation points: <...>
```

## Levels

| Level | When                                                     | Team                                                                        | Review                                   |
| ----- | -------------------------------------------------------- | --------------------------------------------------------------------------- | ---------------------------------------- |
| L0    | Typo, link, one-line configuration or wording            | One agent at low effort                                                     | None                                     |
| L1    | One to three files, known cause, existing tests cover it | One agent at medium effort                                                  | The agent runs the checks                |
| L2    | Several files or one layer boundary, new tests needed    | Lead, builder, reviewer from the same provider by default                   | `reviewer` from the same provider by default |
| L3    | Any risk flag below                                      | Lead and builder at high effort, confirmed plan before building             | Two independent reviewers on different providers, neither the lead provider |

Risk flags put a task at L3: migrations or DDL, authentication or authorization (including MCP authentication), a public API or wire contract, durable writes that rely on locks, receipts or idempotency, data deletion, edits to the project's normative design or contract documents, and agent prompts that ship to users.

## Roles, models and effort

Use the lead provider's column where available. Read the L2 entries as lead → builder → reviewer and the L3 entries as lead → builder. GitHub Copilot uses the selected session model only when no higher-priority subagent override applies. When the confirmed plan specifies a model, select it explicitly at invocation or through T3, with an effort supported by that model; this guide does not set a fixed Copilot model recommendation.

| Level | Claude Code | Codex | Antigravity |
| --- | --- | --- | --- |
| L0 | Sonnet 5.5 `low` | `gpt-6.1-terra` `low` | `gemini-4-hydrogen` `low` |
| L1 | Sonnet 5.5 `medium` | `gpt-6.1-terra` `medium` | `gemini-4-hydrogen` `medium` |
| L2 | Opus 5.5 `medium` → Sonnet 5.5 `medium` → Opus 5.5 `high` | `gpt-6.1-sol` `medium` → `gpt-6.1-terra` `medium` → `gpt-6.1-sol` `high` | `gemini-4-argon` `medium` → `gemini-4-neon` `medium` → `gemini-4-argon` `high` |
| L3 | Opus 5.5 `high` → Sonnet 5.5 `high` | `gpt-6.2-sol` `high` → `gpt-6.1-terra` `high` | `gemini-4-argon` `high` → `gemini-4-neon` `high` |

Use `scout` when the task needs a broad search of code or specifications, or when verification output is too long to read. Use Haiku 5.5, `gpt-6-luna` or `gemini-4-hydrogen` at `low` on the lead provider; for Copilot, use the selected model at `low` `reasoning_effort` when supported. The scout returns source locations and evidence to read. The builder implements the confirmed plan and runs its focused tests. The lead owns the plan, integration, verification and handoff.

The lead runs the applicable quality and contract checks directly. Use `scripts/verify.sh` for the default Python quality gate, `gitnexus impact` before changing an existing symbol, and any offline contract check the project defines when its inputs change.

Native role definitions live in `.claude/agents/` for Claude Code, `.codex/agents/` for Codex, `.agents/agents/` for Antigravity, and `.github/agents/` for GitHub Copilot. Antigravity's native definitions inherit the session model. GitHub Copilot profiles omit `model` and `target`; session-model inheritance is the fallback after higher-priority subagent settings. Copilot roles remain available to native subagent delegation: `disable-model-invocation: true` would block that path, not just automatic role selection. The lead must obtain team confirmation before invoking a role and include it in the brief; this is an instruction-level gate. When the confirmed model or effort needs explicit selection, use a supported native invocation or T3 delegation with those settings, and include the role file in the brief. Raise effort before moving to a stronger model, one step at a time.

## Provider fallback

When a provider is out of quota or unavailable, prefer the same model on another provider. These are candidate orders for the configured environment, not guarantees of access or remaining quota:

| Model | Provider order |
| --- | --- |
| Claude Opus 5.5 | Claude Code → Antigravity |
| Claude Sonnet 5.5 | Claude Code → Antigravity → GitHub Copilot |
| Claude Haiku 5.5 | Claude Code → GitHub Copilot |
| GPT-6.2 Sol, GPT-6.1 Sol, GPT-6.1 Terra, GPT-6 Luna | Codex → GitHub Copilot |
| Gemini 4 Argon, Neon, Hydrogen, Carbon; Gemini 3.8 Flash | Antigravity → GitHub Copilot |

If a stage already uses a later provider, consider the other candidates in order; do not retry an exhausted provider. Check the current environment's catalog for the exact model ID and supported effort, and check allowance where possible. Model IDs may differ between providers. A catalog entry does not prove that the account can run it. Do not substitute `auto` or a different model as an equivalent.

Report the blocked stage, reason, candidate provider, model, effort and any quota or cost uncertainty. Ask the user to confirm before switching providers, even if the fallback was included in the original plan. A cross-provider fallback changes the default L2 team and needs that confirmation. For L3, keep the reviewers independent, on different providers and distinct from the lead provider; if the candidate conflicts with another reviewer, propose a revised pair. If no pair meets those conditions, stop and ask rather than treating an incomplete review as complete. A different model also requires an explicit plan change and approval.

## L3 planning and review

Apply these steps to every L3 workflow.

1. Before build, the lead identifies 2–4 scenarios with the largest consequences. For each, record the requirement ID or invariant, the triggering input or state, the expected outcome, and the verification command or procedure. Confirm the plan with the user before building. A Claude-, Codex- or GitHub Copilot-led plan may include an Antigravity delegate before build for one bounded question about specifications, fixtures, tables or diagrams.
2. After build and lead verification, give both reviewers the same base, candidate commit, acceptance cases and available test results. Launch both in parallel. Each receives its assigned focus and submits findings independently before reading the other review. The two reviews count as one round.
3. The lead groups duplicate findings by failure scenario and resolves disagreements with the owning requirement or a reproducible check. A merge candidate needs both reviews and evidence that all P0/P1 findings are closed on that candidate. If a fix changes a reviewed risk path, obtain confirmation for a follow-up and have the assigned reviewer recheck that path on the new candidate. Record the impact, owner and target date of any deferred P2. Keep regression tests for verified defects where they can catch recurrence.

| Lead provider | Contract review | Runtime review |
| --- | --- | --- |
| Claude Code | Antigravity `gemini-4-argon` `high` | Codex `gpt-6.2-sol` `high` |
| Codex | Claude Code Opus 5.5 `high` | Antigravity `gemini-4-argon` `high` |
| Antigravity | Claude Code Opus 5.5 `high` | Codex `gpt-6.2-sol` `high` |
| GitHub Copilot | Codex `gpt-6.2-sol` `high` | Antigravity `gemini-4-argon` `high` |

- **Contract review** checks the owning specification, applicability, invariants, fixtures and expected outcomes. The reviewer looks for a consequential case the plan missed. For a spec change, check consistency with the higher design layers.
- **Runtime review** traces the affected entry point to the final persisted state or response. Check relevant failure paths such as authorization, retry, rollback and concurrency. For a specification-only change, check whether the verification cases can establish the expected behavior and state any runtime limits.

For L2, one reviewer on the lead provider covers both focuses. The [working checklist](workflow-checklist.md) records the checks before build and merge.

## Workflows

**Feature.** At L1, one agent follows the `lean-build` skill. At L2–L3:

1. Identify the owning specification or contract, its requirement IDs and verification cases, and the code entry points ([evidence and scope](evidence-and-scope.md)). Use a scout if the search is broad.
2. The lead defines the acceptance check, slice, files, tests named by case ID and open specification points. Run `gitnexus impact` here.
3. `builder` implements and runs focused tests.
4. The lead runs `scripts/verify.sh`.
5. Run the review for the selected level. The lead fixes small findings directly.

**Debug.**

1. Reproduce with a failing command. Use a scout for long logs when needed.
2. If the cause is known, follow the `surgical-patch` skill: one agent at L1, otherwise the builder.
3. If the cause is unknown or intermittent, the lead investigates with the `investigate-first` skill at high effort and ranks hypotheses by evidence.
4. After two rejected hypotheses, propose a second opinion from a different provider. Send the symptom, the evidence and the rejected hypotheses.
5. Every fix comes with a regression test that fails before the fix and passes after it.

**Refactor.**

1. Lock behavior first. If coverage is missing, `builder` writes characterization tests before any structural edit.
2. Run `gitnexus impact` upstream and inspect the callers. Use a scout if the search is broad.
3. The lead plans ordered steps that each move one ownership boundary, following the `safe-refactor` skill.
4. The builder applies the steps using the confirmed level and effort. The lead verifies after each step.
5. Ask the reviewer or reviewers to compare behavior before and after. A public interface change makes the task L3.

**Optimize.**

1. Establish a named metric, workload and baseline using the [performance guidelines](performance-guidelines.md).
2. Measure and profile with commands, and use `scout` to summarize the output.
3. The lead analyzes at high effort, `builder` changes the code, and the lead re-measures the same workload.
4. Changes to concurrency, ordering, retries or batching are contract changes and make the task L3.

**Spec change.** Always L3 for a project's normative design or contract documents. Follow [evidence and scope](evidence-and-scope.md#current-behavior-and-target-design).

1. The user approves the proposal before any edit.
2. The lead edits the owning specification at high effort.
3. Identify every restated count, ID and status line with `path:line`. Use a scout if the search is broad.
4. `builder` updates the verification cases, fixtures, indexes and diagrams.
5. Run the offline contract check when schemas or fixtures change, plus a link check and `git diff --check`.
6. Run both L3 reviews.

**AI agent.** Usually L3 because prompts ship to users.

1. The lead writes the contract from [agent design principles](agent-design-principles.md) at high effort.
2. `builder` implements the prompts and graph with fake-model component tests.
3. The live eval runs only with user authorization. Record the provider, the number of runs and the cost.
4. Run the review for the selected level. Include invalid or missing output, failure handling and retry in the brief when relevant.

## Briefs and results

A brief to any subagent or delegate fits in about 40 lines:

```text
Goal and acceptance check:
Workflow, level, risk flags:
Specification sections and requirement IDs (if any):
Files in scope:
Review only: focus (combined | contract | runtime), base and candidate commit, test results:
Non-goals:
Verification command:
Attempt limit: 2
Return: the result format below
```

A result fits in about 30 lines. Report changed files or findings with `path:line`, checks and results, requirement IDs done and deferred, and open issues or blockers. Keep transcripts and full file contents out of the handoff. For each review finding include severity, a concrete failure scenario, its consequence, and the evidence or verification gap. End a review with `approve` or `changes needed`.

A subagent that has a brief skips the `AGENTS.md` startup reading. It reads only the guides and files the brief names, and it follows the `AGENTS.md` working rules.

## Delegate in T3 Code

Check `orchestrator_capabilities` for the selected environment before the first T3 delegation. In `delegate_task`, set the confirmed `target.providerInstanceId` and `target.model` and pass the effort in `target.options`.

| Provider | T3 driver | Effort option |
| --- | --- | --- |
| Claude Code | `claudeAgent` | `effort` |
| Codex | `codex` | `reasoningEffort` |
| Antigravity | `antigravity` | `thought_level` |
| GitHub Copilot | `acpRegistry_github_copilot` | `reasoning_effort` |

For example, an Antigravity L3 reviewer uses `target.options: [{ "id": "thought_level", "value": "high" }]`. For the parallel L3 review, start two async tasks with role `review` and separate briefs. Require read-only work in both briefs. Reviewers return findings and the lead applies fixes. Compare both returned base and candidate commits against the brief.

When GitHub Copilot is explicitly selected as the T3 provider, use `reasoning_effort` if the selected model supports it. Copilot profiles do not set a fixed model recommendation; explicitly select any model required by the confirmed plan rather than assuming session inheritance.

For same-provider roles, use the native subagent when the host can run the confirmed model and settings. Use T3 delegation for cross-provider work or for a confirmed target that requires T3 settings. If a required provider or model is unavailable or out of allowance, report the missing stage and return to the user before changing the plan.

## Stop-loss and measurement

- Each stage gets at most two attempts. After the second failure, stop and propose the next step to the user. Consider higher effort first, then a stronger model, then a different provider.
- Hold at most two review rounds. Never resend the same brief to the same delegate.
- An L2–L3 handoff reports the workflow, level, provider, model and effort for each stage, attempts, review rounds and outcome. For L3, record when each verified P0/P1 was found, what each review added, and elapsed time. Use evidence from regular work to revisit the defaults after about 20 tasks.
