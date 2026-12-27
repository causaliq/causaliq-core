"""Unit tests for causaliq_core.r.session."""

import subprocess
from typing import Any

import pytest

from causaliq_core.r.exceptions import RNotAvailableError, RRuntimeError
from causaliq_core.r.session import (
    _exit_code_hint,
    _find_rscript,
    run_r_script,
)

# Windows return code for an access violation in the R process.
_ACCESS_VIOLATION = 0xC0000005


# Build an Rscript stub result with the given streams and exit code.
def _result(
    returncode: int = 0, stdout: str = "", stderr: str = ""
) -> subprocess.CompletedProcess[str]:
    return subprocess.CompletedProcess(
        ["Rscript"], returncode, stdout=stdout, stderr=stderr
    )


# Patch Rscript discovery and the subprocess call to return a stub.
def _stub_run(mocker: Any, result: subprocess.CompletedProcess[str]) -> None:
    mocker.patch(
        "causaliq_core.r.session._find_rscript",
        return_value="/usr/bin/Rscript",
    )
    mocker.patch("causaliq_core.r.session.subprocess.run", return_value=result)


# Test _find_rscript returns path when Rscript is on PATH.
def test_find_rscript_returns_path_when_on_path(monkeypatch):
    monkeypatch.setattr(
        "causaliq_core.r.session.shutil.which",
        lambda _: "/usr/bin/Rscript",
    )
    assert _find_rscript() == "/usr/bin/Rscript"


# Test _find_rscript returns None when not found anywhere.
def test_find_rscript_returns_none_when_not_found(monkeypatch):
    monkeypatch.setattr("causaliq_core.r.session.shutil.which", lambda _: None)
    monkeypatch.setattr(
        "causaliq_core.r.session.os.environ",
        {},
    )
    assert _find_rscript() is None


# Test run_r_script raises RNotAvailableError when Rscript not found.
def test_run_r_script_raises_when_rscript_not_found(monkeypatch):
    monkeypatch.setattr("causaliq_core.r.session._find_rscript", lambda: None)
    with pytest.raises(RNotAvailableError):
        run_r_script("cat('hello')")


# Test run_r_script returns stdout on successful execution.
def test_run_r_script_returns_stdout(mocker: Any) -> None:
    _stub_run(mocker, _result(stdout="hello\n"))
    assert run_r_script("cat('hello')") == "hello\n"


# Test run_r_script raises RRuntimeError on non-zero exit code.
def test_run_r_script_raises_on_nonzero_exit(mocker: Any) -> None:
    _stub_run(mocker, _result(returncode=1, stderr="Error: went wrong"))
    with pytest.raises(RRuntimeError):
        run_r_script("stop('error')")


# Test the failure message names the exit code and the stderr tail.
def test_run_r_script_message_names_exit_code(mocker: Any) -> None:
    _stub_run(mocker, _result(returncode=3, stderr="Error: boom\n"))
    with pytest.raises(RRuntimeError) as excinfo:
        run_r_script("stop('boom')")
    message = str(excinfo.value)
    assert "Rscript exited with code 3" in message
    assert "stderr:\nError: boom" in message


# Test a silent Windows crash still names the code and the exception.
def test_run_r_script_message_names_access_violation(mocker: Any) -> None:
    _stub_run(mocker, _result(returncode=_ACCESS_VIOLATION))
    with pytest.raises(RRuntimeError) as excinfo:
        run_r_script("cat('x')")
    message = str(excinfo.value)
    assert str(_ACCESS_VIOLATION) in message
    assert "0xC0000005 access violation" in message
    assert "stderr:" not in message
    assert "stdout:" not in message


# Test the raised error exposes the process return code.
def test_run_r_script_exposes_returncode(mocker: Any) -> None:
    _stub_run(mocker, _result(returncode=_ACCESS_VIOLATION))
    with pytest.raises(RRuntimeError) as excinfo:
        run_r_script("cat('x')")
    assert excinfo.value.returncode == _ACCESS_VIOLATION


# Test the stdout tail is reported when stderr is empty.
def test_run_r_script_message_includes_stdout_tail(mocker: Any) -> None:
    _stub_run(mocker, _result(returncode=1, stdout="partial output\n"))
    with pytest.raises(RRuntimeError) as excinfo:
        run_r_script("cat('x')")
    message = str(excinfo.value)
    assert "stdout:\npartial output" in message
    assert "stderr:" not in message


# Test a long captured stream is reported as a bounded tail only.
def test_run_r_script_message_truncates_long_output(mocker: Any) -> None:
    _stub_run(mocker, _result(returncode=1, stderr="x" * 5000 + "END"))
    with pytest.raises(RRuntimeError) as excinfo:
        run_r_script("cat('x')")
    message = str(excinfo.value)
    assert message.endswith("END")
    assert "..." in message
    assert len(message) < 2500


# Test a POSIX signal return code carries no Windows exception hint.
def test_exit_code_hint_ignores_negative_returncode() -> None:
    assert _exit_code_hint(-11) == ""


# Test an ordinary non-zero exit code carries no exception hint.
def test_exit_code_hint_ignores_plain_exit_code() -> None:
    assert _exit_code_hint(1) == ""


# Test RRuntimeError defaults its returncode attribute to None.
def test_runtime_error_returncode_defaults_to_none() -> None:
    assert RRuntimeError("boom").returncode is None


# Test _find_rscript returns path via R_HOME when not on PATH.
def test_find_rscript_returns_path_from_r_home(monkeypatch):
    monkeypatch.setattr("causaliq_core.r.session.shutil.which", lambda _: None)
    monkeypatch.setattr(
        "causaliq_core.r.session.os.environ",
        {"R_HOME": "/fake/R"},
    )
    monkeypatch.setattr(
        "causaliq_core.r.session.os.path.isfile", lambda _: True
    )
    result = _find_rscript()
    assert result is not None
    assert "Rscript" in result
