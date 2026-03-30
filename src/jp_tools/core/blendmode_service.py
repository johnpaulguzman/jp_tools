from jp_tools.core.ports import BlendModePort, FileWatcherPort


class BlendModeService:
    """Service for manipulating PDF annotation blend modes."""

    def __init__(self, blendmode_port: BlendModePort, filewatcher_port: FileWatcherPort) -> None:
        self._blendmode_port = blendmode_port
        self._filewatcher_port = filewatcher_port

    def overwrite_blendmode(self, input_file: str, blend_mode: str) -> None:
        """Overwrite blend mode in the given PDF file."""
        return self._blendmode_port.overwrite_blendmode(input_file, blend_mode)

    def watch_and_overwrite_blendmode(self, input_file: str, blend_mode: str) -> None:
        """Watch a file and re-apply blend mode each time it is modified."""

        def on_modified(file_path):
            return self.overwrite_blendmode(file_path, blend_mode)

        self._filewatcher_port.watch_file(input_file=input_file, on_modified=on_modified)
