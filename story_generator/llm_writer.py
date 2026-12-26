"""Modular AI Story Writer supporting free-tier LLMs with honest fallback.

Supported providers (Bring Your Own Key via .env):
- groq:        GroqCloud OpenAI-compatible endpoint (free tier, 10 RPM / 100 RPD Dec 2026)
- openrouter:  OpenRouter :free models (~50 req/day)
- gemini:      Google Gemini API (AI Studio free prototyping tier)
- ollama:      Self-hosted Ollama server on PC/LAN

Always enforces exact duration: sum(scene.duration_sec) == target_duration_sec.
Never pretends an LLM ran if it fell back to the local offline planner.
"""
from __future__ import annotations

import json
import re
from typing import Any

import httpx

from backend.config import get_provider_env
from character_studio.consistency import compose_scene_prompt
from story_generator.planner import calculate_duration_plan, generate_local_storyboard


def _extract_json(text: str) -> dict[str, Any]:
    """Extract a JSON object from an LLM response (handles markdown code fences)."""
    cleaned = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence:
        cleaned = fence.group(1).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("LLM response did not contain valid JSON.")
    return json.loads(cleaned[start : end + 1])


def _build_system_prompt(
    title: str,
    idea: str,
    language: str,
    durations: list[int],
    characters: list[dict[str, Any]],
) -> str:
    lang_name = {"ar": "Arabic", "fr": "French", "en": "English"}.get(language, "English")
    chars_desc = (
        "\n".join(f"- {c['name']}: {c.get('species_type', '')}, {c.get('clothing', '')}" for c in characters)
        if characters
        else "- Invent original, friendly cartoon characters (no copyrighted characters)."
    )
    return (
        f"You are an animation director writing an original cartoon storyboard.\n"
        f"Title: {title}\n"
        f"Idea: {idea}\n"
        f"Language for narration/dialogue/titles: {lang_name}.\n"
        f"Language for visual_description/background/camera_movement/animation_instructions: English (for image models).\n"
        f"Characters:\n{chars_desc}\n\n"
        f"You MUST output EXACTLY {len(durations)} scenes matching these durations in seconds: {durations}.\n"
        f"Return STRICT JSON ONLY (no extra text) using this schema:\n"
        f'{{\n'
        f'  "story_summary": "short summary",\n'
        f'  "story_ending": "heartwarming ending",\n'
        f'  "scenes": [\n'
        f'    {{\n'
        f'      "title": "short scene title in {lang_name}",\n'
        f'      "visual_description": "vivid visual shot description in English",\n'
        f'      "background": "setting description in English",\n'
        f'      "camera_movement": "e.g. wide pan / slow zoom in / tracking shot",\n'
        f'      "animation_instructions": "character motion and timing in English",\n'
        f'      "narration": "spoken narrator line in {lang_name}",\n'
        f'      "dialogue": "optional short character line in {lang_name} or empty string",\n'
        f'      "sound_effects": "comma-separated foley/SFX",\n'
        f'      "transition": "crossfade | cut | fade_smooth | wipe_soft"\n'
        f'    }}\n'
        f'  ]\n'
        f'}}'
    )


def _call_openai_compat(url: str, api_key: str, model: str, prompt: str, extra_headers: dict[str, str] | None = None) -> str:
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    if extra_headers:
        headers.update(extra_headers)
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "Respond with valid JSON only."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
    }
    with httpx.Client(timeout=45.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return data["choices"][0]["message"]["content"]


def _call_gemini(api_key: str, model: str, prompt: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"},
    }
    with httpx.Client(timeout=45.0) as client:
        resp = client.post(url, params={"key": api_key}, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


def _call_ollama(base_url: str, model: str, prompt: str) -> str:
    url = f"{base_url.rstrip('/')}/api/generate"
    payload = {"model": model, "prompt": prompt, "stream": False, "format": "json"}
    with httpx.Client(timeout=90.0) as client:
        resp = client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return data["response"]


def _pick_auto_provider(env: dict[str, str]) -> str:
    if env["GROQ_API_KEY"]:
        return "groq"
    if env["GEMINI_API_KEY"]:
        return "gemini"
    if env["OPENROUTER_API_KEY"]:
        return "openrouter"
    if env["OLLAMA_SERVER_URL"]:
        return "ollama"
    return "local_planner"


def generate_storyboard_with_provider(
    title: str,
    idea: str,
    target_duration_sec: int,
    language: str,
    style_preset: dict[str, Any],
    custom_style_prompt: str,
    characters: list[dict[str, Any]],
    preferred_clip_sec: float = 5.0,
    story_provider: str = "auto",
) -> dict[str, Any]:
    """Generate a storyboard using the requested LLM or honest fallback to local_planner."""
    env = get_provider_env()
    chosen = _pick_auto_provider(env) if story_provider == "auto" else story_provider

    if chosen == "local_planner":
        result = generate_local_storyboard(
            title=title,
            idea=idea,
            target_duration_sec=target_duration_sec,
            language=language,
            style_preset=style_preset,
            custom_style_prompt=custom_style_prompt,
            characters=characters,
            preferred_clip_sec=preferred_clip_sec,
        )
        result["provider_used"] = "local_planner"
        result["fallback_reason"] = (
            "No free LLM API key configured in .env. Used offline storyboard planner."
            if story_provider == "auto"
            else ""
        )
        return result

    plan = calculate_duration_plan(target_duration_sec, preferred_clip_sec)
    durations = plan["scene_durations"]
    prompt = _build_system_prompt(title, idea or title, language, durations, characters)

    try:
        if chosen == "groq":
            if not env["GROQ_API_KEY"]:
                raise RuntimeError("GROQ_API_KEY is missing in .env.")
            raw = _call_openai_compat(
                "https://api.groq.com/openai/v1/chat/completions",
                env["GROQ_API_KEY"],
                env["GROQ_MODEL"],
                prompt,
            )
        elif chosen == "openrouter":
            if not env["OPENROUTER_API_KEY"]:
                raise RuntimeError("OPENROUTER_API_KEY is missing in .env.")
            raw = _call_openai_compat(
                "https://openrouter.ai/api/v1/chat/completions",
                env["OPENROUTER_API_KEY"],
                env["OPENROUTER_MODEL"],
                prompt,
                extra_headers={"HTTP-Referer": "https://github.com/yCind/cartoon-ai-studio", "X-Title": "Cartoon AI Studio"},
            )
        elif chosen == "gemini":
            if not env["GEMINI_API_KEY"]:
                raise RuntimeError("GEMINI_API_KEY is missing in .env.")
            raw = _call_gemini(env["GEMINI_API_KEY"], env["GEMINI_MODEL"], prompt)
        elif chosen == "ollama":
            if not env["OLLAMA_SERVER_URL"]:
                raise RuntimeError("OLLAMA_SERVER_URL is missing in .env.")
            raw = _call_ollama(env["OLLAMA_SERVER_URL"], env["OLLAMA_MODEL"], prompt)
        else:
            raise RuntimeError(f"Unsupported story provider: {chosen}")

        parsed = _extract_json(raw)
        llm_scenes = parsed.get("scenes") or []
        if not isinstance(llm_scenes, list) or not llm_scenes:
            raise ValueError("LLM returned no scenes.")

        style_suffix = style_preset.get("prompt_suffix", "")
        scenes: list[dict[str, Any]] = []
        # Strictly map onto our exact duration plan so length is NEVER shortened
        for idx, dur in enumerate(durations):
            src = llm_scenes[idx] if idx < len(llm_scenes) else llm_scenes[-1]
            visual_desc = str(src.get("visual_description") or f"Scene {idx + 1} of {title}").strip()
            background = str(src.get("background") or "colorful animated environment").strip()
            composed = compose_scene_prompt(
                visual_description=visual_desc,
                background=background,
                style_suffix=style_suffix,
                custom_style_prompt=custom_style_prompt,
                characters=characters,
            )
            scenes.append(
                {
                    "scene_order": idx,
                    "title": str(src.get("title") or f"Scene {idx + 1}").strip()[:140],
                    "duration_sec": float(dur),
                    "visual_description": visual_desc,
                    "background": background,
                    "camera_movement": str(src.get("camera_movement") or "slow zoom in").strip()[:120],
                    "animation_instructions": str(src.get("animation_instructions") or "").strip()[:600],
                    "dialogue": str(src.get("dialogue") or "").strip()[:1000],
                    "narration": str(src.get("narration") or "").strip()[:1000],
                    "sound_effects": str(src.get("sound_effects") or "").strip()[:300],
                    "character_ids": [c["id"] for c in characters],
                    "composed_prompt": composed,
                    "transition": str(src.get("transition") or "crossfade").strip()[:60],
                }
            )

        return {
            "story_summary": str(parsed.get("story_summary") or f"AI storyboard generated via {chosen}.").strip(),
            "story_ending": str(parsed.get("story_ending") or "").strip(),
            "plan": plan,
            "scenes": scenes,
            "generation_mode": f"llm:{chosen}",
            "provider_used": chosen,
            "fallback_reason": "",
        }
    except Exception as exc:
        # Honest fallback — never silently pretend the LLM succeeded
        fallback = generate_local_storyboard(
            title=title,
            idea=idea,
            target_duration_sec=target_duration_sec,
            language=language,
            style_preset=style_preset,
            custom_style_prompt=custom_style_prompt,
            characters=characters,
            preferred_clip_sec=preferred_clip_sec,
        )
        fallback["provider_used"] = "local_planner"
        fallback["fallback_reason"] = f"'{chosen}' unavailable ({exc}). Fell back honestly to local offline planner."
        return fallback
