from pathlib import Path
from typing import List, Optional
import git

from .diff_parser import DiffParser, FileDiff


class GitRepo:
    """Wrapper for git repository operations."""

    def __init__(self, repo_path: str):
        self.path = Path(repo_path).resolve()
        try:
            self._repo = git.Repo(self.path)
        except git.exc.InvalidGitRepositoryError:
            raise ValueError(f"Not a git repository: {self.path}")

    @property
    def current_branch(self) -> str:
        """Get the current branch name."""
        return self._repo.active_branch.name

    @property
    def is_dirty(self) -> bool:
        """Check if working tree has uncommitted changes."""
        return self._repo.is_dirty(untracked_files=True)

    def get_diff(
        self,
        base: Optional[str] = None,
        target: Optional[str] = None,
        staged: bool = False,
    ) -> List[FileDiff]:
        """Get diff between two revisions.

        Args:
            base: Base revision (commit hash, branch name, etc.)
            target: Target revision (defaults to HEAD)
            staged: Whether to show staged changes

        Returns:
            List of FileDiff objects
        """
        if staged:
            diff_text = self._repo.git.diff("--staged")
        elif base and target:
            diff_text = self._repo.git.diff(f"{base}...{target}")
        elif base:
            diff_text = self._repo.git.diff(base)
        else:
            diff_text = self._repo.git.diff()

        return DiffParser.parse(diff_text)

    def get_changed_files(
        self,
        base: Optional[str] = None,
        target: Optional[str] = None,
        staged: bool = False,
    ) -> List[str]:
        """Get list of changed files."""
        diffs = self.get_diff(base, target, staged)
        files = []
        for d in diffs:
            if d.new_path:
                files.append(d.new_path)
            elif d.old_path:
                files.append(d.old_path)
        return files

    def get_file_content(self, path: str, revision: Optional[str] = None) -> Optional[str]:
        """Get file content at a specific revision."""
        try:
            if revision:
                return self._repo.git.show(f"{revision}:{path}")
            else:
                with open(self.path / path, "r", encoding="utf-8") as f:
                    return f.read()
        except Exception:
            return None
