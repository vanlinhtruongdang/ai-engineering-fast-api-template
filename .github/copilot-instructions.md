<!-- rtk-instructions v2 -->
# RTK — Token-Optimized CLI

**rtk** is a CLI proxy that filters and compresses command outputs, cutting 60-90% of bash output.

## Rule

When `rtk` is installed, use its supported command wrappers:

```bash
# Instead of:              Use:
git status                 rtk git status
git log -10                rtk git log -10
cargo test                 rtk cargo test
docker ps                  rtk docker ps
kubectl get pods           rtk kubectl get pods
```

Do not prefix shell builtins or keywords — `test`, `[`, `read`, `cd`, `echo`,
`export`, `eval`, `source`, `printf`. Commands such as `test`, `read`, and
`env` also have RTK subcommands with different meanings; invoke the native
command directly when you need it.

## Meta commands (use directly)

```bash
rtk gain              # Token savings dashboard
rtk gain --history    # Per-command savings history
rtk discover          # Find missed rtk opportunities
rtk bypass <cmd>      # Run raw (no filtering) but track usage
```
<!-- /rtk-instructions -->

## Repository rules

Follow [AGENTS.md](../AGENTS.md) as the repository entry point. RTK is optional;
when unavailable, run commands directly and report that compression is disabled.

Start no subagent before the user confirms the team plan. Include that
confirmation in each role brief. Reviewers in the [pull request review
loop](../.agents/agent-orchestration.md#pull-request-review-loop) need no separate
confirmation; cite that loop and the pull request in their briefs. This is an
instruction-level gate, not a technical permission boundary.

The RTK hook targets shell tools in trusted Copilot CLI sessions. In the reviewed
Copilot CLI 1.0.116 T3 ACP session, repository hooks were skipped; do not assume
automatic rewriting there. Use supported RTK wrappers explicitly when available.

For GitNexus refreshes, use only `scripts/gitnexus-refresh.sh`, including when the
local runner is missing. This repository rule overrides generic skill examples
using plain `gitnexus analyze` or `node .gitnexus/run.cjs analyze`.

## Caveman and Ponytail activation

Native Copilot CLI setup uses the user-level Caveman `sessionStart` hook in
`~/.copilot/hooks/caveman.json` and the official `ponytail@ponytail` plugin,
including its `sessionStart` and `userPromptSubmitted` hooks. Installing skill
files alone does not activate either mode. These are per-user installations,
not dependencies installed by cloning this repository.

For T3 ACP or another session without native startup context, use this
instruction-level fallback once at fresh session start, before doing task work:
read and apply [Caveman](../.agents/skills/caveman/SKILL.md) and
[Ponytail](../.agents/skills/ponytail/SKILL.md). Defaults are `caveman` and `full`.
Before applying those defaults, respect `CAVEMAN_DEFAULT_MODE`,
`PONYTAIL_DEFAULT_MODE`, the nearest `.caveman.json` from the workspace upwards,
and each tool's
`defaultMode` in `${XDG_CONFIG_HOME:-~/.config}/<tool>/config.json`, including
`off` or Caveman `manual`. Use the corresponding skill for another selected
mode. Do not duplicate rules already supplied by native startup context.

Explicit user mode changes take precedence. Preserve the active mode on resume
or compaction; do not reactivate after `stop caveman`, `stop ponytail`, or
`normal mode`. Repository rules and required approval gates still apply.
Do not enable cloud gateways, telemetry, or automatic model routing as part
of these style and implementation modes.
