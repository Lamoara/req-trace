import pytest

from req_trace.results import ResultsError, parse_results


def suite(body: str) -> str:
    return f"<testsuites><testsuite>{body}</testsuite></testsuites>"


@pytest.mark.req("RT-RES-001")
def test_reads_outcomes():
    results = parse_results(suite(
        '<testcase name="a"/>'
        '<testcase name="b"><failure message="expected 1"/></testcase>'
        '<testcase name="c"><skipped/></testcase>'
        '<testcase name="d"><error>boom</error></testcase>'
    ))
    assert [r.outcome for r in results] == ["passed", "failed", "skipped", "failed"]
    assert results[1].message == "expected 1"
    assert results[3].message == "boom"


@pytest.mark.req("RT-RES-001")
def test_reads_nested_suites_and_tests_outside_a_suite():
    # node --test puts top level tests directly under <testsuites>
    xml = (
        '<testsuites><testcase name="top"/>'
        '<testsuite><testsuite><testcase name="deep"/></testsuite></testsuite></testsuites>'
    )
    assert [r.name for r in parse_results(xml)] == ["top", "deep"]


@pytest.mark.req("RT-RES-002")
def test_links_by_name():
    [result] = parse_results(suite('<testcase name="[A-001, B-C-002] turns left [A-001]"/>'))
    assert result.requirements == ("A-001", "B-C-002")
    assert result.name == "turns left"


@pytest.mark.req("RT-RES-002")
def test_links_by_property():
    [result] = parse_results(suite(
        '<testcase name="test_x[case-1]"><properties>'
        '<property name="requirement" value="A-001"/><property name="other" value="B-001"/>'
        "</properties></testcase>"
    ))
    assert result.requirements == ("A-001",)
    assert result.name == "test_x[case-1]"


@pytest.mark.req("RT-RES-003")
@pytest.mark.parametrize("xml", ["", "not xml", "<html></html>"])
def test_rejects_other_files(xml):
    with pytest.raises(ResultsError):
        parse_results(xml)
