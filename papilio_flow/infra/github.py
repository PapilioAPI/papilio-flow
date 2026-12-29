import json
import subprocess
from pathlib import Path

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
    data = subprocess.check_output(
        ["gh", "api", "--paginate", "--slurp", f"orgs/{org}/repos?type=public&per_page=100"],
        text=True,
    )
    return [
        item
        for page in json.loads(data)
        for item in page
        if not (item["archived"] or item["fork"] or item["private"])
    ]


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
