from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional

from ..git.diff_parser import FileDiff
from ..models.base import LLMProvider, Message


class Severity(Enum):
    """Review comment severity."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ReviewComment:
    """A single review comment."""
    file_path: str
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    severity: Severity = Severity.WARNING
    message: str = ""
    suggestion: Optional[str] = None
    category: str = "general"


@dataclass
class ReviewResult:
    """Result of a code review."""
    reviewer: str
    comments: List[ReviewComment] = field(default_factory=list)
    summary: str = ""
    success: bool = True
    error: Optional[str] = None

    @property
    def has_errors(self) -> bool:
        """Check if there are any error or critical comments."""
        return any(
            c.severity in (Severity.ERROR, Severity.CRITICAL)
            for c in self.comments
        )


class Reviewer(ABC):
    """Abstract base class for code reviewers."""

    def __init__(self, llm_provider: Optional[LLMProvider] = None):
        self.llm = llm_provider

    @abstractmethod
    def name(self) -> str:
        """Return the name of this reviewer."""
        pass

    @abstractmethod
    def review(
        self,
        file_diffs: List[FileDiff],
        base_path: Optional[str] = None,
    ) -> ReviewResult:
        """Review the given code changes.

        Args:
            file_diffs: List of file diffs to review
            base_path: Base path of the repository

        Returns:
            ReviewResult with comments and summary
        """
        pass

    def _build_file_context(self, file_diff: FileDiff) -> str:
        """Build a context string for a file diff."""
        lines = [f"File: {file_diff.new_path or file_diff.old_path}"]
        lines.append(f"Status: {file_diff.status}")

        for hunk in file_diff.hunks:
            lines.append(f"@@ -{hunk.old_start},{hunk.old_count} +{hunk.new_start},{hunk.new_count} @@")
            lines.extend(hunk.lines)

        return "\n".join(lines)
