# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

**IMPORTANT:** Follow documentation rules in [CONTRIBUTING.md](CONTRIBUTING.md) - especially the file creation and naming conventions.

## Project Overview

`notebooklm-py` is an unofficial Python client for Google NotebookLM that uses undocumented RPC APIs. The library enables programmatic automation of NotebookLM features including notebook management, source integration, AI querying, and studio artifact generation (podcasts, videos, quizzes, etc.).

**Critical constraint**: This uses Google's internal `batchexecute` RPC protocol with obfuscated method IDs that Google can change at any time. All RPC method IDs in `src/notebooklm/rpc/types.py` are undocumented and subject to breakage.

**Package metadata**: `notebooklm-py` v0.3.4, MIT license, Python 3.10–3.14.

## Development Commands

```bash
# Create/recreate venv with uv (recommended - relocatable venvs)
uv venv .venv
uv pip install -e ".[all]"
playwright install chromium

# Activate virtual environment
source .venv/bin/activate

# Run all tests (excluding e2e by default)
pytest

# Run with coverage
pytest --cov

# Run e2e tests (requires authentication)
pytest tests/e2e -m e2e

# VCR integration tests (record new cassettes)
NOTEBOOKLM_VCR_RECORD=1 pytest tests/integration/test_vcr_*.py -v

# CLI testing
notebooklm --help
```

## Pre-Commit Checks (REQUIRED before committing)

**IMPORTANT:** Always run these checks before committing to avoid CI failures:

```bash
# Format code with ruff
ruff format src/ tests/

# Check for linting issues
ruff check src/ tests/

# Type checking with mypy
mypy src/notebooklm

# Run tests
pytest
```

Or use this one-liner:
```bash
ruff format src/ tests/ && ruff check src/ tests/ && mypy src/notebooklm && pytest
```

**Ruff config** (from `pyproject.toml`): line length 100, checks E/W/F/I/B/C4/UP/SIM. Notable ignores: `E501` (line-too-long), `B008` (function call in default arg—Click uses this), `SIM102`/`SIM105` (kept for readability in data parsing).

**Coverage threshold**: 90% (configured in `pyproject.toml` under `[tool.coverage.report]`).

## Architecture

### Layered Design

```
CLI Layer (cli/)
    ↓
Client Layer (client.py, _*.py APIs)
    ↓
Core Layer (_core.py)
    ↓
RPC Layer (rpc/)
```

1. **RPC Layer** (`src/notebooklm/rpc/`):
   - `types.py`: All RPC method IDs and enums (source of truth — do not modify without explicit instruction)
   - `encoder.py`: Request encoding
   - `decoder.py`: Response parsing

2. **Core Layer** (`src/notebooklm/_core.py`):
   - HTTP client management via `httpx`
   - RPC call abstraction
   - Request counter handling
   - Auto-refresh on auth failure callback

3. **Client Layer** (`src/notebooklm/client.py`, `_*.py`):
   - `NotebookLMClient`: Main async client with namespaced APIs
   - `_notebooks.py`, `_sources.py`, `_artifacts.py`, etc.: Domain APIs

4. **CLI Layer** (`src/notebooklm/cli/`):
   - Modular Click commands grouped by domain
   - `session.py`, `notebook.py`, `source.py`, `generate.py`, etc.

### Key Files

| File | Purpose |
|------|---------|
| `client.py` | Main `NotebookLMClient` class |
| `_core.py` | HTTP and RPC infrastructure |
| `_notebooks.py` | `client.notebooks` API |
| `_sources.py` | `client.sources` API |
| `_artifacts.py` | `client.artifacts` API |
| `_chat.py` | `client.chat` API |
| `_research.py` | `client.research` API |
| `_notes.py` | `client.notes` API |
| `_sharing.py` | `client.sharing` API |
| `_settings.py` | `client.settings` API (output language, etc.) |
| `rpc/types.py` | RPC method IDs and enums (source of truth) |
| `auth.py` | Authentication — Playwright storage state |
| `types.py` | Public dataclasses (Notebook, Source, Artifact, etc.) |
| `exceptions.py` | Centralized exception hierarchy |
| `paths.py` | Storage path management |
| `migration.py` | Storage migration helpers |
| `cli/` | CLI command modules |

### Repository Structure

```
src/notebooklm/
├── __init__.py          # Public exports and version
├── __main__.py          # python -m notebooklm entry
├── client.py            # NotebookLMClient
├── auth.py              # AuthTokens (Playwright storage state)
├── types.py             # Dataclasses and re-exported enums
├── exceptions.py        # Exception hierarchy
├── paths.py             # Storage path resolution
├── migration.py         # Storage migration
├── _core.py             # Core HTTP/RPC infrastructure
├── _notebooks.py        # NotebooksAPI
├── _sources.py          # SourcesAPI
├── _artifacts.py        # ArtifactsAPI
├── _chat.py             # ChatAPI
├── _research.py         # ResearchAPI
├── _notes.py            # NotesAPI
├── _sharing.py          # SharingAPI
├── _settings.py         # SettingsAPI
├── _logging.py          # Logging configuration
├── _url_utils.py        # URL parsing utilities
├── _version_check.py    # Python version validation
├── notebooklm_cli.py    # CLI entry point
├── rpc/                 # RPC protocol layer
│   ├── __init__.py
│   ├── types.py         # Method IDs and enums (PROTECTED)
│   ├── encoder.py       # Request encoding
│   └── decoder.py       # Response parsing
└── cli/                 # CLI implementation
    ├── __init__.py
    ├── helpers.py        # Shared utilities
    ├── grouped.py        # Grouped command handler
    ├── options.py        # Shared Click options
    ├── error_handler.py  # Error handling
    ├── _encoding.py      # CLI-specific encoding
    ├── session.py        # login, use, status, clear
    ├── notebook.py       # list, create, delete, rename
    ├── source.py         # source add, list, delete, wait, fulltext
    ├── artifact.py       # artifact list, wait
    ├── generate.py       # generate audio, video, quiz, etc.
    ├── download.py       # download commands
    ├── download_helpers.py  # Download utilities
    ├── chat.py           # ask, configure, history
    ├── note.py           # note commands
    ├── research.py       # research status, wait
    ├── share.py          # sharing commands
    ├── language.py       # language list/get/set
    ├── profile.py        # profile create/switch/delete
    ├── doctor.py         # diagnostic commands
    ├── agent.py          # agent template commands
    ├── agent_templates.py  # Agent template definitions
    └── skill.py          # skill install management
```

## API Patterns

### Client Usage

```python
# Correct pattern - uses namespaced APIs
async with await NotebookLMClient.from_storage() as client:
    notebooks = await client.notebooks.list()
    await client.sources.add_url(nb_id, url)
    result = await client.chat.ask(nb_id, question)
    status = await client.artifacts.generate_audio(nb_id)
    await client.sharing.update_permissions(nb_id, ...)
    await client.settings.set_language("ja")
```

### CLI Structure

Commands are organized as:
- **Top-level**: `login`, `use`, `status`, `clear`, `list`, `create`, `ask`, `history`, `doctor`
- **Grouped**: `source add/list/delete/wait/fulltext/add-research`, `artifact list/wait`, `generate audio/video/quiz/flashcards/report/mind-map/data-table/slide-deck/revise-slide`, `download audio/video/report/quiz/flashcards/slide-deck/mind-map/data-table`, `note create/list/delete`, `research status/wait`, `share`, `language list/get/set`, `profile list/create/switch/delete/rename`, `auth check`

### Environment Variables

| Variable | Purpose |
|----------|---------|
| `NOTEBOOKLM_HOME` | Custom config directory (default: `~/.notebooklm`) |
| `NOTEBOOKLM_PROFILE` | Active profile name (default: `default`) |
| `NOTEBOOKLM_AUTH_JSON` | Inline auth JSON — no file writes needed (CI/CD) |
| `NOTEBOOKLM_VCR_RECORD` | Set to `1` to record new VCR cassettes |

**Parallel agent isolation**: Always pass `-n <notebook_id>` or `--notebook <notebook_id>` instead of relying on `notebooklm use` when running multiple concurrent agents. Alternatively use `NOTEBOOKLM_PROFILE=agent-$ID` per agent.

## Testing Strategy

- **Unit tests** (`tests/unit/`): Test encoding/decoding and pure logic, no network
- **Integration tests** (`tests/integration/`): VCR.py cassette-backed and mock HTTP responses
- **E2E tests** (`tests/e2e/`): Real API, require auth, marked `@pytest.mark.e2e`

### Test Markers

| Marker | Meaning |
|--------|---------|
| `e2e` | End-to-end requiring auth — run with `pytest tests/e2e -m e2e` |
| `variants` | Parameter variant tests — skip to save quota |
| `readonly` | Read-only tests against user's test notebook |
| `vcr` | VCR.py cassette tests — record with `NOTEBOOKLM_VCR_RECORD=1` |

### VCR Cassettes

Recorded API responses live in `tests/cassettes/` (100+ YAML files). Re-record with:
```bash
NOTEBOOKLM_VCR_RECORD=1 pytest tests/integration/test_vcr_*.py -v
```

### E2E Test Status

- ✅ Notebook operations (list, create, rename, delete)
- ✅ Source operations (add URL/text/YouTube/file, rename, wait)
- ✅ Download operations (audio, video, infographic, slides)
- ✅ Notes, sharing, research, settings
- ⚠️ Artifact generation may fail due to rate limiting

## Commit Message Style

Follow the existing commit style from the repository history:

```
feat(cli): add revise-slide command
fix(cli): handle empty source list in download
refactor(test): convert integration tests to VCR
style: apply ruff formatting
docs: update cli-reference for language commands
```

Format: `<type>(<scope>): <description>` where scope is optional.

## Common Pitfalls

1. **RPC method IDs change**: Check network traffic and update `rpc/types.py` — these are obfuscated Google-internal IDs
2. **Nested list structures**: Params are position-sensitive. Check existing implementations before adding new RPC calls.
3. **Source ID nesting**: Different methods need `[id]`, `[[id]]`, `[[[id]]]`, or `[[[[id]]]]` — check the specific RPC call
4. **CSRF tokens expire**: Use `client.refresh_auth()` or re-run `notebooklm login`
5. **Rate limiting**: Add delays between bulk operations; generation may fail with `GENERATION_FAILED`
6. **Conversation caching**: `ClientCore` keeps an FIFO `OrderedDict` of up to 100 conversations — new entries evict old ones
7. **Parallel agents overwriting context**: Never use `notebooklm use` in concurrent agent runs; always pass explicit IDs

## Documentation

All docs use lowercase-kebab naming in `docs/`:

| File | Purpose |
|------|---------|
| `docs/cli-reference.md` | CLI commands (complete reference) |
| `docs/python-api.md` | Python API reference |
| `docs/configuration.md` | Storage, profiles, and settings |
| `docs/troubleshooting.md` | Known issues and solutions |
| `docs/development.md` | Architecture, testing, releasing |
| `docs/stability.md` | API versioning and stability policy |
| `docs/releasing.md` | Release checklist and process |
| `docs/rpc-development.md` | RPC capture and debugging |
| `docs/rpc-reference.md` | Detailed RPC payload structures |
| `docs/examples/` | Runnable example scripts |
| `docs/scratch/` | Temporary investigation logs (date-prefixed, periodically cleaned) |

**Scratch files**: Use `docs/scratch/YYYY-MM-DD-<context>.md` for all investigation logs and intermediate analysis. Never create analysis docs in the repo root.

## When to Suggest CLI vs API

- **CLI**: Quick tasks, shell scripts, LLM agent automation
- **Python API**: Application integration, complex workflows, async operations

## Pull Request Workflow (REQUIRED)

After creating a PR, you MUST monitor and address feedback. Use the GitHub MCP tools (`mcp__github__*`) — the `gh` CLI is not available.

### 1. Monitor CI Status

Use `mcp__github__pull_request_read` to check PR state and CI status. Repeat until all checks pass.

### 2. Check for Review Comments

Use `mcp__github__pull_request_read` or `mcp__github__list_pull_requests` to retrieve review comments. For each comment (especially from `gemini-code-assist`):
1. Read and understand the feedback
2. Make the suggested fix if it improves the code
3. Commit with a descriptive message referencing the feedback
4. Push and re-check CI
5. Reply to the review thread using `mcp__github__add_reply_to_pull_request_comment`

### 3. Verify Final State

Use `mcp__github__pull_request_read` to confirm:
- All CI checks pass
- All review comments are addressed
- PR is in a mergeable state

**Important**: Do NOT consider a PR complete until all CI checks pass and all review comments are addressed.
