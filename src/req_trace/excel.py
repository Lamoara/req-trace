"""Traceability matrix as an Excel workbook."""

from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.worksheet.worksheet import Worksheet

from req_trace.trace import Status, Trace

FONT = "Calibri"
COLOURS = {
    Status.PASSED: "C6EFCE",
    Status.FAILED: "FFC7CE",
    Status.NOT_RUN: "FFEB9C",
    Status.NOT_TESTED: "FFEB9C",
    Status.MANUAL: "DDEBF7",
}


def write_excel(trace: Trace, path: Path, project: str) -> None:
    book = Workbook()
    summary = book.active
    summary.title = "Summary"
    matrix = book.create_sheet("Matrix")
    tests = book.create_sheet("Tests")

    _table(
        matrix,
        ["Requirement", "Title", "Section", "Verification", "Tests", "Status"],
        [
            [r.requirement.id, r.requirement.title, r.requirement.section,
             r.requirement.verification, len(r.tests), r.status.value]
            for r in trace.rows
        ],
        widths=[18, 34, 28, 16, 10, 13],
    )
    statuses = f"F2:F{len(trace.rows) + 1}"
    for status, colour in COLOURS.items():
        fill = PatternFill("solid", bgColor=colour)
        matrix.conditional_formatting.add(
            statuses, CellIsRule(operator="equal", formula=[f'"{status.value}"'], fill=fill)
        )

    linked = [
        [r.requirement.id, t.name, t.outcome, t.message] for r in trace.rows for t in r.tests
    ]
    unknown = [[f"{id} (does not exist)", t.name, t.outcome, t.message] for id, t in trace.unknown]
    unlinked = [["", t.name, t.outcome, t.message] for t in trace.unlinked]
    _table(
        tests,
        ["Requirement", "Test", "Outcome", "Message"],
        linked + unknown + unlinked,
        widths=[26, 76, 13, 50],
    )

    _summary(summary, trace, project)
    book.save(path)


def _table(sheet: Worksheet, header: list[str], rows: list[list], widths: list[int]) -> None:
    sheet.append(header)
    for row in rows:
        sheet.append(row)
        for cell in sheet[sheet.max_row]:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if isinstance(cell.value, str):
                cell.data_type = "s"  # a title starting with "=" is text, not a formula
    for cell in sheet[1]:
        cell.font = Font(name=FONT, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F3A5F")
    for column, width in zip("ABCDEFGH", widths):
        sheet.column_dimensions[column].width = width
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    # Print every column on one page and repeat the header
    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A4
    sheet.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 0
    sheet.print_title_rows = "1:1"


def _summary(sheet: Worksheet, trace: Trace, project: str) -> None:
    sheet.append([project])
    sheet["A1"].data_type = "s"
    sheet["A1"].font = Font(name=FONT, bold=True, size=14)
    sheet.append([])
    sheet.append(["Requirements", f"=COUNTA(Matrix!A2:A{len(trace.rows) + 1})"])
    first = sheet.max_row + 1
    # Formulas, so the summary follows if somebody updates the matrix by hand.
    for status in Status:
        row = sheet.max_row + 1
        sheet.append([status.value, f"=COUNTIF(Matrix!F2:F{len(trace.rows) + 1},A{row})"])
        sheet.cell(row, 1).fill = PatternFill("solid", fgColor=COLOURS[status])
    manual = first + list(Status).index(Status.MANUAL)
    row = sheet.max_row + 2
    sheet.cell(row, 1, "Tested and passing").font = Font(name=FONT, bold=True)
    sheet.cell(row, 2, f"=IF(B3=B{manual},1,B{first}/(B3-B{manual}))").number_format = "0%"
    sheet.column_dimensions["A"].width = 24
    sheet.column_dimensions["B"].width = 12
