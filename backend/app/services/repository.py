import os
import subprocess
from pathlib import Path

from git import Repo

from app.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)


class RepositoryService:
    def __init__(self):
        configured = Path(settings.workspace_root)
        if configured.is_absolute() and not configured.parent.exists():
            self.root = Path(__file__).resolve().parents[2] / "workspaces"
        else:
            self.root = configured
        self.root.mkdir(parents=True, exist_ok=True)

    def init_project_repo(self, project_id: int, project_name: str) -> Path:
        slug = f"project-{project_id}-{project_name.lower().replace(' ', '-')[:30]}"
        repo_path = self.root / slug
        if not repo_path.exists():
            repo = Repo.init(repo_path)
            self._write_gitignore(repo_path)
            repo.index.add([".gitignore"])
            repo.index.commit("Initial commit by ForgeAI")
        return repo_path

    def _write_gitignore(self, repo_path: Path) -> None:
        (repo_path / ".gitignore").write_text(
            "cache/\nout/\nbroadcast/\n.env\nnode_modules/\n"
        )

    def write_file(self, repo_path: Path, relative_path: str, content: str) -> None:
        file_path = repo_path / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content)

    def commit_all(self, repo_path: Path, message: str) -> str:
        repo = Repo(repo_path)
        repo.git.add(A=True)
        if repo.is_dirty(untracked_files=True):
            commit = repo.index.commit(message)
            return commit.hexsha
        return repo.head.commit.hexsha

    def create_branch(self, repo_path: Path, branch_name: str) -> None:
        repo = Repo(repo_path)
        if branch_name not in [h.name for h in repo.heads]:
            repo.create_head(branch_name)
        repo.heads[branch_name].checkout()

    def init_foundry_project(self, repo_path: Path) -> None:
        if (repo_path / "foundry.toml").exists():
            return
        try:
            subprocess.run(
                ["forge", "init", "--force", "--no-git"],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=60,
            )
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self._scaffold_foundry_manual(repo_path)

    def _scaffold_foundry_manual(self, repo_path: Path) -> None:
        dirs = ["src", "test", "script", "lib"]
        for d in dirs:
            (repo_path / d).mkdir(exist_ok=True)
        (repo_path / "foundry.toml").write_text(
            '[profile.default]\nsrc = "src"\nout = "out"\nlibs = ["lib"]\n'
        )
        (repo_path / "remappings.txt").write_text(
            "@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/\n"
            "@openzeppelin/contracts-upgradeable/=lib/openzeppelin-contracts-upgradeable/contracts/\n"
        )


repository_service = RepositoryService()
