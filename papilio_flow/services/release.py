from pathlib import Path

from ..domain.build import Artifact
from ..domain.project import Project
from ..domain.release import Destination, PublishError
from ..infra import github, pypi
from .build import digests, verify


def missing(files: list[Artifact], known: dict[str, str]) -> list[Path]:
    """Check all remote collisions before sending even one new file."""
    pending = []
    for artifact in files:
        name = artifact.path.name
        if name not in known:
            pending.append(artifact.path)
        elif known[name] != artifact.sha256:
            raise PublishError(f"Remote checksum mismatch for {name}")
    return pending


def publish(
    project: Project,
    folder: Path,
    to: Destination,
    tag: str | None,
    dry_run: bool,
    token_file: Path | None,
) -> dict:
    files = verify(project, folder.resolve(), tag, manifest=True)
    target = pypi if to == Destination.pypi else github
    if to == Destination.pypi:
        pypi.check_tags(files)
    hashes = digests(files)
    if dry_run:
        return {"destination": to, "dry_run": True, "files": hashes}
    existing = target.remote(project)
    pending = missing(files, existing or {})
    if pending:
        if to == Destination.pypi:
            pypi.upload(pending, token_file)
        else:
            github.upload(project, pending, create=existing is None)
        target.confirm(project, hashes)
    return {"destination": to, "published": [x.name for x in pending], "verified": hashes}
