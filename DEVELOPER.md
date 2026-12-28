# Filename Inspector for Developers

- [Get Started](#get-started)
- [Quality Gates](#quality-gates)
- [Running Unit Tests](#running-unit-tests)
- [Running Integration Tests](#running-integration-tests)
- [Code Coverage](#code-coverage)
- [Managing Dependencies](#managing-dependencies)
- [Run Action Locally](#run-action-locally)
- [Path Matching](#path-matching)
- [Releasing](#releasing)

## Get Started

Prerequisites:
- [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.12.10 or newer. It manages the virtual environment and the development dependencies.
- GNU Make.

The action itself uses only the Python standard library. The dependencies in `pyproject.toml` (`[dependency-groups] dev`, locked in `uv.lock`) are development tools only. Local development uses Python 3.11, pinned in `.python-version`.

Clone the repository and install the locked development dependencies into `.venv`:

```shell
git clone https://github.com/AbsaOSS/filename-inspector.git
cd filename-inspector
make install
```

## Quality Gates

All checks run through Make. The [Run Tests](.github/workflows/tests.yml) workflow runs the same targets on every pull request and fails on any violation.

| Command             | Tool                | What it checks                                                                        |
|---------------------|---------------------|---------------------------------------------------------------------------------------|
| `make lint`         | Ruff                | Linting, including security (`S`, flake8-bandit) and complexity (`C90`, max 10) rules |
| `make format-check` | Ruff                | Code formatting (line length 120). Run `make format` to fix lint issues and formatting |
| `make security`     | Ruff                | Security rules only (a subset of `make lint`)                                         |
| `make complexity`   | Ruff                | Complexity rules only (a subset of `make lint`)                                       |
| `make types`        | mypy                | Static types in `src/`                                                                |
| `make test`         | pytest              | Unit tests without coverage, for quick local runs                                     |
| `make coverage`     | pytest + pytest-cov | Unit tests. Fails when coverage of `src/` is below 80 %                               |
| `make coverage-html` | pytest + pytest-cov | Same as `make coverage`, plus an HTML report in `htmlcov/index.html`                  |
| `make audit`        | `uv audit`          | Known vulnerabilities in the locked dependencies (OSV database)                       |
| `make qa`           | all CI gates        | Runs `lint`, `format-check`, `types`, `coverage` and `audit`                          |
| `make all`          | `install` + `qa`    | Installs the locked dependencies, then runs all gates                                 |

Run `make qa` before you open a pull request. Run `make help` to list all targets. All tool settings are in `pyproject.toml`.

> `uv audit` is still a preview feature of uv, so CI pins the uv version.

## Running Unit Tests

Unit tests are written using pytest and are located in `tests/`. Run them all with:

```shell
make test
```

Run a single test:

```shell
uv run pytest tests/test_filename_inspector.py::test_set_action_output_env_var_set
```

## Running Integration Tests

The [Integration Tests](.github/workflows/integration_tests.yml) workflow runs the action itself (`uses: ./`) on `tests/data/` and checks its outputs. It runs only in GitHub Actions, on every pull request, so `make qa` does not include it.

## Code Coverage

Coverage of `src/` must be at least 80 %. Run the unit tests with this threshold:

```shell
make coverage
```

To also generate an HTML report in `htmlcov/index.html`:

```shell
make coverage-html
```

## Managing Dependencies

- Add a development tool: `uv add --dev <package>==<version>`.
- After editing `pyproject.toml` by hand, refresh the lock file with `uv lock`. CI fails when `uv.lock` is out of date.
- Dependabot keeps `pyproject.toml` and `uv.lock` up to date.
- CI jobs get Python and the pinned uv version from the shared [setup-dev-python-env](.github/actions/setup-dev-python-env/action.yml) action.

## Run Action Locally

Create a `run_locally.sh` file in the project root and run it with `bash run_locally.sh`:

```bash
#!/bin/bash

# Set environment variables based on the action inputs
export INPUT_NAME_PATTERNS="*UnitTest.*,*IntegrationTest.*"
export INPUT_PATHS="**/src/test/java/**,**/src/test/scala/**"
export INPUT_EXCLUDES="src/exclude_dir/*.py,tests/exclude_file.py"
export INPUT_REPORT_FORMAT="console"
export INPUT_VERBOSE_LOGGING="true"
export INPUT_FAIL_ON_VIOLATION="false"

# Run the Python script
uv run python ./src/filename_inspector.py
```

Outside GitHub Actions, the outputs are appended to `default_output.txt`.

## Path Matching

`name-patterns` and `excludes` are matched case-sensitively on every operating system. `paths` is resolved by Python's [glob](https://docs.python.org/3/library/glob.html), whose case handling depends on the OS:
- **Linux**: case-sensitive.
- **macOS**: wildcard parts (`*`, `?`, `[...]`, `**`) are case-sensitive, while literal directory and file names follow the file system (case-insensitive on APFS by default). For example, `*.JAVA` does not find `Foo.java`, but `SRC/**` finds files under `src/`.
- **Windows**: case-insensitive.

## Releasing

1. Set `version` in `pyproject.toml` to the new version, run `uv lock`, and merge both files into `master`.
2. Run the **Draft Release** workflow on `master` with `tag-name` set to the same version, `vX.Y.Z`. It pushes the tag and creates a draft release.
3. Review the draft and publish it.
