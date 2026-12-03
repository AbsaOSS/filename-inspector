#
# Copyright 2024 ABSA Group Limited
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

import glob
import ntpath
import os
from unittest import mock
from unittest.mock import mock_open, patch

import pytest

from src.filename_inspector import (
    find_non_matching_files,
    get_action_input,
    get_action_list_input,
    run,
    set_action_failed,
    set_action_output,
)

# Constants
DEFAULT_NAME_PATTERNS = "*UnitTest.*,*IntegrationTest.*"
PATHS = "**/src/test/**,**/src/xyz/**"
PATHS_WITH_FILE = "**/src/test/**,**/src/xyz/**/*.txt"
EXCLUDES_EMPTY = ""
EXCLUDES = "*src/exclude_dir/*,*ttests.java,*java/test1.java"
REPORT_FORMAT_CONSOLE = "console"
REPORT_FORMAT_CSV = "csv"
REPORT_FORMAT_JSON = "json"
VERBOSE_LOGGING_FALSE = "false"
VERBOSE_LOGGING_TRUE = "true"
FAIL_ON_VIOLATION_FALSE = "false"
FAIL_ON_VIOLATION_TRUE = "true"
VIOLATIONS = [
    "tests/data/src/test/java/test2.java",
    "tests/data/src/test/java/AnotherUnittest.java",
    "tests/data/src/test/java/SomeUnitTests.java",
    "tests/data/src/xyz/file4.txt",
    "tests/data/src/xyz/FileName5.txt",
]

# Variables & parameters
output_values = {}
failed_message: str = ""


# Fixtures
@pytest.fixture(autouse=True)
def clear_output_values():
    output_values.clear()


@pytest.fixture(autouse=True)
def reset_failed_message():
    global failed_message
    failed_message = ""


@pytest.fixture
def mock_getenv(monkeypatch):
    def getenv_mock(key, default=""):
        env = {
            "INPUT_NAME_PATTERNS": DEFAULT_NAME_PATTERNS,
            "INPUT_PATHS": PATHS,
            "INPUT_EXCLUDES": EXCLUDES_EMPTY,
            "INPUT_REPORT_FORMAT": default,
            "INPUT_VERBOSE_LOGGING": VERBOSE_LOGGING_FALSE,
            "INPUT_FAIL_ON_VIOLATION": FAIL_ON_VIOLATION_FALSE,
        }
        return env.get(key, "test_value")

    monkeypatch.setattr(os, "getenv", getenv_mock)


def mock_set_action_output(name, value):
    output_values[name] = value


def mock_set_action_failed(message):
    global failed_message
    failed_message = message


# Tests
def test_set_action_output_env_var_set(tmp_path):
    output_file = tmp_path / "github_output.txt"
    with patch.dict(os.environ, {"GITHUB_OUTPUT": str(output_file)}):
        set_action_output("test_name", "test_value")
    assert "test_name=test_value\n" == output_file.read_text(encoding="utf-8")


def test_set_action_output_env_var_not_set():
    with patch.dict(os.environ, {}, clear=True):
        # Using mock_open with an in-memory stream to simulate file writing
        mock_file = mock_open()
        with patch("builtins.open", mock_file):
            set_action_output("test_name", "test_value")
            mock_file().write.assert_called_with("test_name=test_value\n")


@pytest.mark.parametrize(
    "name, value, expected",
    [("name1", "value1", "name1=value1\n"), ("name2", "value2", "name2=value2\n"), ("foo", "bar", "foo=bar\n")],
)
def test_set_action_output_parametrized(tmp_path, name, value, expected):
    output_file = tmp_path / "github_output.txt"
    with patch.dict(os.environ, {"GITHUB_OUTPUT": str(output_file)}):
        set_action_output(name, value)
    assert expected == output_file.read_text(encoding="utf-8")


def test_get_action_input(mock_getenv):
    with patch("os.getenv", return_value="test_value") as mock_getenv_func:
        assert get_action_input("INPUT_TEST") == "test_value"
        mock_getenv_func.assert_called_with("INPUT_TEST")


@pytest.mark.parametrize(
    "value, expected",
    [
        ("*UnitTest.*, *IT.*", ["*UnitTest.*", "*IT.*"]),
        ("*UnitTest.*,\n*IT.*,\n", ["*UnitTest.*", "*IT.*"]),
        (" src/test/** ,, ", ["src/test/**"]),
        ("", []),
    ],
)
def test_get_action_list_input_strips_items_and_drops_empty_ones(monkeypatch, value, expected):
    monkeypatch.setenv("INPUT_LIST", value)
    assert get_action_list_input("INPUT_LIST") == expected


def test_get_action_list_input_unset_is_empty(monkeypatch):
    monkeypatch.delenv("INPUT_LIST", raising=False)
    assert get_action_list_input("INPUT_LIST") == []


def test_set_failed():
    test_message = "falling!"

    # Mock the logging.error method
    with mock.patch("logging.error") as mock_log_error:
        # Test the SystemExit exception
        with pytest.raises(SystemExit) as pytest_wrapped_e:
            set_action_failed(test_message)
        assert pytest_wrapped_e.type is SystemExit
        assert 1 == pytest_wrapped_e.value.code

        # Ensure logging.error was called with the correct message
        mock_log_error.assert_called_once_with(test_message)


@pytest.mark.parametrize(
    (
        "paths",
        "report_format",
        "verbose_logging",
        "excludes",
        "fail_on_violation",
        "expected_violation_count",
        "expected_report",
        "expected_failed_message",
        "violations",
    ),
    [
        (
            PATHS,
            REPORT_FORMAT_CONSOLE,
            VERBOSE_LOGGING_FALSE,
            EXCLUDES_EMPTY,
            FAIL_ON_VIOLATION_FALSE,
            7,
            None,
            None,
            None,
        ),  # default values
        (
            PATHS_WITH_FILE,
            REPORT_FORMAT_CONSOLE,
            VERBOSE_LOGGING_FALSE,
            EXCLUDES_EMPTY,
            FAIL_ON_VIOLATION_FALSE,
            7,
            None,
            None,
            None,
        ),
        (PATHS, REPORT_FORMAT_CSV, VERBOSE_LOGGING_TRUE, EXCLUDES, FAIL_ON_VIOLATION_FALSE, 5, None, None, VIOLATIONS),
        (
            PATHS,
            REPORT_FORMAT_CSV,
            VERBOSE_LOGGING_FALSE,
            EXCLUDES_EMPTY,
            FAIL_ON_VIOLATION_FALSE,
            7,
            "violations.csv",
            None,
            None,
        ),
        (
            PATHS,
            REPORT_FORMAT_JSON,
            VERBOSE_LOGGING_FALSE,
            EXCLUDES_EMPTY,
            FAIL_ON_VIOLATION_FALSE,
            7,
            "violations.json",
            None,
            None,
        ),
        (
            PATHS,
            REPORT_FORMAT_CONSOLE,
            VERBOSE_LOGGING_FALSE,
            EXCLUDES_EMPTY,
            FAIL_ON_VIOLATION_TRUE,
            7,
            None,
            "There are 7 test file naming convention violations.",
            None,
        ),
    ],
)
def test_run(
    monkeypatch,
    paths,
    report_format,
    verbose_logging,
    excludes,
    fail_on_violation,
    expected_violation_count,
    expected_report,
    expected_failed_message,
    violations,
):
    def getenv_mock(key, default="0"):
        env = {
            "INPUT_NAME_PATTERNS": DEFAULT_NAME_PATTERNS,
            "INPUT_PATHS": paths,
            "INPUT_EXCLUDES": excludes,
            "INPUT_REPORT_FORMAT": report_format,
            "INPUT_VERBOSE_LOGGING": verbose_logging,
            "INPUT_FAIL_ON_VIOLATION": fail_on_violation,
        }
        return env.get(key, default)

    monkeypatch.setattr(os, "getenv", getenv_mock)

    # Patch csv.writer to capture written rows
    csv_writer_mock = mock.Mock()

    with (
        patch("src.filename_inspector.set_action_output", new=mock_set_action_output),
        patch("src.filename_inspector.set_action_failed", new=mock_set_action_failed),
        patch("csv.writer", return_value=csv_writer_mock),
    ):
        run()

        assert str(expected_violation_count) == output_values["violation-count"]

        if expected_report:
            assert expected_report == output_values["report-path"]

        if report_format == "csv" and violations:
            called_args = csv_writer_mock.writerows.call_args[0][0]
            flatten_called_args = [sublist[0] for sublist in called_args]

            for violation in violations:
                assert violation in flatten_called_args

        if expected_failed_message:
            assert expected_failed_message == failed_message


def test_find_non_matching_files_is_case_sensitive_and_uses_forward_slashes(tmp_path, monkeypatch):
    # Names differ by more than case, because some file systems (NTFS, APFS) are case-insensitive.
    test_dir = tmp_path / "src" / "test"
    test_dir.mkdir(parents=True)
    (test_dir / "FooUnitTest.java").touch()
    (test_dir / "BarUnittest.java").touch()
    (test_dir / "ExcludedUnittest.java").touch()
    (test_dir / "KeptUNITTEST.java").touch()
    monkeypatch.chdir(tmp_path)

    violations = find_non_matching_files(["*UnitTest.*"], ["src/test/**"], ["src/test/Excluded*", "*unittest*"])

    # "*unittest*" excludes nothing (case-sensitive); results use "/" even on Windows.
    assert sorted(violations) == ["src/test/BarUnittest.java", "src/test/KeptUNITTEST.java"]


def test_find_non_matching_files_simulated_windows_runner(monkeypatch):
    # Simulate Windows on any OS: "\" separators from glob and case-folding os.path.normcase,
    # which made the former fnmatch.fnmatch-based matching case-insensitive there.
    monkeypatch.setattr(os, "sep", "\\")
    monkeypatch.setattr(os.path, "normcase", ntpath.normcase)
    monkeypatch.setattr(os.path, "isfile", lambda _path: True)
    found = ["src\\test\\FooUnitTest.java", "src\\test\\BarUnittest.java", "src\\gen\\GenUnittest.java"]
    monkeypatch.setattr(glob, "glob", lambda *_args, **_kwargs: found)

    violations = find_non_matching_files(["*UnitTest.*"], ["src/**"], ["src\\gen\\*"])

    # Case-sensitive name check, "\" in excludes still works, results use "/"
    assert violations == ["src/test/BarUnittest.java"]


def test_run_exception_handling():
    with (
        patch("src.filename_inspector.get_action_input", side_effect=KeyError("Test exception")),
        patch("src.filename_inspector.set_action_failed", new=mock_set_action_failed),
    ):
        run()
        assert "Action failed with KeyError: 'Test exception'" == failed_message


# Run the tests
if __name__ == "__main__":
    pytest.main()
