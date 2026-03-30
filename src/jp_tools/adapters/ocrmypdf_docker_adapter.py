from jp_tools.core.ports import OCRmyPDFPort
from jp_tools.infra.docker_client import DockerClient
from jp_tools.infra.logging_config import get_logger

import os
import pathlib
import tempfile
from typing import List, Optional

logger = get_logger(__name__)


class OCRmyPDFDockerAdapter(OCRmyPDFPort):
    """Run OCRmyPDF through the official Docker image using stdin/stdout."""

    IMAGE = "jbarlow83/ocrmypdf-alpine"
    CONTAINER = "ocrmypdf-container"
    DEFAULT_ARGS = [
        "--force-ocr",
        "--rotate-pages",
        "--deskew",
        "--clean",
        "--continue-on-soft-render-error",
        "--output-type",
        "pdf",
        "--tesseract-timeout",
        "600",
        "--optimize",
        "3",
        "--oversample",
        "300",
    ]

    def __init__(self):
        self._docker = DockerClient(
            image=self.IMAGE,
            container=self.CONTAINER,
        )

    def ocr_pdf(
        self, input_file: str, extra_args: Optional[List[str]] = None, use_defaults: bool = True
    ) -> str:
        """OCR a PDF using OCRmyPDF in Docker.

        Args:
            input_file: Path to input PDF
            extra_args: Additional OCRmyPDF arguments
            use_defaults: Whether to include default settings

        Returns:
            Path to output OCR'd PDF

        Raises:
            FileNotFoundError: If input file doesn't exist
            RuntimeError: If OCRmyPDF fails
        """
        input_path = pathlib.Path(input_file).expanduser()
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")

        output_path = self._get_output_path(input_path)
        temp_path = self._create_temp_file(input_path)

        # Build arguments: defaults + extras
        args = list(self.DEFAULT_ARGS) if use_defaults else []

        # Filter out conflicting defaults if overridden by user args
        if extra_args and "--mode" in extra_args:
            # Remove --force-ocr if user specifies --mode, as they conflict
            args = [arg for arg in args if arg != "--force-ocr"]

        args.extend(extra_args or [])

        logger.info(f"Processing: {input_path}")
        logger.debug(f"OCRmyPDF args: {' '.join(args)}")

        try:
            self._run_ocr_in_docker(input_path, temp_path, args)
            os.replace(temp_path, output_path)
            return str(output_path)
        finally:
            if temp_path.exists():
                temp_path.unlink()

    def _get_output_path(self, input_path: pathlib.Path) -> pathlib.Path:
        """Generate output filename with -ocr suffix."""
        return input_path.with_name(f"{input_path.stem}-ocr.pdf")

    def _create_temp_file(self, input_path: pathlib.Path) -> pathlib.Path:
        """Create temporary file in same directory as input."""
        temp_file = tempfile.NamedTemporaryFile(
            delete=False,
            dir=str(input_path.parent),
            prefix=f"{input_path.stem}-ocr-",
            suffix=".pdf",
        )
        temp_path = pathlib.Path(temp_file.name)
        temp_file.close()
        return temp_path

    def _run_ocr_in_docker(
        self, input_path: pathlib.Path, temp_path: pathlib.Path, args: List[str]
    ) -> int:
        """Run OCRmyPDF in Docker with piped stdin/stdout.

        Uses stdin/stdout pipes instead of volume mounts for better isolation.
        """
        logger.info("Launching Docker container for OCRmyPDF...")

        # Build OCRmyPDF command arguments (stdin -> stdout: - -> -)
        command = list(args)
        command.extend(["-", "-"])

        logger.debug(f"Running OCRmyPDF with args: {' '.join(command)}")
        logger.info("Starting OCRmyPDF processing...")

        try:
            with open(input_path, "rb") as stdin_file, open(temp_path, "wb") as stdout_file:
                result = self._docker.run(
                    interactive=True,
                    command=command,
                    stdin=stdin_file,
                    stdout=stdout_file,
                )

            logger.info("✓ OCRmyPDF complete")
            return result.returncode
        except RuntimeError as e:
            raise RuntimeError(f"OCRmyPDF failed: {e}")
        except Exception as e:
            logger.error(f"Error running OCRmyPDF: {e}", exc_info=True)
            raise
