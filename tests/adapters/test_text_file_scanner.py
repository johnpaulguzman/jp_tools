from jp_tools.adapters.text_file_scanner import TextFileScanner


def test_supports_recognized_text_extensions():
    scanner = TextFileScanner()

    assert scanner.supports("notes.md") is True
    assert scanner.supports("config.yaml") is True
    assert scanner.supports("paper.pdf") is False


def test_iter_text_yields_line_numbers(tmp_path):
    file_path = tmp_path / "notes.txt"
    file_path.write_text("a\nb\n", encoding="utf-8")

    scanner = TextFileScanner()
    rows = list(scanner.iter_text(str(file_path)))

    assert rows == [(1, "a"), (2, "b")]
