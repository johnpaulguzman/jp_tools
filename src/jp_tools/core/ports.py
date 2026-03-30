import os
from abc import ABC, abstractmethod
from typing import Callable, Generator, Optional, Tuple


class BlendModePort(ABC):
    """Port interface for blend mode manipulation."""

    @abstractmethod
    def overwrite_blendmode(self, input_file: str, blend_mode: str) -> None:
        """Overwrite blend mode in a PDF file."""
        pass


class FileScanner(ABC):
    """Abstract scanner contract with shared extension support logic."""

    SUPPORTED_EXTENSIONS = frozenset()

    def supports(self, input_file: str) -> bool:
        extension = os.path.splitext(input_file)[1].lower()
        return extension in self.SUPPORTED_EXTENSIONS


class PDFScannerPort(FileScanner):
    """Port interface for scanning PDF pages and annotations."""

    SUPPORTED_EXTENSIONS = frozenset({".pdf"})

    @abstractmethod
    def iter_annotation(self, input_file: str) -> Generator[Tuple[int, str], None, None]:
        """Iterate over PDF annotations."""
        pass

    @abstractmethod
    def iter_text(self, input_file: str) -> Generator[Tuple[int, str], None, None]:
        """Iterate over PDF page text."""
        pass


class PDFOCRPort(ABC):
    """Port interface for PDF OCR operations."""

    @abstractmethod
    def ocr_up(self) -> None:
        """Start the OCR backend/container."""
        pass

    @abstractmethod
    def ocr_down(self) -> None:
        """Stop the OCR backend/container."""
        pass

    @abstractmethod
    def to_markdown(self, input_file: str, pages: Optional[str] = None) -> str:
        """Convert PDF to markdown using OCR."""
        pass


class OCRmyPDFPort(ABC):
    """Port interface for OCRmyPDF-style PDF-in/PDF-out processing."""

    @abstractmethod
    def ocr_pdf(
        self, input_file: str, extra_args: Optional[list] = None, use_defaults: bool = True
    ) -> str:
        """Run OCR on a PDF file and write an OCR'd PDF output."""
        pass


class FileWatcherPort(ABC):
    """Port interface for watching a file and reacting to changes."""

    @abstractmethod
    def watch_file(self, input_file: str, on_modified: Callable[[str], None]) -> None:
        """Watch a file and call `on_modified` when that file changes."""
        pass


def parse_page_range(pages_str: str) -> Tuple[int, int]:
    """Parse 'start-stop' format into (start, stop) tuple.

    Args:
        pages_str: Page range in format 'start-stop', e.g., '2-5'

    Returns:
        Tuple of (start_page, stop_page) as integers

    Raises:
        ValueError: If format is invalid (missing hyphen, non-integer values, etc.)
    """
    try:
        start, stop = [int(x) for x in pages_str.split("-")]
        return start, stop
    except ValueError:
        raise ValueError("pages argument must be in the format 'start-stop', e.g., '2-5'")
