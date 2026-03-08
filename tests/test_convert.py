import csv
from pathlib import Path

import pytest

import convert


class FakePage:
    def __init__(self, text: str) -> None:
        self._text = text

    def extract_text(self) -> str:
        return self._text


class FakePDF:
    def __init__(self, pages: list[FakePage]) -> None:
        self.pages = pages

    def __enter__(self) -> "FakePDF":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


def test_parse_value_ptbr() -> None:
    assert convert.parse_value("1.728,47") == 1728.47
    assert convert.parse_value("-2.208,47") == -2208.47


def test_resolve_pdf_path_returns_existing_file(tmp_path: Path) -> None:
    pdf = tmp_path / "fatura.pdf"
    pdf.write_text("dummy", encoding="utf-8")

    assert convert.resolve_pdf_path(str(pdf)) == pdf


def test_resolve_pdf_path_raises_for_missing_non_default(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)

    with pytest.raises(FileNotFoundError):
        convert.resolve_pdf_path("arquivo-inexistente.pdf")


def test_resolve_pdf_path_uses_latest_from_input(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    input_dir = tmp_path / "input"
    input_dir.mkdir()

    older = input_dir / "fatura_1.pdf"
    newer = input_dir / "fatura_2.pdf"

    older.write_text("old", encoding="utf-8")
    newer.write_text("new", encoding="utf-8")

    # Garante ordem por data de modificação.
    older.touch()
    newer.touch()

    resolved = convert.resolve_pdf_path("input/fatura.pdf")

    assert resolved.resolve() == newer.resolve()


def test_convert_extracts_transactions_and_writes_csv(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pdf_input = tmp_path / "input.pdf"
    pdf_input.write_text("dummy", encoding="utf-8")

    output_csv = tmp_path / "out" / "fatura.csv"

    sample_text = """Header
Lançamentos nesta fatura
Supermercados
01/02 MERCADO TESTE BR R$ 1.234,56
02/02 ESTORNO TESTE BR R$ -12,34
Total da Fatura
"""

    fake_pdf = FakePDF([FakePage(sample_text)])

    def fake_open(path: str) -> FakePDF:
        assert Path(path) == pdf_input
        return fake_pdf

    monkeypatch.setattr(convert.pdfplumber, "open", fake_open)

    total = convert.convert(pdf_input, output_csv)

    assert total == 2
    assert output_csv.exists()

    with output_csv.open("r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    assert rows[0]["data"] == "01/02"
    assert rows[0]["descricao"] == "MERCADO TESTE"
    assert rows[0]["pais"] == "BR"
    assert rows[0]["categoria"] == "Supermercados"
    assert rows[0]["valor"] == "1234.56"
    assert rows[1]["valor"] == "-12.34"
