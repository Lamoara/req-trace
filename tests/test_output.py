from datetime import date

import pytest
from docx import Document
from openpyxl import load_workbook

from req_trace.cli import main
from req_trace.excel import write_excel
from req_trace.word import write_word


@pytest.mark.req("RT-OUT-001")
def test_excel_matrix(trace, tmp_path):
    path = tmp_path / "matrix.xlsx"
    write_excel(trace, path, "Demo")
    book = load_workbook(path)
    assert book.sheetnames == ["Summary", "Matrix", "Tests"]
    rows = list(book["Matrix"].iter_rows(min_row=2, values_only=True))
    assert [(r[0], r[4], r[5]) for r in rows] == [
        ("X-001", 1, "Passed"),
        ("X-002", 1, "Failed"),
        ("X-003", 0, "Not tested"),
        ("X-004", 1, "Not run"),
        ("X-005", 0, "Manual"),
    ]
    assert book["Tests"].max_row == 6


@pytest.mark.req("RT-OUT-001")
def test_text_that_looks_like_a_formula_stays_text(trace, tmp_path):
    path = tmp_path / "matrix.xlsx"
    write_excel(trace, path, "=Demo")
    book = load_workbook(path)
    assert book["Matrix"]["B4"].value == "=1+1"
    assert book["Matrix"]["B4"].data_type == "s"
    assert book["Summary"]["A1"].data_type == "s"


@pytest.mark.req("RT-OUT-001")
def test_tables_print_on_one_page_width_with_the_header(trace, tmp_path):
    path = tmp_path / "matrix.xlsx"
    write_excel(trace, path, "Demo")
    book = load_workbook(path)
    for sheet in (book["Matrix"], book["Tests"]):
        assert sheet.sheet_properties.pageSetUpPr.fitToPage
        assert (sheet.page_setup.fitToWidth, sheet.page_setup.fitToHeight) == (1, 0)
        assert sheet.print_title_rows == "$1:$1"


@pytest.mark.req("RT-OUT-002")
def test_word_keeps_a_requirement_with_its_tests(trace, tmp_path):
    path = tmp_path / "report.docx"
    write_word(trace, path, "Demo")
    paragraphs = {p.text: p.paragraph_format.keep_with_next for p in Document(path).paragraphs}
    assert paragraphs["It shall work."] is True
    assert not paragraphs["Passed: works"]


@pytest.mark.req("RT-OUT-002")
def test_word_report(trace, tmp_path):
    path = tmp_path / "report.docx"
    write_word(trace, path, "Demo", today=date(2026, 1, 2))
    doc = Document(path)
    text = [p.text for p in doc.paragraphs]
    assert "Demo: unit test report" in text
    assert "Date: 2026-01-02" in text
    assert "X-002 failed: Broken" in text
    assert "X-005 Looks (inspection)" in text
    assert "Failed: breaks (expected 1, got 2)" in text
    assert len(doc.tables[1].rows) == 6


@pytest.fixture
def files(tmp_path):
    def write(requirements="# A-001 One\nText", results='<testcase name="[A-001] ok"/>'):
        (tmp_path / "req.md").write_text(requirements, encoding="utf-8")
        (tmp_path / "res.xml").write_text(f"<testsuite>{results}</testsuite>", encoding="utf-8")
        return [str(tmp_path / "req.md"), str(tmp_path / "res.xml")]

    return write


@pytest.mark.req("RT-OUT-003")
def test_exit_0_and_writes_files(files, tmp_path, capsys):
    xlsx, docx = tmp_path / "m.xlsx", tmp_path / "r.docx"
    assert main([*files(), "--xlsx", str(xlsx), "--docx", str(docx)]) == 0
    assert xlsx.exists() and docx.exists()
    assert "100% of the testable ones pass" in capsys.readouterr().out


@pytest.mark.req("RT-OUT-003")
def test_exit_1_with_open_points(files, capsys):
    assert main(files(results="")) == 1
    assert "A-001 not tested: One" in capsys.readouterr().out


@pytest.mark.req("RT-OUT-003")
def test_exit_2_with_wrong_input(files, capsys):
    assert main(files(requirements="nothing")) == 2
    assert main(["missing.md", "missing.xml"]) == 2
    assert "missing.md" in capsys.readouterr().err
