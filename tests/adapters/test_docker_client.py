import subprocess

import pytest

import jp_tools.infra.docker_client as docker_client_module
from jp_tools.infra.docker_client import DockerClient


def test_run_builds_expected_command(monkeypatch):
    captured = {}

    class _FakePopen:
        def __init__(self, command, stdin=None, stdout=None, stderr=None):
            captured["command"] = command
            captured["stdin"] = stdin
            captured["stdout"] = stdout
            captured["stderr"] = stderr
            self.stderr = [b"container log line\n"]

        def wait(self):
            return 0

    monkeypatch.setattr(docker_client_module.subprocess, "Popen", _FakePopen)

    result = DockerClient(container="container", image="image:latest").run(
        interactive=True,
        extra_args=["--label", "app=jp-tools"],
        command=["arg1", "arg2"],
    )

    assert captured["command"] == [
        "docker",
        "run",
        "--rm",
        "--name",
        "container",
        "-i",
        "--label",
        "app=jp-tools",
        "image:latest",
        "arg1",
        "arg2",
    ]
    assert captured["stderr"] == subprocess.PIPE
    assert result.returncode == 0


def test_run_raises_on_nonzero_exit(monkeypatch):
    class _FakePopen:
        def __init__(self, command, stdin=None, stdout=None, stderr=None):
            self.stderr = [b"boom\n"]

        def wait(self):
            return 3

    monkeypatch.setattr(docker_client_module.subprocess, "Popen", _FakePopen)

    with pytest.raises(RuntimeError, match="exit code 3"):
        DockerClient(container="container", image="image:latest").run()


def test_run_keyboard_interrupt_stops_container(monkeypatch):
    calls = []

    class _FakePopen:
        def __init__(self, command, stdin=None, stdout=None, stderr=None):
            self.stderr = []

        def wait(self):
            raise KeyboardInterrupt()

    def fake_run(command, stdin=None, stdout=None, stderr=None, check=None):
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, stderr=b"")

    monkeypatch.setattr(docker_client_module.subprocess, "Popen", _FakePopen)
    monkeypatch.setattr(docker_client_module.subprocess, "run", fake_run)

    with pytest.raises(KeyboardInterrupt):
        DockerClient(container="container", image="image:latest").run()

    assert calls == [["docker", "stop", "container"]]


def test_run_missing_docker_executable_bubbles_up(monkeypatch):
    def fake_popen(command, stdin=None, stdout=None, stderr=None):
        raise FileNotFoundError(2, "No such file or directory", "docker")

    monkeypatch.setattr(docker_client_module.subprocess, "Popen", fake_popen)

    with pytest.raises(FileNotFoundError, match="docker"):
        DockerClient(container="container", image="image:latest").run()


def test_start_starts_existing_container(monkeypatch, caplog):
    calls = []

    def fake_run(command, stdin=None, stdout=None, stderr=None, check=None):
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, stderr=b"")

    monkeypatch.setattr(docker_client_module.subprocess, "run", fake_run)

    result = DockerClient(container="nougat-container", image="image:latest").start()

    assert result.returncode == 0
    assert calls == [["docker", "start", "nougat-container"]]
    assert "Started existing container 'nougat-container'." in caplog.text


def test_start_runs_new_container_when_missing(monkeypatch, caplog):
    calls = []

    def fake_run(command, stdin=None, stdout=None, stderr=None, check=None):
        calls.append(command)
        if len(calls) == 1:
            return subprocess.CompletedProcess(
                command,
                1,
                stderr=b"Error response from daemon: No such container: nougat-container",
            )
        return subprocess.CompletedProcess(command, 0, stderr=b"")

    monkeypatch.setattr(docker_client_module.subprocess, "run", fake_run)

    result = DockerClient(container="nougat-container", image="image:latest").start(
        ports=["8503:8503"],
        gpus="all",
    )

    assert result.returncode == 0
    assert calls == [
        ["docker", "start", "nougat-container"],
        [
            "docker",
            "run",
            "-d",
            "--name",
            "nougat-container",
            "-p",
            "8503:8503",
            "--gpus",
            "all",
            "image:latest",
        ],
    ]
    assert "No existing container 'nougat-container', creating now..." in caplog.text
    assert "Started new container 'nougat-container' (image: image:latest)" in caplog.text


def test_start_reports_create_failure(monkeypatch, caplog):
    calls = []

    def fake_run(command, stdin=None, stdout=None, stderr=None, check=None):
        calls.append(command)
        if len(calls) == 1:
            return subprocess.CompletedProcess(
                command,
                1,
                stderr=b"Error response from daemon: No such container: nougat-container",
            )
        return subprocess.CompletedProcess(command, 1, stderr=b"boom")

    monkeypatch.setattr(docker_client_module.subprocess, "run", fake_run)

    with pytest.raises(RuntimeError, match="Failed to start or run container"):
        DockerClient(container="nougat-container", image="image:latest").start()

    assert len(calls) == 2
    assert "Failed to start or run 'nougat-container': boom" in caplog.text


def test_start_reports_existing_start_failure_without_run(monkeypatch, caplog):
    calls = []

    def fake_run(command, stdin=None, stdout=None, stderr=None, check=None):
        calls.append(command)
        return subprocess.CompletedProcess(
            command,
            1,
            stderr=b"Cannot connect to the Docker daemon at unix:///var/run/docker.sock",
        )

    monkeypatch.setattr(docker_client_module.subprocess, "run", fake_run)

    with pytest.raises(RuntimeError, match="Failed to start existing container"):
        DockerClient(container="nougat-container", image="image:latest").start()

    assert calls == [["docker", "start", "nougat-container"]]
    assert "Failed to start existing container 'nougat-container'" in caplog.text


def test_stop_reports_success(monkeypatch, caplog):
    def fake_run(command, stdin=None, stdout=None, stderr=None, check=None):
        return subprocess.CompletedProcess(command, 0, stderr=b"")

    monkeypatch.setattr(docker_client_module.subprocess, "run", fake_run)

    result = DockerClient(container="nougat-container", image="image:latest").stop()

    assert result.returncode == 0
    assert "Stopped container 'nougat-container' (image: image:latest)" in caplog.text


def test_stop_reports_failure(monkeypatch, caplog):
    def fake_run(command, stdin=None, stdout=None, stderr=None, check=None):
        return subprocess.CompletedProcess(command, 1, stderr=b"not running")

    monkeypatch.setattr(docker_client_module.subprocess, "run", fake_run)

    with pytest.raises(RuntimeError, match="Failed to stop container"):
        DockerClient(container="nougat-container", image="image:latest").stop()

    assert "Failed to stop 'nougat-container': not running" in caplog.text


def test_tail_logs_streams_container_logs(monkeypatch, caplog):
    terminated = []

    class _FakePopen:
        def __init__(self, command, stdout=None, stderr=None):
            self.stdout = [b"log line one\n", b"log line two\n"]

        def terminate(self):
            terminated.append(True)

    monkeypatch.setattr(docker_client_module.subprocess, "Popen", _FakePopen)

    with DockerClient(container="my-container", image="image:latest").tail_logs():
        pass

    assert "[my-container] log line one" in caplog.text
    assert "[my-container] log line two" in caplog.text
    assert terminated  # terminate() was called


def test_tail_logs_splits_carriage_return_frames(monkeypatch, caplog):
    """Each \\r-separated tqdm frame must appear as its own log entry."""

    class _FakePopen:
        def __init__(self, command, stdout=None, stderr=None):
            # Simulate tqdm delivering all frames as one \n-terminated chunk.
            self.stdout = [b"\r 50%|#####     | 5/10\r100%|##########| 10/10\n"]

        def terminate(self):
            pass

    monkeypatch.setattr(docker_client_module.subprocess, "Popen", _FakePopen)

    with DockerClient(container="my-container", image="image:latest").tail_logs():
        pass

    assert "[my-container] 50%|#####     | 5/10" in caplog.text
    assert "[my-container] 100%|##########| 10/10" in caplog.text


def test_tail_logs_uses_tail_zero_flag(monkeypatch):
    captured = {}

    class _FakePopen:
        def __init__(self, command, stdout=None, stderr=None):
            captured["command"] = command
            self.stdout = []

        def terminate(self):
            pass

    monkeypatch.setattr(docker_client_module.subprocess, "Popen", _FakePopen)

    with DockerClient(container="my-container", image="image:latest").tail_logs():
        pass

    assert captured["command"] == ["docker", "logs", "-f", "--tail", "0", "my-container"]


def test_tail_logs_handles_popen_failure(monkeypatch, caplog):
    def fake_popen(command, stdout=None, stderr=None):
        raise FileNotFoundError(2, "No such file or directory", "docker")

    monkeypatch.setattr(docker_client_module.subprocess, "Popen", fake_popen)

    # Should not raise — logs the error and yields normally
    with DockerClient(container="my-container", image="image:latest").tail_logs():
        pass

    assert "Error starting log tail for 'my-container'" in caplog.text
