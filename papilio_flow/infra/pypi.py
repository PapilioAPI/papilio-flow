import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep

import httpx

from ..domain.build import Artifact
from ..domain.project import Project
from ..domain.release import PublishError


def remote(p: Project) -> dict[str, str]:
    url = f"https://pypi.org/pypi/{p.name}/{p.version}/json"
    response = httpx.get(url, timeout=25)
    if response.status_code == 404:
        return {}
    response.raise_for_status()
    return {f["filename"]: f["digests"]["sha256"] for f in response.json()["urls"]}


def upload(paths: list[Path], token_file: Path | None) -> None:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("UV_", "TWINE_"))}
    token = token_file.read_text().strip() if token_file else os.getenv("UV_PUBLISH_TOKEN", "")
    mode = "always"
    if token:
        mode = "never"
        env["UV_PUBLISH_TOKEN"] = token
    elif token_file:
        raise PublishError("Empty token file")
    cmd = [
        "uv",
        "--no-config",
        "publish",
        "--trusted-publishing",
        mode,
        "--publish-url",
        "https://upload.pypi.org/legacy/",
        "--no-progress",
        *map(str, paths),
    ]
    with TemporaryDirectory() as cwd:
        result = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if result.returncode:
        message = result.stderr.replace(token, "[redacted]") if token else result.stderr
        raise PublishError(message[-1600:])


def confirm(p: Project, expected: dict[str, str]) -> None:
    for delay in (1, 2, 4, 8, 15):
        sleep(delay)
        if expected.items() <= remote(p).items():
            return
    raise PublishError(f"PyPI did not confirm the checksums of {p.name} {p.version}")


def latest(client: httpx.Client, name: str) -> dict | None:
    response = client.get(f"https://pypi.org/pypi/{name}/json")
    if response.status_code == 404:
        return None
    response.raise_for_status()
    data = response.json()
    if any(not f["yanked"] for f in data["urls"]):
        return data["info"]
    return None


def check_tags(files: list[Artifact]) -> None:
    for artifact in files:
        if any(tag.startswith("linux_") for tag in artifact.platforms):
            raise PublishError("Repair Linux wheels with auditwheel before uploading to PyPI")
