"""Read configuration relative to the project, without exposing secrets."""

import os
import math
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_EMBEDDING_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
load_dotenv(BASE_DIR / ".env", override=False)


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    policy_dir: Path
    embedding_model: str
    embedding_revision: str | None
    embedding_threads: int
    top_k: int
    llm_model: str
    llm_temperature: float
    llm_timeout: float
    request_timeout: float


def get_settings() -> Settings:
    """Validate startup settings; exported variables take precedence over .env."""
    host = os.getenv("HOST", "127.0.0.1").strip()
    if not host:
        raise ValueError("HOST must not be blank")
    try:
        port = int(os.getenv("PORT", "8000"))
    except ValueError:
        raise ValueError("PORT must be an integer") from None
    if not 1 <= port <= 65535:
        raise ValueError("PORT must be between 1 and 65535")
    policy_value = os.getenv("POLICY_DIR", "policy").strip()
    if not policy_value:
        raise ValueError("POLICY_DIR must not be blank")
    policy_dir = Path(policy_value)
    if not policy_dir.is_absolute():
        policy_dir = BASE_DIR / policy_dir
    embedding_model = os.getenv(
        "EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL
    ).strip()
    if not embedding_model:
        raise ValueError("EMBEDDING_MODEL must not be blank")
    revision = os.getenv("EMBEDDING_REVISION")
    if revision is None:
        revision = DEFAULT_EMBEDDING_REVISION if embedding_model == DEFAULT_EMBEDDING_MODEL else None
    elif not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("EMBEDDING_REVISION must be a full 40-character lowercase commit hash")
    if os.getenv("EMBEDDING_DEVICE", "cpu") != "cpu":
        raise ValueError("EMBEDDING_DEVICE must be cpu for this implementation")
    try:
        threads = int(os.getenv("EMBEDDING_THREADS", "2"))
    except ValueError:
        raise ValueError("EMBEDDING_THREADS must be an integer") from None
    if not 1 <= threads <= 32:
        raise ValueError("EMBEDDING_THREADS must be between 1 and 32")
    try:
        top_k = int(os.getenv("TOP_K", "9"))
    except ValueError:
        raise ValueError("TOP_K must be an integer") from None
    if not 1 <= top_k <= 48:
        raise ValueError("TOP_K must be between 1 and 48")
    llm_model = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite").strip()
    if not llm_model:
        raise ValueError("LLM_MODEL must not be blank")

    def number(name: str, default: str, maximum: float) -> float:
        try:
            value = float(os.getenv(name, default))
        except ValueError:
            raise ValueError(f"{name} must be a number") from None
        if not math.isfinite(value) or not 0 < value <= maximum:
            raise ValueError(f"{name} must be positive and at most {maximum}")
        return value

    llm_timeout = number("LLM_TIMEOUT", "35", 40)
    request_timeout = number("REQUEST_TIMEOUT", "45", 55)
    if llm_timeout >= request_timeout:
        raise ValueError("LLM_TIMEOUT must be less than REQUEST_TIMEOUT")
    try:
        temperature = float(os.getenv("LLM_TEMPERATURE", "0"))
    except ValueError:
        raise ValueError("LLM_TEMPERATURE must be a number") from None
    if not math.isfinite(temperature) or not 0 <= temperature <= 2:
        raise ValueError("LLM_TEMPERATURE must be between 0 and 2")
    return Settings(
        host=host, port=port, policy_dir=policy_dir,
        embedding_model=embedding_model, embedding_threads=threads,
        embedding_revision=revision,
        top_k=top_k,
        llm_model=llm_model, llm_temperature=temperature,
        llm_timeout=llm_timeout, request_timeout=request_timeout,
    )


def get_gemini_api_key() -> str:
    """Keep credentials out of the printable Settings dataclass."""
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise ValueError("GEMINI_API_KEY is not configured")
    return key
