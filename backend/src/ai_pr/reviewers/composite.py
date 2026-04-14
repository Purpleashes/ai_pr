from typing import List, Optional

from .base import Reviewer, ReviewResult, ReviewComment
from .code_quality import CodeQualityReviewer
from .security import SecurityReviewer
from ..git.diff_parser import FileDiff
from ..models.base import LLMProvider


class CompositeReviewer(Reviewer):
    """Combines multiple reviewers into one."""

    def __init__(
        self,
        llm_provider: Optional[LLMProvider] = None,
        reviewers: Optional[List[Reviewer]] = None,
    ):
        super().__init__(llm_provider)
        if reviewers:
            self.reviewers = reviewers
        else:
            self.reviewers = [
                CodeQualityReviewer(llm_provider),
                SecurityReviewer(llm_provider),
            ]

    def name(self) -> str:
        return "composite"

    def review(
        self,
        file_diffs: List[FileDiff],
        base_path: Optional[str] = None,
    ) -> ReviewResult:
        all_comments: List[ReviewComment] = []
        summaries: List[str] = []
        errors: List[str] = []

        for reviewer in self.reviewers:
            result = reviewer.review(file_diffs, base_path)
            if result.success:
                all_comments.extend(result.comments)
                if result.summary:
                    summaries.append(f"[{reviewer.name()}] {result.summary}")
            else:
                errors.append(f"{reviewer.name()}: {result.error}")

        final_result = ReviewResult(
            reviewer=self.name(),
            comments=all_comments,
            summary="\n".join(summaries) if summaries else "",
        )

        if errors:
            final_result.summary += "\n\nErrors:\n" + "\n".join(errors)

        return final_result
