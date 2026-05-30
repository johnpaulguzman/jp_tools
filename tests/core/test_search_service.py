import os
import re

from jp_tools.adapters.text_file_scanner import TextFileScanner
from jp_tools.core.ports import PDFScannerPort
from jp_tools.core.search_service import SearchService


class DummyPDFScannerPort(PDFScannerPort):
    def __init__(self):
        self.annotation_calls = 0
        self.text_calls = 0

    def iter_annotation(self, input_file):
        self.annotation_calls += 1
        yield 1, "annot text"

    def iter_text(self, input_file):
        self.text_calls += 1
        yield 1, "page text"


def _make_service(pdf_scanner):
    return SearchService(pdf_scanner, TextFileScanner())


def test_iter_matches_page():
    service = _make_service(DummyPDFScannerPort())
    matches = list(service._iter_matches("file.pdf", re.compile("page")))
    assert any("page text" in text for _header, text, _match in matches)


def test_iter_matches_annotation():
    service = _make_service(DummyPDFScannerPort())
    matches = list(service._iter_matches("file.pdf", re.compile("(?:annot|page)")))
    # Now searches both text and annotations, so we should get both
    assert any("page text" in text for _header, text, _match in matches)
    assert any("annot text" in text for _header, text, _match in matches)


def test_iter_matches_in_text_file_uses_line_numbers(tmp_path):
    text_file = tmp_path / "notes.md"
    text_file.write_text("alpha\nbeta alpha\n", encoding="utf-8")

    pdf_scanner = DummyPDFScannerPort()
    service = _make_service(pdf_scanner)
    matches = list(service._iter_matches(str(text_file), re.compile("alpha")))

    assert len(matches) == 2
    assert matches[0][0] == "L.1"
    assert matches[1][0] == "L.2"
    assert pdf_scanner.text_calls == 0
    assert pdf_scanner.annotation_calls == 0


def test_iter_matches_returns_all_matches_per_page():
    class MultiMatchScanner(PDFScannerPort):
        def iter_annotation(self, input_file):
            yield 1, ""

        def iter_text(self, input_file):
            yield 1, "foo bar foo"

    service = _make_service(MultiMatchScanner())
    result = list(service._iter_matches("file.pdf", re.compile("foo")))

    # Multiple matches on same page are grouped together
    assert len(result) == 1
    header, text, match_list = result[0]
    assert header == "P.1"
    assert text == "foo bar foo"
    assert len(match_list) == 2
    assert match_list[0].span() == (0, 3)
    assert match_list[1].span() == (8, 11)


def test_color_match_highlights_substring():
    service = _make_service(DummyPDFScannerPort())
    text = "hello world"
    match = re.search("world", text)
    colored_text = service._color_match(text, match, color="yellow", on_color="on_black")
    assert "hello" in colored_text
    assert "world" in colored_text


def test_realtime_display_short_and_long(capsys):
    service = _make_service(DummyPDFScannerPort())
    service.TERMINAL_SIZE = 10

    service._realtime_display("abc")
    service._realtime_display("abcdefghijklmnopqrstuvwxyz")

    out = capsys.readouterr().out
    assert "abc" in out
    assert "..." in out


def test_match_files_respects_exclude_dirs(tmp_path):
    keep_dir = tmp_path / "keep"
    keep_dir.mkdir()
    excluded = tmp_path / ".git"
    excluded.mkdir()

    (keep_dir / "good.md").write_text("ok", encoding="utf-8")
    (excluded / "hidden.md").write_text("ignored", encoding="utf-8")

    service = _make_service(DummyPDFScannerPort())
    original_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        matches = list(service._match_files(r".*\.md$"))
    finally:
        os.chdir(original_cwd)
    paths = [m["path"] for m in matches]

    assert any("good.md" in p for p in paths)
    assert all("hidden.md" not in p for p in paths)


def test_display_matches_prints_headers(monkeypatch, capsys):
    service = _make_service(DummyPDFScannerPort())
    file_path = "/tmp/doc.pdf"
    file_match = re.search("doc", file_path)

    monkeypatch.setattr(
        service,
        "_match_files",
        lambda _pat: iter([{"path": file_path, "match": file_match}]),
    )
    monkeypatch.setattr(
        service,
        "_iter_matches",
        lambda _path, _pattern, scanner_kind=None: iter(
            [
                ("P.1", "foo bar", re.search("foo", "foo bar")),
                ("L.1", "line text", re.search("line", "line text")),
            ]
        ),
    )

    service.display_matches(".*", "x")
    out = capsys.readouterr().out

    assert "Match in file" in out
    assert "P.1" in out
    assert "L.1" in out


def test_display_matches_shows_line_header_for_text_files(monkeypatch, capsys):
    service = _make_service(DummyPDFScannerPort())
    file_path = "./notes.txt"
    file_match = re.search("notes", file_path)

    monkeypatch.setattr(
        service,
        "_match_files",
        lambda _pat: iter([{"path": file_path, "match": file_match}]),
    )
    monkeypatch.setattr(
        service,
        "_iter_matches",
        lambda _path, _pattern, scanner_kind=None: iter(
            [("L.1", "todo item", re.search("todo", "todo item"))]
        ),
    )

    service.display_matches(".*", "todo")
    out = capsys.readouterr().out

    assert "L.1" in out


def test_match_files_accepts_forward_slash_regex_on_windows_paths(monkeypatch):
    service = _make_service(DummyPDFScannerPort())

    def fake_walk(_base, topdown=True):
        yield (r".\\phd", [], ["notes.pdf", "notes.txt"])

    monkeypatch.setattr("jp_tools.core.search_service.os.walk", fake_walk)

    matches = list(service._match_files(r"phd/.*\.pdf$"))

    assert len(matches) == 1
    assert matches[0]["path"].endswith(r"notes.pdf")


def test_iter_matches_skips_unsupported_extension(tmp_path):
    unsupported = tmp_path / "archive.bin"
    unsupported.write_bytes(b"\x00\x01")

    service = _make_service(DummyPDFScannerPort())
    matches = list(service._iter_matches(str(unsupported), re.compile("anything")))

    assert matches == []


def test_display_matches_skips_unsupported_files(monkeypatch, capsys):
    service = _make_service(DummyPDFScannerPort())
    file_path = "./archive.bin"
    file_match = re.search("archive", file_path)

    monkeypatch.setattr(
        service,
        "_match_files",
        lambda _pat: iter([{"path": file_path, "match": file_match}]),
    )

    service.display_matches(".*", "x")
    out = capsys.readouterr().out

    assert "Match in file" not in out


def test_format_header_page():
    service = _make_service(DummyPDFScannerPort())
    service.TERMINAL_SIZE = 40

    header = "L.1"
    formatted = service._format_header(header, ">", "<")

    assert len(formatted) == 40
    assert ">" in formatted
    assert "<" in formatted
    assert "L.1" in formatted
    assert formatted[0] == ">"
    assert formatted[-1] == "<"


def test_format_header_file():
    service = _make_service(DummyPDFScannerPort())
    service.TERMINAL_SIZE = 40

    header = "Match in file: doc.pdf"
    formatted = service._format_header(header, "=", "=")

    assert len(formatted) == 40
    assert "=" in formatted
    assert "doc.pdf" in formatted
    assert formatted[0] == "="
    assert formatted[-1] == "="


def test_format_header_long_header():
    service = _make_service(DummyPDFScannerPort())
    service.TERMINAL_SIZE = 50

    long_header = "Match in file: somefile.pdf"
    formatted = service._format_header(long_header, ">", "<")

    assert len(formatted) == 50
    assert ">" in formatted
    assert "<" in formatted
    assert "somefile.pdf" in formatted
