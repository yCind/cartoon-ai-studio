"""Pydantic request/response schemas for Cartoon AI Studio."""
from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


AspectRatio = Literal["16:9", "9:16", "1:1", "4:3", "custom"]
Resolution = Literal["720p", "1080p"]
Language = Literal["en", "ar", "fr"]


class ProjectCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=140)
    idea: str = Field(default="", max_length=3000)
    style_id: str = Field(default="2d_cartoon")
    custom_style_prompt: str = Field(default="", max_length=600)
    target_duration_sec: int = Field(default=60, ge=5, le=7200)
    aspect_ratio: AspectRatio = "16:9"
    resolution: Resolution = "720p"
    language: Language = "en"
    animation_speed: float = Field(default=1.0, ge=0.25, le=3.0)
    music_mood: str = Field(default="playful", max_length=80)


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=140)
    idea: str | None = Field(default=None, max_length=3000)
    style_id: str | None = None
    custom_style_prompt: str | None = Field(default=None, max_length=600)
    target_duration_sec: int | None = Field(default=None, ge=5, le=7200)
    aspect_ratio: AspectRatio | None = None
    resolution: Resolution | None = None
    language: Language | None = None
    animation_speed: float | None = Field(default=None, ge=0.25, le=3.0)
    music_mood: str | None = Field(default=None, max_length=80)
    status: str | None = None


class CharacterCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    role: str = Field(default="main", max_length=40)
    species_type: str = Field(default="original cartoon character", max_length=100)
    body_proportions: str = Field(default="stylized medium", max_length=100)
    facial_features: str = Field(default="", max_length=400)
    hairstyle: str = Field(default="", max_length=200)
    clothing: str = Field(default="", max_length=300)
    color_palette: str = Field(default="", max_length=200)
    default_expression: str = Field(default="cheerful", max_length=80)
    voice_profile: str = Field(default="child_neutral", max_length=80)
    seed: int = Field(default=1042, ge=1, le=2147483647)
    notes: str = Field(default="", max_length=500)


class CharacterUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    role: str | None = Field(default=None, max_length=40)
    species_type: str | None = Field(default=None, max_length=100)
    body_proportions: str | None = Field(default=None, max_length=100)
    facial_features: str | None = Field(default=None, max_length=400)
    hairstyle: str | None = Field(default=None, max_length=200)
    clothing: str | None = Field(default=None, max_length=300)
    color_palette: str | None = Field(default=None, max_length=200)
    default_expression: str | None = Field(default=None, max_length=80)
    voice_profile: str | None = Field(default=None, max_length=80)
    seed: int | None = Field(default=None, ge=1, le=2147483647)
    notes: str | None = Field(default=None, max_length=500)


class StoryboardRequest(BaseModel):
    idea: str | None = Field(default=None, max_length=3000)
    character_ids: list[str] = Field(default_factory=list)
    preferred_clip_sec: float = Field(default=5.0, ge=2.0, le=15.0)
    replace_existing: bool = True
    story_provider: Literal["auto", "local_planner", "groq", "openrouter", "gemini", "ollama"] = "auto"


class AudioGenerateRequest(BaseModel):
    voice_profile: str = Field(default="child_neutral", max_length=80)
    rate_percent: int = Field(default=0, ge=-50, le=50)
    pitch_hz: int = Field(default=0, ge=-50, le=50)
    custom_voice: str = Field(default="", max_length=80)
    include_dialogue: bool = True


class SceneCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=140)
    duration_sec: float = Field(default=5.0, ge=1.0, le=120.0)
    visual_description: str = Field(default="", max_length=1000)
    background: str = Field(default="", max_length=400)
    camera_movement: str = Field(default="slow zoom in", max_length=120)
    animation_instructions: str = Field(default="", max_length=600)
    dialogue: str = Field(default="", max_length=1000)
    narration: str = Field(default="", max_length=1000)
    sound_effects: str = Field(default="", max_length=300)
    character_ids: list[str] = Field(default_factory=list)
    transition: str = Field(default="crossfade", max_length=60)


class SceneUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=140)
    duration_sec: float | None = Field(default=None, ge=1.0, le=120.0)
    visual_description: str | None = Field(default=None, max_length=1000)
    background: str | None = Field(default=None, max_length=400)
    camera_movement: str | None = Field(default=None, max_length=120)
    animation_instructions: str | None = Field(default=None, max_length=600)
    dialogue: str | None = Field(default=None, max_length=1000)
    narration: str | None = Field(default=None, max_length=1000)
    sound_effects: str | None = Field(default=None, max_length=300)
    character_ids: list[str] | None = None
    transition: str | None = Field(default=None, max_length=60)


class SceneReorderRequest(BaseModel):
    scene_ids: list[str] = Field(..., min_length=1)


class QueueGenerationRequest(BaseModel):
    job_type: Literal["story", "image", "audio", "video"] = "image"
    provider_id: str = Field(..., min_length=1)
    scene_ids: list[str] | None = None
