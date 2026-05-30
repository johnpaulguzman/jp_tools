from jp_tools.adapters.text_file_scanner import TextFileScanner
from jp_tools.core.ports import PDFScannerPort
from jp_tools.infra.logging_config import get_logger

from termcolor import colored

import os
import re
import shutil
from typing import Optional, Dict, Generator, Any, List, Union, Pattern, Match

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
            for line_header, text, matches in self._iter_matches(
                file_path,
                search_regex,
                scanner_kind=scanner_kind,
            ):
                if not file_header_displayed:
                    colored_file = self._color_match(
                        file_path, file_match, color="green", on_color="on_black"
                    )
                    header_text = f"Match in file: {colored_file}"
                    print(self._format_header(header_text, "=", "="))
                    file_header_displayed = True
                    matches_found += 1

                self._print_match_header(line_header, text, matches)

        print(f"\r{' ' * self.TERMINAL_SIZE}\r", end="", flush=True)
        logger.info(f"Search complete. Found {matches_found} matching files.")

    def _get_visual_length(self, text: str) -> int:
        """Get visual length accounting for ANSI color codes."""
        ansi_escape = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
        return len(ansi_escape.sub("", text))

    def _format_header(
        self, header: str, left_delimiter: str = "=", right_delimiter: str = "="
    ) -> str:
        """Format header with left and right delimiters, spaces, filling full terminal width."""
        total_width = self.TERMINAL_SIZE
        # Account for spaces around the header: " header "
        max_header_width = total_width - 2

        if len(header) > max_header_width:
            header = header[:max_header_width]

        # Calculate padding for delimiters on each side (excluding the spaces)
        delimiter_space = total_width - len(header) - 2
        left_pad = delimiter_space // 2
        right_pad = delimiter_space - left_pad

        return left_delimiter * left_pad + " " + header + " " + right_delimiter * right_pad

    def _print_match_header(self, header_text: str, content: str, matches: List[Match]) -> None:
        """Print a match with header and colored content."""
        colored_header = colored(header_text, color="green", on_color="on_black")
        print(self._format_header(colored_header, ">", "<"))
        print(self._color_match(content, matches, color="yellow", on_color="on_black"))
        print()

    def _color_match(self, text: str, matches: Union[Match, List[Match]], **kwargs) -> str:
        """Color matches in text."""
        if not matches:
            return text

        matches = [matches] if not isinstance(matches, list) else matches
        sorted_matches = sorted(matches, key=lambda m: m.span()[0])

        result = []
        last_end = 0
        for match in sorted_matches:
            start, end = match.span()
            result.append(text[last_end:start])
            result.append(colored(text[start:end], **kwargs))
            last_end = end
        result.append(text[last_end:])

        return "".join(result)

    def _realtime_display(self, text: str) -> None:
        """Display text in real-time, truncating if needed."""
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

    def _iter_matches(
        self, input_file: str, regex: Pattern, *, scanner_kind: Optional[str] = None
    ) -> Generator[tuple[str, str, List[Match]], None, None]:
        """Yield tuples of (header, text, matches) grouped by line/page."""
        scanner_kind = scanner_kind or self._scanner_kind(input_file)
        if scanner_kind == "text":
            for line_number, text in self._text_scanner.iter_text(input_file):
                matches = list(regex.finditer(text))
                if matches:
                    yield f"L.{line_number}", text, matches

        elif scanner_kind == "pdf":
            for page_number, text in self._pdf_scanner.iter_text(input_file):
                matches = list(regex.finditer(text))
                if matches:
                    yield f"P.{page_number}", text, matches
            for page_number, text in self._pdf_scanner.iter_annotation(input_file):
                matches = list(regex.finditer(text))
                if matches:
                    yield f"A.{page_number}", text, matches
