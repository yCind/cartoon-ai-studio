"""Voice profiles & real free TTS generation (edge-tts + SRT subtitles)."""
from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

VOICE_PRESETS: dict[str, dict[str, str]] = {
    "child_neutral": {
        "label_en": "Child / Friendly Hero",
        "label_ar": "صوت طفل / بطل ودود",
        "edge_en": "en-US-AnaNeural",
        "edge_ar": "ar-EG-SalmaNeural",
        "edge_fr": "fr-FR-EloiseNeural",
    },
    "narrator_warm_male": {
        "label_en": "Narrator (Male, Warm)",
        "label_ar": "راوي (رجل، دافئ)",
        "edge_en": "en-US-GuyNeural",
        "edge_ar": "ar-SA-HamedNeural",
        "edge_fr": "fr-FR-HenriNeural",
    },
    "narrator_warm_female": {
        "label_en": "Narrator (Female, Warm)",
        "label_ar": "راوية (امرأة، دافئة)",
        "edge_en": "en-US-AriaNeural",
        "edge_ar": "ar-SA-ZariyahNeural",
        "edge_fr": "fr-FR-DeniseNeural",
    },
    "algerian_friendly": {
        "label_en": "Arabic (Algeria) / Playful Sidekick",
        "label_ar": "صديق مرح (عربية - الجزائر)",
        "edge_en": "en-GB-MaisieNeural",
        "edge_ar": "ar-DZ-AminaNeural",
        "edge_fr": "fr-FR-HenriNeural",
    },
    "algerian_male": {
        "label_en": "Arabic (Algeria, Male)",
        "label_ar": "راوي / شخصية (عربية - الجزائر، رجل)",
        "edge_en": "en-US-AndrewNeural",
        "edge_ar": "ar-DZ-IsmaelNeural",
        "edge_fr": "fr-FR-HenriNeural",
    },
}


def resolve_voice(profile_id: str, language: str = "en") -> str:
    """Map a character voice profile to a free edge-tts neural voice name."""
    preset = VOICE_PRESETS.get(profile_id) or VOICE_PRESETS["child_neutral"]
    key = f"edge_{language}" if f"edge_{language}" in preset else "edge_en"
    return preset[key]


def _format_rate(rate_percent: int) -> str:
    clamped = max(-50, min(50, int(rate_percent)))
    return f"+{clamped}%" if clamped >= 0 else f"{clamped}%"


def _format_pitch(pitch_hz: int) -> str:
    clamped = max(-50, min(50, int(pitch_hz)))
    return f"+{clamped}Hz" if clamped >= 0 else f"{clamped}Hz"


def is_edge_tts_available() -> bool:
    try:
        import edge_tts  # noqa: F401
        return True
    except ImportError:
        return False


async def _synthesize_edge_async(
    text: str,
    voice: str,
    output_mp3: Path,
    output_srt: Path,
    rate: str,
    pitch: str,
) -> dict[str, Any]:
    import edge_tts

    output_mp3.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    submaker = edge_tts.SubMaker()

    with output_mp3.open("wb") as audio_file:
        async for chunk in communicate.stream():
            ctype = chunk.get("type")
            if ctype == "audio":
                audio_file.write(chunk["data"])
            elif ctype in ("WordBoundary", "SentenceBoundary"):
                try:
                    submaker.feed(chunk)
                except Exception:
                    # Keep audio generation reliable even if subtitle timing format varies
                    pass

    srt_text = ""
    try:
        srt_text = submaker.get_srt()
    except Exception:
        srt_text = ""
    if not srt_text.strip():
        # Minimal fallback SRT covering the spoken line
        srt_text = f"1\n00:00:00,000 --> 00:00:05,000\n{text.strip()}\n"
    output_srt.write_text(srt_text, encoding="utf-8")

    return {
        "audio_bytes": output_mp3.stat().st_size,
        "srt_generated": bool(srt_text.strip()),
    }


def synthesize_scene_audio(
    text: str,
    voice_profile: str,
    language: str,
    output_mp3: Path,
    output_srt: Path,
    rate_percent: int = 0,
    pitch_hz: int = 0,
    custom_voice: str = "",
) -> dict[str, Any]:
    """Generate real MP3 narration/dialogue + SRT subtitle file using edge-tts."""
    cleaned_text = (text or "").strip()
    if not cleaned_text:
        raise ValueError("Scene has no narration or dialogue text to speak.")
    if not is_edge_tts_available():
        raise RuntimeError(
            "edge-tts is not installed yet. Run: pip install edge-tts"
        )

    voice = (custom_voice or "").strip() or resolve_voice(voice_profile, language)
    rate = _format_rate(rate_percent)
    pitch = _format_pitch(pitch_hz)

    meta = asyncio.run(
        _synthesize_edge_async(
            text=cleaned_text,
            voice=voice,
            output_mp3=output_mp3,
            output_srt=output_srt,
            rate=rate,
            pitch=pitch,
        )
    )
    return {
        "provider": "edge_tts",
        "voice": voice,
        "language": language,
        "rate": rate,
        "pitch": pitch,
        "mp3_path": str(output_mp3),
        "srt_path": str(output_srt),
        **meta,
    }
