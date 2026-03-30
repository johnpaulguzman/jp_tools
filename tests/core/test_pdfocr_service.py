import pytest

from jp_tools.core.pdfocr_service import PDFOCRService
from jp_tools.core.ports import PDFOCRPort


class DummyPDFOCRPort(PDFOCRPort):
    def ocr_up(self):
        return "ocr_up"

    def ocr_down(self):
        return "ocr_down"

    def to_markdown(self, input_file: str, pages=None):
        if pages:
            return f"markdown:{input_file}:{pages}"
        return f"markdown:{input_file}"


def test_ocr_up():
    service = PDFOCRService(DummyPDFOCRPort())
    assert service.ocr_up() == "ocr_up"


def test_ocr_down():
    service = PDFOCRService(DummyPDFOCRPort())
    assert service.ocr_down() == "ocr_down"


def test_to_markdown():
    service = PDFOCRService(DummyPDFOCRPort())
    assert service.to_markdown("file.pdf") == "markdown:file.pdf"
    assert service.to_markdown("file.pdf", pages="2-5") == "markdown:file.pdf:2-5"
