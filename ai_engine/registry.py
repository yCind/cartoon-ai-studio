"""Honest registry of free-first AI providers and local Termux engines."""
from __future__ import annotations

import shutil
from ai_engine.base import ProviderInfo
from backend.config import get_provider_env


def list_providers() -> list[dict]:
    """Return every supported adapter with real configuration status."""
    env = get_provider_env()
    ffmpeg_ok = shutil.which("ffmpeg") is not None
    edge_tts_ok = _module_available("edge_tts")
    piper_ok = shutil.which(env["PIPER_BIN_PATH"]) is not None and bool(env["PIPER_MODEL_PATH"])

    providers = [
        # --- Story / Script ---
        ProviderInfo(
            id="local_planner",
            name="Local Storyboard Planner (Offline)",
            capability="story",
            run_location="android_local",
            configured=True,
            free_tier_summary="100% free & offline on Android/Termux.",
            limitations="Creates structured beat-by-beat outlines and exact duration splits; not an LLM.",
            setup_hint="Built in. No key required.",
        ),
        ProviderInfo(
            id="groq",
            name="Groq Free Tier LLM",
            capability="story",
            run_location="free_api",
            configured=bool(env["GROQ_API_KEY"]),
            free_tier_summary="No credit card. 10 RPM / 100 RPD per model (Dec 2026).",
            limitations="Rate-limited daily quota; Llama moved to enterprise tier.",
            setup_hint="Add GROQ_API_KEY to .env from console.groq.com/keys.",
            env_keys=["GROQ_API_KEY"],
        ),
        ProviderInfo(
            id="openrouter",
            name="OpenRouter (:free models)",
            capability="story",
            run_location="free_api",
            configured=bool(env["OPENROUTER_API_KEY"]),
            free_tier_summary="~50 free requests/day without payment.",
            limitations="Only :free models are $0; queue speeds vary.",
            setup_hint="Add OPENROUTER_API_KEY to .env from openrouter.ai/keys.",
            env_keys=["OPENROUTER_API_KEY"],
        ),
        ProviderInfo(
            id="gemini",
            name="Google Gemini API (AI Studio)",
            capability="story",
            run_location="free_api",
            configured=bool(env["GEMINI_API_KEY"]),
            free_tier_summary="$0 rate-limited prototyping tier.",
            limitations="Usage caps apply; check Google AI Studio quota page.",
            setup_hint="Add GEMINI_API_KEY to .env from aistudio.google.com.",
            env_keys=["GEMINI_API_KEY"],
        ),
        ProviderInfo(
            id="ollama",
            name="Ollama (Self-Hosted PC/Server)",
            capability="story",
            run_location="external_gpu",
            configured=bool(env["OLLAMA_SERVER_URL"]),
            free_tier_summary="Free & open source if hosted on your PC/server.",
            limitations="Too heavy for most Android phones.",
            setup_hint="Set OLLAMA_SERVER_URL=http://<pc-ip>:11434 in .env.",
            env_keys=["OLLAMA_SERVER_URL"],
        ),
        # --- Image Generation ---
        ProviderInfo(
            id="cloudflare_flux",
            name="Cloudflare Workers AI (FLUX.1 schnell)",
            capability="image",
            run_location="free_api",
            configured=bool(env["CLOUDFLARE_ACCOUNT_ID"] and env["CLOUDFLARE_API_TOKEN"]),
            free_tier_summary="10,000 free Neurons/day (~100–170 images/day), resets daily.",
            limitations="No credit card needed; hard-stops when daily neurons hit 0.",
            setup_hint="Set CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN in .env.",
            env_keys=["CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN"],
        ),
        ProviderInfo(
            id="ai_horde",
            name="AI Horde (Volunteer GPUs)",
            capability="image",
            run_location="volunteer_gpu",
            configured=bool(env["AI_HORDE_API_KEY"]),
            free_tier_summary="Free community GPU network; anonymous key 0000000000 works.",
            limitations="Slow queue (~45–90s per 512×512 image) without earned kudos.",
            setup_hint="Defaults to 0000000000. Optional free account key improves priority.",
            env_keys=["AI_HORDE_API_KEY"],
        ),
        ProviderInfo(
            id="pollinations",
            name="Pollinations AI",
            capability="image",
            run_location="free_api",
            configured=bool(env["POLLINATIONS_API_KEY"]),
            free_tier_summary="API key required at enter.pollinations.ai (limited free tier).",
            limitations="Old no-key URL is heavily limited/watermarked as of late 2026.",
            setup_hint="Add POLLINATIONS_API_KEY to .env.",
            env_keys=["POLLINATIONS_API_KEY"],
        ),
        ProviderInfo(
            id="comfyui_image",
            name="ComfyUI (SD / FLUX / IP-Adapter)",
            capability="image",
            run_location="external_gpu",
            configured=bool(env["COMFYUI_SERVER_URL"]),
            free_tier_summary="Free open-source software; best character consistency.",
            limitations="Requires external GPU (PC, Google Colab, Kaggle, or cloud GPU).",
            setup_hint="Set COMFYUI_SERVER_URL in .env.",
            env_keys=["COMFYUI_SERVER_URL"],
        ),
        # --- Voice / TTS ---
        ProviderInfo(
            id="edge_tts",
            name="Edge Neural TTS (EN / AR / FR)",
            capability="audio",
            run_location="free_api",
            configured=edge_tts_ok,
            free_tier_summary="Free, no API key, supports Arabic/English/French + SRT.",
            limitations="Requires internet connection; unofficial Edge endpoint.",
            setup_hint="Install in Phase 2 with: pip install edge-tts",
        ),
        ProviderInfo(
            id="piper_local",
            name="Piper TTS (Offline Termux)",
            capability="audio",
            run_location="android_local",
            configured=piper_ok,
            free_tier_summary="100% free & offline local neural voices.",
            limitations="Requires downloading binary (piper-tts-for-termux) & voice model.",
            setup_hint="Set PIPER_BIN_PATH and PIPER_MODEL_PATH in .env.",
            env_keys=["PIPER_BIN_PATH", "PIPER_MODEL_PATH"],
        ),
        # --- Video Assembly & AI Video ---
        ProviderInfo(
            id="ffmpeg_motion",
            name="FFmpeg Motion Animator (Local)",
            capability="video",
            run_location="android_local",
            configured=ffmpeg_ok,
            free_tier_summary="100% free & runs on Android Termux CPU.",
            limitations="Animates keyframes via pan/zoom/transitions/audio/subtitles (no diffusion video).",
            setup_hint="Install in Termux with: pkg install ffmpeg",
            max_clip_sec=None,
        ),
        ProviderInfo(
            id="comfyui_video",
            name="ComfyUI Video (Wan 2.2 / AnimateDiff / LTX-2.5)",
            capability="video",
            run_location="external_gpu",
            configured=bool(env["COMFYUI_SERVER_URL"]),
            free_tier_summary="Open-weight video models, no per-clip API fee.",
            limitations="Requires 12–40+ GB VRAM GPU server. Auto-chunks scenes > 5s.",
            setup_hint="Set COMFYUI_SERVER_URL pointing to your Colab/PC/Kaggle server.",
            env_keys=["COMFYUI_SERVER_URL"],
            max_clip_sec=5,
        ),
    ]
    return [p.to_dict() for p in providers]


def get_provider(provider_id: str) -> dict | None:
    for item in list_providers():
        if item["id"] == provider_id:
            return item
    return None


def _module_available(module_name: str) -> bool:
    try:
        __import__(module_name)
        return True
    except ImportError:
        return False
