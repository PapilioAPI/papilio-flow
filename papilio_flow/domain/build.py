from dataclasses import dataclass
from pathlib import Path


class InvalidBuild(ValueError):
    """Distribution metadata or contents do not match the release."""


@dataclass(frozen=True)
class Artifact:
    path: Path
    sha256: str
    platforms: frozenset[str]
