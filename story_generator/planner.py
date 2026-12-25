"""Exact-duration scene calculator and structured storyboard generator.

Guarantees that sum(scene.duration_sec) == target_duration_sec so videos are
never silently shortened.
"""
from __future__ import annotations

import math
from typing import Any

from character_studio.consistency import compose_scene_prompt

CAMERA_CYCLE = [
    "wide establishing pan",
    "slow zoom in",
    "medium tracking shot",
    "close-up expressive focus",
    "gentle tilt up",
    "over-the-shoulder reveal",
    "slow pull back",
]

TRANSITION_CYCLE = ["crossfade", "cut", "fade_smooth", "wipe_soft"]

STORY_BEATS = [
    ("Opening World", "Introduce the setting and main character's everyday world."),
    ("Inciting Discovery", "Something unusual sparkles or calls the hero to explore."),
    ("First Challenge", "A playful obstacle tests curiosity and courage."),
    ("Unexpected Encounter", "A new friend or magical surprise appears."),
    ("Rising Adventure", "The characters team up to cross a memorable landmark."),
    ("Heartwarming Moment", "They share a laugh, clue, or encouraging dialogue."),
    ("Climax Turn", "They solve the central puzzle using kindness and teamwork."),
    ("Joyful Resolution", "The forest/world celebrates their success as the sky glows."),
]


def calculate_duration_plan(
    target_seconds: int,
    preferred_clip_seconds: float = 5.0,
) -> dict[str, Any]:
    """Split target_seconds into scenes whose sum EXACTLY equals target_seconds."""
    target_seconds = max(5, int(target_seconds))
    preferred = max(2.0, min(float(preferred_clip_seconds), 15.0))

    scene_count = max(1, math.ceil(target_seconds / preferred))
    # Distribute integer seconds evenly, assigning remainder +1s to earliest scenes
    base_sec = target_seconds // scene_count
    remainder = target_seconds % scene_count

    durations: list[int] = [
        base_sec + (1 if idx < remainder else 0) for idx in range(scene_count)
    ]

    # Verify invariant strictly
    assert sum(durations) == target_seconds, "Duration plan must match target exactly."

    return {
        "target_duration_sec": target_seconds,
        "preferred_clip_sec": preferred,
        "scene_count": scene_count,
        "scene_durations": durations,
        "total_planned_sec": sum(durations),
        "exact_match": True,
        "ffmpeg_chunk_note": (
            "If an external AI video provider caps clips at 5s, longer scenes are "
            "automatically subdivided before FFmpeg concatenation."
        ),
    }


def generate_local_storyboard(
    title: str,
    idea: str,
    target_duration_sec: int,
    language: str,
    style_preset: dict[str, Any],
    custom_style_prompt: str,
    characters: list[dict[str, Any]],
    preferred_clip_sec: float = 5.0,
) -> dict[str, Any]:
    """Generate a structured, editable storyboard without calling any paid API.

    Note: This is a deterministic structural planner (MVP offline mode).
    In Phase 2, users can optionally enable Groq, OpenRouter, or Gemini free tiers
    to enrich script dialogue and plot twists.
    """
    plan = calculate_duration_plan(target_duration_sec, preferred_clip_sec)
    durations = plan["scene_durations"]
    count = plan["scene_count"]
    idea_clean = (idea or title).strip()
    char_names = [c["name"] for c in characters] if characters else ["the hero"]
    hero_label = char_names[0]
    style_suffix = style_preset.get("prompt_suffix", "")

    scenes: list[dict[str, Any]] = []
    for idx, dur in enumerate(durations):
        ratio = idx / max(1, count - 1) if count > 1 else 0.0
        beat_idx = min(len(STORY_BEATS) - 1, int(ratio * len(STORY_BEATS)))
        beat_title, beat_goal = STORY_BEATS[beat_idx]
        camera = CAMERA_CYCLE[idx % len(CAMERA_CYCLE)]
        transition = TRANSITION_CYCLE[idx % len(TRANSITION_CYCLE)]

        if language == "ar":
            scene_title = f"المشهد {idx + 1}: {beat_title}"
            narration = (
                f"في المشهد {idx + 1} من قصة «{title}»، {hero_label} يواصل المغامرة. "
                f"الفكرة: {idea_clean[:120]}"
            )
            dialogue = f"{hero_label}: «هيا نكتشف ما ينتظرنا هنا!»" if idx % 2 == 1 else ""
        elif language == "fr":
            scene_title = f"Scène {idx + 1}: {beat_title}"
            narration = (
                f"Dans la scène {idx + 1} de « {title} », {hero_label} poursuit l'aventure. "
                f"Idée : {idea_clean[:120]}"
            )
            dialogue = f"{hero_label} : « Allons voir ce qui se passe ! »" if idx % 2 == 1 else ""
        else:
            scene_title = f"Scene {idx + 1}: {beat_title}"
            narration = (
                f"In scene {idx + 1} of '{title}', {hero_label} continues the journey. "
                f"Beat: {beat_goal}"
            )
            dialogue = (
                f"{hero_label}: 'Whoa, look at what we just found!'"
                if idx % 2 == 1
                else ""
            )

        visual_desc = (
            f"{beat_goal} Story focus: {idea_clean}. "
            f"Featuring {', '.join(char_names)}. Shot {idx + 1} of {count}."
        )
        background = (
            f"Luminous animated environment matching '{idea_clean[:70]}', "
            f"layered depth for smooth parallax camera motion."
        )
        animation_instr = (
            f"Smooth {camera}, lively character blinking and breathing, "
            f"gentle background foliage/light motion for {dur}s."
        )
        sfx = "gentle chime, soft footsteps, ambient breeze" if idx == 0 else (
            "sparkle transition, warm musical swell" if idx == count - 1 else "ambient world foley"
        )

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
                "title": scene_title,
                "duration_sec": float(dur),
                "visual_description": visual_desc,
                "background": background,
                "camera_movement": camera,
                "animation_instructions": animation_instr,
                "dialogue": dialogue,
                "narration": narration,
                "sound_effects": sfx,
                "character_ids": [c["id"] for c in characters],
                "composed_prompt": composed,
                "transition": transition,
            }
        )

    summary = (
        f"Offline storyboard draft for '{title}' — {count} scenes totaling "
        f"exactly {target_duration_sec}s. Connect a free LLM key (Groq, OpenRouter, "
        f"or Gemini) in Phase 2 to expand richer dialogue."
    )
    ending = (
        f"{hero_label} celebrates with new friends as the world glows peacefully "
        f"— closing scene hits {target_duration_sec}s exactly."
    )

    return {
        "story_summary": summary,
        "story_ending": ending,
        "plan": plan,
        "scenes": scenes,
        "generation_mode": "local_planner",
    }
