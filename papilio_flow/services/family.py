from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from functools import partial
from pathlib import Path

import httpx

from ..domain.family import Member
from ..infra import family, github, pypi


def published(client: httpx.Client, repo: dict) -> Member | None:
    """A matching distribution must point back to this public repository."""
    name = github.distribution(client, repo)
    if not name:
        return None
    info = pypi.latest(client, name)
    if not info:
        return None
    urls = info.get("project_urls") or {}
    source = repo["html_url"].lower()
    if not any(url.lower().rstrip("/").removesuffix(".git") == source for url in urls.values()):
        return None
    return Member(info["name"], info["version"], repo["full_name"], repo["default_branch"])


def accent(client: httpx.Client, member: Member) -> tuple[str, str]:
    svg = github.source(client, member.repo, member.branch, "assets/logo-dark.svg")
    return member.name, family.color(member.name, svg)


def inventory(org: str, *, refresh: Path | None = None) -> dict:
    repos = github.public_projects(org)
    with httpx.Client(timeout=20) as client, ThreadPoolExecutor(max_workers=6) as pool:
        results = pool.map(partial(published, client), repos)
        members = sorted((m for m in results if m), key=lambda m: m.name)
        if refresh is not None:
            libraries = [m for m in members if m.repo != f"{org}/papilio"]
            if not libraries:
                raise ValueError("No published libraries found. Keeping the current index.")
            colors = list(pool.map(partial(accent, client), libraries))
            family.update(refresh, libraries, colors)
    return {"packages": [asdict(member) for member in members]}
