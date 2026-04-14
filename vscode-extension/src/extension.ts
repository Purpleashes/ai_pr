import * as vscode from 'vscode';
import { ReviewClient } from './client';
import { ReviewViewProvider } from './reviewView';

let reviewClient: ReviewClient;
let reviewViewProvider: ReviewViewProvider;

export function activate(context: vscode.ExtensionContext) {
    console.log('AI PR Reviewer is now active!');

    reviewClient = new ReviewClient(context);

    // Register view provider
    reviewViewProvider = new ReviewViewProvider(context.extensionUri);
    context.subscriptions.push(
        vscode.window.registerWebviewViewProvider(ReviewViewProvider.viewType, reviewViewProvider)
    );

    // Register commands
    context.subscriptions.push(
        vscode.commands.registerCommand('aiPrReviewer.reviewChanges', async () => {
            await reviewChanges(false);
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('aiPrReviewer.reviewStaged', async () => {
            await reviewChanges(true);
        })
    );

    context.subscriptions.push(
        vscode.commands.registerCommand('aiPrReviewer.startServer', async () => {
            await reviewClient.startServer();
        })
    );
}

async function reviewChanges(staged: boolean) {
    const workspaceFolders = vscode.workspace.workspaceFolders;
    if (!workspaceFolders) {
        vscode.window.showErrorMessage('No workspace folder open');
        return;
    }

    const repoPath = workspaceFolders[0].uri.fsPath;

    const progress = await vscode.window.withProgress({
        location: vscode.ProgressLocation.Notification,
        title: staged ? 'Reviewing staged changes...' : 'Reviewing changes...',
        cancellable: false
    }, async (progress) => {
        progress.report({ increment: 0, message: 'Connecting to backend...' });

        const isServerRunning = await reviewClient.checkServer();
        if (!isServerRunning) {
            const startServer = await vscode.window.showWarningMessage(
                'Backend server not running. Start it now?',
                'Yes', 'No'
            );
            if (startServer === 'Yes') {
                await reviewClient.startServer();
                // Give server time to start
                await new Promise(resolve => setTimeout(resolve, 2000));
            } else {
                return;
            }
        }

        progress.report({ increment: 50, message: 'Analyzing code...' });

        try {
            const result = await reviewClient.review(repoPath, staged);
            reviewViewProvider.showResults(result);

            if (result.comments.length > 0) {
                vscode.window.showInformationMessage(
                    `Found ${result.comments.length} issue(s) in your code`
                );
            } else {
                vscode.window.showInformationMessage('No issues found!');
            }

            progress.report({ increment: 100, message: 'Done!' });
        } catch (error) {
            vscode.window.showErrorMessage(
                `Review failed: ${error instanceof Error ? error.message : 'Unknown error'}`
            );
        }
    });
}

export function deactivate() {
    reviewClient?.stopServer();
}
