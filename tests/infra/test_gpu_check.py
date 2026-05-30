import subprocess

import pytest

import jp_tools.infra.gpu_check as gpu_check_module
from jp_tools.infra.gpu_check import run_gpu_check


def _completed(cmd, returncode=0, stdout="", stderr=""):
    return subprocess.CompletedProcess(cmd, returncode, stdout=stdout, stderr=stderr)


class TestRunGpuCheckAllPass:
    def test_returns_true_and_prints_ok(self, monkeypatch, capsys):
        calls = []

        def fake_run(cmd, capture_output=None, text=None, check=None):
            calls.append(cmd)
            if cmd[1] == "--version":
                return _completed(cmd, stdout="Docker version 24.0.5")
            if cmd[1] == "info" and "ServerVersion" in cmd[-1]:
                return _completed(cmd, stdout="Server Version: 24.0.5")
            if cmd[1] == "run":
                return _completed(cmd, stdout="+-------------+\n| GPU 0       |\n+-------------+")
            return _completed(cmd)

        monkeypatch.setattr(gpu_check_module.subprocess, "run", fake_run)

        result = run_gpu_check()

        assert result is True
        out = capsys.readouterr().out
        assert "✓" in out
        assert "All checks passed" in out


class TestRunGpuCheckDockerMissing:
    def test_returns_false_when_docker_not_on_path(self, monkeypatch, capsys):
        def fake_run(cmd, **kwargs):
            raise FileNotFoundError("docker")

        monkeypatch.setattr(gpu_check_module.subprocess, "run", fake_run)

        result = run_gpu_check()

        assert result is False
        out = capsys.readouterr().out
        assert "✗" in out
        assert "not found on PATH" in out


class TestRunGpuCheckDaemonDown:
    def test_returns_false_when_daemon_not_running(self, monkeypatch, capsys):
        def fake_run(cmd, **kwargs):
            if cmd[1] == "--version":
                return _completed(cmd, stdout="Docker version 24.0.5")
            # daemon check fails
            return _completed(cmd, returncode=1, stderr="Cannot connect to the Docker daemon")

        monkeypatch.setattr(gpu_check_module.subprocess, "run", fake_run)

        result = run_gpu_check()

        assert result is False
        out = capsys.readouterr().out
        assert "✗" in out
        assert "Docker daemon running" in out


class TestRunGpuCheckContainerFails:
    def test_returns_false_when_container_fails(self, monkeypatch, capsys):
        def fake_run(cmd, **kwargs):
            if cmd[1] == "--version":
                return _completed(cmd, stdout="Docker version 24.0.5")
            if cmd[1] == "info" and "ServerVersion" in cmd[-1]:
                return _completed(cmd, stdout="Server Version: 24.0.5")
            # GPU container fails
            return _completed(
                cmd,
                returncode=125,
                stderr="could not select device driver with capabilities: [[gpu]]",
            )

        monkeypatch.setattr(gpu_check_module.subprocess, "run", fake_run)

        result = run_gpu_check()

        assert result is False
        out = capsys.readouterr().out
        assert "✗" in out
        assert "GPU accessible inside container" in out


class TestRunGpuCheckCommandsIssued:
    def test_issues_correct_docker_run_command(self, monkeypatch):
        """Verify the GPU container test uses --gpus all and the Nougat image."""
        captured = {}

        def fake_run(cmd, **kwargs):
            if cmd[1] == "run":
                captured["gpu_cmd"] = cmd
                return _completed(cmd, stdout="nvidia-smi output")
            if cmd[1] == "--version":
                return _completed(cmd, stdout="Docker version 24.0.5")
            return _completed(cmd, stdout="Server Version: 24.0.5")

        monkeypatch.setattr(gpu_check_module.subprocess, "run", fake_run)
        run_gpu_check()

        assert "--gpus" in captured["gpu_cmd"]
        assert "all" in captured["gpu_cmd"]
        assert "nvidia-smi" in captured["gpu_cmd"]
        assert gpu_check_module._NOUGAT_IMAGE in captured["gpu_cmd"]
