# Filename Inspector: developer guide

## Purpose

This page is how to change this repository: setup, the quality gates, a local run, how the action runs on the
caller's Python, what CI runs, how a release is versioned and cut, and the page rules.

Read before: [README](README.md) · Next: [Contributing](CONTRIBUTING.md)

## Contents

- [Setup](#setup)
- [Gates](#gates)
- [Run locally](#run-locally)
- [Action venv](#action-venv)
- [CI](#ci)
- [Versioning](#versioning)
- [Release](#release)
- [Writing documentation](#writing-documentation)

## Setup

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.12.10 or newer and GNU Make; on Windows,
   use Git Bash or WSL.
2. Run `make install`: uv creates `.venv` with the development dependencies pinned in `uv.lock`.
3. Run a tool in it with `uv run`, for example `uv run pytest tests/test_filename_inspector.py`.

- The supported floor is Python 3.11, as `pyproject.toml` `requires-python` states; `.python-version` pins it for
  local work.
- The action imports the standard library only: `[project].dependencies` is empty, and `[dependency-groups].dev`
  holds the tools.
- Add a tool with `uv add --dev <package>==<version>`. After editing `pyproject.toml` by hand, run `uv lock` and
  commit it with `uv.lock`; CI fails on a stale lock file.
- Dependabot keeps both files up to date.

## Gates

`make qa` runs `lint`, `format-check`, `typecheck`, `test` and `audit`. Run it before opening a pull request; CI
runs the same targets.

| Target | Runs | Gate |
|---|---|---|
| `make lint` | Ruff, rules in `[tool.ruff.lint]`, security `S` and complexity `C90` included | clean |
| `make format-check` | Ruff format in check mode, line length 120; `make format` rewrites the files | clean |
| `make security` | Ruff `S` rules (flake8-bandit) only, a subset of `make lint` | clean |
| `make complexity` | Ruff `C90` rules (mccabe) only, a subset of `make lint` | complexity at most 10 |
| `make typecheck` | mypy over `src/` | clean |
| `make test` | pytest over `tests/`, the page checks in `tests/docs/` included, with coverage of `src/` | at least 80 % |
| `make audit` | `uv audit` against the OSV database | no known vulnerability |

- `make help` lists every target; `make -k qa` reports every failing gate in one run.
- `make test` writes an HTML coverage report to `htmlcov/index.html`.
- `uv audit` is a preview feature of uv; the `audit` target opts in with `--preview-features audit-command`, and CI
  pins the uv version.

## Run locally

Run the action's script on this repository's test data:

```shell
export INPUT_NAME_PATTERNS="*UnitTest.*,*IntegrationTest.*"
export INPUT_PATHS="**/src/test/java/**,**/src/test/scala/**"
export INPUT_EXCLUDES="src/exclude_dir/*.py,tests/exclude_file.py"
export INPUT_REPORT_FORMAT="console"
export INPUT_VERBOSE_LOGGING="true"
export INPUT_FAIL_ON_VIOLATION="false"
python3 ./src/filename_inspector.py
```

- Each input reaches the script as `INPUT_<NAME>`, upper case with `_` for `-`, as `action.yml` maps it.
- Outside a workflow the outputs go to `default_output.txt`, as `GITHUB_OUTPUT` is not set.

## Action venv

The action needs no venv: `action.yml` runs `python3 src/filename_inspector.py` on the caller's Python. What the
caller provides: [Prerequisites](docs/action.md#prerequisites).

- The script imports the standard library only, so nothing is installed.
  - Why: no install step means no network, no pip configuration and no change to the caller's interpreter.
- Every input reaches the script through the step's `env:`.
- The script writes its outputs to `$GITHUB_OUTPUT`, and a `csv` or `json` report into the working directory.
- A runtime dependency would need a venv of its own, as in the
  [living-doc reference § Action venv](https://github.com/AbsaOSS/living-doc-generator-markdown/blob/master/DEVELOPER.md#action-venv).

## CI

| Workflow | Runs on | Does |
|---|---|---|
| `tests.yml` | every pull request | the gates: Ruff lint, Ruff format, mypy, unit tests with coverage on Python 3.11 and 3.x, `uv audit`; `Integration Tests`: the action through `uses: ./` on `tests/data/`, with its outputs asserted; then `QA Gate` over them all |
| `check-pr-requirements.yml` | every pull request but Dependabot's | `PR Requirements`: the rules of [CONTRIBUTING.md](CONTRIBUTING.md) |
| `check_pr_release_notes.yml` | pull requests to `master` | `check-release-notes`: release notes present and no `TBD` placeholder |
| `link-check.yml` | pushes to `master`, pull requests | lychee over the changed Markdown files: links and anchors |
| `release_draft.yml` | manual, from `master` | the tag, the release notes and a draft release ([Release](#release)) |
| `dependabot.yml` | Dependabot's pull requests | approval and auto-merge |
| `aquasec-night-scan.yml` | nightly, manual | an Aqua security scan through the organization's reusable workflow and secrets |

- `QA Gate` needs every other `tests.yml` job and fails when one fails or is cancelled; a skipped job passes.
  - Why: it always reports, so the ruleset names one test check, and a new job joins it through `needs`.
- The `master` ruleset requires `QA Gate`, `PR Requirements` and `check-release-notes`.
  - Dependabot's skip of `PR Requirements` reports success, so its pull requests still merge.
- Every `uses:` is pinned to a full commit SHA, with the version in a trailing comment.
- The PR rules live in `CONTRIBUTING.md`, `.github/pull_request_template.md` and the two PR workflows: change them
  together.

## Versioning

- Releases follow Semantic Versioning: `vMAJOR.MINOR.PATCH`; the latest is `v0.1.1`.
- Callers pin a release tag, such as `@v0.1.1`, or its commit SHA.
- While the version is `0.x`, a minor release may break and a patch never does; the release notes name each breaking
  change with its migration.
- The inputs, their defaults, the outputs and the report formats are the contract: changing one is a breaking change.
- `version` in `pyproject.toml` stays `0.0.0`: the tag is the version, and nothing reads that field.

## Release

1. Merge every change of the release into `master` through a pull request, after `make qa`.
2. Actions → **Draft Release** → **Run workflow** on `master`, with `tag-name` `vX.Y.Z` and `from-tag-name` the
   previous tag → `.github/workflows/release_draft.yml`
   - From the CLI: `gh workflow run release_draft.yml --ref master -f tag-name=vX.Y.Z -f from-tag-name=vX.Y.W`.
3. The workflow checks that the tag is well formed and a valid increment, tags the head of `master` and pushes the
   tag, collects the release notes, then creates a draft release.
4. Review and edit the draft, then click **Publish release**.

- The workflow fails unless it runs from `master` → `.github/workflows/release_draft.yml::Run only from master`
  - Why: callers pin the tag, so it must name a reviewed commit.
- The tag is pushed when the workflow runs, not when the draft is published.
  - Why: deleting a draft leaves its tag; a wrong release is followed by the next patch, never by a moved tag.
- Each merged pull request gives the bullets under its `## Release Notes` heading, one line each: a bullet wrapped
  over two lines is cut after the first.
- An issue or pull request labelled `no RN`, `duplicate`, `invalid` or `wontfix` gives nothing.
- The chapters follow the labels the issue forms set; `operative`, `spike` and `pointer` work is hidden.

## Writing documentation

These rules hold for every page: `README.md`, `CONTRIBUTING.md`, `DEVELOPER.md` and every page under `docs/`. This
section is their only copy; they follow the
[living-doc page rules](https://github.com/AbsaOSS/living-doc/blob/master/CONTRIBUTING.md#writing-documentation).

### Pages

| Page | Holds |
|---|---|
| `README.md` | the entry: what the action does, an overview, one usage step, the inputs and outputs at a glance, where next |
| `docs/action.md` | the action reference: prerequisites, every input and output, the errors; the only page that defines an input or output |
| `docs/<topic>.md` | one topic in depth, such as a specification or a feature guide |
| `CONTRIBUTING.md` | issues, branches and pull requests |
| `DEVELOPER.md` | setup, gates, local run, CI, versioning, release and these rules |

- One fact, one page: a fact is defined on one page; other pages name it and link.
- A moved page keeps a redirect stub at its old path: its `# Title`, a blank line and one
  ``Moved to [`<path>`](<link>).`` line. No page links a stub.

### Every page

1. `# Title`.
2. `## Purpose`: one to three sentences on what the page is for; then `Read before:` and `Next:` links where the page
   sits on a reading path. `README.md`'s Purpose says what the action does instead.
3. `## Contents`: one `- [title](#chapter)` line for each other `##` chapter, and nothing else.
4. Only the parts the page needs.

### Parts

| Part | Form |
|---|---|
| Fact or decision list | one line per item |
| Option list | every option with a one-line meaning; complete |
| Why | one indented `Why:` line under a rule, at most 20 words |
| Example | at most 20 lines |
| Prose | only in Purpose and one-line list lead-ins; a block is at most four lines |
| Language | sentences of at most 20 words; active voice; one term per idea |

- Nothing planned is described as available.
- The limits are targets: exceed one only with a reason, in an `<!-- over limit: <reason> -->` comment next to it.

### Checks

| Check | Where |
|---|---|
| Purpose, then Contents listing every other chapter; relative links and anchors resolve; `README.md` reaches every page; no page links a stub; `docs/action.md` and `README.md` list exactly the inputs and outputs of `action.yml` | `tests/docs/test_page_structure.py`, in `make test` |
| external links and their anchors resolve | `.github/workflows/link-check.yml` |

To add a page: put it under `docs/`, give it Purpose and Contents, and link it from `README.md` § Where next.
