#!/usr/bin/env bash
# Generates a project from the current commit and runs the checks that its first pull request would run.
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
TEST_DIR="$(mktemp -d)"
trap 'rm -rf -- "$TEST_DIR"' EXIT
export GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.invalid
export GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.invalid

# Copier would include uncommitted files, such as the reports of earlier CI steps.
git clone --quiet "$ROOT_DIR" "$TEST_DIR/template"
uvx copier@9.19.1 copy --trust --defaults --quiet --vcs-ref HEAD \
  --data project_name="Demo Service" --data description='Answers "why" questions 📄.' --data github_owner=octocat \
  "$TEST_DIR/template" "$TEST_DIR/project"

# A file that the user keeps must survive.
mkdir "$TEST_DIR/existing"
echo "mine" > "$TEST_DIR/existing/CHANGELOG.md"
uvx copier@9.19.1 copy --trust --defaults --quiet --vcs-ref HEAD --skip CHANGELOG.md \
  --data project_name="Demo Service" --data github_owner=octocat "$TEST_DIR/template" "$TEST_DIR/existing"
[[ "$(< "$TEST_DIR/existing/CHANGELOG.md")" == "mine" ]]

cd "$TEST_DIR/project"
if grep -rniE 'fastapi.template|template-only|vanlinhtruongdang' . \
  --exclude=LICENSE --exclude=.copier-answers.yml | grep -v 'fastapi-templates'; then
  echo "The generated project still names the template." >&2
  exit 1
fi
[[ "$(head -n 3 README.md)" == $'# Demo Service\n\nAnswers "why" questions 📄.' ]]
[[ ! -s CHANGELOG.md ]]
[[ ! -e copier.yml ]]

git init --quiet --initial-branch=main
git add --all
git commit --quiet --message "feat: create project from template"
uv sync --quiet --locked
uv run pre-commit run --all-files
scripts/verify.sh
uv run cz bump --version-files-only --yes
grep -q '^## v0.1.0 ' CHANGELOG.md
uv lock --check
