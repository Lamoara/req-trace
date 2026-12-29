"""Test report as a Word document."""

from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from req_trace.trace import Status, Trace

STYLE = "Light Grid Accent 1"
COLOURS = {
    Status.PASSED: RGBColor(0x1E, 0x7B, 0x34),
    Status.FAILED: RGBColor(0xB0, 0x1E, 0x1E),
    Status.NOT_RUN: RGBColor(0x9A, 0x67, 0x00),
    Status.NOT_TESTED: RGBColor(0x9A, 0x67, 0x00),
    Status.MANUAL: RGBColor(0x1F, 0x4E, 0x79),
}


def write_word(trace: Trace, path: Path, project: str, today: date | None = None) -> None:
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10.5)
    for section in doc.sections:
        section.left_margin = section.right_margin = Cm(2)

    doc.add_heading(f"{project}: unit test report", level=0)
    doc.add_paragraph(f"Date: {(today or date.today()).isoformat()}")

    doc.add_heading("Summary", level=1)
    doc.add_paragraph(
        f"{len(trace.rows)} requirements. {trace.coverage:.0f}% of those verified by test "
        f"are tested and passing."
    )
    table = _table(doc, ["Status", "Requirements"], [Cm(5), Cm(3.5)])
    for status in Status:
        cells = table.add_row().cells
        _coloured(cells[0], status)
        cells[1].text = str(trace.counts[status])

    doc.add_heading("Open points", level=1)
    if trace.problems:
        for problem in trace.problems:
            doc.add_paragraph(problem, style="List Bullet")
    else:
        doc.add_paragraph("None.")
    manual = [r.requirement for r in trace.rows if r.status is Status.MANUAL]
    if manual:
        doc.add_paragraph("To be verified by hand:")
        for requirement in manual:
            doc.add_paragraph(
                f"{requirement.id} {requirement.title} ({requirement.verification})",
                style="List Bullet",
            )

    doc.add_heading("Traceability", level=1)
    table = _table(doc, ["Requirement", "Title", "Tests", "Status"], [Cm(4), Cm(8), Cm(2), Cm(3)])
    for row in trace.rows:
        cells = table.add_row().cells
        cells[0].text = row.requirement.id
        cells[1].text = row.requirement.title
        cells[2].text = str(len(row.tests))
        _coloured(cells[3], row.status)
    _fix_widths(table, [Cm(4), Cm(8), Cm(2), Cm(3)])

    doc.add_heading("Detail", level=1)
    for row in trace.rows:
        doc.add_heading(f"{row.requirement.id} {row.requirement.title}", level=2)
        # Keep the requirement on the same page as its tests
        doc.add_paragraph(row.requirement.text).paragraph_format.keep_with_next = True
        for number, test in enumerate(row.tests, start=1):
            text = f"{test.outcome.capitalize()}: {test.name}"
            if test.outcome == "failed" and test.message:
                text += f" ({test.message.splitlines()[0]})"
            item = doc.add_paragraph(text, style="List Bullet")
            item.paragraph_format.keep_with_next = number < len(row.tests)
        if not row.tests:
            doc.add_paragraph(f"{row.status.value}.")
    doc.save(path)


def _table(doc, header: list[str], widths: list):
    table = doc.add_table(rows=1, cols=len(header), style=STYLE)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    for cell, title in zip(table.rows[0].cells, header):
        cell.text = title
    # Repeat the header when the table runs over several pages
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    table.rows[0]._tr.get_or_add_trPr().append(repeat)
    _fix_widths(table, widths)
    return table


def _fix_widths(table, widths: list) -> None:
    table.autofit = False
    for column, width in zip(table.columns, widths):
        column.width = width
        for cell in column.cells:
            cell.width = width


def _coloured(cell, status: Status) -> None:
    run = cell.paragraphs[0].add_run(status.value)
    run.font.color.rgb = COLOURS[status]
