# Contributing

## Set up

Install [uv](https://docs.astral.sh/uv/), then create the locked environment and install the Git hooks:

```bash
uv sync --locked
uv run pre-commit install
```

The second command installs both the `pre-commit` and `commit-msg` hooks. They check `uv.lock`, Ruff, Ty, shell scripts, GitHub workflows, YAML syntax, final newlines, committed secrets and the commit message format. The first commit takes longer because pre-commit builds its hook environments.

## Make a change

1. Branch from the current `dev`, for example `feat/<topic>` or `fix/<topic>`.
2. Use [Conventional Commits](https://www.conventionalcommits.org/): `<type>(<scope>): <summary>`. Name the affected area as the scope; the check also accepts a message without one.
3. Run `scripts/verify.sh`. It checks formatting, lint and types, then runs the default tests and fails below the coverage threshold in `pyproject.toml`.
4. Open a pull request into `dev`. Only `dev` can be merged into `main`.

CI checks every commit message in the pull request, not its title, because pull requests are merged with merge commits. To fix a rejected message, reword the commit on your branch and push again.

The full rules are in the [Git conventions](.agents/git-conventions.md), [Python and FastAPI conventions](.agents/python-fastapi-conventions.md) and [testing guidelines](.agents/testing-guidelines.md). Coding agents start with [AGENTS.md](AGENTS.md).

Commit types decide the next version and the changelog: `feat` and `fix` appear in [CHANGELOG.md](CHANGELOG.md), and `!` after the type marks a breaking change. Maintainers release as described in the [Git conventions](.agents/git-conventions.md#release).

## Report a problem

Use the issue forms for bugs and feature requests. Report vulnerabilities as described in [SECURITY.md](SECURITY.md), never in a public issue.
