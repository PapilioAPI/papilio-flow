import json
import subprocess
import tomllib
from pathlib import Path

import httpx

from ..domain.project import Project
from ..domain.release import PublishError


def gh(p: Project, *args: str) -> str:
    return subprocess.check_output(["gh", *args], cwd=p.root, text=True).strip()


def remote(p: Project) -> dict[str, str] | None:
    tag = f"v{p.version}"
    result = subprocess.run(
        ["gh", "api", f"repos/{{owner}}/{{repo}}/releases/tags/{tag}"],
        cwd=p.root,
        text=True,
        capture_output=True,
    )
    if result.returncode:
        if "HTTP 404" in result.stderr:
            return None
        raise PublishError(result.stderr)
    return {
        a["name"]: (a.get("digest") or "").removeprefix("sha256:")
        for a in json.loads(result.stdout)["assets"]
    }


def upload(p: Project, paths: list[Path], *, create: bool) -> None:
    tag = f"v{p.version}"
    if create:
        gh(p, "release", "create", tag, "--verify-tag", "--generate-notes", *map(str, paths))
    else:
        gh(p, "release", "upload", tag, *map(str, paths))


def public_projects(org: str) -> list[dict]:
    endpoint = f"orgs/{org}/repos?type=public&per_page=100"
    query = ".[] | select(.archived or .fork or .private | not) | {full_name, html_url, default_branch} | @json"
    data = subprocess.check_output(
        ["gh", "api", "--paginate", endpoint, "--jq", query], text=True
    )
    return [json.loads(line) for line in data.splitlines()]


def sample(project: str) -> dict:
    return {
        "repository": {"full_name": project},
        "pull_request": {
            "number": 1,
            "html_url": "https://github.com/example/project/pull/1",
            "user": {"login": "author"},
            "title": "Review the release plan",
            "base": {"ref": "main"},
        },
    }


def confirm(project: Project, expected: dict[str, str]) -> None:
    if not expected.items() <= (remote(project) or {}).items():
        raise PublishError("GitHub assets could not be verified")


def source(client: httpx.Client, repo: str, branch: str, path: str) -> bytes | None:
    response = client.get(f"https://raw.githubusercontent.com/{repo}/{branch}/{path}")
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.content


def distribution(client: httpx.Client, repo: dict) -> str | None:
    """A repository can have a different PyPI name or be an application."""
    data = source(client, repo["full_name"], repo["default_branch"], "pyproject.toml")
    if data is None:
        return None
    config = tomllib.loads(data.decode())
    if config.get("tool", {}).get("uv", {}).get("package") is False:
        return None
    return config.get("project", {}).get("name")
