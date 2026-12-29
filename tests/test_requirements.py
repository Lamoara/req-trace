import pytest

from req_trace.requirements import RequirementsError, parse_requirements

DOC = """\
# Requirements
Introduction.

## Altitude

### PFD-ALT-001 Altimeter setting
Altitude shall be corrected
with the QNH.
Verification: test

### PFD-UI-001: Legibility
Readouts shall be legible.
verification: Inspection
"""


@pytest.mark.req("RT-REQ-001")
def test_reads_every_field():
    first, second = parse_requirements(DOC)
    assert first.id == "PFD-ALT-001"
    assert first.title == "Altimeter setting"
    assert first.text == "Altitude shall be corrected with the QNH."
    assert first.section == "Altitude"
    assert first.verification == "test"
    assert (second.title, second.verification) == ("Legibility", "inspection")


@pytest.mark.req("RT-REQ-001")
def test_verification_is_test_by_default():
    assert parse_requirements("# A-001 Title\nText")[0].verification == "test"


@pytest.mark.req("RT-REQ-001")
def test_text_after_the_next_heading_is_not_part_of_the_requirement():
    [only] = parse_requirements("## A-001 Title\nText\n## Notes\nSomething else")
    assert only.text == "Text"


@pytest.mark.req("RT-REQ-002")
@pytest.mark.parametrize(
    ("document", "message"),
    [
        ("# A-001 One\nText\n# A-001 Two\nText", "A-001 is defined twice"),
        ("# A-001 One\n\n# A-002 Two\nText", "A-001 has no text"),
        ("# A-001 One\nText\nVerification: magic", "line 3: unknown verification method 'magic'"),
        ("# Just a title\nText", "no requirements found"),
        ("", "no requirements found"),
    ],
)
def test_rejects_invalid_documents(document, message):
    with pytest.raises(RequirementsError, match=message):
        parse_requirements(document)


@pytest.mark.req("RT-REQ-003")
def test_ignores_code_blocks():
    document = "# A-001 Real\nText\n```\n# A-002 Example\nText\n```\nmore"
    [only] = parse_requirements(document)
    assert only.text == "Text more"
