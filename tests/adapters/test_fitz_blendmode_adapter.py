import jp_tools.adapters.fitz_blendmode_adapter as blend_module
from jp_tools.adapters.fitz_blendmode_adapter import FitzBlendModeAdapter


class _FakeAnnot:
    def __init__(self):
        self.calls = []

    def update(self, blend_mode):
        self.calls.append(blend_mode)


class _FakePage:
    def __init__(self, annots):
        self._annots = annots

    def annots(self):
        return self._annots


class _FakeDoc:
    def __init__(self, pages):
        self._pages = pages
        self.saved_to = None
        self.closed = False

    def pages(self):
        return self._pages

    def ez_save(self, path):
        self.saved_to = path

    def close(self):
        self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False


def test_overwrite_blendmode_calls_update_save_and_move(monkeypatch, caplog):
    annot1 = _FakeAnnot()
    annot2 = _FakeAnnot()
    fake_doc = _FakeDoc([_FakePage([annot1]), _FakePage([annot2])])
    move_calls = []

    monkeypatch.setattr(blend_module.fitz, "open", lambda _path: fake_doc)
    monkeypatch.setattr(
        blend_module.shutil,
        "move",
        lambda src, dst: move_calls.append((src, dst)),
    )

    FitzBlendModeAdapter().overwrite_blendmode("./some/../file.pdf", blend_mode="Multiply")

    assert annot1.calls == ["Multiply"]
    assert annot2.calls == ["Multiply"]
    assert fake_doc.saved_to.endswith("-output")
    assert fake_doc.closed is True
    assert move_calls and move_calls[0][1].endswith("file.pdf")
    assert "Overwritten blend_mode=Multiply" in caplog.text


def test_overwrite_blendmode_ignores_pages_without_annots(monkeypatch):
    fake_doc = _FakeDoc([_FakePage(None)])

    monkeypatch.setattr(blend_module.fitz, "open", lambda _path: fake_doc)
    monkeypatch.setattr(blend_module.shutil, "move", lambda _src, _dst: None)

    FitzBlendModeAdapter().overwrite_blendmode("file.pdf", blend_mode="Screen")

    assert fake_doc.saved_to.endswith("-output")
