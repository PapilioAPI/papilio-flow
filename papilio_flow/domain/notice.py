from dataclasses import dataclass
from html import escape
from textwrap import shorten
from urllib.parse import urlparse

from .project import Project


class DeliveryError(RuntimeError):
    """A message could not be confirmed."""


@dataclass(frozen=True)
class Notice:
    text: str
    links: dict[str, str]
    photo: bytes | None = None


@dataclass(frozen=True)
class Announcement:
    mode: str
    event: dict
    summary: str
    actor: str
    links: tuple[str, ...]
    message_id: int | None
    preview: bool


@dataclass(frozen=True)
class Delivery:
    key: str
    notice: Notice
    private: bool = False


def release(
    p: Project, summary: str, actor: str, links: dict[str, str], photo: bytes | None
) -> Notice:
    text = shorten(summary or p.description, width=490 if photo else 2800, placeholder="…")
    heading = f"🦋  <b>{escape(p.name)}</b>   ·   <code>v{p.version}</code>"
    by = f"\n\nReleased by <b>{escape(actor[:64])}</b>" if actor else ""
    install = f"\n\n<code>pip install {p.name}=={p.version}</code>" if "PyPI" in links else ""
    return Notice(f"{heading}\n\n{escape(text)}{install}{by}", links, photo)


def review(event: dict) -> Notice:
    pr = event["pull_request"]
    url = pr["html_url"]
    if urlparse(url).hostname != "github.com":
        raise DeliveryError("Expected a GitHub pull request")
    author = escape(pr["user"]["login"])
    target = escape(pr["base"]["ref"])
    title = escape(pr["title"][:300])
    return Notice(
        f"🔎  <b>Review #{pr['number']}</b>  ·  {escape(event['repository']['full_name'])}\n\n{title}\n\n<b>{author}</b>  →  <code>{target}</code>",
        {"Review": url, "Files": url + "/files", "Commits": url + "/commits"},
    )
