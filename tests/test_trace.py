import pytest

from req_trace.requirements import Requirement
from req_trace.results import TestResult
from req_trace.trace import Status, build_trace


def status(*outcomes, verification="test"):
    results = [TestResult(o, o, ("A-001",)) for o in outcomes]
    return build_trace([Requirement("A-001", "", "x", verification)], results).rows[0].status


@pytest.mark.req("RT-TRC-001")
@pytest.mark.parametrize(
    ("outcomes", "expected"),
    [
        (["passed"], Status.PASSED),
        (["passed", "passed"], Status.PASSED),
        (["passed", "failed"], Status.FAILED),
        (["passed", "skipped"], Status.NOT_RUN),
        (["skipped", "failed"], Status.FAILED),
        ([], Status.NOT_TESTED),
    ],
)
def test_status(outcomes, expected):
    assert status(*outcomes) is expected


@pytest.mark.req("RT-TRC-002")
def test_reports_unknown_ids(trace):
    assert [id for id, _ in trace.unknown] == ["X-999"]
    assert "X-999 does not exist, named by test: typo" in trace.problems


@pytest.mark.req("RT-TRC-003")
def test_manual_requirements_do_not_count(trace):
    assert trace.counts[Status.MANUAL] == 1
    assert trace.coverage == 25  # 1 of the 4 verified by test
    assert not any("X-005" in p for p in trace.problems)


@pytest.mark.req("RT-TRC-003")
def test_a_manual_requirement_that_has_tests_follows_them():
    assert status("failed", verification="inspection") is Status.FAILED


def test_tests_without_requirement_are_not_a_problem(trace):
    assert [t.name for t in trace.unlinked] == ["helper"]
    assert not any("helper" in p for p in trace.problems)
