"""Typed Python exceptions for the R integration layer."""


class RNotAvailableError(RuntimeError):
    """Raised when R or rpy2 is not available."""


class RPackageNotAvailableError(RuntimeError):
    """Raised when a required R package is not installed."""


class RRuntimeError(RuntimeError):
    """Raised when an R function call fails at runtime.

    Attributes:
        returncode: Process return code of the failed Rscript run, or
            None when the error did not originate from a process exit.
    """

    def __init__(self, message: str, returncode: int | None = None) -> None:
        """Initialise the error with an optional process return code.

        Args:
            message: Description of the failure.
            returncode: Return code of the failed Rscript process.
        """
        super().__init__(message)
        self.returncode = returncode
