"""Runtime configuration loaded from environment variables (.env)."""
from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))

STORAGE_DIR = (BASE_DIR / os.getenv("STORAGE_DIR", "./storage")).resolve()
DATABASE_PATH = (BASE_DIR / os.getenv("DATABASE_PATH", "./storage/cartoon_studio.db")).resolve()
ASSETS_DIR = BASE_DIR / "assets"
STYLES_FILE = ASSETS_DIR / "styles" / "presets.json"
FRONTEND_DIR = BASE_DIR / "frontend"

# Ensure local runtime directories exist
for subdir in ("projects", "characters", "exports", "audio"):
    (STORAGE_DIR / subdir).mkdir(parents=True, exist_ok=True)
DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_provider_env() -> dict[str, str]:
    """Return non-secret boolean/status info and server URLs for provider checks."""
    return {
        "GROQ_API_KEY": os.getenv("GROQ_API_KEY", "").strip(),
        "GROQ_MODEL": os.getenv("GROQ_MODEL", "qwen/qwen3-32b").strip(),
        "OPENROUTER_API_KEY": os.getenv("OPENROUTER_API_KEY", "").strip(),
        "OPENROUTER_MODEL": os.getenv("OPENROUTER_MODEL", "openrouter/auto").strip(),
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", "").strip(),
        "GEMINI_MODEL": os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip(),
        "CLOUDFLARE_ACCOUNT_ID": os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip(),
        "CLOUDFLARE_API_TOKEN": os.getenv("CLOUDFLARE_API_TOKEN", "").strip(),
        "CLOUDFLARE_IMAGE_MODEL": os.getenv(
            "CLOUDFLARE_IMAGE_MODEL", "@cf/black-forest-labs/flux-1-schnell"
        ).strip(),
        "AI_HORDE_API_KEY": os.getenv("AI_HORDE_API_KEY", "0000000000").strip(),
        "POLLINATIONS_API_KEY": os.getenv("POLLINATIONS_API_KEY", "").strip(),
        "COMFYUI_SERVER_URL": os.getenv("COMFYUI_SERVER_URL", "").strip(),
        "OLLAMA_SERVER_URL": os.getenv("OLLAMA_SERVER_URL", "").strip(),
        "OLLAMA_MODEL": os.getenv("OLLAMA_MODEL", "llama3.2").strip(),
        "DEFAULT_TTS_PROVIDER": os.getenv("DEFAULT_TTS_PROVIDER", "edge_tts").strip(),
        "PIPER_BIN_PATH": os.getenv("PIPER_BIN_PATH", "piper").strip(),
        "PIPER_MODEL_PATH": os.getenv("PIPER_MODEL_PATH", "").strip(),
    }
