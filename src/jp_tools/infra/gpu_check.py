"""Diagnostic checks for Docker and NVIDIA GPU availability."""

import subprocess
from jp_tools.infra.logging_config import get_logger

logger = get_logger(__name__)

# Reuse the same image as the Nougat adapter — no extra pull needed,
# and the image already contains nvidia-smi.
_NOUGAT_IMAGE = "falcomaster3000/nougat:latest"
_OK = "✓"  # ✓
_FAIL = "✗"  # ✗
_WIDTH = 45


def _run(cmd: list[str]) -> subprocess.CompletedProcess | None:
    """Run a command and return the result, or None if the executable is not found."""
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=False)
    except FileNotFoundError:
        return None


def _print_step(label: str, ok: bool, detail: str = "") -> bool:
    icon = _OK if ok else _FAIL
    print(f"  {icon}  {label}")
    if detail:
        for line in detail.splitlines():
            print(f"     {line}")
    return ok


def _print_summary(ok: bool) -> None:
    print("\n" + "=" * _WIDTH)
    if ok:
        print(f"  {_OK}  All checks passed — Docker GPU is working.")
    else:
        print(f"  {_FAIL}  Some checks failed. See messages above.")


def run_gpu_check() -> bool:
    """Run Docker + NVIDIA GPU diagnostic checks.

    Executes three checks in sequence and prints pass/fail output to stdout:
      1. Docker CLI is on PATH
      2. Docker daemon is running
      3. nvidia-smi runs successfully inside the Nougat container with --gpus all

    Returns:
        True if all checks pass, False otherwise.
    """
    print("Docker + NVIDIA GPU Check")
    print("=" * _WIDTH)

    # 1. Docker CLI on PATH
    result = _run(["docker", "--version"])
    if result is None:
        _print_step("Docker CLI available", False, "docker not found on PATH")
        _print_summary(False)
        return False
    ok = result.returncode == 0
    detail = result.stdout.strip() if ok else result.stderr.strip()
    if not _print_step("Docker CLI available", ok, detail):
        _print_summary(False)
        return False

    # 2. Docker daemon running
    result = _run(["docker", "info", "--format", "Server Version: {{.ServerVersion}}"])
    daemon_ok = result is not None and result.returncode == 0
    if daemon_ok:
        detail = result.stdout.strip()
    elif result and result.stderr.strip():
        detail = result.stderr.strip().splitlines()[0]
    else:
        detail = "no response from daemon"
    if not _print_step("Docker daemon running", daemon_ok, detail):
        print("     Start the Docker daemon and retry.")
        _print_summary(False)
        return False

    # 3. GPU accessible inside the Nougat container
    print(f"\n  Running: docker run --rm --gpus all {_NOUGAT_IMAGE} nvidia-smi")
    print("  (pulls the image on first run if not already cached)\n")
    result = _run(["docker", "run", "--rm", "--gpus", "all", _NOUGAT_IMAGE, "nvidia-smi"])
    gpu_ok = result is not None and result.returncode == 0
    if gpu_ok:
        lines = result.stdout.strip().splitlines()[:12]
        _print_step("GPU accessible inside container", True, "\n".join(lines))
    else:
        stderr = result.stderr.strip() if result else ""
        stdout = result.stdout.strip() if result else ""
        err_text = (stderr or stdout or "no output").splitlines()[0]
        _print_step("GPU accessible inside container", False, err_text)

    _print_summary(gpu_ok)
    return gpu_ok
