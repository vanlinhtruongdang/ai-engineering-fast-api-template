# Set up a repository created from this template

GitHub does not copy rulesets or security settings to a new repository. The workflow files only run checks; the settings below make those checks mandatory.

## Branch ruleset

Create the `dev` branch, then add a branch ruleset under **Settings > Rules > Rulesets**. Set it to **Active** and target `main` and `dev`.

| Rule | Value |
| --- | --- |
| Restrict deletions | On |
| Block force pushes | On |
| Require a pull request before merging | On |
| Require status checks to pass | `quality` and `container`, from GitHub Actions |
| Require branches to be up to date before merging | On |

The required check names are the job names in [`ci.yml`](../.github/workflows/ci.yml). Renaming a job, or adding a matrix to it, changes the name that GitHub reports, and pull requests then wait for a check that never arrives. Update the ruleset in the same change.

Leave the jobs in [`security.yml`](../.github/workflows/security.yml) out of the ruleset. They scan for known vulnerabilities every week and when a pull request changes `uv.lock`, the `Dockerfile` or the workflow. A new advisory can fail them without a change in the repository, and it should not block unrelated work. A pull request that skips the workflow would also wait forever for a required check.

Allow merge commits under **Settings > General > Pull Requests**. The `dev` to `main` promotion relies on them to keep both branches on the same history.

## Security settings

Under **Settings > Advanced Security**, enable:

- private vulnerability reporting, which [SECURITY.md](../SECURITY.md) tells reporters to use;
- secret scanning and push protection, where your plan includes them. The gitleaks checks in the hooks and CI still run without them.

Dependabot reads [`dependabot.yml`](../.github/dependabot.yml) from the default branch, so changes to it take effect only after promotion to `main`. If you also enable Dependabot security updates, their pull requests target `main` and fail the `dev`-only check. Apply the same update on a branch from `dev` and promote it as usual; Dependabot closes its pull request once `main` contains the fix.

## Files to change

| File | Change |
| --- | --- |
| [`LICENSE`](../LICENSE) | Keep the MIT notice for template code. Choose the license for your own code. |
| [`.github/CODEOWNERS`](../.github/CODEOWNERS) | Replace the owner |
| [`pyproject.toml`](../pyproject.toml) | Name, description, authors and license, then run `uv lock` and commit `uv.lock`; CI rejects a stale lockfile |
| [`CHANGELOG.md`](../CHANGELOG.md) | Empty it and set your first version in `pyproject.toml` and `app/core/config.py`. Otherwise the [release workflow](../.github/workflows/release.yml) publishes the template's latest version from your repository. |
| [`.gitnexusrc`](../.gitnexusrc) | Index alias; see the [GitNexus guidelines](../.agents/gitnexus-guidelines.md) |
