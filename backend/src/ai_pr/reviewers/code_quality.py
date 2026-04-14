from typing import List, Optional
import json

from .base import Reviewer, ReviewResult, ReviewComment, Severity
from ..git.diff_parser import FileDiff
from ..models.base import Message


class CodeQualityReviewer(Reviewer):
    """Reviews code for quality issues: style, best practices, potential bugs."""

    def name(self) -> str:
        return "code-quality"

    def review(
        self,
        file_diffs: List[FileDiff],
        base_path: Optional[str] = None,
    ) -> ReviewResult:
        result = ReviewResult(reviewer=self.name())

        if not self.llm:
            result.success = False
            result.error = "LLM provider not configured"
            return result

        if not file_diffs:
            result.summary = "No files to review"
            return result

        # Build prompt for LLM
        context = self._build_review_context(file_diffs)
        system_prompt = self._get_system_prompt()

        messages = [
            Message(role="system", content=system_prompt),
            Message(role="user", content=context),
        ]

        response = self.llm.chat(messages, temperature=0.3)

        if not response.success:
            result.success = False
            result.error = response.error or "Failed to get review from LLM"
            return result

        # Parse the response
        try:
            parsed = json.loads(response.content)
            result.comments = self._parse_comments(parsed.get("comments", []))
            result.summary = parsed.get("summary", "")
        except json.JSONDecodeError:
            # Fallback: treat the whole response as summary
            result.summary = response.content

        return result

    def _build_review_context(self, file_diffs: List[FileDiff]) -> str:
        parts = ["请审查以下代码变更的质量问题：\n"]

        for diff in file_diffs:
            parts.append(self._build_file_context(diff))
            parts.append("")

        parts.append("""
请使用以下 JSON 格式回复：
{
  "comments": [
    {
      "file_path": "path/to/file.py",
      "line_start": 10,
      "line_end": 15,
      "severity": "warning|error|info|critical",
      "message": "问题描述",
      "suggestion": "修复建议（可选）",
      "category": "style|bug|performance|maintainability"
    }
  ],
  "summary": "代码质量审查的总体总结"
}
""")

        return "\n".join(parts)

    def _get_system_prompt(self) -> str:
        return """你是一位代码质量专家。请审查提供的代码变更，识别以下问题：
- 代码风格问题
- 潜在的 bug 或逻辑错误
- 性能问题
- 可维护性问题
- 违反最佳实践

请具体说明并提供可操作的建议。专注于有意义的问题，不要过于挑剔。请用中文回复。"""

    def _parse_comments(self, comments_data: List[dict]) -> List[ReviewComment]:
        comments = []
        for data in comments_data:
            try:
                severity_map = {
                    "info": Severity.INFO,
                    "warning": Severity.WARNING,
                    "error": Severity.ERROR,
                    "critical": Severity.CRITICAL,
                }
                comments.append(ReviewComment(
                    file_path=data.get("file_path", ""),
                    line_start=data.get("line_start"),
                    line_end=data.get("line_end"),
                    severity=severity_map.get(data.get("severity", "warning"), Severity.WARNING),
                    message=data.get("message", ""),
                    suggestion=data.get("suggestion"),
                    category=data.get("category", "general"),
                ))
            except Exception:
                continue
        return comments
