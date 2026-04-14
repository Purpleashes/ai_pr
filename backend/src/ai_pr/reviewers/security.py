from typing import List, Optional
import json

from .base import Reviewer, ReviewResult, ReviewComment, Severity
from ..git.diff_parser import FileDiff
from ..models.base import Message


class SecurityReviewer(Reviewer):
    """Reviews code for security vulnerabilities."""

    def name(self) -> str:
        return "security"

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

        context = self._build_review_context(file_diffs)
        system_prompt = self._get_system_prompt()

        messages = [
            Message(role="system", content=system_prompt),
            Message(role="user", content=context),
        ]

        response = self.llm.chat(messages, temperature=0.2)

        if not response.success:
            result.success = False
            result.error = response.error or "Failed to get review from LLM"
            return result

        try:
            parsed = json.loads(response.content)
            result.comments = self._parse_comments(parsed.get("comments", []))
            result.summary = parsed.get("summary", "")
        except json.JSONDecodeError:
            result.summary = response.content

        return result

    def _build_review_context(self, file_diffs: List[FileDiff]) -> str:
        parts = ["请审查以下代码变更的安全问题：\n"]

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
      "severity": "warning|error|critical|info",
      "message": "安全问题描述",
      "suggestion": "如何修复（可选）",
      "category": "injection|auth|crypto|xss|other"
    }
  ],
  "summary": "整体安全评估总结"
}
""")

        return "\n".join(parts)

    def _get_system_prompt(self) -> str:
        return """你是一位安全专家。请审查提供的代码变更，检查以下安全漏洞：
- SQL 注入、NoSQL 注入
- XSS 漏洞
- 认证/授权问题
- 不安全的加密
- 命令注入
- 路径遍历
- 不安全的反序列化
- 敏感数据泄露

请全面审查，优先处理关键问题。对高风险漏洞使用 "critical" 级别。请用中文回复。"""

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
                    category=data.get("category", "security"),
                ))
            except Exception:
                continue
        return comments
