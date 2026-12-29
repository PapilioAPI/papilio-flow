from pathlib import Path

from ..domain.notice import Announcement, Delivery, DeliveryError, release, review
from ..domain.project import Project
from ..infra import github, pypi, telegram


def destinations(project: Project, request: Announcement) -> dict[str, str]:
    links = {}
    if "pypi" in request.links and (request.preview or pypi.remote(project)):
        links["PyPI"] = f"https://pypi.org/project/{project.name}/{project.version}/"
    if "github" in request.links:
        url = request.event.get("release", {}).get("html_url")
        if not url and not request.preview:
            url = github.gh(
                project,
                "release",
                "view",
                f"v{project.version}",
                "--json",
                "url",
                "--jq",
                ".url",
            )
        if url:
            links["Release notes"] = url
    return links


def pull_request(project: Project, request: Announcement) -> Delivery:
    event = request.event
    if not event and request.preview:
        event = github.sample(project.name)
    if "pull_request" not in event:
        raise DeliveryError("A pull request event is required")
    return Delivery(event["pull_request"]["html_url"], review(event), private=True)


def published(project: Project, request: Announcement) -> Delivery | None:
    data = request.event.get("release", {})
    if request.event.get("repository", {}).get("private") or data.get("draft"):
        return None
    if data.get("tag_name", f"v{project.version}").removeprefix("v") != str(project.version):
        raise DeliveryError("Release tag differs from project version")
    links = destinations(project, request)
    actor = request.actor or data.get("author", {}).get("login", "")
    body = request.summary or data.get("body") or ""
    photo = telegram.render(project.banner)
    message = release(project, body, actor, links, photo)
    return Delivery(f"{project.name}/{project.version}", message)


def notify(project: Project, request: Announcement, receipts: Path, image: Path | None) -> dict:
    private = request.mode == "pr" or "pull_request" in request.event
    delivery = pull_request(project, request) if private else published(project, request)
    if delivery is None:
        return {"state": "skipped"}
    notice = delivery.notice
    if request.preview:
        if image and notice.photo:
            image.write_bytes(notice.photo)
        return {
            "state": "preview",
            "text": notice.text,
            "links": notice.links,
            "photo": bool(notice.photo),
        }
    return telegram.deliver(receipts, delivery, request.message_id)
