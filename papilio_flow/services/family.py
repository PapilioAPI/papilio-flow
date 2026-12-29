from dataclasses import asdict

import httpx

from ..domain.family import Member
from ..infra import github, pypi


def inventory(org: str) -> dict:
    """Only list public projects whose distribution links back to the same repository."""
    members = []
    with httpx.Client(timeout=20) as client:
        for repo in github.public_projects(org):
            info = pypi.latest(client, repo["name"])
            if not info:
                continue
            urls = info.get("project_urls") or {}
            source = repo["html_url"].lower()
            if source not in {
                url.lower().rstrip("/").removesuffix(".git") for url in urls.values()
            }:
                continue
            member = Member(
                info["name"], info["version"], repo["full_name"], repo["default_branch"]
            )
            members.append(asdict(member))
    return {"packages": sorted(members, key=lambda item: item["name"])}
