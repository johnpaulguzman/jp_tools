import pytest

import jp_tools.adapters.pymuocr_pdfocr_adapter as pymuocr_adapter
from jp_tools.adapters.pymuocr_pdfocr_adapter import PyMuOCRPDFOCRAdapter


class _FakePyMuPDF4LLM:
    def __init__(self):
        self.calls = []

    def to_markdown(self, path, pages=None, **kwargs):
        self.calls.append((path, pages, kwargs))
        return "RAW_MD"


def test_pymuocr_up_down_prints(caplog):
    adapter = PyMuOCRPDFOCRAdapter()

    adapter.ocr_up()
    adapter.ocr_down()

    assert "no container necessary" in caplog.text


def test_to_markdown_writes_output_md(monkeypatch, tmp_path):
    input_file = tmp_path / "sample.pdf"
    input_file.write_bytes(b"%PDF-1.7")

    fake_ocr = _FakePyMuPDF4LLM()

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(pymuocr_adapter, "pymupdf4llm", fake_ocr)

    adapter = PyMuOCRPDFOCRAdapter()
    out = adapter.to_markdown(str(input_file))

    assert out == str(tmp_path / "sample.md")
    assert fake_ocr.calls == [
        (
            str(input_file),
            None,
            {"header": False, "footer": False, "show_progress": True},
        )
    ]
    assert (tmp_path / "sample.md").read_bytes() == b"RAW_MD"


def test_to_markdown_with_pages(monkeypatch, tmp_path):
    input_file = tmp_path / "sample.pdf"
    input_file.write_bytes(b"%PDF-1.7")

    fake_ocr = _FakePyMuPDF4LLM()

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(pymuocr_adapter, "pymupdf4llm", fake_ocr)

    adapter = PyMuOCRPDFOCRAdapter()
    adapter.to_markdown(str(input_file), pages="2-4")

    assert fake_ocr.calls == [
        (
            str(input_file),
            [2, 3, 4],
            {"header": False, "footer": False, "show_progress": True},
        )
    ]


def test_to_markdown_invalid_pages_raises(monkeypatch, tmp_path):
    input_file = tmp_path / "sample.pdf"
    input_file.write_bytes(b"%PDF-1.7")
    monkeypatch.setattr(pymuocr_adapter, "pymupdf4llm", _FakePyMuPDF4LLM())
    adapter = PyMuOCRPDFOCRAdapter()

    with pytest.raises(ValueError, match="start-stop"):
        adapter.to_markdown(str(input_file), pages="invalid")
