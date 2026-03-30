import os

import jp_tools.adapters.watchdog_filewatcher_adapter as watcher_module
from jp_tools.adapters.watchdog_filewatcher_adapter import (
    WatchdogFileWatcherAdapter,
)


def test_watch_file_schedules_and_triggers(monkeypatch, tmp_path):
    target_file = tmp_path / "test.pdf"
    target_file.write_text("initial")

    class DummyObserver:
        def __init__(self):
            self.handler = None
            self.directory = None
            self.recursive = None
            self.started = False
            self.stopped = False
            self.joined = False

        def schedule(self, handler, directory, recursive=False):
            self.handler = handler
            self.directory = directory
            self.recursive = recursive

        def start(self):
            self.started = True

        def stop(self):
            self.stopped = True

        def join(self):
            self.joined = True

    observer = DummyObserver()
    callbacks = []

    monkeypatch.setattr(watcher_module, "Observer", lambda: observer)
    monkeypatch.setattr(watcher_module.time, "time", lambda: 100)

    class Event:
        is_directory = False

        def __init__(self, src_path):
            self.src_path = src_path

    def fake_sleep(_):
        observer.handler.on_modified(Event(str(target_file)))
        raise KeyboardInterrupt

    monkeypatch.setattr(watcher_module.time, "sleep", fake_sleep)

    adapter = WatchdogFileWatcherAdapter()
    adapter.watch_file(str(target_file), lambda path: callbacks.append(path))

    assert observer.started is True
    assert observer.stopped is True
    assert observer.joined is True
    assert observer.directory == os.path.dirname(os.path.abspath(str(target_file)))
    assert observer.recursive is False
    assert callbacks == [os.path.abspath(str(target_file))]


def test_watch_file_debounces_events(monkeypatch, tmp_path):
    target_file = tmp_path / "test.pdf"
    target_file.write_text("initial")

    class DummyObserver:
        def __init__(self):
            self.handler = None

        def schedule(self, handler, directory, recursive=False):
            self.handler = handler

        def start(self):
            return None

        def stop(self):
            return None

        def join(self):
            return None

    observer = DummyObserver()
    callbacks = []
    time_values = iter([10, 10.5, 13])

    monkeypatch.setattr(watcher_module, "Observer", lambda: observer)
    monkeypatch.setattr(watcher_module.time, "time", lambda: next(time_values))

    class Event:
        is_directory = False

        def __init__(self, src_path):
            self.src_path = src_path

    call_count = {"value": 0}

    def fake_sleep(_):
        call_count["value"] += 1
        observer.handler.on_modified(Event(str(target_file)))
        observer.handler.on_modified(Event(str(target_file)))
        observer.handler.on_modified(Event(str(target_file)))
        raise KeyboardInterrupt

    monkeypatch.setattr(watcher_module.time, "sleep", fake_sleep)

    adapter = WatchdogFileWatcherAdapter()
    adapter.watch_file(str(target_file), lambda path: callbacks.append(path))

    assert call_count["value"] == 1
    assert callbacks == [
        os.path.abspath(str(target_file)),
        os.path.abspath(str(target_file)),
    ]


def test_watch_file_handles_callback_errors(monkeypatch, tmp_path, caplog):
    target_file = tmp_path / "test.pdf"
    target_file.write_text("initial")

    class DummyObserver:
        def __init__(self):
            self.handler = None
            self.stopped = False
            self.joined = False

        def schedule(self, handler, directory, recursive=False):
            self.handler = handler

        def start(self):
            return None

        def stop(self):
            self.stopped = True

        def join(self):
            self.joined = True

    observer = DummyObserver()

    monkeypatch.setattr(watcher_module, "Observer", lambda: observer)
    monkeypatch.setattr(watcher_module.time, "time", lambda: 100)

    class Event:
        is_directory = False

        def __init__(self, src_path):
            self.src_path = src_path

    def fake_sleep(_):
        observer.handler.on_modified(Event(str(target_file)))
        raise KeyboardInterrupt

    monkeypatch.setattr(watcher_module.time, "sleep", fake_sleep)

    adapter = WatchdogFileWatcherAdapter()
    adapter.watch_file(str(target_file), lambda _path: (_ for _ in ()).throw(RuntimeError("boom")))

    assert "Error while processing file change" in caplog.text
    assert observer.stopped is True
    assert observer.joined is True
