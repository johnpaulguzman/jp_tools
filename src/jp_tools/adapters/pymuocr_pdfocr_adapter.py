"""PyMuPDF-based OCR adapter implementing the PDFOCRPort interface."""

from jp_tools.core.ports import PDFOCRPort, parse_page_range
from jp_tools.infra.logging_config import get_logger

import pymupdf.layout  # Note that this unused import is necessary to enable layout analysis in pymupdf4llm
import pymupdf4llm

import pathlib
from typing import Optional

logger = get_logger(__name__)


class PyMuOCRPDFOCRAdapter(PDFOCRPort):
    """Convert PDFs to markdown using PyMuPDF4LLM and PyMuPDF Layout."""

    def ocr_up(self) -> None:
        logger.info("PyMuOCR ready; no container necessary.")

    def ocr_down(self) -> None:
        logger.info("PyMuOCR stopped; no container necessary.")

    def to_markdown(self, input_file: str, pages: Optional[str] = None) -> str:
        input_path = pathlib.Path(input_file).expanduser()
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")

        page_list = None
        if pages:
            start, stop = parse_page_range(pages)
            page_list = list(range(start, stop + 1))

        md_text = pymupdf4llm.to_markdown(
            str(input_path), pages=page_list, header=False, footer=False, show_progress=True
        )
        output_path = input_path.with_suffix(".md")
        output_path.write_text(md_text, encoding="utf-8")
        logger.info(f"Wrote markdown to {output_path}")
        return str(output_path)
