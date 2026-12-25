"""Deterministic character identity prompt builder for cross-scene consistency."""
from __future__ import annotations

from typing import Any


def build_consistency_prompt(character: dict[str, Any]) -> str:
    """Create a stable visual identity block injected into every scene prompt."""
    parts = [
        f"Character '{character.get('name', 'Unnamed')}'",
        character.get("species_type") or "original cartoon character",
    ]
    if character.get("body_proportions"):
        parts.append(f"proportions: {character['body_proportions']}")
    if character.get("facial_features"):
        parts.append(f"face: {character['facial_features']}")
    if character.get("hairstyle"):
        parts.append(f"hair: {character['hairstyle']}")
    if character.get("clothing"):
        parts.append(f"wearing {character['clothing']}")
    if character.get("color_palette"):
        parts.append(f"signature colors: {character['color_palette']}")
    if character.get("default_expression"):
        parts.append(f"expression: {character['default_expression']}")
    seed = character.get("seed", 42)
    parts.append(f"consistent identity ref-seed:{seed}")
    return ", ".join(p.strip() for p in parts if p and p.strip())


def compose_scene_prompt(
    visual_description: str,
    background: str,
    style_suffix: str,
    custom_style_prompt: str,
    characters: list[dict[str, Any]],
) -> str:
    """Merge scene action, locked character identities, background, and style."""
    blocks: list[str] = []
    if style_suffix:
        blocks.append(style_suffix.strip())
    if custom_style_prompt:
        blocks.append(custom_style_prompt.strip())
    if characters:
        char_block = " | ".join(
            c.get("consistency_prompt") or build_consistency_prompt(c)
            for c in characters
        )
        blocks.append(f"Consistent characters: {char_block}")
    if visual_description:
        blocks.append(f"Scene action: {visual_description.strip()}")
    if background:
        blocks.append(f"Background: {background.strip()}")
    blocks.append("no watermark, no text, original non-copyrighted character design")
    return ". ".join(blocks)
