from jp_tools.core.ports import PDFScannerPort

import fitz

import os
from typing import Generator, Tuple


class FitzPageScannerAdapter(PDFScannerPort):
    def _open_pdf(self, input_file: str) -> fitz.Document:
        """Open a PDF file with normalized path."""
        return fitz.open(os.path.normpath(input_file))

    def iter_annotation(self, input_file: str) -> Generator[Tuple[int, str], None, None]:
        with self._open_pdf(input_file) as doc:
            for page in doc.pages():
                annots = page.annots() or []
                for annot in annots:
                    yield page.number + 1, annot.info.get("content", "")

    def iter_text(self, input_file: str) -> Generator[Tuple[int, str], None, None]:
        with self._open_pdf(input_file) as doc:
            for page in doc.pages():
                yield page.number + 1, page.get_text()
