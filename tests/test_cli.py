import pytest

from req_trace.cli import main


@pytest.fixture
def files(tmp_path):
    def write(requirements="# A-001 One\nText", results='<testcase name="[A-001] ok"/>'):
        (tmp_path / "req.md").write_text(requirements, encoding="utf-8")
        (tmp_path / "res.xml").write_text(f"<testsuite>{results}</testsuite>", encoding="utf-8")
        return [str(tmp_path / "req.md"), str(tmp_path / "res.xml")]

    return write


@pytest.mark.req("RT-OUT-003")
def test_exit_0_when_all_is_covered(files, capsys):
    assert main(files()) == 0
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
