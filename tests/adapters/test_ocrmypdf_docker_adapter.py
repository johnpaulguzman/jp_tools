import pathlib
import subprocess

import pytest

from jp_tools.adapters.ocrmypdf_docker_adapter import OCRmyPDFDockerAdapter


class _FakeDockerClient:
    """Mock DockerClient for testing."""

    def __init__(self, result=None, write_output=True, should_fail=False):
        self.calls = []
        self.image = None
        self.container = None
        self.result = result or subprocess.CompletedProcess(
            ["docker", "run"], 0, stdout=b"", stderr=b""
        )
        self.write_output = write_output
        self.should_fail = should_fail

    def run(self, **kwargs):
        self.calls.append(("run", kwargs))
        stdout = kwargs.get("stdout")

        # Simulate docker command failure
        if self.should_fail:
            raise RuntimeError("Docker command failed with exit code 3")

        # Write output to file if provided and write_output is True
        if stdout is not None and self.result.returncode == 0 and self.write_output:
            stdout.write(b"OCR PDF")
            stdout.flush()
        return self.result


def test_ocr_pdf_writes_ocr_suffixed_output(monkeypatch, tmp_path, caplog):
    input_pdf = tmp_path / "doc.pdf"
    input_pdf.write_bytes(b"%PDF-1.7")

    docker_client = _FakeDockerClient()
    monkeypatch.setattr(
        "jp_tools.adapters.ocrmypdf_docker_adapter.DockerClient",
        lambda image, container: docker_client,
    )

    output_path = OCRmyPDFDockerAdapter().ocr_pdf(
        str(input_pdf),
        extra_args=["--deskew", "--language", "eng"],
    )

    assert pathlib.Path(output_path).name == "doc-ocr.pdf"
    assert (tmp_path / "doc-ocr.pdf").read_bytes() == b"OCR PDF"
    # Check that DockerClient.run was called with interactive=True
    call_name, kwargs = docker_client.calls[0]
    assert call_name == "run"
    assert kwargs["interactive"] is True
    assert "OCRmyPDF complete" in caplog.text


def test_ocr_pdf_missing_file_raises(tmp_path):
    missing = tmp_path / "missing.pdf"
    with pytest.raises(FileNotFoundError):
        OCRmyPDFDockerAdapter().ocr_pdf(str(missing))


def test_ocr_pdf_reports_docker_failure(monkeypatch, tmp_path, caplog):
    input_pdf = tmp_path / "doc.pdf"
    input_pdf.write_bytes(b"%PDF-1.7")

    docker_client = _FakeDockerClient(should_fail=True)
    monkeypatch.setattr(
        "jp_tools.adapters.ocrmypdf_docker_adapter.DockerClient",
        lambda image, container: docker_client,
    )

    with pytest.raises(RuntimeError, match="OCRmyPDF failed"):
        OCRmyPDFDockerAdapter().ocr_pdf(str(input_pdf))

    assert not (tmp_path / "doc-ocr.pdf").exists()


def test_ocr_pdf_reports_missing_docker(monkeypatch, tmp_path):
    input_pdf = tmp_path / "doc.pdf"
    input_pdf.write_bytes(b"%PDF-1.7")

    def mock_docker_client(image, container):
        raise FileNotFoundError(2, "No such file or directory", "docker")

    monkeypatch.setattr(
        "jp_tools.adapters.ocrmypdf_docker_adapter.DockerClient",
        mock_docker_client,
    )

    with pytest.raises(FileNotFoundError, match="docker"):
        OCRmyPDFDockerAdapter().ocr_pdf(str(input_pdf))


def test_ocr_pdf_overwrites_existing_output(monkeypatch, tmp_path):
    input_pdf = tmp_path / "doc.pdf"
    output_pdf = tmp_path / "doc-ocr.pdf"
    input_pdf.write_bytes(b"%PDF-1.7")
    output_pdf.write_bytes(b"old")

    docker_client = _FakeDockerClient(write_output=False)

    def mock_run(**kwargs):
        stdout = kwargs.get("stdout")
        if stdout is not None:
            stdout.write(b"new")
            stdout.flush()
        return subprocess.CompletedProcess(["docker", "run"], 0, stdout=b"", stderr=b"")

    docker_client.run = mock_run
    monkeypatch.setattr(
        "jp_tools.adapters.ocrmypdf_docker_adapter.DockerClient",
        lambda image, container: docker_client,
    )

    OCRmyPDFDockerAdapter().ocr_pdf(str(input_pdf))

    assert output_pdf.read_bytes() == b"new"


def test_ocr_pdf_drops_default_mode_when_user_overrides(monkeypatch, tmp_path):
    input_pdf = tmp_path / "doc.pdf"
    input_pdf.write_bytes(b"%PDF-1.7")

    docker_client = _FakeDockerClient()
    monkeypatch.setattr(
        "jp_tools.adapters.ocrmypdf_docker_adapter.DockerClient",
        lambda image, container: docker_client,
    )

    OCRmyPDFDockerAdapter().ocr_pdf(
        str(input_pdf),
        extra_args=["--mode", "redo"],
    )

    command = docker_client.calls[0][1]["command"]
    assert "--force-ocr" not in command
    assert command[-4:-2] == ["--mode", "redo"]


def test_ocr_pdf_without_defaults_uses_only_user_args(monkeypatch, tmp_path):
    input_pdf = tmp_path / "doc.pdf"
    input_pdf.write_bytes(b"%PDF-1.7")

    docker_client = _FakeDockerClient()
    monkeypatch.setattr(
        "jp_tools.adapters.ocrmypdf_docker_adapter.DockerClient",
        lambda image, container: docker_client,
    )

    OCRmyPDFDockerAdapter().ocr_pdf(
        str(input_pdf),
        extra_args=["--redo-ocr"],
        use_defaults=False,
    )

    command = docker_client.calls[0][1]["command"]
    assert "--redo-ocr" in command
    assert "--force-ocr" not in command
    assert "--deskew" not in command


def test_adapter_initializes_docker_client_with_image(monkeypatch):
    """Test that the adapter initializes with correct image and container."""
    clients = []

    def mock_docker_client(image, container):
        client = type(
            "MockDockerClient", (), {"image": image, "container": container}
        )()
        clients.append(client)
        return client

    monkeypatch.setattr(
        "jp_tools.adapters.ocrmypdf_docker_adapter.DockerClient",
        mock_docker_client,
    )

    adapter = OCRmyPDFDockerAdapter()

    assert len(clients) > 0
    assert clients[0].image == "jbarlow83/ocrmypdf-alpine"
    assert clients[0].container == "ocrmypdf-container"
