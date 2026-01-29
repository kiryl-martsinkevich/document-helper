# Document Compliance Checker - Design Document

## Overview

A Python/Gradio application that checks documents against templates for compliance, highlights areas needing updates, generates adopted versions, and provides an AI chat for specific changes.

## Requirements Summary

- **Document formats:** PDF, Word (.docx), Markdown
- **Template compliance:** Hybrid approach (structural matching + semantic similarity)
- **Model configuration:** `.env` file with separate LLM and embedding settings
- **LLM provider:** LiteLLM (supports OpenAI, Anthropic, Ollama, etc.)
- **Embeddings:** Configurable, default `text-embedding-3-small`
- **Vector store:** ChromaDB in-memory, session-based
- **UI:** Annotated document view with inline highlights
- **Export:** PDF and Markdown
- **Adopted version:** Auto-fix structural issues, approval required for content
- **Chat:** Full scope - document-focused, template-aware, editing assistant
- **Error handling:** Guided recovery via chat
- **Build tool:** UV

---

## Project Structure

```
document-helper/
├── pyproject.toml          # UV project config
├── .env.example            # Template for environment variables
├── src/
│   └── document_helper/
│       ├── __init__.py
│       ├── app.py          # Gradio UI entry point
│       ├── config.py       # Load .env, settings dataclass
│       ├── parsers/        # Document parsing (PDF, Word, MD)
│       │   ├── __init__.py
│       │   ├── base.py     # ParsedDocument, Section dataclasses
│       │   ├── pdf.py      # PyMuPDF-based parser
│       │   ├── docx.py     # python-docx parser
│       │   └── markdown.py # Markdown parser
│       ├── compliance/     # Template matching & analysis
│       │   ├── __init__.py
│       │   ├── structural.py   # Heading/section comparison
│       │   ├── semantic.py     # Embedding-based similarity
│       │   └── report.py       # ComplianceReport, Issue classes
│       ├── embeddings/     # Embedding generation, ChromaDB
│       │   ├── __init__.py
│       │   ├── generator.py    # LiteLLM embedding wrapper
│       │   └── store.py        # ChromaDB session store
│       ├── llm/            # LiteLLM integration
│       │   ├── __init__.py
│       │   ├── client.py       # LiteLLM completion wrapper
│       │   └── prompts.py      # System prompts for different tasks
│       └── export/         # PDF & Markdown export
│           ├── __init__.py
│           ├── pdf.py          # WeasyPrint export
│           └── markdown.py     # Markdown export
└── tests/
```

## Dependencies

```toml
[project]
dependencies = [
    "gradio>=4.0",
    "litellm>=1.0",
    "chromadb>=0.4",
    "python-dotenv>=1.0",
    "pymupdf>=1.23",
    "python-docx>=1.0",
    "markdown>=3.5",
    "weasyprint>=60.0",
]
```

## Environment Configuration

`.env.example`:
```
# LLM Configuration
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o

# Embedding Configuration
EMBED_PROVIDER=openai
EMBED_MODEL=text-embedding-3-small

# API Keys (set as needed)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Optional: Ollama (no key needed if local)
# LLM_MODEL=ollama/llama3
# EMBED_MODEL=ollama/nomic-embed-text
```

---

## Document Parsing

### Unified Interface

All parsers return a `ParsedDocument`:

```python
@dataclass
class Section:
    heading: str
    level: int          # 1 = h1, 2 = h2, etc.
    content: str
    start_pos: int      # Character position in original
    end_pos: int

@dataclass
class ParsedDocument:
    sections: list[Section]
    raw_text: str
    format: str         # "pdf", "docx", "markdown"
    metadata: dict      # Title, author, etc. if available
```

### Parser Selection

Auto-detected from file extension:
- `.pdf` → `PdfParser`
- `.docx` → `DocxParser`
- `.md` → `MarkdownParser`

---

## Compliance Engine

### Structural Analysis

Compares template and document section trees:

1. Extract headings/sections from both
2. Identify:
   - **Missing sections** - In template but not document
   - **Extra sections** - In document but not template
   - **Misordered sections** - Wrong sequence
   - **Heading level mismatches** - e.g., `###` should be `##`

### Semantic Analysis

For sections that exist in both documents:

1. Chunk section content (overlapping chunks, ~500 chars)
2. Generate embeddings via LiteLLM
3. Store template chunks in ChromaDB with section metadata
4. For each document chunk, find nearest template chunks
5. Flag sections where average similarity < threshold (default 0.7)

### Issue Classification

```python
@dataclass
class Issue:
    location: str           # Section name or position
    issue_type: str         # "structural" | "content"
    severity: str           # "error" | "warning" | "info"
    description: str        # Human-readable explanation
    suggested_fix: str      # Proposed correction
    auto_fixable: bool      # Can be fixed without approval
```

### Compliance Report

```python
@dataclass
class ComplianceReport:
    issues: list[Issue]
    structural_score: float     # 0-1, section structure match
    semantic_score: float       # 0-1, average content similarity
    overall_status: str         # "pass" | "needs_review" | "fail"
```

---

## Gradio UI

### Layout

```
┌─────────────────────────────────────────────────────────┐
│  [Upload Template]  [Upload Document]  [Analyze]        │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │          Annotated Document View                 │   │
│  │  (gr.HTML component)                             │   │
│  │                                                  │   │
│  │  Section 1: Introduction                         │   │
│  │  [red bg] Missing required subsection [/red]    │   │
│  │                                                  │   │
│  │  Section 2: Methods ✓                            │   │
│  │                                                  │   │
│  └─────────────────────────────────────────────────┘   │
│                                                         │
│  [Export PDF]  [Export Markdown]  [Generate Adopted]    │
├─────────────────────────────────────────────────────────┤
│  Chat (gr.ChatInterface)                                │
│  ┌─────────────────────────────────────────────────┐   │
│  │ User: Expand the methodology section             │   │
│  │ AI: I'll expand that section. Here's my draft... │   │
│  └─────────────────────────────────────────────────┘   │
│  [Your message...]                          [Send]      │
└─────────────────────────────────────────────────────────┘
```

### Annotation Styling

```css
.annotation-error { background-color: #ffcccc; }    /* Red - structural */
.annotation-warning { background-color: #ffffcc; }  /* Yellow - content */
.annotation-ok { color: green; }                    /* Green checkmark */
```

---

## Adopted Document Generation

### Phase 1: Auto-fix Structural Issues

Applied automatically without approval:
- Insert missing section headings
- Reorder sections to match template
- Fix heading levels

Shown in UI with "✓ Auto-fixed" label.

### Phase 2: Content Changes (Approval Required)

Interactive flow via chat:

1. Identify content gaps (low semantic similarity sections)
2. Present each change one at a time:
   ```
   AI: "Section 3 'Risk Assessment' is missing required content
        about mitigation strategies. Suggested addition:

        [proposed text]

        Accept this change?"
   ```
3. User options:
   - **Accept** - Apply change, continue
   - **Edit** - Modify text, then accept
   - **Skip** - Keep original, continue

4. Final adopted document ready for export

---

## Chat Functionality

### System Prompt Context

Each chat message includes:
- Template structure summary
- Current document content (relevant sections)
- Compliance report findings
- Conversation history

### Capabilities

| User Request | AI Action |
|--------------|-----------|
| "Why is section 2 flagged?" | Explain template requirement vs. document |
| "Rewrite the introduction" | Generate new text, show diff, await approval |
| "Make it shorter" | Condense last discussed section |
| "Add a conclusion" | Generate based on template + document context |

### Guided Recovery

When issues occur, AI provides helpful guidance:
- "This PDF appears to be scanned images. Could you upload a text-based version?"
- "The template has no clear sections. Should I treat it as one section?"

---

## Export

### Markdown Export

- Annotations as HTML comments: `<!-- WARNING: Low similarity -->`
- Option for clean version (no annotations)
- Direct download via `gr.File`

### PDF Export

- Render annotated HTML via WeasyPrint
- Colored highlights preserved
- Header: "Compliance Report - Generated [date]"
- Option for clean PDF (adopted version)

---

## Session Lifecycle

```
[App Start]
    → ChromaDB in-memory collection created
    → .env loaded, LiteLLM configured

[Upload Template]
    → Parse → Chunk → Embed → Store in ChromaDB

[Upload Document]
    → Parse → Analyze against template
    → Generate ComplianceReport
    → Render annotated view

[Chat / Edit / Generate]
    → Modify document state in memory
    → Re-render annotated view

[Export]
    → Generate PDF/Markdown from current state

[New Session / Browser Refresh]
    → ChromaDB cleared, fresh start
```

---

## Data Flow Diagram

```
┌──────────┐     ┌──────────┐
│ Template │     │ Document │
└────┬─────┘     └────┬─────┘
     │                │
     ▼                ▼
┌─────────────────────────┐
│       Parsers           │
│  (PDF, DOCX, Markdown)  │
└───────────┬─────────────┘
            │
            ▼
    ┌───────────────┐
    │ ParsedDocument │
    └───────┬───────┘
            │
     ┌──────┴──────┐
     ▼             ▼
┌─────────┐  ┌──────────┐
│Structural│  │ Semantic │
│ Analyzer │  │ Analyzer │
└────┬────┘  └────┬─────┘
     │            │
     │    ┌───────┴───────┐
     │    ▼               │
     │  ┌──────────┐      │
     │  │ ChromaDB │      │
     │  │(embeddings)│    │
     │  └──────────┘      │
     │            │       │
     └──────┬─────┴───────┘
            ▼
   ┌─────────────────┐
   │ComplianceReport │
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │  Annotated View │
   │   (Gradio UI)   │
   └────────┬────────┘
            │
     ┌──────┴──────┐
     ▼             ▼
┌─────────┐  ┌─────────┐
│  Chat   │  │ Export  │
│ (LLM)   │  │(PDF/MD) │
└─────────┘  └─────────┘
```

---

## Error Handling

All errors routed through guided recovery:

| Error Type | User-Facing Message |
|------------|---------------------|
| PDF parse failure | "This PDF couldn't be read. It may be scanned or corrupted. Try uploading a Word or Markdown version." |
| No sections found | "No clear section structure detected. Should I analyze the whole document as one section?" |
| API rate limit | "The AI service is temporarily busy. I'll retry in a moment..." |
| Low similarity everywhere | "This document differs significantly from the template. Would you like me to explain the key differences?" |

---

## Future Considerations (Out of Scope)

- Multi-template library management
- User authentication
- Version history / undo
- Collaborative editing
- Template creation wizard
