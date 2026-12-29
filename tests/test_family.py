import httpx
import pytest

from papilio_flow.infra import github, pypi
from papilio_flow.services.family import inventory


def test_family(monkeypatch):
    repos = [
        dict(
            name=n,
            html_url=f"https://github.com/org/{n}",
            full_name=f"org/{n}",
            default_branch="main",
        )
        for n in ("match", "foreign", "absent")
    ]
    monkeypatch.setattr(github, "public_projects", lambda org: repos)
    monkeypatch.setattr(github, "distribution", lambda client, repo: repo["name"])
    monkeypatch.setattr(
        pypi,
        "latest",
        lambda c, n: (
            None
            if n == "absent"
            else {"name": n, "version": "1", "project_urls": {"Source": repos[0]["html_url"]}}
        ),
    )
    assert [item["name"] for item in inventory("org")["packages"]] == ["match"]


def test_refresh_uses_distribution_name_and_repository_color(tmp_path, monkeypatch):
    repo = dict(
        full_name="org/papilio-cli",
        html_url="https://github.com/org/papilio-cli",
        default_branch="main",
    )
    monkeypatch.setattr(github, "public_projects", lambda org: [repo])

    def source(client, name, branch, path):
        if path == "pyproject.toml":
            return b'[project]\nname = "custom-name"'
        return b'<svg><linearGradient id="accent"><stop stop-color="#f12345"/></linearGradient></svg>'

    monkeypatch.setattr(github, "source", source)
    monkeypatch.setattr(
        pypi,
        "latest",
        lambda client, name: {
            "name": name,
            "version": "1",
            "project_urls": {"Repository": repo["html_url"]},
        },
    )
    assets = tmp_path / "assets"
    assets.mkdir()
    for theme in ("light", "dark"):
        (assets / f"logo-{theme}.png").write_bytes(b"logo")
    for filename in ("README.md", "README.fa.md"):
        (tmp_path / filename).write_text("start<!-- family:start -->old<!-- family:end -->end")

    for _ in range(2):
        inventory("org", refresh=tmp_path)
        for theme in ("light", "dark"):
            svg = (assets / f"banner-{theme}.svg").read_text()
            assert svg.count("#f12345") == 1
            assert "<title>custom-name</title>" in svg
        for filename in ("README.md", "README.fa.md"):
            text = (tmp_path / filename).read_text()
            assert text.startswith("start") and text.endswith("end")
            assert text.count("[`custom-name`](https://github.com/org/papilio-cli)") == 1


def test_application_is_excluded():
    body = '[project]\nname="app"\n[tool.uv]\npackage=false'
    transport = httpx.MockTransport(lambda req: httpx.Response(200, text=body))
    with httpx.Client(transport=transport) as client:
        assert (
            github.distribution(client, {"full_name": "org/app", "default_branch": "main"})
            is None
        )


def test_empty_inventory_keeps_previous_index(monkeypatch, tmp_path):
    monkeypatch.setattr(github, "public_projects", lambda org: [])
    readme = tmp_path / "README.md"
    readme.write_text("index")
    with pytest.raises(ValueError, match="No published"):
        inventory("org", refresh=tmp_path)
    assert readme.read_text() == "index"
