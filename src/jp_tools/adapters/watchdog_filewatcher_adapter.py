from jp_tools.core.ports import FileWatcherPort
from jp_tools.infra.logging_config import get_logger

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

import os
import time
from typing import Callable

logger = get_logger(__name__)


class _WatchFileHandler(FileSystemEventHandler):
    def __init__(
        self, target_file: str, on_modified: Callable[[str], None], debounce_interval: float
    ) -> None:
        self.target_file = os.path.normpath(target_file)
        self._on_modified = on_modified
        self.debounce_interval = debounce_interval
        self._last_trigger = 0.0

    def on_modified(self, event) -> None:
        if event.is_directory:
            return

        if os.path.normpath(event.src_path) != self.target_file:
            return

        now = time.time()
        if now - self._last_trigger <= self.debounce_interval:
            return

        try:
            self._on_modified(self.target_file)
        except Exception as exc:
            logger.error(
                f"Error while processing file change for {self.target_file}: {exc}",
                exc_info=True,
            )
        self._last_trigger = now


class WatchdogFileWatcherAdapter(FileWatcherPort):
    POLL_INTERVAL = 1
    DEBOUNCE_INTERVAL = 2

    def watch_file(self, input_file: str, on_modified: Callable[[str], None]) -> None:
        target_file = os.path.abspath(input_file)
        directory = os.path.dirname(target_file)

        event_handler = _WatchFileHandler(target_file, on_modified, self.DEBOUNCE_INTERVAL)
        observer = Observer()
        observer.schedule(event_handler, directory, recursive=False)
        observer.start()
        logger.info(f"Watching {target_file} for changes. Press Ctrl+C to stop.")
        try:
            while True:
                time.sleep(self.POLL_INTERVAL)
        except KeyboardInterrupt:
            observer.stop()
            logger.info(f"Stopped watching {target_file}")
        observer.join()
