import sys
import tomllib
from pathlib import Path

from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import Version

from ..domain.project import Matrix, Project, ProjectError, TestOptions


def tests(options: dict, groups: dict, available: dict) -> TestOptions:
    default = next((name for name in ("test", "dev") if name in groups), None)
    group = options.get("group", default)
    if group and group not in groups:
        raise ProjectError(f"Unknown test group {group}")
    extras = tuple(options.get("extras", ()))
    unknown = set(extras).difference(available)
    if unknown:
        raise ProjectError(f"Unknown extras {sorted(unknown)}")
    return TestOptions(group, extras, tuple(options.get("services", ())))


def matrix(flow: dict, requires: str) -> Matrix:
    current = f"{sys.version_info.major}.{sys.version_info.minor}"
    versions = tuple(flow.get("python", [current]))
    systems = tuple(flow.get("systems", [sys.platform]))
    supported = SpecifierSet(requires)
    if not versions or not systems or any(v not in supported for v in versions):
        raise ProjectError(f"Invalid test matrix for Python {requires}")
    return Matrix(versions, systems)


def read(root: Path) -> Project:
    root = root.resolve()
    with (root / "pyproject.toml").open("rb") as file:
        data = tomllib.load(file)
    meta = data.get("project", {})
    if not meta.get("name") or not meta.get("version"):
        raise ProjectError(f"{root} needs a static project name and version")
    tool = data.get("tool", {})
    flow = tool.get("flow", {})
    requires = meta.get("requires-python", "")
    backend = data.get("build-system", {}).get("build-backend")
    native = "cibuildwheel" in tool or backend in {
        "scikit_build_core.build",
        "maturin",
        "mesonpy",
    }
    banner = flow.get("notify", {}).get("banner", "assets/banner-dark.svg")
    return Project(
        root=root,
        name=canonicalize_name(meta["name"], validate=True),
        version=Version(meta["version"]),
        requires=requires,
        dependencies=tuple(map(Requirement, meta.get("dependencies", []))),
        matrix=matrix(flow, requires),
        tests=tests(
            flow.get("test", {}),
            data.get("dependency-groups", {}),
            meta.get("optional-dependencies", {}),
        ),
        native=flow.get("native", native),
        banner=root / banner,
        description=meta.get("description", ""),
        files=tuple(flow.get("wheel-files", [])),
    )
