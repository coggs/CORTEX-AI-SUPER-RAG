"""Read-only connectivity check for the two phase 1 providers."""

from __future__ import annotations

import requests

from utils.config import get_settings
from utils.oracle_store import OracleRagStore


def main() -> None:
    settings = get_settings()

    response = requests.get(f"{settings.ollama_base_url}/api/tags", timeout=5)
    response.raise_for_status()
    models = {model["name"] for model in response.json().get("models", [])}
    if settings.ollama_model not in models:
        raise RuntimeError(f"Ollama model is not installed: {settings.ollama_model}")
    print(f"Ollama ready: {settings.ollama_model}")

    store = OracleRagStore(settings)
    try:
        health = store.health_check()
        print(
            "Autonomous AI Database ready: "
            f"{health['service_name']} ({health['embedding_dimensions']} dimensions)"
        )
    finally:
        store.close()


if __name__ == "__main__":
    main()
