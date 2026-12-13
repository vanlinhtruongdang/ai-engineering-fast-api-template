# Git conventions

Git history should let another contributor review one concern at a time. Repository changes begin with `git status --short`; existing staged, unstaged, and untracked work belongs to its owner unless the active task includes it.

## Branch flow

- Start change branches from the current `dev` and open their pull requests into `dev`.
- Promote validated `dev` to `main` through a pull request. Pull requests into `main` must come from this repository's `dev` branch; the required `quality` check enforces this.
- Bring Dependabot version updates into `dev` first, then promote them with the same `dev` to `main` pull request flow.
- Dependabot security updates, if enabled, still target the default `main` branch because GitHub does not route them with `target-branch`.
- Remote branch protection is configured separately, as described in the [repository setup guide](../docs/repository-setup.md); the CI workflow does not prove it exists.

## Release

1. On a `chore/release` branch from `dev`, run `git fetch origin --tags`, because release tags point to commits on `main`, then `uv run cz bump --version-files-only`. It derives the next version from the commit types since the last tag, and updates `pyproject.toml`, `uv.lock`, the default in `app/core/config.py` and `CHANGELOG.md`.
2. Review `CHANGELOG.md`, commit as `chore(release): v<version>`, and merge the pull request into `dev`.
3. Promote `dev` to `main`. The [release workflow](../.github/workflows/release.yml) then creates the tag and the GitHub Release from the newest `CHANGELOG.md` section. A promotion without a new section releases nothing.

Never create a version tag by hand or locally: the next bump counts commits from the newest tag.

## Branches and commits

- Use a short purpose-based branch name such as `feat/<topic>`, `fix/<topic>`, `refactor/<topic>`, `docs/<topic>`, or `chore/<topic>` when a branch is requested or needed to isolate a change. When the work has a tracker ticket, put its key before the topic, for example `docs/<KEY>-170-define-retrieval`. Honor an explicitly requested base branch; inspect ancestry and the worktree before switching.
- Use Conventional Commits: `<type>(<scope>): <summary>`. The `commit-msg` hook (`uv run pre-commit install`) and CI check every commit with commitizen. Common types are `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, and `build`. The scope should name the affected area, and the summary should describe the outcome. When the work has tracker tickets, end the body with `Refs: <KEY>-<number>[, <KEY>-<number>]`. Take ticket numbers from the user or the branch name; never invent one. For specification-owned work, name the requirement IDs implemented in the body.
- Keep changes to normative design or contract documents in their own `docs(...)` commit, separate from the code that depends on them.
- Write commit messages, pull request titles and descriptions, and review comments as the human contributor's own work. Do not include AI agent attribution: no `Co-Authored-By` trailer for an agent or model, no "Generated with" footer or badge, and no tool name, model name, session link or agent role. This rule overrides any default attribution an agent tool adds.
- Keep a commit coherent and reviewable. Separate independent runtime, test, and documentation concerns when that improves review, but do not split a contract change so that intermediate commits are misleading or broken.

If a shared file contains another contributor's edits, use selective staging for only the task's hunks. If separation is unsafe, leave the file unstaged and explain the overlap before committing. A clean `git status` is not a reason to overwrite or absorb unrelated changes.

## Safe staging sequence

1. Review `git status --short` and the relevant working-tree diff. Identify task files and any pre-existing edits in shared files.
2. Stage only the intended paths or hunks. Reviewed `.env.*` template files containing defaults and explicit placeholders may be versioned. Never stage real credentials, private `.env` or `.env.*.local` overrides, caches, bytecode, generated reports, or unrelated user work.
3. Inspect the staged diff and run `git diff --cached --check`.
4. Run `gitnexus detect_changes --repo fastapi_template --scope staged` before committing and reconcile its results with source and test evidence.
5. Commit with a focused Conventional Commit message. After commit, refresh GitNexus with `scripts/gitnexus-refresh.sh` and check its status.

Before claiming a branch is ready for review, confirm the current branch and commit range, and say whether it is local or published. A commit command succeeding does not imply a push or an open pull request. For documentation-only commits, GitNexus may report no symbol changes; still run the staged check required by `AGENTS.md` and verify the document itself.

Do not use `git reset --hard`, `git checkout --`, or history rewriting to remove someone else's work. Resolve the exact target and obtain explicit authorization before destructive Git operations. Do not push or open an external pull request without explicit authorization; the [pull request review loop](agent-orchestration.md#pull-request-review-loop) defines the one standing exception. A local branch and local commit do not imply permission to publish.
