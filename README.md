# Filename Inspector

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

## Purpose

A GitHub Action that checks the names of the files under given paths against name patterns, and reports each file
that matches none. It can fail the workflow on a violation, or only report it.

## Contents

- [Overview](#overview)
- [Usage](#usage)
- [Inputs and outputs](#inputs-and-outputs)
- [Where next](#where-next)
- [Developer Guide](#developer-guide)
- [Contributing](#contributing)
- [License](#license)
- [Contact](#contact)

## Overview

- Finds the files by glob paths, such as `**/src/test/java/**` → [How it works](docs/action.md#how-it-works)
- Checks each file against fnmatch name patterns, such as `*UnitTest.*` → [How it works](docs/action.md#how-it-works)
- Leaves out the files that an exclude pattern matches → [Inputs](docs/action.md#inputs)
- Reports the violations to the log, or to a CSV or JSON file → [Reports](docs/action.md#reports)
- Counts the violations in an output, and fails the step on one only when asked → [Outputs](docs/action.md#outputs)
- Works for any language: it checks names, not file contents

## Usage

One step after `actions/checkout` ([Prerequisites](docs/action.md#prerequisites)):

```yaml
- uses: actions/checkout@v7
- name: Check test file names
  id: filename-inspector
  uses: AbsaOSS/filename-inspector@v0.1.1
  with:
    name-patterns: '*UnitTest.*,*IntegrationTest.*'
    paths: '**/src/test/java/**,**/src/test/scala/**'
    fail-on-violation: 'true'
```

A later step reads the count as `${{ steps.filename-inspector.outputs.violation-count }}`.

## Inputs and outputs

Every input at a glance; required flags, defaults and formats are in the [action reference](docs/action.md#inputs).

- `name-patterns` (required): the fnmatch patterns a file name must match, one at least
- `paths` (required): the glob paths of the files to check
- `excludes`: the fnmatch patterns of files to leave out
- `report-format`: where the violations go: `console`, `csv` or `json`
- `verbose-logging`: debug logging
- `fail-on-violation`: fail the step when a file violates the patterns
- `violation-count` (output): the number of files that match no name pattern
- `report-path` (output): the report file, for `csv` and `json`

## Where next

| I want to… | Read |
|---|---|
| set every input, read the outputs and the report, handle an error | [Action reference](docs/action.md) |
| set up the repository, run the gates, cut a release | [Developer guide](DEVELOPER.md) |
| contribute a change | [Contributing](CONTRIBUTING.md) |

## Developer Guide

Setup, the gates, a local run, the action's venv, CI, versioning, the release and the page rules:
[DEVELOPER.md](DEVELOPER.md).

## Contributing

Contributions are welcome. Bug reports, feature requests, and branch and pull request rules:
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

Licensed under the Apache License 2.0; see [LICENSE](LICENSE).

## Contact

Maintained by [ABSA Group Limited](https://github.com/AbsaOSS). Open a
[GitHub Issue](https://github.com/AbsaOSS/filename-inspector/issues) for a bug or a feature request, or ask in
[GitHub Discussions](https://github.com/AbsaOSS/filename-inspector/discussions).
