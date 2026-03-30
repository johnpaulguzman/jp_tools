from jp_tools.core.ports import PDFOCRPort

from typing import Optional


class PDFOCRService:
    """Service for PDF OCR operations and conversion to markdown."""

    def __init__(self, pdfocr_port: PDFOCRPort) -> None:
        self._port = pdfocr_port

    def ocr_up(self) -> None:
        """Start the OCR backend/container."""
        return self._port.ocr_up()

    def ocr_down(self) -> None:
        """Stop the OCR backend/container."""
        return self._port.ocr_down()

    def to_markdown(self, input_file: str, pages: Optional[str] = None) -> str:
        """Convert a PDF file to markdown using OCR."""
        return self._port.to_markdown(input_file, pages)
