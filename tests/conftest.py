import pytest

from req_trace.requirements import Requirement
from req_trace.results import TestResult
from req_trace.trace import build_trace


@pytest.fixture(autouse=True)
def _link_requirements(request, record_property):
    """Writes @pytest.mark.req("RT-...") to the JUnit report."""
    for mark in request.node.iter_markers("req"):
        for id in mark.args:
            record_property("requirement", id)


@pytest.fixture
def trace():
    """One requirement in each state, plus a wrong link and a test without any."""
    requirements = [
        Requirement("X-001", "Good", "It shall work.", section="Core"),
        Requirement("X-002", "Broken", "It shall not break."),
        Requirement("X-003", "=1+1", "It shall be text."),
        Requirement("X-004", "Skipped", "It shall run."),
        Requirement("X-005", "Looks", "It shall look good.", verification="inspection"),
    ]
    results = [
        TestResult("works", "passed", ("X-001",)),
        TestResult("breaks", "failed", ("X-002",), "expected 1, got 2\nstack"),
        TestResult("later", "skipped", ("X-004",)),
        TestResult("typo", "passed", ("X-999",)),
        TestResult("helper", "passed"),
    ]
    return build_trace(requirements, results)
