# Requirements

## Reading requirements

### RT-REQ-001 Requirement format
The tool shall read as a requirement every Markdown heading that starts with
an identifier, with its title, text, section and verification method.
Verification: test

### RT-REQ-002 Invalid documents
A repeated identifier, a requirement without text, an unknown verification
method or a document without requirements shall be reported as an error.
Verification: test

### RT-REQ-003 Code blocks
Headings inside code blocks shall be ignored.
Verification: test

## Reading results

### RT-RES-001 JUnit format
The tool shall read passed, failed and skipped tests from JUnit XML.
Verification: test

### RT-RES-002 Links to requirements
A test shall be linked to the requirements in square brackets in its name and
in its "requirement" properties.
Verification: test

### RT-RES-003 Invalid reports
A file that is not a JUnit report shall be reported as an error.
Verification: test

## Traceability

### RT-TRC-001 Requirement status
A requirement shall count as passed only if it has tests and all of them
passed.
Verification: test

### RT-TRC-002 Unknown identifiers
A test that names a requirement that does not exist shall be reported.
Verification: test

### RT-TRC-003 Manual verification
Requirements not verified by test shall be listed apart and not count in the
percentage.
Verification: test

## Output

### RT-OUT-001 Excel matrix
The tool shall write a workbook with a summary, the matrix and the tests. Text
that looks like a formula shall be kept as text.
Verification: test

### RT-OUT-002 Word report
The tool shall write a Word report with the summary, the open points and the
detail of each requirement.
Verification: test

### RT-OUT-003 Exit code
The exit code shall be 0 without open points, 1 with them and 2 if the input
cannot be read, so that a CI job can stop on it.
Verification: test

### RT-OUT-004 Document layout
The Excel and Word files shall open without warnings and be readable without
adjusting columns.
Verification: inspection
