from enum import StrEnum


class Destination(StrEnum):
    pypi = "pypi"
    github = "github"


class PublishError(RuntimeError):
    """The remote destination could not confirm a publication."""
