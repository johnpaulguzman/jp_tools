from jp_tools.core.blendmode_service import BlendModeService
from jp_tools.core.ports import BlendModePort, FileWatcherPort


class DummyBlendModePort(BlendModePort):
    def __init__(self):
        self.calls = []

    def overwrite_blendmode(self, input_file, blend_mode):
        self.calls.append((input_file, blend_mode))
        return f"blendmode:{blend_mode}:{input_file}"


class DummyFileWatcherPort(FileWatcherPort):
    def __init__(self):
        self.calls = []

    def watch_file(self, input_file, on_modified):
        self.calls.append({"input_file": input_file})
        on_modified(input_file)


def test_overwrite_blendmode():
    service = BlendModeService(DummyBlendModePort(), DummyFileWatcherPort())
    result = service.overwrite_blendmode("file.pdf", "Multiply")
    assert result == "blendmode:Multiply:file.pdf"


def test_watch_and_overwrite_blendmode():
    blendmode_port = DummyBlendModePort()
    filewatcher_port = DummyFileWatcherPort()
    service = BlendModeService(blendmode_port, filewatcher_port)

    service.watch_and_overwrite_blendmode("file.pdf", "Screen")

    assert filewatcher_port.calls == [{"input_file": "file.pdf"}]
    assert blendmode_port.calls == [("file.pdf", "Screen")]
