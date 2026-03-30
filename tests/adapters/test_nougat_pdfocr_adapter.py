import subprocess

import pytest

import jp_tools.adapters.nougat_pdfocr_adapter as nougat_module
from jp_tools.adapters.nougat_pdfocr_adapter import NougatPDFOCRAdapter


class _FakeResponse:
    def __init__(self, payload="OUT_MD"):
        self._payload = payload
        self.raise_called = 0

    def raise_for_status(self):
        self.raise_called += 1

    def json(self):
        return self._payload


class _FakeDockerClient:
    def __init__(self, *, run_result=0, stop_result=0):
        self.run_result = run_result
        self.stop_result = stop_result
        self.calls = []
        self.container = "nougat-container"

    def start(self, **kwargs):
        self.calls.append(("start", kwargs))
        return subprocess.CompletedProcess(["docker", "run"], self.run_result, stderr=b"")

    def stop(self):
        self.calls.append(("stop",))
        return subprocess.CompletedProcess(["docker", "stop"], self.stop_result, stderr=b"")


def test_methods_exist():
    adapter = NougatPDFOCRAdapter()
    assert hasattr(adapter, "ocr_up")
    assert hasattr(adapter, "ocr_down")
    assert hasattr(adapter, "to_markdown")
    assert hasattr(adapter, "postprocess")


def test_ocr_up_delegates_to_docker_client(monkeypatch):
    docker_client = _FakeDockerClient(run_result=0)
    monkeypatch.setattr(
        "jp_tools.adapters.nougat_pdfocr_adapter.DockerClient",
        lambda image, container: docker_client,
    )

    NougatPDFOCRAdapter().ocr_up()

    assert docker_client.calls == [("start", {"ports": ["8503:8503"], "gpus": "all"})]


def test_ocr_up_failure_raises_runtime_error(monkeypatch):
    class _FailureDockerClient(_FakeDockerClient):
        def start(self, **kwargs):
            self.calls.append(("start", kwargs))
            raise RuntimeError("boom")

    docker_client = _FailureDockerClient()
    monkeypatch.setattr(
        "jp_tools.adapters.nougat_pdfocr_adapter.DockerClient",
        lambda image, container: docker_client,
    )

    with pytest.raises(RuntimeError, match="boom"):
        NougatPDFOCRAdapter().ocr_up()

    assert docker_client.calls == [("start", {"ports": ["8503:8503"], "gpus": "all"})]


def test_ocr_down_delegates_to_docker_client(monkeypatch):
    docker_client = _FakeDockerClient(stop_result=0)
    monkeypatch.setattr(
        "jp_tools.adapters.nougat_pdfocr_adapter.DockerClient",
        lambda image, container: docker_client,
    )

    NougatPDFOCRAdapter().ocr_down()

    assert docker_client.calls == [("stop",)]


def test_ocr_down_failure_raises_runtime_error(monkeypatch):
    class _FailureDockerClient(_FakeDockerClient):
        def stop(self):
            self.calls.append(("stop",))
            raise RuntimeError("not running")

    docker_client = _FailureDockerClient()
    monkeypatch.setattr(
        "jp_tools.adapters.nougat_pdfocr_adapter.DockerClient",
        lambda image, container: docker_client,
    )

    with pytest.raises(RuntimeError, match="not running"):
        NougatPDFOCRAdapter().ocr_down()

    assert docker_client.calls == [("stop",)]


def test_adapter_initializes_docker_client_with_container_and_image():
    adapter = NougatPDFOCRAdapter()

    assert adapter._docker.container == "nougat-container"
    assert adapter._docker.image == "falcomaster3000/nougat:latest"


def test_to_markdown_writes_output_file(monkeypatch, tmp_path, caplog):
    input_pdf = tmp_path / "doc.pdf"
    input_pdf.write_bytes(b"%PDF-1.7")
    fake_resp = _FakeResponse(r"Inline \(x+y\) and block \[z^2\]")

    captured = {}

    def fake_post(url, files):
        captured["url"] = url
        captured["files"] = files
        return fake_resp

    monkeypatch.setattr(nougat_module.requests, "post", fake_post)

    adapter = NougatPDFOCRAdapter()
    adapter.to_markdown(str(input_pdf), pages="2-5")

    output_file = tmp_path / "doc.md"
    assert output_file.read_text(encoding="utf-8") == "Inline $x+y$ and block $$z^2$$"
    assert captured["url"].endswith("?start=2&stop=5")
    file_name, _file_obj, mime = captured["files"]["file"]
    assert file_name == "doc.pdf"
    assert mime == "application/pdf"
    assert fake_resp.raise_called == 1
    assert "Wrote markdown to" in caplog.text


def test_postprocess_rewrites_math_delimiters():
    assert (
        NougatPDFOCRAdapter.postprocess(r"Inline \(x+y\) and block \[z^2\]")
        == "Inline $x+y$ and block $$z^2$$"
    )


def test_to_markdown_no_pages(monkeypatch, tmp_path):
    input_pdf = tmp_path / "doc.pdf"
    input_pdf.write_bytes(b"%PDF-1.7")

    captured = {}

    def fake_post(url, files):
        captured["url"] = url
        return _FakeResponse("X")

    monkeypatch.setattr(nougat_module.requests, "post", fake_post)

    NougatPDFOCRAdapter().to_markdown(str(input_pdf))
    assert captured["url"] == "http://127.0.0.1:8503/predict/"


def test_to_markdown_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        NougatPDFOCRAdapter().to_markdown("/definitely/missing.pdf")


def test_to_markdown_invalid_pages_raises(tmp_path):
    input_pdf = tmp_path / "doc.pdf"
    input_pdf.write_bytes(b"%PDF-1.7")
    with pytest.raises(ValueError, match="start-stop"):
        NougatPDFOCRAdapter().to_markdown(str(input_pdf), pages="bad")
