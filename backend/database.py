"""SQLite database initialization and helpers."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Iterator

from backend.config import DATABASE_PATH


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    idea TEXT NOT NULL DEFAULT '',
    style_id TEXT NOT NULL DEFAULT '2d_cartoon',
    custom_style_prompt TEXT NOT NULL DEFAULT '',
    target_duration_sec INTEGER NOT NULL DEFAULT 60,
    actual_duration_sec INTEGER NOT NULL DEFAULT 0,
    aspect_ratio TEXT NOT NULL DEFAULT '16:9',
    resolution TEXT NOT NULL DEFAULT '720p',
    language TEXT NOT NULL DEFAULT 'en',
    animation_speed REAL NOT NULL DEFAULT 1.0,
    music_mood TEXT NOT NULL DEFAULT 'playful',
    status TEXT NOT NULL DEFAULT 'draft',
    story_summary TEXT NOT NULL DEFAULT '',
    story_ending TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS characters (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'main',
    species_type TEXT NOT NULL DEFAULT 'cartoon character',
    body_proportions TEXT NOT NULL DEFAULT 'stylized medium',
    facial_features TEXT NOT NULL DEFAULT '',
    hairstyle TEXT NOT NULL DEFAULT '',
    clothing TEXT NOT NULL DEFAULT '',
    color_palette TEXT NOT NULL DEFAULT '',
    default_expression TEXT NOT NULL DEFAULT 'cheerful',
    voice_profile TEXT NOT NULL DEFAULT 'child_neutral',
    reference_image_path TEXT NOT NULL DEFAULT '',
    seed INTEGER NOT NULL DEFAULT 42,
    consistency_prompt TEXT NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS scenes (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    scene_order INTEGER NOT NULL,
    title TEXT NOT NULL,
    duration_sec REAL NOT NULL,
    visual_description TEXT NOT NULL DEFAULT '',
    background TEXT NOT NULL DEFAULT '',
    camera_movement TEXT NOT NULL DEFAULT 'slow zoom in',
    animation_instructions TEXT NOT NULL DEFAULT '',
    dialogue TEXT NOT NULL DEFAULT '',
    narration TEXT NOT NULL DEFAULT '',
    sound_effects TEXT NOT NULL DEFAULT '',
    character_ids_json TEXT NOT NULL DEFAULT '[]',
    composed_prompt TEXT NOT NULL DEFAULT '',
    transition TEXT NOT NULL DEFAULT 'crossfade',
    asset_status TEXT NOT NULL DEFAULT 'pending',
    image_path TEXT NOT NULL DEFAULT '',
    video_path TEXT NOT NULL DEFAULT '',
    audio_path TEXT NOT NULL DEFAULT '',
    subtitle_path TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS generation_jobs (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    scene_id TEXT,
    job_type TEXT NOT NULL,
    provider_id TEXT NOT NULL,
    status TEXT NOT NULL,
    progress INTEGER NOT NULL DEFAULT 0,
    attempts INTEGER NOT NULL DEFAULT 0,
    max_attempts INTEGER NOT NULL DEFAULT 3,
    message TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (scene_id) REFERENCES scenes(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_scenes_project ON scenes(project_id, scene_order);
CREATE INDEX IF NOT EXISTS idx_jobs_project ON generation_jobs(project_id, created_at);
"""


def init_db() -> None:
    """Create tables if they do not exist and apply safe Phase 2 migrations."""
    with get_db() as conn:
        conn.executescript(SCHEMA_SQL)
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(scenes)").fetchall()}
        if "subtitle_path" not in cols:
            conn.execute("ALTER TABLE scenes ADD COLUMN subtitle_path TEXT NOT NULL DEFAULT ''")


@contextmanager
def get_db() -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection with foreign keys and Row dicts enabled."""
    conn = sqlite3.connect(str(DATABASE_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
