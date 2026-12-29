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

