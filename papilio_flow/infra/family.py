"""Render the framework's bilingual package index and its transparent SVG header."""

import base64
import hashlib
import re
from pathlib import Path
from xml.etree import ElementTree

from ..domain.family import Member

TEMPLATE = Path(__file__).with_name("family.svg")
GROUPS = (
    ("HTTP and auth", "وب و دسترسی", "http fastapi litestar"),
    ("Database", "پایگاه داده", "sql sqlalchemy tortoise oxyde"),
    ("Tasks and events", "تسک و پیام", "taskiq celery faststream"),
    ("State and caching", "دادهٔ مشترک و کش", "redis cache"),
    ("Search and graphs", "جست‌وجو، بردار و گراف", "es ts qdrant chroma neo4j"),
    ("File processing", "فایل و ذخیره‌سازی", "files storage docs pdf image av"),
    ("Application tools", "ابزارهای برنامه", "helpers cli security locale tabular"),
    ("Computation", "محاسبات", "numpilio wingpilio"),
)


def table(packages: list[Member], fa: bool) -> str:
    available = {p.repo.split("/")[-1].removeprefix("papilio-"): p for p in packages}
    lines = ["| بخش | بسته‌ها |" if fa else "| Area | Packages |", "| --- | --- |"]
    for en, pr, keys in (*GROUPS, ("More libraries", "کتابخانه‌های دیگر", "")):
        row = []
        for key in keys.split() if keys else sorted(available):
            item = available.pop(key, None)
            if item:
                row.append(f"[`{item.name}`](https://github.com/{item.repo})")
        if row:
            lines.append(f"| {pr if fa else en} | {' · '.join(row)} |")
    return "\n".join(lines)


def color(name: str, svg: bytes | None) -> str:
    if svg:
        gradient = ElementTree.fromstring(svg).find(".//*[@id='accent']")
        if gradient is not None and len(gradient):
            value = gradient[0].get("stop-color", "")
            if re.fullmatch("#[0-9a-fA-F]{6}", value):
                return value
    return "#" + hashlib.sha256(name.encode()).hexdigest()[:6]


def flight(index: int, count: int, name: str, color: str) -> str:
    # Each side uses a staggered formation. Wings fold around their own thorax.
    side = -1 if index % 2 == 0 else 1
    column = index // 2 % 4
    row = index // 8
    rows = (count + 7) // 8
    x = 600 + side * (283 + column * 74 + (row % 2) * 18)
    y = 180 + (row - (rows - 1) / 2) * min(74, 288 / rows) + side * (column - 1.5) * 12
    size = min(1, 4 / rows) * (0.72 + 0.12 * ((index * 7) % 4))
    delay = index / count * 3
    return f'''  <g transform="translate({x} {y:.2f}) rotate({-side * 20}) scale({size:.3f})" color="{color}">
    <title>{name}</title>
    <g class="flight" style="--dx:{-side * (abs(x - 600) - 165)}px;--dy:{180 - y:.2f}px;--delay:{delay:.3f}s">
      <g class="flutter"><use href="#butterfly"/></g>
    </g>
  </g>'''


def banner(assets: Path, colors: list[tuple[str, str]], theme: str) -> str:
    logo = base64.b64encode((assets / f"logo-{theme}.png").read_bytes()).decode()
    formation = "\n".join(flight(i, len(colors), *pair) for i, pair in enumerate(colors))
    template = TEMPLATE.read_text()
    return (
        template.replace("{{formation}}", formation)
        .replace("{{logo}}", logo)
        .replace("{{brightness}}", "4" if theme == "dark" else "1")
    )


def update(root: Path, libraries: list[Member], colors: list[tuple[str, str]]) -> None:
    """Render both languages and themes before replacing any of the four files."""
    assets = root / "assets"
    changes = {}
    for theme in ("light", "dark"):
        changes[assets / f"banner-{theme}.svg"] = banner(assets, colors, theme)
    for name in ("README.md", "README.fa.md"):
        path = root / name
        before, body = path.read_text().split("<!-- family:start -->")
        _, after = body.split("<!-- family:end -->")
        content = table(libraries, name == "README.fa.md")
        changes[path] = (
            before + "<!-- family:start -->\n\n" + content + "\n\n<!-- family:end -->" + after
        )
    for target, value in changes.items():
        target.write_text(value)
