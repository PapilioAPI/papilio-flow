from dataclasses import replace

import pytest

from papilio_flow.domain.build import InvalidBuild
from papilio_flow.domain.release import Destination, PublishError
from papilio_flow.infra import github, pypi
from papilio_flow.services.build import verify
from papilio_flow.services.release import publish


def test_changed_digest(project, dist):
    verify(project, dist, "v0.1.0")
    manifest = dist / "SHA256SUMS"
    manifest.write_text("invalid")
    with pytest.raises(InvalidBuild, match="manifest"):
        verify(project, dist)


def test_wrong_version(project, dist):
    with pytest.raises(InvalidBuild, match="Tag"):
        verify(project, dist, "v0.1.1")


def test_platform(project, dist):
    with pytest.raises(InvalidBuild, match="macos"):
        verify(project, dist, platforms=("macosx",))


def test_file_requirement(project, dist):
    with pytest.raises(InvalidBuild, match="missing"):
        verify(replace(project, files=("*/licenses/OpenBLAS.txt",)), dist)


def test_reject_incomplete(project, dist):
    next(dist.glob("*.whl")).unlink()
    with pytest.raises(InvalidBuild, match="sdist"):
        verify(project, dist)


def test_wrong_metadata(project, dist):
    from zipfile import ZipFile

    with ZipFile(next(dist.glob("*.whl")), "w") as archive:
        archive.writestr("example-0.1.0.dist-info/METADATA", "Name: other\nVersion: 0.1.0\n")
        archive.writestr("example-0.1.0.dist-info/WHEEL", "Tag: py3-none-any\n")
    with pytest.raises(InvalidBuild, match="Expected"):
        verify(project, dist)


@pytest.mark.parametrize("to", list(Destination))
def test_offline_preview(project, dist, to, monkeypatch):
    verify(project, dist)
    monkeypatch.setattr(pypi, "remote", lambda p: pytest.fail())
    monkeypatch.setattr(github, "remote", lambda p: pytest.fail())
    assert publish(project, dist, to, None, True, dist / "absent")["dry_run"]


def test_resume(project, dist, monkeypatch):
    wheel, source = verify(project, dist)
    known = {wheel.path.name: wheel.sha256}
    monkeypatch.setattr(pypi, "remote", lambda p: known)

    def send(paths, token):
        assert paths == [source.path]
        known[source.path.name] = source.sha256

    monkeypatch.setattr(pypi, "upload", send)
    monkeypatch.setattr(pypi, "sleep", lambda delay: None)
    assert publish(project, dist, Destination.pypi, None, False, None)["published"] == [
        source.path.name
    ]
    assert not publish(project, dist, Destination.pypi, None, False, None)["published"]


def test_reject_collision(project, dist, monkeypatch):
    _, source = verify(project, dist)
    monkeypatch.setattr(github, "remote", lambda p: {source.path.name: "bad"})
    with pytest.raises(PublishError, match="checksum"):
        publish(project, dist, Destination.github, None, False, None)


def test_build_real_wheel(project, monkeypatch):
    import sys

    from papilio_flow.services.build import build

    monkeypatch.setenv("UV_OFFLINE", "1")
    source = project.root / "example"
    source.mkdir()
    (source / "__init__.py").write_text("")
    with (project.root / "pyproject.toml").open("a") as out:
        out.write('[build-system]\nrequires=[]\nbuild-backend="backend"\nbackend-path=["."]\n')
    (project.root / "backend.py").write_text("""
from pathlib import Path
from zipfile import ZipFile

def build_wheel(wheel_directory,config_settings=None,metadata_directory=None):
    filename="example-0.1.0-py3-none-any.whl"
    with ZipFile(Path(wheel_directory)/filename,"w") as archive:
        archive.writestr("example-0.1.0.dist-info/METADATA","Name: example\\nVersion: 0.1.0\\n")
        archive.writestr("example-0.1.0.dist-info/WHEEL","Tag: py3-none-any\\n")
    return filename
""")
    result = build(project, project.root / "dist", sys.executable, "wheel")
    assert list(result) == ["example-0.1.0-py3-none-any.whl"]
