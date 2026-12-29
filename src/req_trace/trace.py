"""Links requirements with the tests that check them."""

from collections import Counter
from dataclasses import dataclass
from enum import StrEnum

from req_trace.requirements import Requirement
from req_trace.results import TestResult


class Status(StrEnum):
    PASSED = "Passed"
    FAILED = "Failed"
    NOT_RUN = "Not run"
    NOT_TESTED = "Not tested"
    MANUAL = "Manual"


@dataclass(frozen=True)
class Row:
    requirement: Requirement
    tests: tuple[TestResult, ...]
    status: Status


@dataclass(frozen=True)
class Trace:
    rows: tuple[Row, ...]
    unknown: tuple[tuple[str, TestResult], ...]  # tests that name an id that does not exist
    unlinked: tuple[TestResult, ...]  # tests that name no requirement

    @property
    def counts(self) -> Counter:
        return Counter(row.status for row in self.rows)

    @property
    def coverage(self) -> float:
        """Share of the requirements verified by test that pass, from 0 to 100."""
        testable = [r for r in self.rows if r.status is not Status.MANUAL]
        if not testable:
            return 100.0
        return 100 * sum(r.status is Status.PASSED for r in testable) / len(testable)

    @property
    def problems(self) -> list[str]:
        found = [
            f"{row.requirement.id} {row.status.lower()}: {row.requirement.title}"
            for row in self.rows
            if row.status not in (Status.PASSED, Status.MANUAL)
        ]
        found += [f"{id} does not exist, named by test: {test.name}" for id, test in self.unknown]
        return found


def _status(requirement: Requirement, tests: tuple[TestResult, ...]) -> Status:
    outcomes = {test.outcome for test in tests}
    if "failed" in outcomes:
        return Status.FAILED
    # A skipped test proves nothing, even if others for the same requirement pass.
    if "skipped" in outcomes:
        return Status.NOT_RUN
    if "passed" in outcomes:
        return Status.PASSED
    return Status.NOT_TESTED if requirement.verification == "test" else Status.MANUAL


def build_trace(requirements: list[Requirement], results: list[TestResult]) -> Trace:
    rows = []
    for requirement in requirements:
        tests = tuple(t for t in results if requirement.id in t.requirements)
        rows.append(Row(requirement, tests, _status(requirement, tests)))
    known = {r.id for r in requirements}
    return Trace(
        rows=tuple(rows),
        unknown=tuple((id, t) for t in results for id in t.requirements if id not in known),
        unlinked=tuple(t for t in results if not t.requirements),
    )
