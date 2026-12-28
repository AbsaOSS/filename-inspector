# Filename Inspector

- [Description](#description)
- [How It Works](#how-it-works)
- [Inputs](#inputs)
- [Outputs](#outputs)
- [Usage Example](#usage-example)
  - [Default](#default)
  - [Full example](#full-example)
- [Development](#development)
  - [Prerequisites](#prerequisites)
  - [Set Up the Environment](#set-up-the-environment)
  - [Quality Gates](#quality-gates)
  - [Managing Dependencies](#managing-dependencies)
- [Run Action Locally](#run-action-locally)
- [Contributing](#contributing)
- [License](#license)

## Description
The **Filename Inspector** GitHub Action is designed to ensure naming conventions in project files within specified repository directories. It scans for project files and reports any missing specified file name patterns, helping maintain consistency and adherence to project standards. The tool is not limited to any programming language files; it scans file names and ignores extensions until they are used in filters.

## How It Works
This action scans the specified `paths` for project files and checks if their file names fit the `name_patterns.` It reports the count of files not meeting the naming conventions, with options to fail the action if violations are found.

`name-patterns` and `excludes` are matched case-sensitively on every operating system, and reported file paths always use `/` as the separator, also on Windows runners. Use `/` as the separator in all inputs.

`paths` is resolved by Python's [glob](https://docs.python.org/3/library/glob.html), whose case handling depends on the runner OS:
- **Linux**: case-sensitive.
- **macOS**: wildcard parts (`*`, `?`, `[...]`, `**`) are case-sensitive, while literal directory and file names follow the file system (case-insensitive on APFS by default). For example, `*.JAVA` does not find `Foo.java`, but `SRC/**` finds files under `src/`.
- **Windows**: case-insensitive.

## Inputs
### `name-patterns`
- **Description**: List of file name patterns that project files should fit, separated by commas. Supports [fnmatch pattern](https://docs.python.org/3/library/fnmatch.html).
- **Required**: Yes
- **Example**: `*UnitTest.*,*IntegrationTest.*`

### `paths`
- **Description**: List of paths to include in the scan, separated by commas. Supports the [glob pattern](https://code.visualstudio.com/docs/editor/glob-patterns).
- **Required**: Yes
- **Example**: `**/src/test/java/**,**/src/test/scala/**/*.txt`

### `excludes`
- **Description**: List of filenames to exclude from name-pattern checks, separated by commas. Support [fnmatch pattern](https://docs.python.org/3/library/fnmatch.html).
- **Required**: No
- **Default**: ``

### `report-format`
- **Description**: Specifies the format of the output report. Options include console, csv, and json.
- **Required**: No
- **Default**: `console`
- **Options**:
  - `console`: Prints the list of violated files to the console.
  - `csv`: Generates a CSV file with the report. No printout of violated files to the console, unless verbose is enabled. Path to the report file is provided in the `report-path` output.
  - `json`: Generates a JSON file with the report. No printout of violated files to the console, unless verbose is enabled. Path to the report file is provided in the `report-path` output.

### `verbose-logging`
- **Description**: Enable verbose logging to provide detailed output during the action’s execution, aiding in troubleshooting and setup.
- **Required**: No
- **Default**: `false`
- **Note**: If workflow run in debug mode, 'verbose-logging' is set to 'true.'

### `fail-on-violation`
- **Description**: Set to true to fail the action if any convention violations are detected. Set false to continue without failure.
- **Required**: No
- **Default**: `false`

## Outputs
### `violation-count`
- **Description**: Count of files not complying with the specified file name patterns.

### `report-path`
- **Description**: Path to the generated report file. **Not used** if the `report-format` is set to `console`.

## Usage Example
### Default
```yaml
name: Check Project Files Naming Conventions
on: [push]
jobs:
  check_naming:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Filename Inspector Default
      id: scan-test-files
      uses: AbsaOSS/filename-inspector@v0.1.0
      with:
        name-patterns: '*UnitTest.*,*IntegrationTest.*'
        paths: '**/src/test/java/**,**/src/test/scala/**'
```

### Full example
```yaml
name: Check Project Files Naming Conventions
on: [push]
jobs:
  check_naming:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v2

        - name: Filename Inspector Full Custom
          id: scan-test-files
          uses: AbsaOSS/filename-inspector@v0.1.0
          with:
            name-patterns: |
              *UnitTest.*,
              *IntegrationTest.*
            paths: |
              **/src/test/java/**,
              **/src/test/scala/**
            excludes: |
              src/exclude_dir/*.py,
              tests/exclude_file.py
            report-format: 'console'
            verbose-logging: 'false'
            fail-on-violation: 'false'
```

## Development

### Prerequisites
- [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.12.10 or newer. It manages the virtual environment and the development dependencies.
- GNU Make.

The action itself uses only the Python standard library. The dependencies in `pyproject.toml` (`[dependency-groups] dev`, locked in `uv.lock`) are development tools only. Local development uses Python 3.11, pinned in `.python-version`.

### Set Up the Environment
Clone the repository and install the locked development dependencies into `.venv`:

```shell
git clone https://github.com/AbsaOSS/filename-inspector.git
cd filename-inspector
make install
```

### Quality Gates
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

### Managing Dependencies
- Add a development tool: `uv add --dev <package>==<version>`.
- After editing `pyproject.toml` by hand, refresh the lock file with `uv lock`. CI fails when `uv.lock` is out of date.
- Dependabot keeps `pyproject.toml` and `uv.lock` up to date.

## Run Action Locally
Create *.sh file and place it in the project root.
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
python3 ./src/filename_inspector.py
```


## Contributing
Feel free to submit issues or pull requests. For major changes, please open an issue first to discuss what you would like to change.

## License

This project is licensed under the Apache 2.0 License - see the [LICENSE](LICENSE) file for details.
