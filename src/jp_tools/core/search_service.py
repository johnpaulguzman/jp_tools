from jp_tools.adapters.text_file_scanner import TextFileScanner
from jp_tools.core.ports import PDFScannerPort
from jp_tools.infra.logging_config import get_logger

from termcolor import colored

import os
import re
import shutil
from typing import Optional, Dict, Generator, Tuple, Any

logger = get_logger(__name__)


class SearchService:
    EXCLUDE_DIRS = {".git", ".ipynb_checkpoints", "__pycache__", "node_modules"}

    def __init__(self, pdf_scanner: PDFScannerPort, text_scanner: TextFileScanner) -> None:
        self._pdf_scanner = pdf_scanner
        self._text_scanner = text_scanner
        self.TERMINAL_SIZE = shutil.get_terminal_size().columns

    def display_matches(self, file_pattern: str, pattern: str) -> None:
        """Search files for a pattern and display matches."""
        logger.info(f"Starting search with file_pattern={file_pattern}, pattern={pattern}")
        search_regex = re.compile(pattern)
        matches_found = 0
        for matched_file in self._match_files(file_pattern):
            file_path, file_match = matched_file["path"], matched_file["match"]
            scanner_kind = self._scanner_kind(file_path)
            if scanner_kind is None:
                continue
            self._realtime_display("Searching in file: " + file_path)

            file_header_displayed = False
            for line_header, text, match in self._iter_matches(
                file_path,
                search_regex,
                scanner_kind=scanner_kind,
            ):
                if not file_header_displayed:
                    self._print_file_match_header(file_path, file_match)
                    file_header_displayed = True
                    matches_found += 1

                self._print_match_line(line_header, text, match)
        # Clear terminal after search
        print(f"\r{' ' * self.TERMINAL_SIZE}\r", end="", flush=True)
        logger.info(f"Search complete. Found {matches_found} matching files.")

    def _get_visual_length(self, text: str) -> int:
        """Get the visual length of text, accounting for ANSI color codes."""
        ansi_escape = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
        return len(ansi_escape.sub("", text))

    def _format_centered_header(self, text: str, visual_length: Optional[int] = None) -> str:
        """Format text centered between equal signs using full terminal width."""
        if visual_length is None:
            visual_length = self._get_visual_length(text)

        total_padding = self.TERMINAL_SIZE - visual_length - 2
        left_padding = total_padding // 2
        right_padding = total_padding - left_padding

        return f"{'=' * left_padding} {text} {'=' * right_padding}"

    def _print_file_match_header(self, file_path: str, file_match) -> None:
        colored_file = self._color_match(file_path, file_match, color="green", on_color="on_black")
        header_text = f"Match in file: {colored_file}"
        visual_length = self._get_visual_length(header_text)

        print("=" * self.TERMINAL_SIZE)
        print(self._format_centered_header(header_text, visual_length))
        print("=" * self.TERMINAL_SIZE)

    def _print_match_line(self, line_header: str, text: str, match) -> None:
        colored_header = colored(line_header, color="green", on_color="on_black")
        print(self._format_centered_header(colored_header))
        print(self._color_match(text, match, color="yellow", on_color="on_black"))
        print()  # Extra newline for better separation between matches

    def _color_match(self, text: str, match, **kwargs) -> str:
        start, end = match.span()
        colored_text = text[:start] + colored(text[start:end], **kwargs) + text[end:]
        return colored_text

    def _realtime_display(self, text: str) -> None:
        """Display text in real-time, truncating if needed to fit terminal width."""
        if len(text) <= self.TERMINAL_SIZE:
            padded_text = f"{text:<{self.TERMINAL_SIZE}}"
        else:
            keep = max(self.TERMINAL_SIZE - 3, 1)
            half = keep // 2
            truncated_text = text[:half] + "..." + text[-(keep - half) :]
            padded_text = f"{truncated_text:<{self.TERMINAL_SIZE}}"
        print(f"\r{padded_text}", end="", flush=True)

    def _match_files(self, file_pattern: str) -> Generator[Dict[str, Any], None, None]:
        file_regex = re.compile(file_pattern)
        for root, dirs, files in os.walk(os.curdir, topdown=True):
            dirs[:] = [d for d in dirs if d not in self.EXCLUDE_DIRS]
            for file in files:
                path = os.path.join(root, file)
                normalized_path = path.replace("\\", "/")
                match = file_regex.search(normalized_path)
                if match:
                    yield {"path": normalized_path, "match": match}

    def _scanner_kind(self, input_file: str) -> Optional[str]:
        if self._pdf_scanner.supports(input_file):
            return "pdf"
        if self._text_scanner.supports(input_file):
            return "text"
        return None

    def _iter_matches(self, input_file: str, regex, *, scanner_kind: Optional[str] = None):
        scanner_kind = scanner_kind or self._scanner_kind(input_file)
        if scanner_kind == "text":
            for line_number, text in self._text_scanner.iter_text(input_file):
                for match in regex.finditer(text):
                    yield f"L.{line_number}", text, match

        elif scanner_kind == "pdf":
            for page_number, text in self._pdf_scanner.iter_text(input_file):
                for match in regex.finditer(text):
                    yield f"P.{page_number}", text, match
            for page_number, text in self._pdf_scanner.iter_annotation(input_file):
                for match in regex.finditer(text):
                    yield f"A.{page_number}", text, match
