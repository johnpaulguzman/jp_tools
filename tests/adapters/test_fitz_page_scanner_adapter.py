import jp_tools.adapters.fitz_page_scanner_adapter as scanner_module
from jp_tools.adapters.fitz_page_scanner_adapter import FitzPageScannerAdapter


class _FakeAnnot:
    def __init__(self, content):
        self.info = {"content": content}


class _FakeAnnotMissingContent:
    def __init__(self):
        self.info = {}


class _FakePage:
    def __init__(self, number, text, annots):
        self.number = number
        self._text = text
        self._annots = annots

    def annots(self):
        return self._annots

    def get_text(self):
        return self._text


class _FakeDoc:
    def __init__(self, pages):
        self._pages = pages

    def pages(self):
        return self._pages

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_iter_annotation_and_text(monkeypatch):
    pages = [
        _FakePage(0, "page zero", [_FakeAnnot("a1"), _FakeAnnot("a2")]),
        _FakePage(1, "page one", [_FakeAnnot("b1")]),
    ]
    monkeypatch.setattr(scanner_module.fitz, "open", lambda _path: _FakeDoc(pages))

    adapter = FitzPageScannerAdapter()
    annots = list(adapter.iter_annotation("./x/../demo.pdf"))
    texts = list(adapter.iter_text("./x/../demo.pdf"))

    assert annots == [(1, "a1"), (1, "a2"), (2, "b1")]
    assert texts == [(1, "page zero"), (2, "page one")]


def test_iter_annotation_skips_pages_without_annots(monkeypatch):
    pages = [
        _FakePage(0, "page zero", None),
        _FakePage(1, "page one", [_FakeAnnot("b1")]),
    ]
    monkeypatch.setattr(scanner_module.fitz, "open", lambda _path: _FakeDoc(pages))

    adapter = FitzPageScannerAdapter()
    annots = list(adapter.iter_annotation("./x/../demo.pdf"))

    assert annots == [(2, "b1")]


def test_iter_annotation_with_missing_content_key(monkeypatch):
    pages = [_FakePage(0, "page zero", [_FakeAnnotMissingContent()])]
    monkeypatch.setattr(scanner_module.fitz, "open", lambda _path: _FakeDoc(pages))

    adapter = FitzPageScannerAdapter()
    annots = list(adapter.iter_annotation("demo.pdf"))

    assert annots == [(1, "")]
