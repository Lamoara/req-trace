"""Reads test results in JUnit XML, the format most test runners can write.

A test says which requirements it checks in its name, "[PFD-ALT-001] ...",
or with a property called "requirement", which suits pytest better.
"""

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass

from req_trace.requirements import ID

_TAG = re.compile(rf"\[({ID}(?:\s*,\s*{ID})*)\]")


class ResultsError(ValueError):
    """The file is not a usable JUnit report."""


@dataclass(frozen=True)
class TestResult:
    __test__ = False  # not a test class, whatever pytest thinks of the name

    name: str
    outcome: str  # passed, failed or skipped
    requirements: tuple[str, ...] = ()
    message: str = ""


def parse_results(xml: str | bytes) -> list[TestResult]:
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as error:
        raise ResultsError(f"not valid XML: {error}") from error
    if root.tag not in ("testsuites", "testsuite"):
        raise ResultsError(f"not a JUnit report: root element is <{root.tag}>")
    return [_result(case) for case in root.iter("testcase")]


def _result(case: ET.Element) -> TestResult:
    name = case.get("name", "")
    ids = [i.strip() for tag in _TAG.findall(name) for i in tag.split(",")]
    ids += [
        prop.get("value", "")
        for prop in case.iterfind("properties/property")
        if prop.get("name") == "requirement"
    ]

    outcome, message = "passed", ""
    for tag, value in (("skipped", "skipped"), ("failure", "failed"), ("error", "failed")):
        if (node := case.find(tag)) is not None:
            outcome = value
            message = node.get("message") or (node.text or "").strip()
    clean = " ".join(_TAG.sub("", name).split())
    return TestResult(clean, outcome, tuple(dict.fromkeys(ids)), message)
