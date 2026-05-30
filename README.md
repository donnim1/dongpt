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
