# Local CLI RAG Agent Design

## Goal

Build the first version of a private, local-first RAG agent for sensitive documents. The first version is intentionally small: a CLI workflow that can ingest PDF and text files from a dedicated local folder, store searchable chunks locally, retrieve relevant context, and answer questions through Ollama running on the same machine.

This design does not claim perfect security. Instead, it reduces leakage risk by making local-only behavior the default, avoiding broad filesystem access, avoiding cloud APIs, keeping logs minimal, and requiring explicit opt-in before any future online feature is added.

## Scope

Version 1 includes:

- CLI-only interface.
- PDF and plain text ingestion.
- Dedicated document folder, `data/documents/`.
- Local SQLite database, `data/private_agent.db`.
- Local embeddings generated through Ollama on `localhost`.
- Local answer generation through Ollama on `localhost`.
- Simple vector similarity search suitable for fewer than 100 documents.
- Source references in answers.
- Index reset command for deleting locally indexed data.

Version 1 excludes:

- Cloud LLMs or remote embedding APIs.
- Hosted vector databases.
- Web UI.
- Broad filesystem indexing.
- Unrestricted shell tools.
- Telemetry or analytics.
- Background uploads, sync jobs, or auto-update behavior.

## Architecture

```text
CLI
  -> Config
  -> Document Loader
  -> Deterministic Chunker
  -> Ollama Embedding Client
  -> SQLite Retrieval Store
  -> Retriever
  -> Ollama Chat Client
  -> Answer Formatter
```

The CLI is the only user-facing surface in v1. It exposes a small command set and calls application services with narrow inputs.

The document loader reads only files under `data/documents/`. It rejects paths outside that directory. PDF text extraction and text file reading happen locally.

The chunker produces deterministic chunks so repeated indexing of the same content is reproducible. Chunks include metadata such as source path, chunk id, and optional page number when available.

The retrieval store uses SQLite as the first backend. Embeddings are stored locally in the database as serialized vectors. For under 100 documents, Python cosine similarity over stored vectors is adequate and easier to audit than adding a vector database service immediately.

The LLM and embedding clients call Ollama only at a configured local base URL, defaulting to `http://127.0.0.1:11434`. Version 1 should accept only loopback hosts such as `127.0.0.1` and `localhost` for Ollama. No external model provider is configured by default.

## CLI Workflow

Initial commands:

- `private-agent ingest`: index all supported files in `data/documents/`.
- `private-agent ask "question"`: retrieve local context and ask the local Ollama model.
- `private-agent reset-index`: delete the local index database after confirmation.

The CLI should print concise operational output, such as indexed file counts and source references. It should not print raw document chunks unless a future explicit debug mode is added.

## Data Storage

Default local paths:

- Source documents: `data/documents/`
- SQLite index: `data/private_agent.db`
- Optional local logs: disabled by default in v1

Generated local data, databases, logs, and user documents must be ignored by Git.

The SQLite schema should separate documents, chunks, and embeddings. Raw text storage should be minimized. For v1, chunk text may be stored locally in SQLite to support retrieval context, but it must never be logged or sent outside the local Ollama request.

## Privacy And Security Rules

The application must:

- Use local-only defaults.
- Restrict ingestion to `data/documents/`.
- Reject path traversal and out-of-scope file paths.
- Avoid network calls except to the configured loopback Ollama endpoint.
- Reject non-loopback Ollama URLs in v1.
- Avoid logging prompts, document text, retrieved chunks, secrets, environment variables, or embeddings.
- Keep debug logging opt-in and privacy-labeled if added later.
- Keep errors clear but sanitized.
- Put sensitive runtime files in `.gitignore`.

Future online features must be named clearly, disabled by default, and documented before implementation.

## Retrieval Behavior

Ingestion:

1. Discover supported files under `data/documents/`.
2. Extract text locally.
3. Chunk text deterministically.
4. Generate embeddings through local Ollama.
5. Store metadata, chunk text, and embeddings in SQLite.

Question answering:

1. Embed the user question through local Ollama.
2. Compute cosine similarity against stored chunk embeddings.
3. Select the top relevant chunks.
4. Send the question and selected local context to the local Ollama chat model.
5. Return an answer with source references.
6. If context is insufficient, say so instead of guessing.

## Configuration

Configuration should use environment variables with safe defaults:

- `PRIVATE_AGENT_DATA_DIR=data`
- `PRIVATE_AGENT_DOCUMENTS_DIR=data/documents`
- `PRIVATE_AGENT_DB_PATH=data/private_agent.db`
- `OLLAMA_BASE_URL=http://127.0.0.1:11434`, restricted to loopback hosts in v1.
- `OLLAMA_CHAT_MODEL` with a documented local model placeholder.
- `OLLAMA_EMBED_MODEL` with a documented local embedding model placeholder.

The `.env.example` file should contain placeholders only, never secrets.

## Testing Strategy

Tests should cover:

- Config defaults and path resolution.
- Rejection of non-loopback Ollama URLs.
- Rejection of document paths outside the allowed folder.
- Text chunking determinism.
- SQLite storage and retrieval behavior.
- Cosine similarity ordering.
- CLI command behavior for ingest, ask, and reset-index where practical.
- Sanitized errors that do not expose document content.

Ollama-dependent behavior should be isolated behind clients so most tests can run without a live model.

## Implementation Sequence

Build this step by step:

1. Project skeleton, `.gitignore`, `.env.example`, and README privacy notes.
2. Config and path-safety tests.
3. Text ingestion and deterministic chunking.
4. SQLite storage.
5. Local embedding client interface and Ollama adapter.
6. Retrieval ranking.
7. CLI `ingest`.
8. CLI `ask`.
9. CLI `reset-index`.
10. PDF ingestion.

Each step should be small, tested, and reviewed before moving to the next.
