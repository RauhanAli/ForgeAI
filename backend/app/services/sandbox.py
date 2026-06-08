import subprocess
from pathlib import Path

from app.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)


class SandboxResult:
    def __init__(self, success: bool, stdout: str, stderr: str, exit_code: int):
        self.success = success
        self.stdout = stdout
        self.stderr = stderr
        self.exit_code = exit_code


class SandboxService:
    """Execute commands in isolated containers or local subprocess fallback."""

    def __init__(self):
        self._docker = None
        if settings.sandbox_enabled:
            try:
                import docker

                self._docker = docker.from_env()
            except Exception as e:
                logger.warning("docker_unavailable", error=str(e))

    def run_in_container(self, repo_path: Path, command: str, timeout: int = 300) -> SandboxResult:
        if self._docker:
            return self._run_docker(repo_path, command, timeout)
        return self._run_local(repo_path, command, timeout)

    def _run_docker(self, repo_path: Path, command: str, timeout: int) -> SandboxResult:
        try:
            container = self._docker.containers.run(
                settings.sandbox_image,
                command,
                volumes={str(repo_path.resolve()): {"bind": "/workspace", "mode": "rw"}},
                working_dir="/workspace",
                detach=True,
                remove=True,
            )
            result = container.wait(timeout=timeout)
            logs = container.logs().decode("utf-8", errors="replace")
            exit_code = result.get("StatusCode", 1)
            return SandboxResult(exit_code == 0, logs, "", exit_code)
        except Exception as e:
            logger.warning("docker_run_failed", error=str(e))
            return self._run_local(repo_path, command, timeout)

    def _run_local(self, repo_path: Path, command: str, timeout: int) -> SandboxResult:
        try:
            proc = subprocess.run(
                command,
                shell=True,
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            return SandboxResult(
                proc.returncode == 0,
                proc.stdout,
                proc.stderr,
                proc.returncode,
            )
        except subprocess.TimeoutExpired:
            return SandboxResult(False, "", "Command timed out", -1)
        except Exception as e:
            return SandboxResult(False, "", str(e), -1)

    def run_forge_test(self, repo_path: Path) -> SandboxResult:
        return self.run_in_container(repo_path, "forge test -vv")

    def run_slither(self, repo_path: Path) -> SandboxResult:
        return self.run_in_container(repo_path, "slither . --json - 2>/dev/null || slither .")


sandbox_service = SandboxService()
