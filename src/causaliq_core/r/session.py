"""R session management via Rscript subprocess."""

import os
import shutil
import subprocess

from causaliq_core.r.exceptions import (
    RNotAvailableError,
    RRuntimeError,
)

# Characters of captured R output reproduced in a failure message.
_MAX_OUTPUT_CHARS = 2000

# Windows exception codes reported as the Rscript process return code.
_WINDOWS_EXCEPTION_HINTS: dict[int, str] = {
    0xC0000005: "access violation",
    0xC0000374: "heap corruption",
    0xC0000409: "stack buffer overrun",
    0xC00000FD: "stack overflow",
}


def _find_rscript() -> str | None:
    """Return path to the Rscript executable, or None if not found.

    Searches PATH first, then falls back to the R_HOME environment
    variable to locate the executable on Windows.

    Returns:
        Absolute path to Rscript, or None if not found.
    """
    path = shutil.which("Rscript")
    if path:
        return path
    r_home = os.environ.get("R_HOME", "")
    if r_home:
        for candidate in (
            os.path.join(r_home, "bin", "Rscript.exe"),
            os.path.join(r_home, "bin", "Rscript"),
            os.path.join(r_home, "bin", "x64", "Rscript.exe"),
        ):
            if os.path.isfile(candidate):
                return candidate
    return None


def _exit_code_hint(returncode: int) -> str:
    """Return a diagnostic hint for an Rscript process return code.

    Windows reports an unhandled native exception as a large integer
    return code, so the low 32 bits are matched against the exception
    codes that indicate a crashed process.  A negative return code is
    the POSIX convention for a terminating signal and has no hint.

    Args:
        returncode: Process return code reported by subprocess.

    Returns:
        Hint such as ``" (0xC0000005 access violation)"``, or an empty
        string when the code names no known exception.
    """
    if returncode < 0:
        return ""
    code = returncode & 0xFFFFFFFF
    hint = _WINDOWS_EXCEPTION_HINTS.get(code)
    if hint is None:
        return ""
    return f" (0x{code:08X} {hint})"


def _output_tail(text: str, limit: int = _MAX_OUTPUT_CHARS) -> str:
    """Return the stripped end of a captured output stream.

    Args:
        text: Captured standard error or standard output.
        limit: Maximum number of characters to keep.

    Returns:
        Stripped text, prefixed with an ellipsis when longer than
        ``limit`` characters.
    """
    stripped = text.strip()
    if len(stripped) <= limit:
        return stripped
    return "..." + stripped[-limit:]


def _failure_message(result: subprocess.CompletedProcess[str]) -> str:
    """Return the RRuntimeError message for a failed Rscript run.

    A process killed by a native exception prints nothing, so the exit
    code is always reported and the captured streams are included only
    when they have content.

    Args:
        result: Completed subprocess result with a non-zero return code.

    Returns:
        Message naming the return code, its exception hint when there
        is one, and the tail of each non-empty captured stream.
    """
    lines = [f"Rscript exited with code {result.returncode}"]
    hint = _exit_code_hint(result.returncode)
    if hint:
        lines[0] += hint
    for label, text in (("stderr", result.stderr), ("stdout", result.stdout)):
        tail = _output_tail(text or "")
        if tail:
            lines.append(f"{label}:\n{tail}")
    return "\n".join(lines)


def run_r_script(script: str, timeout: int = 60) -> str:
    """Run R code via Rscript subprocess and return stdout.

    The script is piped via stdin to avoid temporary files and
    file-locking issues under parallel test execution.

    A non-zero return code raises ``RRuntimeError`` carrying the exit
    code and a bounded tail of the captured output, so that a native
    crash of the R process is distinguishable from an R-level error.

    Args:
        script: R source code to execute.
        timeout: Seconds to wait before raising
                 subprocess.TimeoutExpired.

    Raises:
        RNotAvailableError: If Rscript cannot be found.
        RRuntimeError: If the script exits with a non-zero status.

    Returns:
        The stdout produced by the R script.
    """
    rscript = _find_rscript()
    if rscript is None:
        raise RNotAvailableError(
            "Rscript not found. Install R from " "https://cran.r-project.org/"
        )
    result = subprocess.run(
        [rscript, "--vanilla", "-"],
        input=script,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if result.returncode != 0:
        raise RRuntimeError(
            _failure_message(result), returncode=result.returncode
        )
    return result.stdout
