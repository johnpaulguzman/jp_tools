import argparse
import logging
import sys

import pytest

from jp_tools import cli


def test_cli_pymuocr_md_dispatch(monkeypatch):
    called = {}

    def fake_md(path, pages=None):
        called["path"] = path
        called["pages"] = pages

    monkeypatch.setattr(cli.jp_tools, "pymuocr_to_markdown", fake_md)
    monkeypatch.setattr(sys, "argv", ["jpt", "pymuocr", "md", "doc.pdf", "--pages", "1-2"])

    cli.main()

    assert called == {"path": "doc.pdf", "pages": "1-2"}


def test_cli_pymuocr_up_dispatch(monkeypatch):
    called = {"up": 0}

    def fake_up():
        called["up"] += 1

    monkeypatch.setattr(cli.jp_tools, "pymuocr_up", fake_up)
    monkeypatch.setattr(sys, "argv", ["jpt", "pymuocr", "up"])

    cli.main()

    assert called["up"] == 1


def test_cli_pymuocr_down_dispatch(monkeypatch):
    called = {"down": 0}

    def fake_down():
        called["down"] += 1

    monkeypatch.setattr(cli.jp_tools, "pymuocr_down", fake_down)
    monkeypatch.setattr(sys, "argv", ["jpt", "pymuocr", "down"])

    cli.main()

    assert called["down"] == 1


def test_cli_obm_dispatch(monkeypatch):
    called = {}

    def fake_obm(path, blend):
        called["path"] = path
        called["blend"] = blend

    monkeypatch.setattr(cli.jp_tools, "overwrite_blendmode", fake_obm)
    monkeypatch.setattr(sys, "argv", ["jpt", "obm", "doc.pdf", "Screen"])

    cli.main()
    assert called == {"path": "doc.pdf", "blend": "Screen"}


def test_cli_obm_watch_dispatch(monkeypatch):
    called = {}

    def fake_watch(path, blend):
        called["path"] = path
        called["blend"] = blend

    monkeypatch.setattr(cli.jp_tools, "watch_and_overwrite_blendmode", fake_watch)
    monkeypatch.setattr(sys, "argv", ["jpt", "obm", "doc.pdf", "Darken", "--watch"])

    cli.main()
    assert called == {"path": "doc.pdf", "blend": "Darken"}


def test_cli_search_dispatch(monkeypatch):
    called = {}

    def fake_search(file_pattern, pattern):
        called["args"] = (file_pattern, pattern)

    monkeypatch.setattr(cli.jp_tools, "display_matches", fake_search)
    monkeypatch.setattr(
        sys,
        "argv",
        ["jpt", "search", r".*\.md$", "pattern"],
    )

    cli.main()
    assert called["args"] == (r".*\.md$", "pattern")


def test_cli_ocrmypdf_dispatch(monkeypatch):
    called = {}

    def fake_run(path, extra_args=None, use_defaults=True):
        called["path"] = path
        called["extra_args"] = extra_args
        called["use_defaults"] = use_defaults

    monkeypatch.setattr(cli.jp_tools, "run_ocrmypdf", fake_run)
    monkeypatch.setattr(
        sys,
        "argv",
        ["jpt", "ocrmypdf", "doc.pdf", "--language", "eng", "--redo-ocr"],
    )

    cli.main()

    assert called == {
        "path": "doc.pdf",
        "extra_args": ["--language", "eng", "--redo-ocr"],
        "use_defaults": True,
    }


def test_cli_ocrmypdf_dispatch_without_defaults(monkeypatch):
    called = {}

    def fake_run(path, extra_args=None, use_defaults=True):
        called["path"] = path
        called["extra_args"] = extra_args
        called["use_defaults"] = use_defaults

    monkeypatch.setattr(cli.jp_tools, "run_ocrmypdf", fake_run)
    monkeypatch.setattr(
        sys,
        "argv",
        ["jpt", "ocrmypdf", "--no-defaults", "doc.pdf", "--language", "eng"],
    )

    cli.main()

    assert called == {
        "path": "doc.pdf",
        "extra_args": ["--language", "eng"],
        "use_defaults": False,
    }


def test_cli_nougatocr_dispatch_up_down_md(monkeypatch):
    called = {"up": 0, "down": 0, "md": None}

    monkeypatch.setattr(cli.jp_tools, "ocr_up", lambda: called.__setitem__("up", 1))
    monkeypatch.setattr(cli.jp_tools, "ocr_down", lambda: called.__setitem__("down", 1))
    monkeypatch.setattr(
        cli.jp_tools,
        "to_markdown",
        lambda path, pages=None: called.__setitem__("md", (path, pages)),
    )

    monkeypatch.setattr(sys, "argv", ["jpt", "nougatocr", "up"])
    cli.main()
    monkeypatch.setattr(sys, "argv", ["jpt", "nougatocr", "down"])
    cli.main()
    monkeypatch.setattr(sys, "argv", ["jpt", "nougatocr", "md", "a.pdf", "--pages", "1-2"])
    cli.main()

    assert called == {"up": 1, "down": 1, "md": ("a.pdf", "1-2")}


def test_cli_nougatocr_invalid_subcommand_exits(monkeypatch):
    def fake_parse_known_args(self):
        return (
            argparse.Namespace(
                command="nougatocr",
                nougatocr_cmd="bad",
                input_file="x",
                pages=None,
                verbose=False,
            ),
            [],
        )

    monkeypatch.setattr(cli.argparse.ArgumentParser, "parse_known_args", fake_parse_known_args)
    with pytest.raises(SystemExit):
        cli.main()


def test_cli_unknown_command_exits(monkeypatch):
    def fake_parse_known_args(self):
        return (argparse.Namespace(command="unknown", verbose=False), [])

    monkeypatch.setattr(cli.argparse.ArgumentParser, "parse_known_args", fake_parse_known_args)
    with pytest.raises(SystemExit):
        cli.main()


def test_cli_verbose_flag_enables_debug_logging(monkeypatch):
    level_calls = []
    # cli.py imports set_log_level directly into its namespace, so patch there
    monkeypatch.setattr(cli, "set_log_level", lambda level: level_calls.append(level))
    monkeypatch.setattr(cli.jp_tools, "overwrite_blendmode", lambda _f, _b: None)
    monkeypatch.setattr(sys, "argv", ["jpt", "--verbose", "obm", "doc.pdf"])

    cli.main()

    assert logging.DEBUG in level_calls


def test_cli_version_exits_cleanly(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["jpt", "--version"])
    with pytest.raises(SystemExit) as exc_info:
        cli.main()
    assert exc_info.value.code == 0


def test_cli_check_gpu_dispatch(monkeypatch):
    called = {}
    monkeypatch.setattr(
        cli.jp_tools, "run_gpu_check", lambda: called.__setitem__("called", True) or True
    )
    monkeypatch.setattr(sys, "argv", ["jpt", "check-gpu"])

    cli.main()

    assert called.get("called") is True


def test_cli_check_gpu_exits_nonzero_on_failure(monkeypatch):
    monkeypatch.setattr(cli.jp_tools, "run_gpu_check", lambda: False)
    monkeypatch.setattr(sys, "argv", ["jpt", "check-gpu"])

    with pytest.raises(SystemExit) as exc_info:
        cli.main()
    assert exc_info.value.code == 1
