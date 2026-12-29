import subprocess
from tarfile import TarError
from zipfile import BadZipFile

import httpx
from papilio_cli import Terminal

ERRORS = (
    ValueError,
    RuntimeError,
    KeyError,
    OSError,
    subprocess.CalledProcessError,
    TarError,
    BadZipFile,
    httpx.HTTPError,
)


def report(error: Exception) -> None:
    Terminal().message(str(error), tone="error")
