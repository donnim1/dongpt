# Local CLI RAG Phase 1 Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create the secure project foundation for a local CLI RAG agent without implementing ingestion, embeddings, retrieval, or chat yet.

**Architecture:** Phase 1 establishes the package layout, safe runtime defaults, Git ignore rules for sensitive local data, and tests for the most important security boundary: the app may only read from its configured document folder and may only talk to loopback Ollama URLs.

**Tech Stack:** Python 3.11+, standard library, pytest for tests, Ruff and mypy configuration prepared for later checks.

---

## Concept Notes

This phase is deliberately small. A RAG agent has many pieces, but the first thing to protect is the boundary around sensitive data. Before adding document parsing or LLM calls, we define where private files live, where generated indexes live, and what network endpoint is allowed.

Key concepts:

- **Project skeleton:** The folder structure that lets Python import your app cleanly.
- **Configuration:** A single place for defaults such as `data/documents` and the local Ollama URL.
- **Path safety:** A guard that prevents accidental reads outside the approved document folder.
- **Loopback-only networking:** A guard that accepts `127.0.0.1` and `localhost`, but rejects remote hostnames and LAN IPs in v1.
- **Test-first implementation:** We write tests that fail first, then add the smallest code needed to pass.

## File Structure

Create or modify these files:

- Create: `pyproject.toml`
  - Defines the Python package, console script placeholder, and tool configuration.
- Create: `.gitignore`
  - Prevents local documents, databases, logs, caches, and virtual environments from being committed.
- Create: `.env.example`
  - Documents safe placeholder configuration only.
- Create: `README.md`
  - Explains local-only purpose, data paths, and Phase 1 status.
- Create: `src/private_agent/__init__.py`
  - Marks the package and exports a version.
- Create: `src/private_agent/config.py`
  - Owns safe defaults, path resolution, and loopback Ollama validation.
- Create: `tests/test_config.py`
  - Tests config defaults and loopback URL validation.
- Create: `tests/test_path_safety.py`
  - Tests that only files under `data/documents` are accepted.

Do not create `data/documents` with real user files. Runtime data folders will be ignored by Git.

---

### Task 1: Project Metadata And Privacy Ignore Rules

**Files:**

- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `.env.example`
- Create: `README.md`
- Create: `src/private_agent/__init__.py`

- [x] **Step 1: Create project metadata**

Create `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "private-agent"
version = "0.1.0"
description = "Local-first CLI RAG agent for sensitive documents"
readme = "README.md"
requires-python = ">=3.11"
dependencies = []

[project.optional-dependencies]
dev = [
  "pytest>=8.0",
  "ruff>=0.4",
  "mypy>=1.8",
]

[project.scripts]
private-agent = "private_agent.ui.cli:main"

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.mypy]
python_version = "3.11"
strict = true
files = ["src"]
```

Concept: `pyproject.toml` is the standard Python project file. This does not install or download anything by itself; it only declares how the project should behave when you choose to install or test it.

- [x] **Step 2: Ignore sensitive runtime data**

Create `.gitignore`:

```gitignore
# Python
__pycache__/
*.py[cod]
.pytest_cache/
.ruff_cache/
.mypy_cache/
.venv/
venv/

# Local private runtime data
data/
*.db
*.sqlite
*.sqlite3
logs/
*.log

# Local environment files
.env
.env.*
!.env.example
```

Concept: Git ignore rules are a privacy control. `data/` will hold documents and indexes, so it must never be committed.

- [x] **Step 3: Document safe config placeholders**

Create `.env.example`:

```dotenv
PRIVATE_AGENT_DATA_DIR=data
PRIVATE_AGENT_DOCUMENTS_DIR=data/documents
PRIVATE_AGENT_DB_PATH=data/private_agent.db
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_CHAT_MODEL=llama3.1
OLLAMA_EMBED_MODEL=nomic-embed-text
```

Concept: `.env.example` shows users what can be configured without containing secrets. It is safe to commit because it has placeholders only.

- [x] **Step 4: Create README with Phase 1 boundaries**

Create `README.md`:

```markdown
# Private Agent

Private Agent is a local-first CLI RAG agent for sensitive documents.

## Current Status

Phase 1 creates the secure project foundation:

- Local-only configuration defaults.
- A dedicated document folder: `data/documents/`.
- A local index path: `data/private_agent.db`.
- Loopback-only Ollama URL validation.
- Tests for path safety and configuration.

Document ingestion, embeddings, retrieval, and chat are planned next.

## Privacy Defaults

The project is designed to avoid cloud APIs, hosted vector databases, telemetry, and broad filesystem indexing by default.

Runtime data is stored under `data/`, which is ignored by Git. Do not place real secrets in committed files.

## Local Ollama Endpoint

Version 1 only allows loopback Ollama URLs such as:

```text
http://127.0.0.1:11434
http://localhost:11434
```

Remote model servers are intentionally rejected in this phase.

Concept: The README should tell future-you what exists now and what does not exist yet. That prevents false confidence.

- [x] **Step 5: Create package marker**

Create `src/private_agent/__init__.py`:

```python
"""Private local-first RAG agent package."""

__version__ = "0.1.0"
```

- [x] **Step 6: Check status**

Run:

```powershell
git status --short
```

Expected: Only files under `C:\Users\HP\dongpt` appear.

---

### Task 2: Config Defaults And Loopback Ollama Validation

**Files:**

- Create: `tests/test_config.py`
- Create: `src/private_agent/config.py`

- [x] **Step 1: Write failing tests**

Create `tests/test_config.py`:

```python
from pathlib import Path

import pytest

from private_agent.config import AppConfig, ConfigError


def test_default_config_uses_local_data_paths(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    config = AppConfig.from_env({})

    assert config.data_dir == tmp_path / "data"
    assert config.documents_dir == tmp_path / "data" / "documents"
    assert config.db_path == tmp_path / "data" / "private_agent.db"
    assert config.ollama_base_url == "http://127.0.0.1:11434"


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1:11434",
        "http://localhost:11434",
    ],
)
def test_loopback_ollama_urls_are_allowed(url: str, tmp_path: Path) -> None:
    config = AppConfig.from_env({"OLLAMA_BASE_URL": url}, project_root=tmp_path)

    assert config.ollama_base_url == url


@pytest.mark.parametrize(
    "url",
    [
        "https://api.example.com",
        "http://192.168.1.20:11434",
        "http://10.0.0.5:11434",
        "http://ollama.example.test:11434",
    ],
)
def test_non_loopback_ollama_urls_are_rejected(url: str, tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="loopback"):
        AppConfig.from_env({"OLLAMA_BASE_URL": url}, project_root=tmp_path)
```

Concept: These tests encode the security expectation before implementation. If a future edit accidentally permits a remote Ollama endpoint, the test fails.

- [x] **Step 2: Run tests and verify they fail**

Run:

```powershell
python -m pytest tests/test_config.py -v
```

Expected: FAIL because `private_agent.config` does not exist yet.

- [x] **Step 3: Implement minimal config module**

Create `src/private_agent/config.py`:

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse


class ConfigError(ValueError):
    """Raised when configuration would weaken local-first privacy defaults."""


@dataclass(frozen=True)
class AppConfig:
    data_dir: Path
    documents_dir: Path
    db_path: Path
    ollama_base_url: str
    ollama_chat_model: str
    ollama_embed_model: str

    @classmethod
    def from_env(
        cls,
        env: dict[str, str],
        *,
        project_root: Path | None = None,
    ) -> "AppConfig":
        root = (project_root or Path.cwd()).resolve()

        data_dir = _resolve_under_root(root, env.get("PRIVATE_AGENT_DATA_DIR", "data"))
        documents_dir = _resolve_under_root(
            root,
            env.get("PRIVATE_AGENT_DOCUMENTS_DIR", "data/documents"),
        )
        db_path = _resolve_under_root(root, env.get("PRIVATE_AGENT_DB_PATH", "data/private_agent.db"))
        ollama_base_url = env.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")

        _validate_loopback_url(ollama_base_url)

        return cls(
            data_dir=data_dir,
            documents_dir=documents_dir,
            db_path=db_path,
            ollama_base_url=ollama_base_url,
            ollama_chat_model=env.get("OLLAMA_CHAT_MODEL", "llama3.1"),
            ollama_embed_model=env.get("OLLAMA_EMBED_MODEL", "nomic-embed-text"),
        )


def _resolve_under_root(root: Path, value: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        path = root / path
    return path.resolve()


def _validate_loopback_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ConfigError("Ollama URL must use http or https on a loopback host")

    if parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ConfigError("Ollama URL must use a loopback host in v1")
```

Concept: `AppConfig` is frozen, which means other code cannot casually mutate it after startup. That helps keep runtime behavior explicit.

- [x] **Step 4: Run tests and verify they pass**

Run:

```powershell
python -m pytest tests/test_config.py -v
```

Expected: PASS.

---

### Task 3: Document Folder Path Safety

**Files:**

- Modify: `tests/test_path_safety.py`
- Modify: `src/private_agent/config.py`

- [ ] **Step 1: Write failing path-safety tests**

Create `tests/test_path_safety.py`:

```python
from pathlib import Path

import pytest

from private_agent.config import ConfigError, ensure_document_path


def test_document_path_inside_documents_dir_is_allowed(tmp_path: Path) -> None:
    documents_dir = tmp_path / "data" / "documents"
    target = documents_dir / "notes.txt"

    resolved = ensure_document_path(target, documents_dir)

    assert resolved == target.resolve()


def test_document_path_outside_documents_dir_is_rejected(tmp_path: Path) -> None:
    documents_dir = tmp_path / "data" / "documents"
    outside_file = tmp_path / "Desktop" / "secret.txt"

    with pytest.raises(ConfigError, match="documents directory"):
        ensure_document_path(outside_file, documents_dir)


def test_document_path_traversal_is_rejected(tmp_path: Path) -> None:
    documents_dir = tmp_path / "data" / "documents"
    traversal = documents_dir / ".." / ".." / "secret.txt"

    with pytest.raises(ConfigError, match="documents directory"):
        ensure_document_path(traversal, documents_dir)
```

Concept: Path traversal is when an input like `../../secret.txt` escapes the intended folder. We test the resolved absolute path, not the raw string, because raw strings can lie.

- [ ] **Step 2: Run tests and verify they fail**

Run:

```powershell
python -m pytest tests/test_path_safety.py -v
```

Expected: FAIL because `ensure_document_path` does not exist yet.

- [ ] **Step 3: Implement document path guard**

Append this function to `src/private_agent/config.py`:

```python
def ensure_document_path(path: Path, documents_dir: Path) -> Path:
    resolved_path = path.resolve()
    resolved_documents_dir = documents_dir.resolve()

    if resolved_path == resolved_documents_dir:
        raise ConfigError("Document path must point to a file inside the documents directory")

    try:
        resolved_path.relative_to(resolved_documents_dir)
    except ValueError as exc:
        raise ConfigError("Document path must stay inside the configured documents directory") from exc

    return resolved_path
```

Concept: `Path.relative_to()` is a clean standard-library way to prove one path is inside another after both have been resolved.

- [ ] **Step 4: Run path-safety tests**

Run:

```powershell
python -m pytest tests/test_path_safety.py -v
```

Expected: PASS.

- [ ] **Step 5: Run all current tests**

Run:

```powershell
python -m pytest -v
```

Expected: PASS.

---

### Task 4: Quality Checks And Phase 1 Review

**Files:**

- Review: all files created in Phase 1.

- [ ] **Step 1: Run Ruff**

Run:

```powershell
python -m ruff check .
```

Expected: PASS if Ruff is installed. If Ruff is not installed, record the exact error and do not claim it passed.

- [ ] **Step 2: Run mypy**

Run:

```powershell
python -m mypy src
```

Expected: PASS if mypy is installed. If mypy is not installed, record the exact error and do not claim it passed.

- [ ] **Step 3: Review privacy boundaries**

Check:

```powershell
git status --short
```

Expected: No files under `data/`, no `.env`, no database files, and no logs are tracked.

- [ ] **Step 4: Commit Phase 1 only if the user approves**

Run only after user approval:

```powershell
git add AGENTS.md README.md .gitignore .env.example pyproject.toml src tests docs
git commit -m "chore: add local rag foundation"
```

Expected: A focused commit containing only the local RAG project files.

Concept: Because this is security-sensitive, commits should be small and understandable. Phase 1 should not include hidden runtime data.

---

## Self-Review

Spec coverage:

- CLI-only direction is preserved; no web UI is added.
- Local-only defaults are represented in config and README.
- Dedicated `data/documents/` boundary is tested.
- Loopback-only Ollama URL validation is tested.
- Sensitive local files are ignored by Git.
- Ingestion, embeddings, retrieval, and PDF support are intentionally deferred.

Placeholder scan:

- No task uses TBD, TODO, or vague implementation steps.
- Commands and expected results are explicit.

Type consistency:

- `AppConfig`, `ConfigError`, and `ensure_document_path` are used consistently across tests and implementation snippets.
