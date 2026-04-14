# AI PR Reviewer Backend

## Installation

```bash
cd backend
poetry install
```

## Configuration

Create a `.env` file:

```env
AI_PR_OPENAI_API_KEY=your-key-here
AI_PR_ANTHROPIC_API_KEY=your-key-here
AI_PR_DEFAULT_PROVIDER=openai
```

## Usage

### CLI

```bash
# Review current changes
poetry run ai-pr review

# Review staged changes
poetry run ai-pr review --staged

# Review between branches
poetry run ai-pr review --base main --target feature-branch

# Use specific provider
poetry run ai-pr review --provider anthropic

# List providers
poetry run ai-pr providers

# Start API server
poetry run ai-pr serve
```

### API

```bash
# Start server
poetry run ai-pr serve
```

Endpoints:
- `POST /api/review` - Review code changes
- `GET /api/providers` - List available providers
- `GET /health` - Health check
