# Document Compliance Checker

AI-powered tool to check document compliance against templates.

## Setup

```bash
# Clone and install
uv sync

# Copy environment config
cp .env.example .env
# Edit .env with your API keys
```

## Usage

```bash
# Run the app
uv run document-helper

# Or directly
uv run python -m document_helper.app
```

## Features

- Upload PDF, Word, or Markdown documents
- Structural compliance checking (sections, order, headings)
- Semantic similarity analysis using embeddings
- Annotated document view with highlighted issues
- AI chat for explaining issues and suggesting fixes
- Export to PDF or Markdown

## Configuration

Set in `.env`:

- `LLM_MODEL` - LiteLLM model name (default: gpt-4o)
- `EMBED_MODEL` - Embedding model (default: text-embedding-3-small)
- `OPENAI_API_KEY` - OpenAI API key
- `ANTHROPIC_API_KEY` - Anthropic API key (optional)

For Ollama:
```
LLM_MODEL=ollama/llama3
EMBED_MODEL=ollama/nomic-embed-text
```

## Development

```bash
# Run tests
uv run pytest

# Run with coverage
uv run pytest --cov=document_helper
```
