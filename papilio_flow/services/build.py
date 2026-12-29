from pathlib import Path

from ..domain.build import Artifact, InvalidBuild
from ..domain.project import Project
from ..infra import wheels


def digests(files: list[Artifact]) -> dict[str, str]:
    return {f.path.name: f.sha256 for f in files}


def verify(
    p: Project,
    folder: Path,
    tag: str | None = None,
    platforms: tuple[str, ...] = (),
    *,
    manifest: bool = False,
) -> list[Artifact]:
    if tag and tag.removeprefix("v") != str(p.version):
        raise InvalidBuild(f"Tag {tag} does not match {p.version}")
    files = [
        wheels.inspect(p, path)
        for path in sorted(folder.iterdir())
        if path.name != "SHA256SUMS"
    ]
    targets = {t for f in files for t in f.platforms}
    if not targets or sum(not f.platforms for f in files) != 1:
        raise InvalidBuild("Expected exactly one sdist and at least one wheel")
    if p.native and "any" in targets:
        raise InvalidBuild("Expected platform-specific wheels")
    for platform in platforms:
        if not any(t.startswith(platform) for t in targets):
            raise InvalidBuild(f"Missing wheel for {platform}")
    sums = folder / "SHA256SUMS"
    expected = "".join(f"{f.sha256}  {f.path.name}\n" for f in files)
    if sums.exists() or manifest:
        if sums.is_symlink() or sums.read_text() != expected:
            raise InvalidBuild("Distribution manifest mismatch")
    else:
        with sums.open("x") as out:
            out.write(expected)
    return files


def build(p: Project, folder: Path, python: str, kind: str) -> dict[str, str]:
    folder = folder.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        raise InvalidBuild(f"Choose an empty output directory instead of {folder}")
    if kind == "auto":
        kind = "native" if p.native else "standard"
    wheels.build(p, folder, python, kind)
    if kind in {"sdist", "wheel"}:
        (artifact,) = folder.iterdir()
        return digests([wheels.inspect(p, artifact)])
    return digests(verify(p, folder))
