"""Lightweight Docker configuration holder."""

import subprocess
import threading
from contextlib import contextmanager

from jp_tools.infra.logging_config import get_logger

logger = get_logger(__name__)
_THREAD_JOIN_TIMEOUT = 2  # seconds to wait for a log-streaming thread to finish


class DockerClient:
    """Lightweight Docker configuration holder.

    Stores Docker image and container configuration. Direct subprocess calls
    are preferred for Docker operations to keep concerns separated and avoid
    unnecessary abstraction layers.

    Usage patterns:
    - run(): For one-off ephemeral containers (e.g., ocrmypdf). Container is
      automatically removed after execution.
    - start()/stop(): For persistent long-lived servers (e.g., nougat API
      server). Container persists between Python process invocations, allowing
      multiple API calls without container restart overhead.
    """

    def __init__(self, *, image: str, container: str) -> None:
        """Initialize Docker client configuration.

        Args:
            image: Docker image name/tag
            container: Default container name for this client
        """
        self.image = image
        self.container = container

    @staticmethod
    def _stderr_message(result: subprocess.CompletedProcess) -> str:
        """Return a readable stderr message from a subprocess result."""
        if not result.stderr:
            return "unknown error"
        message = result.stderr.decode(errors="replace").strip()
        return message or "unknown error"

    def _start_stderr_log_thread(self, stderr_stream) -> threading.Thread | None:
        """Start a daemon thread that streams stderr to logs."""
        if stderr_stream is None:
            return None

        def stream_logs() -> None:
            for line in stderr_stream:
                logger.info(f"[{self.container}] {line.decode(errors='replace').rstrip()}")

        log_thread = threading.Thread(target=stream_logs, daemon=True)
        log_thread.start()
        return log_thread

    @contextmanager
    def tail_logs(self):
        """Context manager for tailing container logs.

        Usage:
            with docker_client.tail_logs():
                # perform operations here
                pass

        Automatically starts tailing logs on entry and stops on exit.
        """
        try:
            process = subprocess.Popen(
                ["docker", "logs", "-f", "--tail", "0", self.container],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
        except Exception as e:
            logger.error(f"Error starting log tail for '{self.container}': {e}")
            yield
            return

        def stream_logs() -> None:
            for raw_line in process.stdout:
                # tqdm uses \r to overwrite progress in-place
                for segment in raw_line.split(b"\r"):
                    text = segment.decode(errors="replace").strip()
                    if text:
                        logger.info(f"[{self.container}] {text}")

        thread = threading.Thread(target=stream_logs, daemon=True)
        thread.start()
        try:
            yield
        finally:
            process.terminate()
            thread.join(timeout=_THREAD_JOIN_TIMEOUT)

    def start(
        self,
        *,
        ports: list[str] | None = None,
        gpus: str | None = None,
        extra_args: list[str] | None = None,
        command: list[str] | None = None,
    ):
        """Start a persistent long-lived container.

        Used for services (e.g., nougat API server) where you want the container
        to persist between Python process invocations. This avoids repeated startup
        overhead when making multiple API calls. Container is reused if already running.

        Args:
            ports: List of port mappings (e.g., ["8503:8503"])
            gpus: GPU access string (e.g., "all")
            extra_args: Additional docker run arguments
            command: Command to run in container

        Returns:
            CompletedProcess result from the operation
        """
        logger.info(f"Starting container '{self.container}'...")

        # Try to start existing container
        result = subprocess.run(
            ["docker", "start", self.container],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

        if result.returncode == 0:
            logger.info(f"Started existing container '{self.container}'.")
            return result

        stderr_msg = self._stderr_message(result)
        if "No such container" not in stderr_msg:
            logger.error(f"Failed to start existing container '{self.container}': " f"{stderr_msg}")
            raise RuntimeError(
                f"Failed to start existing container '{self.container}': {stderr_msg}"
            )

        # Container does not exist, create it
        logger.info(f"No existing container '{self.container}', creating now...")
        args = ["docker", "run", "-d", "--name", self.container]
        for port in ports or []:
            args.extend(["-p", port])
        if gpus:
            args.extend(["--gpus", gpus])
        args.extend(extra_args or [])
        args.append(self.image)
        args.extend(command or [])

        result = subprocess.run(args, check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        if result.returncode != 0:
            stderr_msg = self._stderr_message(result)
            logger.error(f"Failed to start or run '{self.container}': {stderr_msg}")
            raise RuntimeError(f"Failed to start or run container '{self.container}': {stderr_msg}")
        logger.info(f"Started new container '{self.container}' (image: {self.image})")
        return result

    def run(
        self,
        *,
        interactive: bool = False,
        extra_args: list[str] | None = None,
        command: list[str] | None = None,
        stdin=None,
        stdout=None,
    ):
        """Run an ephemeral one-off container with stderr logs streamed to logger.

        Used for one-time processing tasks (e.g., ocrmypdf). Container is
        automatically removed after execution (--rm flag). Ideal for stateless
        batch operations.

        Args:
            interactive: Whether to run in interactive mode (-i flag)
            extra_args: Additional docker run arguments
            command: Command to run in container
            stdin: File object or stream for stdin (enables -i if provided)
            stdout: File object or stream for stdout

        Returns:
            CompletedProcess result from the operation

        Raises:
            RuntimeError: If docker command fails
            KeyboardInterrupt: If interrupted by user (Ctrl+C)
        """
        args = ["docker", "run", "--rm", "--name", self.container]
        if interactive or stdin is not None:
            args.append("-i")
        args.extend(extra_args or [])
        args.append(self.image)
        args.extend(command or [])

        try:
            process = subprocess.Popen(
                args,
                stdin=stdin,
                stdout=stdout,
                stderr=subprocess.PIPE,
            )
            log_thread = self._start_stderr_log_thread(process.stderr)

            return_code = process.wait()
            if log_thread is not None:
                log_thread.join(timeout=_THREAD_JOIN_TIMEOUT)

            if return_code != 0:
                raise RuntimeError(f"Docker command failed with exit code {return_code}")

            return subprocess.CompletedProcess(args, return_code, stdout=b"", stderr=b"")
        except KeyboardInterrupt:
            logger.info("\nStopping container...")
            subprocess.run(
                ["docker", "stop", self.container],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
            raise

    def stop(self):
        """Stop the persistent container.

        Used to stop a long-lived container started with start(). Counterpart
        to start() for managing persistent service containers.

        Returns:
            CompletedProcess result from the operation
        """
        logger.info(f"Stopping container '{self.container}'...")
        result = subprocess.run(
            ["docker", "stop", self.container],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

        if result.returncode != 0:
            stderr_msg = self._stderr_message(result)
            logger.error(f"Failed to stop '{self.container}': {stderr_msg}")
            raise RuntimeError(f"Failed to stop container '{self.container}': {stderr_msg}")

        logger.info(f"Stopped container '{self.container}' (image: {self.image})")
        return result
