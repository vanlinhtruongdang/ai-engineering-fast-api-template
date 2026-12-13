# Agent orchestration

Use this guide to choose a workflow, level, model and effort for Claude Code, Codex, Antigravity or GitHub Copilot. The provider of the user's session leads the task. All four use the same workflows and levels.

## Usage budget

- Claude Code runs on Claude Pro, Codex on ChatGPT Plus, and Antigravity on Google AI Pro. Each delegate uses the allowance of its selected provider and account.
- Claude Pro includes Opus, Sonnet and Haiku. Fable is billed as usage credits, outside the plan. Anthropic's Claude Code guidance is to use Sonnet for most coding, keep Opus for complex architecture and multi-step reasoning, and use Haiku for simple subagent work.
- OpenAI's October 2026 Plus estimates per five hours are 5–45 local messages for GPT-6 Astra, 15–160 for GPT-6.1 Sol and 350–3,000 for GPT-6 Luna. These rows cover earlier versions than the Astra and Sol models in the table below, so check the Codex usage page for the current allowance. Astra uses it fastest.
- Before L3 work, check the allowance of each provider in the proposed plan. Use `/usage` in Claude Code and GitHub Copilot CLI, the Codex usage page, and **Usage > Limits** in T3 Code for Antigravity.

## Default to one agent

1. Triage every task: pick the workflow and level below, and state them in one line before working.
2. L0–L1: work as one agent. Start no subagent except the reviewers in the [pull request review loop](#pull-request-review-loop).
3. L2–L3: split the work as described in [Decomposition](#decomposition), write a team proposal and wait for the user's confirmation before starting any subagent or cross-provider task other than those reviewers. The user may change models, effort or stages.
4. Ask again before using Claude Fable, before escalating a model, before a review round beyond the three in the [pull request review loop](#pull-request-review-loop), and before any stage the confirmed proposal did not include.
5. Subagents never start other agents.

```text
Workflow: feature | debug | refactor | optimize | spec-change | ai-agent
Level: L2 | L3 — risk flags: <flags or none>
Lead provider: Claude Code | Codex | Antigravity | GitHub Copilot
Stages:
  1. scouts, if needed (provider, model, effort): <one line per question>
  2. lead (provider, model, effort): <context pack, acceptance cases, slices with owned files>
  3. builder, tests phase (provider, model, effort): <case IDs → test files>
  4. builder, implement phase (provider, model, effort): <one line per slice: owned files, acceptance check, order>
  5. lead: <verification commands and expected results>
  6. reviewers (provider, model, effort): <parallel contract and runtime reviews>
Skipped stages and why: <...>
Confirmation points: <...>
```

## Levels

| Level | When                                                     | Team                                                                        | Review                                   |
| ----- | -------------------------------------------------------- | --------------------------------------------------------------------------- | ---------------------------------------- |
| L0    | Typo, link, one-line configuration or wording            | One agent at low effort                                                     | Two independent reviewers on different providers, neither the lead provider |
| L1    | One to three files, known cause, existing tests cover it | One agent at medium effort                                                  | The agent runs the checks, then two independent reviewers as at L0 |
| L2    | Several files or one layer boundary, new tests needed    | Lead and builder (tests phase, then implement phase)                        | Two independent reviewers on different providers, neither the lead provider |
| L3    | Any risk flag below                                      | Lead and builder (tests phase, then implement phase) at high effort, confirmed plan before building | Two independent reviewers on different providers, neither the lead provider |

Risk flags put a task at L3: migrations or DDL, authentication or authorization (including MCP authentication), a public API or wire contract, durable writes that rely on locks, receipts or idempotency, data deletion, edits to the project's normative design or contract documents, and agent prompts that ship to users.

## Roles, models and effort

Use the lead provider's column where available. Read the L2 and L3 entries as lead → builder; the [review table](#l3-planning-and-review) sets the reviewers for every level. GitHub Copilot uses the selected session model only when no higher-priority subagent override applies. When the confirmed plan specifies a model, select it explicitly at invocation or through T3, with an effort supported by that model; this guide does not set a fixed Copilot model recommendation.

| Level | Claude Code | Codex | Antigravity |
| --- | --- | --- | --- |
| L0 | Sonnet 5.5 `low` | `gpt-6.2-sol` `low` | `gemini-4-hydrogen` `low` |
| L1 | Sonnet 5.5 `medium` | `gpt-6.2-sol` `medium` | `gemini-4-hydrogen` `medium` |
| L2 | Opus 5.5 `medium` → Sonnet 5.5 `medium` | `gpt-6.3-astra` `medium` → `gpt-6.2-sol` `medium` | `gemini-4-neon` `medium` → `gemini-4-neon` `medium` |
| L3 | Opus 5.5 `high` → Sonnet 5.5 `high` | `gpt-6.3-astra` `high` → `gpt-6.2-sol` `high` | `gemini-4-neon` `high` → `gemini-4-neon` `high` |

Use `scout` when the task needs a broad search of code or specifications, or when verification output is too long to read. Use Haiku 5.5, `gpt-6-luna` or `gemini-4-hydrogen` at `low` on the lead provider; for Copilot, use the selected model at `low` `reasoning_effort` when supported. The scout returns source locations and evidence to read. The builder writes the tests or implements one slice of the confirmed plan, using the builder model for its level in both phases. The lead owns the context pack, plan, integration, verification and handoff.

The lead runs the applicable quality and contract checks directly. Use `scripts/verify.sh` for the default Python quality gate, `gitnexus impact` before changing an existing symbol, and any offline contract check the project defines when its inputs change.

Native role definitions live in `.claude/agents/` for Claude Code, `.codex/agents/` for Codex, `.agents/agents/` for Antigravity, and `.github/agents/` for GitHub Copilot. Antigravity's native definitions inherit the session model. GitHub Copilot profiles omit `model` and `target`; session-model inheritance is the fallback after higher-priority subagent settings. Copilot roles remain available to native subagent delegation: `disable-model-invocation: true` would block that path, not just automatic role selection. The lead must obtain team confirmation before invoking a role and include it in the brief; this is an instruction-level gate. For reviewers in the [pull request review loop](#pull-request-review-loop), the brief cites that loop and the pull request instead. When the confirmed model or effort needs explicit selection, use a supported native invocation or T3 delegation with those settings, and include the role file in the brief. Raise effort before moving to a stronger model, one step at a time.

## Decomposition

At L2–L3, give each subagent one question or one slice, with its own acceptance check. Read-only work (scouting and review) can be split freely and run in parallel. Split write work only where file ownership and dependencies separate it, because two writers that share a decision drift apart. Every extra agent costs a cold start, so the lead hands each one the context it needs instead of letting it search again.

**Context pack.** Before the first build or review brief, the lead writes one context pack of at most about 60 lines, labels it with a version (`pack v1`, `pack v2`) and pastes the current version unchanged into every brief of the task. It has two parts:

- **Decisions**, which stay fixed unless the lead corrects them: the acceptance cases with requirement or case IDs and the invariants they protect; the decisions every slice shares, such as names, signatures, schemas, error and status codes, settings keys and where each belongs; the conventions to copy, as an existing example; and the verification commands.
- **Anchors**: the entry points, callers and tests that matter, as `path:line` with one line each. The lead opens each one before adding it, and refreshes the anchors before each phase and before review, because earlier edits move lines.

Subagents start from the pack and do not search again for what it already states. They read further only when the pack is not enough, and they report what was missing. If a subagent finds that a decision conflicts with the source, it stops and reports the conflict. When the lead corrects a decision, the lead stops and rebriefs every active agent that depends on it, and rechecks the tests and slices already built on the old decision.

**Scouts.** Scouts run before the pack exists, so each one gets its own question brief. Use one scout per question, with up to four in parallel, for example "every caller of `get_settings`" or "the tests that cover readiness". Before the lead copies a scout's `path:line` into the pack, the lead opens that line to confirm it.

**Tests phase, then implement phase.** When an L2–L3 task adds or changes behavior that code tests can check (Feature, Debug, AI agent), one tests-phase builder writes the tests, then one implement-phase builder runs per slice. Each is a separate subagent with its own brief.

1. The tests phase writes tests from the acceptance cases and the pack, without seeing an implementation, names each after its case ID and runs them. Each new test must fail for the expected reason: an assertion, or an import or attribute error that names the symbol the case introduces. A failure for any other reason, such as a broken fixture or an unrelated import, means the test is not finished.
2. The lead then reads every test's setup and assertions against the owning requirement or case. Having a test per case is not enough: a test that asserts the wrong status or field encodes the wrong contract. The lead records the observed failing result for each case.
3. The implement phase makes the tests its brief names pass. It must not edit the accepted tests or fixtures. If a test looks wrong, the builder stops and reports why. Only the lead may change an accepted test, after checking the case it encodes, and then reruns it to see the expected failure. At L3, changing an acceptance case needs the user's confirmation.

Other workflows use their own evidence instead of a failing test. In a refactor, characterization tests must pass on the current code, and the phase is skipped when existing tests already lock the behavior. Optimize uses the measured baseline, and a spec change uses its updated verification cases and contract checks. Documentation-only and test-only tasks have no implement phase.

**Slices.** A task has at most three implement slices. Each slice owns a disjoint set of files, and its brief names the tests it must pass. Tests that span slices run after the last slice. Record decisions that cross slices in the pack before building. Run slices one at a time in dependency order. After each slice, the lead checks that its diff stays within its owned files and leaves the accepted tests and fixtures unchanged, then verifies it before the next slice starts. Run slices in parallel only when they share no file and do not depend on each other, the accepted tests are committed on the task branch before the worktrees are created, and the lead merges the slices and runs the full verification before review. If a task needs more than three slices, split it into separate tasks.

**Reviews.** Contract and runtime reviews run in parallel on two providers other than the lead, at every level. Steps 2 and 3 of [L3 planning and review](#l3-planning-and-review) apply to all of them, and the [pull request review loop](#pull-request-review-loop) repeats them. Reviewers check the pack decisions relevant to their focus against the source, and a wrong decision is a finding. They spend the rest of their effort on test intent, file ownership and the integrated candidate.

**Lead verification.** Treat a subagent claim without `path:line` or command output as unverified. Before acting on a claim, open the cited line or rerun the command.

## Provider fallback

When a provider is out of quota or unavailable, prefer the same model on another provider. These are candidate orders for the configured environment, not guarantees of access or remaining quota:

| Model | Provider order |
| --- | --- |
| Claude Opus 5.5 | Claude Code → Antigravity |
| Claude Sonnet 5.5 | Claude Code → Antigravity → GitHub Copilot |
| Claude Haiku 5.5 | Claude Code → GitHub Copilot |
| GPT-6.3 Astra, GPT-6.2 Sol, GPT-6 Luna | Codex → GitHub Copilot |
| Gemini 4 Neon, Hydrogen, Carbon; Gemini 3.8 Flash | Antigravity → GitHub Copilot |

If a stage already uses a later provider, consider the other candidates in order; do not retry an exhausted provider. Check the current environment's catalog for the exact model ID and supported effort, and check allowance where possible. Model IDs may differ between providers. A catalog entry does not prove that the account can run it. Do not substitute `auto` or a different model as an equivalent.

Report the blocked stage, reason, candidate provider, model, effort and any quota or cost uncertainty. Ask the user to confirm before switching providers, even if the fallback was included in the original plan. Keep the reviewers independent, on different providers and distinct from the lead provider; if the candidate conflicts with another reviewer, propose a revised pair. If no pair meets those conditions, stop and ask rather than treating an incomplete review as complete. A different model also requires an explicit plan change and approval.

## L3 planning and review

Apply these steps to every L3 workflow. Steps 2 and 3 also apply to reviews at every other level.

1. Before build, the lead identifies 2–4 scenarios with the largest consequences. For each, record the requirement ID or invariant, the triggering input or state, the expected outcome, and the verification command or procedure. Confirm the plan with the user before building. A Claude-, Codex- or GitHub Copilot-led plan may include an Antigravity delegate before build for one bounded question about specifications, fixtures, tables or diagrams.
2. After build and lead verification, give both reviewers the same base, candidate commit, acceptance cases and available test results. Launch both in parallel. Each receives its assigned focus and submits findings independently before reading the other review. The two reviews count as one round.
3. The lead groups duplicate findings by failure scenario and resolves disagreements with the owning requirement or a reproducible check. A merge candidate needs both reviews and evidence that all P0/P1 findings are closed on that candidate. If a fix changes a reviewed risk path, the next round of the [pull request review loop](#pull-request-review-loop) rechecks that path on the new candidate. Keep regression tests for verified defects where they can catch recurrence.

| Lead provider | Contract review | Runtime review |
| --- | --- | --- |
| Claude Code | Antigravity `gemini-4-neon` `high` | Codex `gpt-6.3-astra` `high` |
| Codex | Claude Code Opus 5.5 `high` | Antigravity `gemini-4-neon` `high` |
| Antigravity | Claude Code Opus 5.5 `high` | Codex `gpt-6.3-astra` `high` |
| GitHub Copilot | Codex `gpt-6.3-astra` `high` | Antigravity `gemini-4-neon` `high` |

- **Contract review** checks the owning specification, applicability, invariants, fixtures and expected outcomes. The reviewer looks for a consequential case the plan missed. For a spec change, check consistency with the higher design layers.
- **Runtime review** traces the affected entry point to the final persisted state or response. Check relevant failure paths such as authorization, retry, rollback and concurrency. For a specification-only change, check whether the verification cases can establish the expected behavior and state any runtime limits.

The [working checklist](workflow-checklist.md) records the checks before build and merge.

## Pull request review loop

Every pull request, at any level, goes through this loop before it is merged. That includes Dependabot pull requests. The only exemption is the promotion from `dev` to `main`, because its changes were reviewed on their way into `dev`. The user has approved it as a standing rule, so the lead does not ask again before rounds 1–3, before pushing fixes to the branch under review, before posting the round comments, or before the merge in step 6. The first push, opening the pull request, and promoting `dev` to `main` still need the user's authorization.

1. Open the authorized pull request and confirm that its required checks pass. Start the two reviewers from the table above in parallel, with separate briefs and the same base and candidate commit. Use `medium` effort at L0–L1 and `high` at L2–L3. Paste the review bar below into both briefs.
2. Verify each finding against the source or with a reproducible check, then decide. Fix every confirmed P0 and P1. Lower the severity or reject a finding that does not meet the review bar. Fix a P2 only when the fix is small and makes nothing more complex; otherwise note it and move on.
3. Commit and push the fixes, and confirm that the required checks pass.
4. Post one comment on the pull request for the round, including a round without findings. Give the base and candidate commit and each reviewer's verdict, then one row per finding: severity, `path:line` and failure scenario, decision, how it was resolved and checked, and the fixing commit. Follow the attribution rule in the [Git conventions](git-conventions.md): name the review focus (contract or runtime), not the tool or model. Describe an unfixed vulnerability only through the private channel in [SECURITY.md](../SECURITY.md).
5. Start another round only when a P0 or P1 was fixed, or was rejected without a reproducible check. Use a new delegate on the provider that reported it. The brief covers only that finding and its fix diff, not the rest of the pull request.
6. Merge the pull request into `dev` with a merge commit when no P0 or P1 is open and the required checks pass on the head commit. If a P0 or P1 is still open after round 3, hand the decision to the user instead.

One round is the normal case and three is the limit. Stop as soon as no P0 or P1 is open. After round 3, list what is still open in the last comment and in the handoff; a further round needs the user's confirmation. When the user requests another change after the loop has ended, review only that change, and only if it affects behavior, configuration or a risk flag. The lead checks a wording change alone.

### Review bar

The aim is to deliver a change that works, not to find something to say. Finding nothing is a good result.

- **P0:** the change breaks the build, loses or leaks data, or opens a security hole. **P1:** the change does not do what was asked, or normal use gives a wrong result. Hostile input at a trust boundary counts as normal use. **P2:** a real but minor problem.
- A P0 or P1 needs a reproduction, or the exact path from normal use to the harm. If a required check or another layer already stops the harm, it is at most P2.
- Return `changes needed` only for a P0 or P1. Otherwise return `approve` and list any P2 as a note.
- Report at most five findings, the most severe first. Leave out style, wording that misleads nobody, rare misuse, unrequested hardening and problems that the change did not cause. Mention a serious existing problem in one line without blocking on it.
- Suggest the smallest fix. Do not propose a new option, abstraction, rule or document to cover a hypothetical case.

## Workflows

**Feature.** At L1, one agent derives the acceptance check and non-goals from the request, delivers the smallest end-to-end path through the layers that own the behavior, and stops when the check passes. At L2–L3:

1. Identify the owning specification or contract, its requirement IDs and verification cases, and the code entry points ([evidence and scope](evidence-and-scope.md)). Use one scout per question if the search is broad.
2. The lead defines the acceptance check, slices with owned files, tests named by case ID and open specification points, then writes the context pack. Run `gitnexus impact` here.
3. `builder` tests phase writes the failing tests. The lead checks them against the cases.
4. `builder` implement phase builds each slice in order and runs focused tests. The lead checks each slice.
5. The lead runs `scripts/verify.sh`.
6. Run the review for the selected level. The lead fixes small findings directly.

**Debug.**

1. Reproduce with a failing command. Use a scout for long logs when needed.
2. If the cause is known, change the narrowest layer that owns the incorrect behavior and leave unrelated cleanup out: one agent at L1, otherwise the builder.
3. If the cause is unknown or intermittent, the lead investigates at high effort and ranks hypotheses by evidence. Do not edit product code until one mechanism explains the evidence.
4. After two rejected hypotheses, propose a second opinion from a different provider. Send the symptom, the evidence and the rejected hypotheses.
5. Every fix comes with a regression test that fails before the fix and passes after it. When a builder fixes the bug, a tests-phase builder writes the regression test first.

**Refactor.**

1. Lock behavior first. If coverage is missing, `builder` tests phase writes characterization tests that pass on the current code before any structural edit.
2. Run `gitnexus impact` upstream and inspect the callers. Use a scout if the search is broad.
3. The lead plans ordered steps that each move one ownership boundary, keep every intermediate state testable, and exclude feature changes.
4. The builder applies the steps using the confirmed level and effort. The lead verifies after each step.
5. Ask the reviewers to compare behavior before and after. A public interface change makes the task L3.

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
2. `builder` tests phase writes fake-model component tests from the contract; `builder` implement phase builds the prompts and graph to pass them.
3. The live eval runs only with user authorization. Record the provider, the number of runs and the cost.
4. Run the review for the selected level. Include invalid or missing output, failure handling and retry in the brief when relevant.

## Briefs and results

A brief to any subagent or delegate fits in about 40 lines, plus the task's [context pack](#decomposition):

```text
Goal and acceptance check:
Workflow, level, risk flags:
Role and phase: scout question | builder tests phase | builder implement phase, slice <n> and the tests it must pass | reviewer
Specification sections and requirement IDs (if any):
Files you own (edit only these); files to read; files not to touch:
Context pack: <current version, pasted unchanged; not for scouts>
Review only: focus (contract | runtime), base and candidate commit, test results, and the review bar pasted in full:
Non-goals:
Verification command:
Attempt limit: 2 for this question, phase or slice, counting earlier briefs
Return: the result format below
```

A result fits in about 30 lines. Report changed files or findings with `path:line`, checks and results, requirement IDs done and deferred, and open issues or blockers. Keep transcripts and full file contents out of the handoff. For each review finding include severity, a concrete failure scenario, its consequence, and the evidence or verification gap. End a review with `approve` or `changes needed`, following the [review bar](#review-bar).

A subagent that has a brief skips the `AGENTS.md` startup reading. It reads only the guides and files the brief names, and it follows the `AGENTS.md` working rules.

## Delegate in T3 Code

Check `orchestrator_capabilities` for the selected environment before the first T3 delegation. In `delegate_task`, set the confirmed `target.providerInstanceId` and `target.model` and pass the effort in `target.options`.

| Provider | T3 driver | Effort option |
| --- | --- | --- |
| Claude Code | `claudeAgent` | `effort` |
| Codex | `codex` | `reasoningEffort` |
| Antigravity | `antigravity` | `thought_level` |
| GitHub Copilot | `acpRegistry_github_copilot` | `reasoning_effort` |

For example, an Antigravity L3 reviewer uses `target.options: {"thought_level": "high"}`. For the parallel reviews, start two async tasks with role `review` and separate briefs. Require read-only work in both briefs. Reviewers return findings and the lead applies fixes. Compare both returned base and candidate commits against the brief.

When GitHub Copilot is explicitly selected as the T3 provider, use `reasoning_effort` if the selected model supports it. Copilot profiles do not set a fixed model recommendation; explicitly select any model required by the confirmed plan rather than assuming session inheritance.

For same-provider roles, use the native subagent when the host can run the confirmed model and settings. Use T3 delegation for cross-provider work or for a confirmed target that requires T3 settings. If a required provider or model is unavailable or out of allowance, report the missing stage and return to the user before changing the plan.

## Stop-loss and measurement

- Each question, phase or slice gets at most two attempts, counted across revised briefs and replacement agents. A stop for a test the lead confirms was wrong does not count. After the second failure, stop and propose the next step to the user. Consider higher effort first, then a stronger model, then a different provider.
- Hold at most three review rounds, as described in the [pull request review loop](#pull-request-review-loop). Never resend the same brief to the same delegate.
- An L2–L3 handoff reports the workflow, level, provider, model and effort for each stage, attempts, review rounds and outcome. For L3, record when each verified P0/P1 was found, what each review added, and elapsed time. Use evidence from regular work to revisit the defaults after about 20 tasks.
