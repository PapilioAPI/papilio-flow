from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from packaging.utils import canonicalize_name

from ..domain.project import Project, ProjectError
from ..infra.project import read


def order(projects: list[Project]) -> list[list[str]]:
    versions = {p.name: p.version for p in projects}
    if len(versions) != len(projects):
        raise ProjectError("Duplicate project name")
    graph = TopologicalSorter[str]()
    for p in projects:
        graph.add(p.name)
        for requirement in p.dependencies:
            dep = canonicalize_name(requirement.name)
            if dep not in versions or (
                requirement.marker and not requirement.marker.evaluate()
            ):
                continue
            if versions[dep] not in requirement.specifier:
                raise ProjectError(f"{p.name} requires {requirement}, found {versions[dep]}")
            graph.add(p.name, dep)
    try:
        graph.prepare()
    except CycleError as exc:
        raise ProjectError(f"Dependency cycle {exc.args[1]}") from exc
    groups = []
    while graph.is_active():
        batch = sorted(graph.get_ready())
        groups.append(batch)
        graph.done(*batch)
    return groups


def plan(paths: list[Path]) -> dict:
    projects = [read(path) for path in paths]
    return {
        "order": order(projects),
        "projects": [
            dict(
                name=p.name,
                version=str(p.version),
                native=p.native,
                python=p.matrix.python,
                systems=p.matrix.systems,
                requires=p.requires,
                extras=p.tests.extras,
                services=p.tests.services,
            )
            for p in projects
        ],
    }
