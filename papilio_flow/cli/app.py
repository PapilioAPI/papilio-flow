import json
import sys
from pathlib import Path
from typing import Annotated, Literal

import typer

from ..domain.notice import Announcement
from ..domain.release import Destination
from ..infra.project import read
from ..services import build, plan, release
from ..services.family import inventory
from ..services.notify import notify
from ..services.test import test_wheel
from .output import show

app = typer.Typer(
    no_args_is_help=True,
    pretty_exceptions_enable=False,
    help="Plan, test, build and publish Python projects.",
)
Root = Annotated[Path, typer.Option("--path", exists=True, file_okay=False)]
Json = Annotated[bool, typer.Option("--json")]
Python = Annotated[str, typer.Option("--python")]


@app.command("plan")
def schedule(
    paths: Annotated[list[Path] | None, typer.Argument()] = None, as_json: Json = False
):
    """Show the matrix and release order without building or uploading."""
    show(plan.plan(paths or [Path.cwd()]), as_json)


@app.command("test")
def test(
    path: Root = Path("."),
    wheel: Path | None = None,
    python: Python = sys.executable,
    types: bool = False,
    as_json: Json = False,
):
    """Install a wheel in a temporary environment and run the project's tests."""
    show(test_wheel(read(path), wheel, python, types), as_json)


@app.command("build")
def assemble(
    path: Root = Path("."),
    out: Path = Path("dist"),
    python: Python = sys.executable,
    kind: Literal["auto", "standard", "native", "sdist", "wheel"] = "auto",
    as_json: Json = False,
):
    """Build into an empty directory on the selected runner."""
    show(build.build(read(path), out, python, kind), as_json)


@app.command("verify")
def verify(
    folder: Annotated[Path, typer.Argument()],
    path: Root = Path("."),
    tag: str | None = None,
    platform: Annotated[list[str] | None, typer.Option()] = None,
    as_json: Json = False,
):
    """Check artifacts and write or validate SHA256SUMS."""
    files = build.verify(read(path), folder, tag, tuple(platform or []))
    show(build.digests(files), as_json)


@app.command("publish")
def publish(
    folder: Annotated[Path, typer.Argument()],
    to: Annotated[Destination, typer.Option()],
    path: Root = Path("."),
    tag: str | None = None,
    token_file: Path | None = None,
    dry_run: bool = False,
    as_json: Json = False,
):
    """Publish exactly the verified files to one explicit destination."""
    show(release.publish(read(path), folder, to, tag, dry_run, token_file), as_json)


@app.command("notify")
def announce(
    mode: Literal["release", "pr", "edit"],
    path: Root = Path("."),
    preview: bool = False,
    message_id: Annotated[int | None, typer.Option(min=1)] = None,
    event: Annotated[Path | None, typer.Option(envvar="GITHUB_EVENT_PATH")] = None,
    summary: str = "",
    actor: str = "",
    image: Path | None = None,
    link: Annotated[list[Destination] | None, typer.Option()] = None,
    receipts: Path = Path(".flow/receipts"),
    as_json: Json = False,
):
    """Preview or deliver a Telegram notice independently of publication."""
    if (mode == "edit") != bool(message_id):
        raise typer.BadParameter("Use --message-id only with edit")
    data = json.loads(event.read_text()) if event else {}
    request = Announcement(mode, data, summary, actor, tuple(link or []), message_id, preview)
    show(notify(read(path), request, receipts, image), as_json)


@app.command("family")
def family(
    organization: str, path: Root = Path("."), refresh: bool = False, as_json: Json = False
):
    """List published projects or refresh the family index and both banners."""
    show(inventory(organization, refresh=path if refresh else None), as_json)
