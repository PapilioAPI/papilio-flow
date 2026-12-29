import os
import subprocess
import sys
from pathlib import Path

from ..domain.project import Project


def run(cmd: list[str], cwd: Path, **variables: str) -> None:
    env = os.environ.copy()
    for key in (
        "UV_PUBLISH_TOKEN",
        "PYPI_TOKEN",
        "TWINE_PASSWORD",
        "TELEGRAM_BOT_TOKEN",
        "GH_TOKEN",
        "GITHUB_TOKEN",
    ):
        env.pop(key, None)
    env.update(variables)
    subprocess.run(cmd, cwd=cwd, env=env, stdout=sys.stderr, check=True)


def environment(p: Project, folder: Path, python: str, wheel: Path, types: bool) -> Path:
    venv = folder / "env"
    run(["uv", "venv", "--python", python, str(venv)], folder)
    executable = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    install = ["uv", "pip", "install", "--python", str(executable), str(wheel), "pytest"]
    if p.tests.extras:
        install.append(f"{p.name}[{','.join(p.tests.extras)}]=={p.version}")
    if p.tests.group:
        install.extend(["--group", f"{p.root / 'pyproject.toml'}:{p.tests.group}"])
    if types:
        install.append("pyright")
    run(install, folder)
    run(["uv", "pip", "check", "--python", str(executable)], folder)
    return executable


def pytest(root: Path, executable: Path, cwd: Path) -> None:
    run(
        [str(executable), "-I", "-m", "pytest", "--import-mode=importlib", str(root / "tests")],
        cwd,
        PATH=str(executable.parent) + os.pathsep + os.environ["PATH"],
        VIRTUAL_ENV=str(executable.parent.parent),
        PYTHONPATH="",
    )


def pyright(root: Path, executable: Path) -> None:
    run([str(executable), "-m", "pyright", "--pythonpath", str(executable)], root)
