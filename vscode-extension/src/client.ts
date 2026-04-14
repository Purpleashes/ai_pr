import * as vscode from 'vscode';
import * as child_process from 'child_process';
import * as path from 'path';
import axios, { AxiosInstance } from 'axios';

export interface ReviewComment {
    file_path: string;
    line_start?: number;
    line_end?: number;
    severity: 'info' | 'warning' | 'error' | 'critical';
    message: string;
    suggestion?: string;
    category: string;
}

export interface ReviewResponse {
    success: boolean;
    comments: ReviewComment[];
    summary: string;
    error?: string;
}

export class ReviewClient {
    private client: AxiosInstance;
    private serverProcess: child_process.ChildProcess | null = null;
    private context: vscode.ExtensionContext;

    constructor(context: vscode.ExtensionContext) {
        this.context = context;
        const config = vscode.workspace.getConfiguration('aiPrReviewer');
        const host = config.get<string>('backendHost', '127.0.0.1');
        const port = config.get<number>('backendPort', 8765);

        this.client = axios.create({
            baseURL: `http://${host}:${port}`,
            timeout: 120000,
        });
    }

    private getBaseUrl(): string {
        const config = vscode.workspace.getConfiguration('aiPrReviewer');
        const host = config.get<string>('backendHost', '127.0.0.1');
        const port = config.get<number>('backendPort', 8765);
        return `http://${host}:${port}`;
    }

    async checkServer(): Promise<boolean> {
        try {
            await axios.get(`${this.getBaseUrl()}/health`, { timeout: 2000 });
            return true;
        } catch {
            return false;
        }
    }

    async startServer(): Promise<void> {
        const config = vscode.workspace.getConfiguration('aiPrReviewer');
        const pythonPath = config.get<string>('pythonPath', 'python');
        const backendPath = config.get<string>('backendPath', '');

        if (!backendPath) {
            vscode.window.showErrorMessage('Please set aiPrReviewer.backendPath in settings');
            return;
        }

        const port = config.get<number>('backendPort', 8765);

        // Check if server is already running
        if (this.serverProcess) {
            vscode.window.showInformationMessage('Server is already running');
            return;
        }

        const scriptPath = path.join(backendPath, 'src', 'ai_pr', 'cli.py');

        // Try to use poetry if available
        const options: child_process.SpawnOptions = {
            cwd: backendPath,
            detached: false,
            stdio: 'ignore',
        };

        try {
            // Check if poetry is available and pyproject.toml exists
            this.serverProcess = child_process.spawn(
                'poetry',
                ['run', 'python', '-m', 'ai_pr.cli', 'serve', '--port', String(port)],
                options
            );
        } catch {
            // Fallback to direct python
            this.serverProcess = child_process.spawn(
                pythonPath,
                [scriptPath, 'serve', '--port', String(port)],
                options
            );
        }

        this.serverProcess.on('error', (err) => {
            vscode.window.showErrorMessage(`Failed to start server: ${err.message}`);
            this.serverProcess = null;
        });

        this.serverProcess.on('exit', (code) => {
            if (code !== 0 && code !== null) {
                vscode.window.showErrorMessage(`Server exited with code ${code}`);
            }
            this.serverProcess = null;
        });

        vscode.window.showInformationMessage('Starting AI PR Reviewer server...');
    }

    stopServer(): void {
        if (this.serverProcess) {
            this.serverProcess.kill();
            this.serverProcess = null;
            vscode.window.showInformationMessage('Server stopped');
        }
    }

    async review(repoPath: string, staged: boolean): Promise<ReviewResponse> {
        const config = vscode.workspace.getConfiguration('aiPrReviewer');
        const provider = config.get<string>('provider');

        const response = await this.client.post<ReviewResponse>('/api/review', {
            repo_path: repoPath,
            staged,
            provider,
        });

        return response.data;
    }

    async listProviders(): Promise<{ name: string; available: boolean }[]> {
        const response = await axios.get(`${this.getBaseUrl()}/api/providers`);
        return response.data.providers;
    }
}
