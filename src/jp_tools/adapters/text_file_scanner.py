from jp_tools.core.ports import FileScanner

from typing import Generator, Tuple


class TextFileScanner(FileScanner):
    """Concrete scanner for line-by-line text file traversal."""

    SUPPORTED_EXTENSIONS = frozenset(
        (
            ".bib",
            ".csv",
            ".htm",
            ".html",
            ".ini",
            ".ipynb",
            ".json",
            ".log",
            ".md",
            ".org",
            ".py",
            ".rst",
            ".rtf",
            ".sql",
            ".tex",
            ".toml",
            ".tsv",
            ".txt",
            ".xml",
            ".yaml",
            ".yml",
        )
    )

    def iter_text(self, input_file: str) -> Generator[Tuple[int, str], None, None]:
        with open(input_file, "r", encoding="utf-8", errors="replace") as handle:
            for line_number, line in enumerate(handle, start=1):
                yield line_number, line.rstrip("\n")
