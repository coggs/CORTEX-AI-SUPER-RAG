"""Application configuration sourced exclusively from environment variables."""

from __future__ import annotations

from dataclasses import dataclass
import os

from dotenv import find_dotenv, load_dotenv


load_dotenv(find_dotenv())


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


@dataclass(frozen=True)
class Settings:
    ollama_base_url: str
    ollama_model: str
    cross_encoder_model: str
    oracle_user: str
    oracle_password: str
    oracle_dsn: str
    oracle_wallet_dir: str
    oracle_wallet_password: str | None
    oracle_embedding_model: str
    oracle_embedding_dimension: int
    max_upload_batch_bytes: int

    @property
    def ollama_generate_url(self) -> str:
        return f"{self.ollama_base_url}/api/generate"


def get_settings(*, require_database: bool = True) -> Settings:
    """Build immutable settings, validating database secrets when requested."""
    get_value = _required if require_database else lambda name: os.getenv(name, "").strip()
    return Settings(
        ollama_base_url=os.getenv("OLLAMA_API_URL", "http://10.0.1.24:11434").rstrip("/"),
        ollama_model=os.getenv("MODEL", "gemma4:latest"),
        cross_encoder_model=os.getenv(
            "CROSS_ENCODER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2"
        ),
        oracle_user=get_value("ORACLE_USER"),
        oracle_password=get_value("ORACLE_PASSWORD"),
        oracle_dsn=get_value("ORACLE_DSN"),
        oracle_wallet_dir=get_value("ORACLE_WALLET_DIR"),
        oracle_wallet_password=os.getenv("ORACLE_WALLET_PASSWORD") or None,
        oracle_embedding_model=os.getenv(
            "ORACLE_EMBEDDING_MODEL", "ALL_MINILM_L12_V2"
        ).upper(),
        oracle_embedding_dimension=int(os.getenv("ORACLE_EMBEDDING_DIMENSION", "384")),
        max_upload_batch_bytes=int(os.getenv("MAX_UPLOAD_BATCH_BYTES", str(15 * 1024 * 1024))),
    )
