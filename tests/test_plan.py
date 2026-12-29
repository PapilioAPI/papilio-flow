from dataclasses import replace

import pytest
from packaging.requirements import Requirement

from papilio_flow.domain.project import ProjectError
from papilio_flow.infra.project import read
from papilio_flow.services.plan import order
from papilio_flow.services.test import test_wheel as execute


def test_runtime_dependencies_only(project):
    user = replace(project, name="user", dependencies=(Requirement("example==0.1.0"),))
    optional = replace(
        project, name="optional", dependencies=(Requirement('user; extra=="test"'),)
    )
    assert order([user, project, optional]) == [["example", "optional"], ["user"]]


def test_wrong_pin(project):
    with pytest.raises(ProjectError, match="requires"):
        order(
            [project, replace(project, name="user", dependencies=(Requirement("example==2"),))]
        )


def test_reject_cycle(project):
    user = replace(project, name="user", dependencies=(Requirement("example"),))
    with pytest.raises(ProjectError, match="cycle"):
        order([user, replace(project, dependencies=(Requirement("user"),))])


def test_reject_duplicate(project):
    with pytest.raises(ProjectError, match="Duplicate"):
        order([project, project])


def test_native_matrix(project):
    path = project.root / "pyproject.toml"
    with path.open("a") as f:
        f.write('[tool.cibuildwheel]\n[tool.flow]\npython=["3.11","3.13"]\n')
    plan = read(project.root)
    assert plan.native and plan.matrix.python == ("3.11", "3.13")


def test_required_service(project, monkeypatch):
    monkeypatch.delenv("EXAMPLE_DB", raising=False)
    tests = replace(project.tests, services=("EXAMPLE_DB",))
    with pytest.raises(ProjectError, match="EXAMPLE_DB"):
        execute(replace(project, tests=tests), None, "3.13", False)
