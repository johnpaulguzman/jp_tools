from jp_tools.core.ports import OCRmyPDFPort

from typing import List, Optional


class OCRmyPDFService:
    """Service for OCRmyPDF-backed PDF-to-PDF processing."""

    def __init__(self, ocrmypdf_port: OCRmyPDFPort) -> None:
        self._port = ocrmypdf_port

    def ocr_pdf(
        self, input_file: str, extra_args: Optional[List[str]] = None, use_defaults: bool = True
    ) -> str:
        """Run OCR on a PDF file and return the output path."""
        return self._port.ocr_pdf(input_file, extra_args, use_defaults)
