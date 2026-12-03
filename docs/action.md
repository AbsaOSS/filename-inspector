# Action reference

## Purpose

This page is the action's full reference: what the runner needs, how the files are checked, the reports, every input
and output, and the errors.

Read before: [README](../README.md) · Next: [Developer guide](../DEVELOPER.md)

## Contents

- [Prerequisites](#prerequisites)
- [How it works](#how-it-works)
- [Reports](#reports)
- [Inputs](#inputs)
- [Outputs](#outputs)
- [Errors](#errors)

## Prerequisites

- Python 3.11 or later is on `PATH` as `python3`
  - GitHub's Ubuntu runners have one; elsewhere, add `actions/setup-python` before the step.
  - The action does not check the version.
- The files to check are on the runner: `actions/checkout` runs before the step
- The action needs no token, no network and no venv: it runs one script on the standard library only
  - How it runs: [Action venv](../DEVELOPER.md#action-venv).

## How it works

1. Each `paths` glob finds files, relative to the working directory; `**` spans folders.
2. A file that an `excludes` pattern matches is left out.
3. A file that matches no `name-patterns` pattern is a violation.

- A pattern is matched against the whole path, such as `src/test/java/FooUnitTest.java`; `*` spans `/`.
- `name-patterns` and `excludes` are case-sensitive on every runner.
- Paths use `/` as the separator, in the inputs and in the reports, also on Windows runners.
- The case handling of `paths` follows Python's [glob](https://docs.python.org/3/library/glob.html) on the runner:
  - Linux: case-sensitive.
  - macOS: wildcard parts are case-sensitive; literal names follow the file system, case-insensitive on APFS by default.
  - Windows: case-insensitive.

## Reports

| `report-format` | Where the violations go |
|---|---|
| `console` | the log, as one warning line |
| `csv` | `violations.csv` in the working directory, one file per row; the path is in `report-path` |
| `json` | `violations.json` in the working directory, as `{"violations": [...]}`; the path is in `report-path` |

- With `verbose-logging`, the log lists the violations for `csv` and `json` too.
- The value is not case-sensitive; any other value writes no report.

## Inputs

| Input | Required | Default | Meaning |
|---|---|---|---|
| `name-patterns` | yes | | [fnmatch](https://docs.python.org/3/library/fnmatch.html) patterns a file must match one of, such as `*UnitTest.*,*IntegrationTest.*` |
| `paths` | yes | | glob paths of the files to check, such as `**/src/test/java/**,**/src/test/scala/**/*.txt` |
| `excludes` | no | empty | fnmatch patterns of files to leave out, such as `src/exclude_dir/*.py` |
| `report-format` | no | `console` | `console`, `csv` or `json` ([Reports](#reports)) |
| `verbose-logging` | no | `false` | `true` turns on debug logging, as a debug run of the workflow does |
| `fail-on-violation` | no | `false` | `true` fails the step when a file violates the patterns |

- A list input is comma-separated; line breaks are dropped, so a YAML block with one item per line works.
- Spaces around a comma are ignored, and an empty item is dropped: `*UnitTest.*, *IT.*` names two patterns.
  - `v0.1.1` keeps the spaces; there, write no space after a comma.

```yaml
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
  report-format: 'json'
  verbose-logging: 'false'
  fail-on-violation: 'true'
```

## Outputs

| Output | Meaning |
|---|---|
| `violation-count` | the number of files that match no name pattern; always set |
| `report-path` | the report file, `violations.csv` or `violations.json`; not set for `console` |

## Errors

| Message | Cause |
|---|---|
| `There are <n> test file naming convention violations.` | `fail-on-violation` is `true` and a file violates the patterns |
| `Action failed with ValueError: <error>` | a value cannot be read, such as a non-numeric `RUNNER_DEBUG` |
| `Action failed with FileNotFoundError: <error>` | a file the action reads or writes is missing |
| `Action failed with KeyError: <error>` | a key the action reads is missing |
| `Action failed with an unexpected error: <error>` | any other error; the log has the details |

Each failure fails the step with exit code 1. `violation-count` is set before a violation fails the step.
