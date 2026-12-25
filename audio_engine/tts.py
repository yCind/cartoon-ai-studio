"""Voice profiles & TTS catalog for English, Arabic, and French."""
from __future__ import annotations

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
    "playful_sidekick": {
        "label_en": "Playful Companion",
        "label_ar": "صديق مرح",
        "edge_en": "en-GB-MaisieNeural",
        "edge_ar": "ar-DZ-AminaNeural",
        "edge_fr": "fr-FR-HenriNeural",
    },
}


def resolve_voice(profile_id: str, language: str = "en") -> str:
    """Map a character voice profile to a free edge-tts neural voice name."""
    preset = VOICE_PRESETS.get(profile_id) or VOICE_PRESETS["child_neutral"]
    key = f"edge_{language}" if f"edge_{language}" in preset else "edge_en"
    return preset[key]
