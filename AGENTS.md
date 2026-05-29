# AGENTS.md

## Project Purpose

This repository is for building a private, local-first AI agent with a strong focus on data privacy, reproducibility, and safe tool use.

The agent should run locally by default. Avoid cloud APIs, external telemetry, hosted vector databases, or remote model providers unless explicitly configured and documented.

## Core Principles

* Privacy first: do not send user data, documents, prompts, embeddings, logs, or secrets to external services by default.
* Local by default: prefer local models, local embeddings, local databases, and local file storage.
* Explicit over implicit: dangerous or external actions must be opt-in and documented.
* Small, testable changes: prefer focused commits and simple implementations over large rewrites.
* Security-conscious development: assume local files may contain sensitive data.

## Architecture Expectations

The default architecture should be:

```text
User Interface
  -> Agent Orchestrator
  -> Local LLM Runtime
  -> Local Tools
  -> Local Retrieval / Memory
  -> Local Storage
```

Preferred local components:

* LLM runtime: Ollama, llama.cpp, or another local OpenAI-compatible runtime
* Embeddings: local embedding model only
* Vector database: Chroma, SQLite-based vector store, FAISS, or another local-only option
* Metadata / memory: SQLite or encrypted local files
* API layer: FastAPI or a minimal local HTTP server
* UI: CLI, TUI, local web UI, or Streamlit

## Privacy Rules

Do not add code that sends any of the following to a remote service unless the user explicitly asks for it and the behavior is clearly documented:

* Prompts
* Chat history
* Uploaded documents
* File contents
* Embeddings
* Vector database contents
* Logs
* API keys
* Environment variables
* Personal data
* Telemetry or analytics

If a dependency enables telemetry by default, disable it in code or document the required environment variable.

## Secrets Handling

* Never commit real secrets, API keys, tokens, passwords, private keys, or credentials.
* Use `.env.example` for placeholder configuration.
* Use environment variables for secrets.
* Add sensitive local files to `.gitignore`.
* Do not print secrets in logs, test output, or error messages.

## Tool Safety

Agent tools should be designed with least privilege.

Before adding or modifying tools, consider:

* What local files can this tool read?
* Can this tool write, delete, or overwrite files?
* Can this tool execute shell commands?
* Can this tool access the network?
* Can this tool leak private data through logs or errors?

For tools that mutate files, run commands, or access the network:

* Make the behavior explicit.
* Add confirmation gates where appropriate.
* Prefer allowlists over blocklists.
* Keep tool inputs narrow and typed.
* Return concise, sanitized outputs.

## Network Policy

Default behavior should be offline-capable.

* Do not introduce mandatory network calls during normal local operation.
* Avoid package code that downloads models or data at runtime without clear user action.
* Any optional online feature must be clearly named, configurable, and disabled by default.

## Logging Policy

Logs should be minimal and privacy-preserving.

* Do not log full prompts by default.
* Do not log document contents by default.
* Do not log retrieved chunks unless debugging is explicitly enabled.
* Do not log environment variables.
* Prefer structured logs with event names and non-sensitive metadata.
* Debug logging must be opt-in.

## Retrieval / RAG Guidelines

When implementing retrieval:

* Keep source documents local.
* Keep embeddings local.
* Store document metadata needed for citations, such as file path, title, page, section, or chunk id.
* Avoid storing duplicate raw text unless necessary.
* Prefer deterministic chunking where possible.
* Include source references in answers when using retrieved documents.
* If retrieved context is insufficient, the agent should say so instead of guessing.

## Coding Style

* Prefer simple, readable Python.
* Use type hints for public functions.
* Keep functions small and focused.
* Prefer dependency injection for model clients, vector stores, and tool registries.
* Separate pure logic from I/O.
* Avoid hidden global state.
* Avoid unnecessary abstractions.
* Write clear error messages without exposing sensitive data.

## Suggested Project Layout

```text
.
├── AGENTS.md
├── README.md
├── .env.example
├── .gitignore
├── pyproject.toml
├── src/
│   └── private_agent/
│       ├── __init__.py
│       ├── config.py
│       ├── agent.py
│       ├── llm.py
│       ├── embeddings.py
│       ├── retrieval.py
│       ├── memory.py
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── file_search.py
│       │   └── shell.py
│       └── ui/
│           ├── cli.py
│           └── server.py
└── tests/
    ├── test_config.py
    ├── test_retrieval.py
    └── test_tools.py
```

## Testing Instructions

Before finishing a coding task, run the most relevant checks.

Preferred commands:

```bash
python -m pytest
python -m ruff check .
python -m mypy src
```

If the project does not yet have these tools configured, do not invent passing results. Instead:

1. Explain which checks are missing.
2. Add minimal configuration only when it is useful.
3. Run the available tests.

## Dependency Guidelines

Before adding a new dependency:

* Prefer standard library first.
* Prefer small, well-maintained packages.
* Avoid packages that require cloud accounts for core functionality.
* Avoid dependencies with unclear telemetry behavior.
* Add the dependency to the correct project file.
* Document why it is needed if it affects privacy, storage, or networking.

## Documentation Expectations

Update documentation when changing:

* Setup steps
* Environment variables
* Model requirements
* Storage locations
* Network behavior
* Privacy-sensitive behavior
* Tool permissions
* CLI commands
* Public APIs

The README should clearly explain:

* How to run fully locally
* Which models are expected
* Where data is stored
* How to delete indexed data
* How to disable logs
* Which features, if any, use the network

## Git / PR Guidelines

When preparing changes:

* Keep diffs focused.
* Do not include unrelated formatting churn.
* Do not commit generated databases, model files, logs, caches, or local user data.
* Include tests for new logic.
* Include documentation for new user-facing behavior.
* Mention privacy implications when relevant.

## Prohibited Changes Unless Explicitly Requested

Do not add the following without explicit instruction:

* Cloud LLM providers
* Remote embedding APIs
* Hosted vector databases
* Analytics or telemetry
* Auto-update mechanisms
* Background upload jobs
* Broad filesystem indexing
* Unrestricted shell execution
* Secret collection
* Authentication bypasses
* Code that weakens local privacy defaults

## Agent Behavior

When working in this repository:

* Read the relevant files before editing.
* Prefer minimal, targeted changes.
* Ask for clarification only when required to avoid unsafe or destructive changes.
* If a command fails, report the exact failure and next best step.
* Do not claim tests passed unless they were actually run.
* Do not remove privacy protections to make implementation easier.
* Preserve local-first behavior.
