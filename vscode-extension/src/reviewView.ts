import * as vscode from 'vscode';
import { ReviewResponse } from './client';

export class ReviewViewProvider implements vscode.WebviewViewProvider {
    public static readonly viewType = 'aiPrReviewer.reviewView';

    private view?: vscode.WebviewView;

    constructor(private readonly extensionUri: vscode.Uri) {}

    resolveWebviewView(
        webviewView: vscode.WebviewView,
        _context: vscode.WebviewViewResolveContext,
        _token: vscode.CancellationToken
    ): void {
        this.view = webviewView;

        webviewView.webview.options = {
            enableScripts: true,
            localResourceRoots: [this.extensionUri],
        };

        webviewView.webview.html = this.getEmptyHtml();
    }

    showResults(result: ReviewResponse): void {
        if (this.view) {
            this.view.webview.html = this.getResultsHtml(result);
        }
    }

    private getEmptyHtml(): string {
        return `<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI PR Reviewer</title>
    <style>
        body {
            padding: 20px;
            color: var(--vscode-foreground);
        }
        .empty-state {
            text-align: center;
            padding: 40px 20px;
            opacity: 0.7;
        }
        .empty-state-icon {
            font-size: 48px;
            margin-bottom: 16px;
        }
    </style>
</head>
<body>
    <div class="empty-state">
        <div class="empty-state-icon">🤖</div>
        <h3>AI PR Reviewer</h3>
        <p>Run a review to see results here</p>
    </div>
</body>
</html>`;
    }

    private getResultsHtml(result: ReviewResponse): string {
        const commentsHtml = result.comments.map(comment => {
            const severityClass = comment.severity;
            const severityIcon = {
                'info': 'ℹ️',
                'warning': '⚠️',
                'error': '❌',
                'critical': '🚨'
            }[comment.severity] || '📝';

            const lineInfo = comment.line_start
                ? comment.line_end && comment.line_end !== comment.line_start
                    ? `Lines ${comment.line_start}-${comment.line_end}`
                    : `Line ${comment.line_start}`
                : '';

            return `
<div class="comment ${severityClass}">
    <div class="comment-header">
        <span class="severity-icon">${severityIcon}</span>
        <span class="category">${comment.category}</span>
        <span class="file">${comment.file_path}</span>
        ${lineInfo ? `<span class="line">${lineInfo}</span>` : ''}
    </div>
    <div class="message">${this.escapeHtml(comment.message)}</div>
    ${comment.suggestion ? `<div class="suggestion">💡 ${this.escapeHtml(comment.suggestion)}</div>` : ''}
</div>`;
        }).join('');

        return `<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI PR Reviewer</title>
    <style>
        body {
            padding: 16px;
            color: var(--vscode-foreground);
        }
        h2 { margin-top: 0; }
        .summary {
            background: var(--vscode-editor-background);
            border: 1px solid var(--vscode-panel-border);
            border-radius: 6px;
            padding: 16px;
            margin-bottom: 20px;
            white-space: pre-wrap;
        }
        .stats {
            display: flex;
            gap: 16px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        .stat {
            background: var(--vscode-badge-background);
            padding: 8px 16px;
            border-radius: 4px;
            font-size: 14px;
        }
        .comment {
            background: var(--vscode-editor-background);
            border: 1px solid var(--vscode-panel-border);
            border-radius: 6px;
            padding: 12px;
            margin-bottom: 12px;
        }
        .comment.warning { border-left: 3px solid #dcdcaa; }
        .comment.error { border-left: 3px solid #f14c4c; }
        .comment.critical { border-left: 3px solid #ff0000; }
        .comment.info { border-left: 3px solid #3794ff; }
        .comment-header {
            display: flex;
            gap: 8px;
            align-items: center;
            margin-bottom: 8px;
            flex-wrap: wrap;
        }
        .severity-icon { font-size: 14px; }
        .category {
            background: var(--vscode-badge-background);
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 12px;
            text-transform: uppercase;
        }
        .file {
            font-weight: 600;
            font-family: var(--vscode-editor-font-family);
        }
        .line {
            color: var(--vscode-descriptionForeground);
        }
        .message {
            margin-bottom: 8px;
            line-height: 1.5;
        }
        .suggestion {
            background: var(--vscode-textBlockQuote-background);
            padding: 8px 12px;
            border-radius: 4px;
            font-size: 13px;
        }
    </style>
</head>
<body>
    <h2>Review Results</h2>

    <div class="stats">
        <div class="stat">Total: ${result.comments.length}</div>
        <div class="stat">Critical: ${result.comments.filter(c => c.severity === 'critical').length}</div>
        <div class="stat">Error: ${result.comments.filter(c => c.severity === 'error').length}</div>
        <div class="stat">Warning: ${result.comments.filter(c => c.severity === 'warning').length}</div>
    </div>

    ${result.summary ? `<div class="summary">${this.escapeHtml(result.summary)}</div>` : ''}

    ${commentsHtml || '<p>No issues found!</p>'}
</body>
</html>`;
    }

    private escapeHtml(text: string): string {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}
