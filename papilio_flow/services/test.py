import os
from pathlib import Path
from tempfile import TemporaryDirectory

from ..domain.project import Project, ProjectError
from ..infra import python, wheels


def test_wheel(project: Project, wheel: Path | None, interpreter: str, types: bool) -> dict:
    missing = [key for key in project.tests.services if not os.environ.get(key)]
    if missing:
        raise ProjectError(f"Missing test service settings {missing}")
    with TemporaryDirectory() as tmp:
        cwd = Path(tmp)
        if wheel is None:
            wheels.build(project, cwd, interpreter, "wheel")
            (wheel,) = cwd.glob("*.whl")
        artifact = wheels.inspect(project, wheel.resolve())
        if not artifact.platforms:
            raise ProjectError("Expected a wheel")
        executable = python.environment(project, cwd, interpreter, artifact.path, types)
        python.pytest(project.root, executable, cwd)
        if types:
            python.pyright(project.root, executable)
    return {"tested": wheel.name, "sha256": artifact.sha256, "types": types}
