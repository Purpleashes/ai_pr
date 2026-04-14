import click
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from .config import settings
from .git.repo import GitRepo
from .models import get_provider
from .reviewers.composite import CompositeReviewer
from .reviewers.base import Severity

console = Console()


@click.group()
@click.version_option()
def cli():
    """AI-assisted code review tool."""
    pass


@cli.command()
@click.option("--repo", "-r", default=".", help="Path to git repository")
@click.option("--base", "-b", help="Base revision to compare against")
@click.option("--target", "-t", help="Target revision (defaults to HEAD)")
@click.option("--staged", "-s", is_flag=True, help="Review staged changes")
@click.option("--provider", "-p", help="LLM provider to use")
def review(repo: str, base: str, target: str, staged: bool, provider: str):
    """Review code changes."""
    try:
        with console.status("[bold green]Analyzing changes...[/]"):
            git_repo = GitRepo(repo)
            file_diffs = git_repo.get_diff(base, target, staged)

        if not file_diffs:
            console.print("[yellow]No changes found to review[/]")
            return

        # Show files changed
        console.print(f"\n[bold]Found {len(file_diffs)} file(s) to review:[/]")
        for diff in file_diffs:
            path = diff.new_path or diff.old_path
            status_color = {
                "added": "green",
                "modified": "yellow",
                "deleted": "red",
                "renamed": "blue",
            }.get(diff.status, "white")
            console.print(f"  [{status_color}]• {path} ({diff.status})[/{status_color}]")

        # Run review
        with console.status("[bold green]Running AI review...[/]"):
            llm_provider = get_provider(provider)
            reviewer = CompositeReviewer(llm_provider)
            result = reviewer.review(file_diffs, repo)

        if not result.success:
            console.print(f"[red]Review failed: {result.error}[/]")
            sys.exit(1)

        # Display results
        console.print()
        if result.comments:
            table = Table(title="Review Comments")
            table.add_column("File", style="cyan")
            table.add_column("Line", style="magenta")
            table.add_column("Severity", style="bold")
            table.add_column("Category", style="blue")
            table.add_column("Message", style="white")

            for comment in result.comments:
                severity_color = {
                    Severity.INFO: "cyan",
                    Severity.WARNING: "yellow",
                    Severity.ERROR: "red",
                    Severity.CRITICAL: "bold red",
                }.get(comment.severity, "white")

                line_str = ""
                if comment.line_start:
                    line_str = str(comment.line_start)
                    if comment.line_end and comment.line_end != comment.line_start:
                        line_str += f"-{comment.line_end}"

                table.add_row(
                    comment.file_path,
                    line_str,
                    f"[{severity_color}]{comment.severity.value}[/{severity_color}]",
                    comment.category,
                    comment.message,
                )

            console.print(table)

            if comment.suggestion:
                console.print(f"\n[blue]Suggestion:[/blue] {comment.suggestion}")

        if result.summary:
            console.print(Panel(result.summary, title="Summary"))

        # Exit with error code if there are critical issues
        if result.has_errors:
            sys.exit(1)

    except Exception as e:
        console.print(f"[red]Error: {e}[/]")
        sys.exit(1)


@cli.command()
@click.option("--host", default=None, help="Host to bind to")
@click.option("--port", type=int, default=None, help="Port to listen on")
def serve(host: str, port: int):
    """Start the API server."""
    import uvicorn
    from .server.api import app

    host = host or settings.host
    port = port or settings.port

    console.print(f"[bold green]Starting server on {host}:{port}[/]")
    uvicorn.run(app, host=host, port=port)


@cli.command()
def providers():
    """List available LLM providers."""
    from .models import get_provider

    table = Table(title="LLM Providers")
    table.add_column("Provider", style="cyan")
    table.add_column("Available", style="bold")

    for name in ["openai", "anthropic", "ollama"]:
        try:
            provider = get_provider(name)
            available = provider.is_available()
            status = "[green]✓[/green]" if available else "[red]✗[/red]"
            table.add_row(name, status)
        except Exception:
            table.add_row(name, "[red]✗[/red]")

    console.print(table)


if __name__ == "__main__":
    cli()
