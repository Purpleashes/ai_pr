from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from ..config import settings
from ..git.diff_parser import FileDiff, DiffParser
from ..git.repo import GitRepo
from ..models import get_provider
from ..reviewers.composite import CompositeReviewer


app = FastAPI(title="AI PR Reviewer API")


class ReviewRequest(BaseModel):
    repo_path: str
    diff: Optional[str] = None
    base: Optional[str] = None
    target: Optional[str] = None
    staged: bool = False
    provider: Optional[str] = None


class ReviewCommentResponse(BaseModel):
    file_path: str
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    severity: str
    message: str
    suggestion: Optional[str] = None
    category: str


class ReviewResponse(BaseModel):
    success: bool
    comments: List[ReviewCommentResponse]
    summary: str
    error: Optional[str] = None


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/review", response_model=ReviewResponse)
async def review(request: ReviewRequest):
    try:
        # Get file diffs
        if request.diff:
            file_diffs = DiffParser.parse(request.diff)
        else:
            repo = GitRepo(request.repo_path)
            file_diffs = repo.get_diff(request.base, request.target, request.staged)

        if not file_diffs:
            return ReviewResponse(
                success=True,
                comments=[],
                summary="No changes found to review"
            )

        # Get LLM provider
        llm_provider = get_provider(request.provider)

        # Run review
        reviewer = CompositeReviewer(llm_provider)
        result = reviewer.review(file_diffs, request.repo_path)

        # Convert to response
        comments = [
            ReviewCommentResponse(
                file_path=c.file_path,
                line_start=c.line_start,
                line_end=c.line_end,
                severity=c.severity.value,
                message=c.message,
                suggestion=c.suggestion,
                category=c.category,
            )
            for c in result.comments
        ]

        return ReviewResponse(
            success=result.success,
            comments=comments,
            summary=result.summary,
            error=result.error,
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/providers")
async def list_providers():
    providers = []
    for name in ["openai", "anthropic", "ollama"]:
        try:
            provider = get_provider(name)
            providers.append({
                "name": name,
                "available": provider.is_available(),
            })
        except Exception:
            providers.append({
                "name": name,
                "available": False,
            })
    return {"providers": providers}
