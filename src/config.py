"""
Module: config
Loads and validates environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Find the root .env file regardless of where the script was launched
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

# Load variables from .env with utf-8-sig to automatically strip Windows PowerShell BOM
load_dotenv(dotenv_path=ENV_PATH, override=True, encoding="utf-8-sig")
load_dotenv(dotenv_path=Path.cwd() / ".env", override=True, encoding="utf-8-sig")

def _read_env_manually() -> dict:
    """Fallback manual parser that strips BOM and whitespace cleanly."""
    env_vars = {}
    for p in [ENV_PATH, Path.cwd() / ".env"]:
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8-sig") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            k, v = line.split("=", 1)
                            env_vars[k.strip()] = v.strip().strip('"').strip("'")
            except Exception:
                pass
    return env_vars

_MANUAL_ENV = _read_env_manually()

def get_openai_api_key() -> str:
    """Gets the current OpenAI API key from environment or manual parse."""
    val = os.getenv("OPENAI_API_KEY") or _MANUAL_ENV.get("OPENAI_API_KEY", "")
    return val.strip()

def get_openai_model() -> str:
    """Gets the current OpenAI model from environment or manual parse."""
    val = os.getenv("OPENAI_MODEL") or _MANUAL_ENV.get("OPENAI_MODEL", "gpt-4o-mini")
    return val.strip()

def get_use_mock_llm() -> bool:
    """Checks if mock LLM mode is enabled."""
    val = os.getenv("USE_MOCK_LLM") or _MANUAL_ENV.get("USE_MOCK_LLM", "false")
    return val.strip().lower() in ("true", "1", "yes")

OPENAI_API_KEY = get_openai_api_key()
OPENAI_MODEL = get_openai_model()
USE_MOCK_LLM = get_use_mock_llm()
FAQ_DATA_PATH = BASE_DIR / "data" / "faq.json"


def validate_config() -> None:
    """
    Validates that essential configuration variables are present.
    If USE_MOCK_LLM is True, API key validation is skipped.
    """
    if get_use_mock_llm():
        return  # Mock mode does not require an active API key

    key = get_openai_api_key()
    if not key or key == "your_openai_api_key_here":
        raise ValueError(
            "\n[CONFIG ERROR] OPENAI_API_KEY is not set!\n"
            "Please open the .env file and paste your valid OpenAI API key:\n"
            "OPENAI_API_KEY=sk-proj-...\n"
            "Or set USE_MOCK_LLM=true in .env to use the free local mock mode.\n"
        )


if __name__ == "__main__":
    try:
        validate_config()
        if get_use_mock_llm():
            print("Config valid! [Running in FREE MOCK LLM MODE]")
        else:
            print(f"Config valid! Using OpenAI live model: {get_openai_model()}")
    except ValueError as e:
        print(e)
