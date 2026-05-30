from jp_tools.core.ports import PDFOCRPort, parse_page_range
from jp_tools.infra.docker_client import DockerClient
from jp_tools.infra.logging_config import get_logger

import requests

import pathlib
from typing import Optional

logger = get_logger(__name__)


class NougatPDFOCRAdapter(PDFOCRPort):
    IMAGE = "falcomaster3000/nougat:latest"
    CONTAINER = "nougat-container"

    @staticmethod
    def postprocess(markdown_text: str) -> str:
        """Convert escaped math delimiters to markdown math syntax."""
        return (
            markdown_text.replace("\\[", "$$")
            .replace("\\]", "$$")
            .replace("\\(", "$")
            .replace("\\)", "$")
        )

    def __init__(self) -> None:
        self._docker = DockerClient(
            image=self.IMAGE,
            container=self.CONTAINER,
        )

    def ocr_up(self) -> None:
        self._docker.start(
            ports=["8503:8503"],
            gpus="all",
        )

    def ocr_down(self) -> None:
        self._docker.stop()

    def to_markdown(self, input_file: str, pages: Optional[str] = None) -> str:
        input_path = pathlib.Path(input_file).expanduser()
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")

        url = "http://127.0.0.1:8503/predict/"
        if pages:
            start, stop = parse_page_range(pages)
            url += f"?start={start}&stop={stop}"

        logger.debug(f"Sending request to {url}")
        try:
            with self._docker.tail_logs():
                with open(input_path, "rb") as f:
                    files = {"file": (input_path.name, f, "application/pdf")}
                    # No timeout: Nougat GPU inference can take hours for large documents.
                    resp = requests.post(url, files=files)
            resp.raise_for_status()
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to connect to Nougat service at {url}: {e}")
            raise RuntimeError(f"Nougat OCR service unavailable: {e}") from e

        try:
            out_text = resp.json()
        except requests.exceptions.JSONDecodeError as e:
            raise RuntimeError(
                f"Nougat service returned non-JSON response: {resp.text[:200]!r}"
            ) from e

        out_text = self.postprocess(out_text)
        output_path = input_path.with_suffix(".md")
        output_path.write_text(out_text, encoding="utf-8")
        logger.info(f"Wrote markdown to {output_path}")
        return str(output_path)
