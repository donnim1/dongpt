from pathlib import Path

import pytest

from private_agent.config import AppConfig, ConfigError


def test_default_config_uses_local_data_paths(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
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
