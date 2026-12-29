from dataclasses import dataclass
from pathlib import Path

from packaging.requirements import Requirement
from packaging.version import Version


class ProjectError(ValueError):
    """The selected project cannot be planned."""


@dataclass(frozen=True)
class Matrix:
    python: tuple[str, ...]
    systems: tuple[str, ...]


@dataclass(frozen=True)
class TestOptions:
    group: str | None
    extras: tuple[str, ...]
    services: tuple[str, ...]


@dataclass(frozen=True)
class Project:
    root: Path
    name: str
    version: Version
    requires: str
    dependencies: tuple[Requirement, ...]
    matrix: Matrix
    tests: TestOptions
    native: bool
    banner: Path
    description: str
    files: tuple[str, ...]
