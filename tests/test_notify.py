from dataclasses import replace
from subprocess import CompletedProcess

import httpx
import pytest

from papilio_flow.domain.notice import Announcement, DeliveryError
from papilio_flow.infra import github, pypi, telegram
from papilio_flow.services.family import inventory
from papilio_flow.services.notify import notify


@pytest.fixture
def message(monkeypatch):
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "public")
    monkeypatch.setenv("TELEGRAM_PR_CHAT_ID", "private")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "offline")
    return Announcement("release", {}, "<b>Example</b>", "Ada", (), None, False)


def test_private(project, message):
    event = {"repository": {"private": True}}
    assert (
        notify(project, replace(message, event=event), project.root, None)["state"] == "skipped"
    )


def test_preview(project, message):
    project.banner.parent.mkdir()
    project.banner.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"/>'
    )
    image = project.root / "preview.png"
    output = notify(project, replace(message, preview=True), project.root, image)
    assert image.read_bytes().startswith(b"\x89PNG")
    assert "&lt;b&gt;" in output["text"] and not output["links"]


def test_no_repeat(project, message, monkeypatch):
    calls = []

    def send(*args):
        calls.append(args[1])
        return 12

    monkeypatch.setattr(telegram, "send", send)
    for _ in range(2):
        assert notify(project, message, project.root, None)["message_id"] == 12
    pr = replace(message, event=github.sample(project.name), mode="pr")
    notify(project, pr, project.root, None)
    assert calls == ["public", "private"]


def test_timeout(project, message, monkeypatch):
    def timeout(*args, **kwargs):
        raise httpx.ReadTimeout("failure")

    monkeypatch.setattr(httpx, "post", timeout)
    with pytest.raises(DeliveryError, match="unknown"):
        notify(project, message, project.root, None)
    with pytest.raises(DeliveryError, match="Pending"):
        notify(project, message, project.root, None)


def test_image_fallback(project, message, monkeypatch):
    calls = []

    def request(token, method, *args):
        calls.append(method)
        if method == "sendPhoto":
            return {"error_code": 400}
        return {"ok": True, "result": {"message_id": 12}}

    monkeypatch.setattr(telegram, "request", request)
    notice = telegram.Notice("ok", {}, b"image")
    assert telegram.send("offline", "channel", notice, None) == 12
    assert calls == ["sendPhoto", "sendMessage"]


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


def test_token_in_upload_environment_only(tmp_path, monkeypatch):
    token = tmp_path / "secret"
    token.write_text("example-token")

    def run(cmd, **kwargs):
        assert kwargs["env"]["UV_PUBLISH_TOKEN"] == "example-token"
        assert "example-token" not in repr(cmd)
        return CompletedProcess(cmd, 0)

    monkeypatch.setattr(pypi.subprocess, "run", run)
    pypi.upload([], token)
