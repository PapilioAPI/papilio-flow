import tarfile
from io import BytesIO
from tarfile import TarInfo
from zipfile import ZipFile

import pytest

from papilio_flow.infra.project import read


@pytest.fixture
def project(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nname="example"\nversion="0.1.0"\n')
    return read(tmp_path)


@pytest.fixture
def dist(project):
    path = project.root / "dist"
    path.mkdir()
    meta = b"Metadata-Version: 2.4\nName: example\nVersion: 0.1.0\n"
    with ZipFile(path / "example-0.1.0-py3-none-any.whl", "w") as archive:
        archive.writestr("example-0.1.0.dist-info/METADATA", meta)
        archive.writestr(
            "example-0.1.0.dist-info/WHEEL", "Wheel-Version: 1.0\nTag: py3-none-any\n"
        )
    with tarfile.open(path / "example-0.1.0.tar.gz", "w:gz") as archive:
        info = TarInfo("example-0.1.0/PKG-INFO")
        info.size = len(meta)
        archive.addfile(info, BytesIO(meta))
    return path
