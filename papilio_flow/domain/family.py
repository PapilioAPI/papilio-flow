from dataclasses import dataclass


@dataclass(frozen=True)
class Member:
    name: str
    version: str
    repo: str
    branch: str
