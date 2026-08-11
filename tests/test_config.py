import pytest

from utils.config import get_settings


REQUIRED_DATABASE_ENV = {
    "ORACLE_USER": "CEC",
    "ORACLE_PASSWORD": "test-password",
    "ORACLE_DSN": "cecatp26ai_high",
    "ORACLE_WALLET_DIR": "/tmp/test-wallet",
}


def test_settings_normalise_ollama_url_and_use_database_model(monkeypatch):
    for name, value in REQUIRED_DATABASE_ENV.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setenv("OLLAMA_API_URL", "http://10.0.1.24:11434/")
    monkeypatch.setenv("MODEL", "gemma4:latest")
    monkeypatch.setenv("ORACLE_EMBEDDING_MODEL", "all_minilm_l12_v2")

    settings = get_settings()

    assert settings.ollama_base_url == "http://10.0.1.24:11434"
    assert settings.ollama_generate_url == "http://10.0.1.24:11434/api/generate"
    assert settings.ollama_model == "gemma4:latest"
    assert settings.oracle_embedding_model == "ALL_MINILM_L12_V2"
    assert settings.oracle_embedding_dimension == 384
    assert settings.max_upload_batch_bytes == 15 * 1024 * 1024


def test_settings_reject_missing_database_secret(monkeypatch):
    for name in REQUIRED_DATABASE_ENV:
        monkeypatch.delenv(name, raising=False)

    with pytest.raises(RuntimeError, match="ORACLE_USER"):
        get_settings()
