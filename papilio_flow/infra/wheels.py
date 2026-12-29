import hashlib
import tarfile
import zipfile
from email.parser import BytesParser
from fnmatch import fnmatch
from pathlib import Path

from packaging.tags import parse_tag
from packaging.utils import canonicalize_name, parse_sdist_filename, parse_wheel_filename
from packaging.version import Version

from ..domain.build import Artifact, InvalidBuild
from ..domain.project import Project
from .python import run


def checksum(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def wheel_metadata(p: Project, path: Path):
    name, version, _, tags = parse_wheel_filename(path.name)
    with zipfile.ZipFile(path) as wheel:
        files = wheel.namelist()
        if len(set(files)) != len(files) or wheel.testzip():
            raise InvalidBuild(f"Corrupt or duplicate entries in {path.name}")
        (metadata,) = [f for f in files if f.endswith(".dist-info/METADATA")]
        directory = metadata.rsplit("/", 1)[0]
        headers = BytesParser().parsebytes(wheel.read(directory + "/WHEEL"))
        recorded = set()
        for value in headers.get_all("Tag", []):
            recorded.update(parse_tag(value))
        if tags != recorded:
            raise InvalidBuild(f"Tag mismatch in {path.name}")
        for pattern in p.files:
            if not any(fnmatch(f, pattern) for f in files):
                raise InvalidBuild(f"{path.name} is missing {pattern}")
        return name, version, wheel.read(metadata), frozenset(t.platform for t in tags)


def sdist_metadata(path: Path):
    name, version = parse_sdist_filename(path.name)
    with tarfile.open(path, "r:gz") as sdist:
        (info,) = [
            f
            for f in sdist
            if f.isfile() and f.name.count("/") == 1 and f.name.endswith("/PKG-INFO")
        ]
        stream = sdist.extractfile(info)
        if stream is None:
            raise InvalidBuild("Missing PKG-INFO")
        return name, version, stream.read(), frozenset()


def inspect(p: Project, path: Path) -> Artifact:
    if path.is_symlink() or not path.is_file():
        raise InvalidBuild(f"Expected a regular file {path}")
    if path.suffix == ".whl":
        name, version, raw, platforms = wheel_metadata(p, path)
    elif path.name.endswith(".tar.gz"):
        name, version, raw, platforms = sdist_metadata(path)
    else:
        raise InvalidBuild(f"Unexpected file {path.name}")
    info = BytesParser().parsebytes(raw, headersonly=True)
    if (
        name != p.name
        or version != p.version
        or canonicalize_name(info.get("Name", "")) != name
        or Version(info.get("Version", "")) != version
    ):
        raise InvalidBuild(f"Expected {p.name} {p.version}, received {path.name}")
    return Artifact(path, checksum(path), platforms)


def build(p: Project, out: Path, python: str, kind: str) -> None:
    cmd = ["uv", "build", "--no-create-gitignore", "--python", python, "--out-dir", str(out)]
    if kind == "native":
        run([*cmd, "--sdist"], p.root)
        (source,) = out.glob("*.tar.gz")
        run(["cibuildwheel", str(source), "--output-dir", str(out)], p.root)
    else:
        if kind in {"sdist", "wheel"}:
            cmd.append("--" + kind)
        run(cmd, p.root)
