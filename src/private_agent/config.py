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
    ) -> AppConfig:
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
