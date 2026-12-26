"""Cartoon AI Studio — FastAPI REST Server (Phase 1 MVP)."""
from __future__ import annotations

import json
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from ai_engine.queue_manager import enqueue_scene_jobs, list_jobs, retry_job
from ai_engine.registry import list_providers
from audio_engine.tts import VOICE_PRESETS, synthesize_scene_audio
from backend.config import ASSETS_DIR, DATABASE_PATH, FRONTEND_DIR, STORAGE_DIR, STYLES_FILE
from backend.database import get_db, init_db
from backend.schemas import (
    AudioGenerateRequest,
    CharacterCreate,
    CharacterUpdate,
    ProjectCreate,
    ProjectUpdate,
    QueueGenerationRequest,
    SceneCreate,
    SceneReorderRequest,
    SceneUpdate,
    StoryboardRequest,
)
from character_studio.consistency import build_consistency_prompt, compose_scene_prompt
from story_generator.llm_writer import generate_storyboard_with_provider
from story_generator.planner import calculate_duration_plan
from video_engine.assembler import build_export_plan, detect_ffmpeg


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_styles() -> list[dict[str, Any]]:
    with STYLES_FILE.open("r", encoding="utf-8") as f:
        return json.load(f).get("styles", [])


def _get_style(style_id: str) -> dict[str, Any]:
    for s in _load_styles():
        if s["id"] == style_id:
            return s
    styles = _load_styles()
    return styles[0] if styles else {"id": style_id, "name_en": style_id, "prompt_suffix": ""}


def _recalc_project_duration(conn, project_id: str) -> float:
    row = conn.execute(
        "SELECT COALESCE(SUM(duration_sec), 0) AS total FROM scenes WHERE project_id = ?",
        (project_id,),
    ).fetchone()
    total = round(float(row["total"] or 0), 2)
    conn.execute(
        "UPDATE projects SET actual_duration_sec = ?, updated_at = ? WHERE id = ?",
        (total, _now(), project_id),
    )
    return total


def _serialize_scene(row) -> dict[str, Any]:
    data = dict(row)
    try:
        data["character_ids"] = json.loads(data.pop("character_ids_json", "[]"))
    except json.JSONDecodeError:
        data["character_ids"] = []
    audio_rel = data.get("audio_path") or ""
    sub_rel = data.get("subtitle_path") or ""
    data["audio_url"] = f"/media/audio/{audio_rel}" if audio_rel else ""
    data["subtitle_url"] = f"/media/audio/{sub_rel}" if sub_rel else ""
    return data


def _fetch_characters_by_ids(conn, char_ids: list[str]) -> list[dict[str, Any]]:
    if not char_ids:
        return []
    placeholders = ",".join("?" for _ in char_ids)
    rows = conn.execute(
        f"SELECT * FROM characters WHERE id IN ({placeholders})",
        char_ids,
    ).fetchall()
    return [dict(r) for r in rows]


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Cartoon AI Studio API",
    description="Free-first, modular, Termux-friendly AI cartoon video creation studio.",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# System & Catalog Endpoints
# ---------------------------------------------------------------------------

@app.get("/api/health")
def health_check() -> dict[str, Any]:
    with get_db() as conn:
        projects_count = conn.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        characters_count = conn.execute("SELECT COUNT(*) FROM characters").fetchone()[0]
        scenes_count = conn.execute("SELECT COUNT(*) FROM scenes").fetchone()[0]
        jobs_count = conn.execute("SELECT COUNT(*) FROM generation_jobs").fetchone()[0]
    return {
        "status": "ok",
        "app": "Cartoon AI Studio",
        "version": "0.2.0",
        "phase": "Phase 2 (LLM Story Writer + Edge-TTS Voices)",
        "database_path": str(DATABASE_PATH),
        "ffmpeg": detect_ffmpeg(),
        "counts": {
            "projects": projects_count,
            "characters": characters_count,
            "scenes": scenes_count,
            "jobs": jobs_count,
        },
    }


@app.get("/api/styles")
def get_styles() -> dict[str, Any]:
    return {"styles": _load_styles()}


@app.get("/api/voices")
def get_voices() -> dict[str, Any]:
    return {"voices": VOICE_PRESETS}


@app.get("/api/providers")
def get_providers() -> dict[str, Any]:
    return {"providers": list_providers()}


@app.get("/api/duration-plan")
def preview_duration_plan(
    target_seconds: int = Query(..., ge=5, le=7200),
    clip_seconds: float = Query(5.0, ge=2.0, le=15.0),
) -> dict[str, Any]:
    return calculate_duration_plan(target_seconds, clip_seconds)


# ---------------------------------------------------------------------------
# Projects CRUD
# ---------------------------------------------------------------------------

@app.get("/api/projects")
def list_projects() -> dict[str, Any]:
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT p.*,
                   (SELECT COUNT(*) FROM scenes s WHERE s.project_id = p.id) AS scene_count
            FROM projects p
            ORDER BY p.updated_at DESC
            """
        ).fetchall()
    return {"projects": [dict(r) for r in rows]}


@app.post("/api/projects", status_code=201)
def create_project(payload: ProjectCreate) -> dict[str, Any]:
    project_id = f"proj_{uuid.uuid4().hex[:10]}"
    now = _now()
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO projects (
                id, title, idea, style_id, custom_style_prompt,
                target_duration_sec, actual_duration_sec, aspect_ratio,
                resolution, language, animation_speed, music_mood,
                status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?, 'draft', ?, ?)
            """,
            (
                project_id,
                payload.title.strip(),
                payload.idea.strip(),
                payload.style_id,
                payload.custom_style_prompt.strip(),
                payload.target_duration_sec,
                payload.aspect_ratio,
                payload.resolution,
                payload.language,
                payload.animation_speed,
                payload.music_mood,
                now,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    return dict(row)


@app.get("/api/projects/{project_id}")
def get_project(project_id: str) -> dict[str, Any]:
    with get_db() as conn:
        proj = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if not proj:
            raise HTTPException(status_code=404, detail="Project not found")
        scenes = conn.execute(
            "SELECT * FROM scenes WHERE project_id = ? ORDER BY scene_order ASC",
            (project_id,),
        ).fetchall()
    proj_dict = dict(proj)
    scene_list = [_serialize_scene(s) for s in scenes]
    total_sec = round(sum(float(s["duration_sec"]) for s in scene_list), 2)
    proj_dict["actual_duration_sec"] = total_sec
    proj_dict["exact_duration_match"] = (
        len(scene_list) > 0 and abs(total_sec - proj_dict["target_duration_sec"]) < 0.01
    )
    proj_dict["scenes"] = scene_list
    return proj_dict


@app.patch("/api/projects/{project_id}")
def update_project(project_id: str, payload: ProjectUpdate) -> dict[str, Any]:
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return get_project(project_id)
    updates["updated_at"] = _now()
    fields = ", ".join(f"{k} = ?" for k in updates.keys())
    values = list(updates.values()) + [project_id]
    with get_db() as conn:
        cur = conn.execute(f"UPDATE projects SET {fields} WHERE id = ?", values)
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Project not found")
    return get_project(project_id)


@app.delete("/api/projects/{project_id}")
def delete_project(project_id: str) -> dict[str, Any]:
    with get_db() as conn:
        cur = conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Project not found")
    return {"deleted": True, "project_id": project_id}


# ---------------------------------------------------------------------------
# Character Studio (Consistency Library)
# ---------------------------------------------------------------------------

@app.get("/api/characters")
def list_characters() -> dict[str, Any]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM characters ORDER BY updated_at DESC").fetchall()
    return {"characters": [dict(r) for r in rows]}


@app.post("/api/characters", status_code=201)
def create_character(payload: CharacterCreate) -> dict[str, Any]:
    char_id = f"char_{uuid.uuid4().hex[:10]}"
    now = _now()
    data = payload.model_dump()
    consistency_prompt = build_consistency_prompt(data)
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO characters (
                id, name, role, species_type, body_proportions,
                facial_features, hairstyle, clothing, color_palette,
                default_expression, voice_profile, seed,
                consistency_prompt, notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                char_id,
                data["name"].strip(),
                data["role"].strip(),
                data["species_type"].strip(),
                data["body_proportions"].strip(),
                data["facial_features"].strip(),
                data["hairstyle"].strip(),
                data["clothing"].strip(),
                data["color_palette"].strip(),
                data["default_expression"].strip(),
                data["voice_profile"].strip(),
                data["seed"],
                consistency_prompt,
                data["notes"].strip(),
                now,
                now,
            ),
        )
        row = conn.execute("SELECT * FROM characters WHERE id = ?", (char_id,)).fetchone()
    return dict(row)


@app.patch("/api/characters/{character_id}")
def update_character(character_id: str, payload: CharacterUpdate) -> dict[str, Any]:
    updates = payload.model_dump(exclude_unset=True)
    with get_db() as conn:
        existing = conn.execute("SELECT * FROM characters WHERE id = ?", (character_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Character not found")
        merged = dict(existing)
        merged.update(updates)
        updates["consistency_prompt"] = build_consistency_prompt(merged)
        updates["updated_at"] = _now()
        fields = ", ".join(f"{k} = ?" for k in updates.keys())
        conn.execute(f"UPDATE characters SET {fields} WHERE id = ?", list(updates.values()) + [character_id])
        row = conn.execute("SELECT * FROM characters WHERE id = ?", (character_id,)).fetchone()
    return dict(row)


@app.delete("/api/characters/{character_id}")
def delete_character(character_id: str) -> dict[str, Any]:
    with get_db() as conn:
        cur = conn.execute("DELETE FROM characters WHERE id = ?", (character_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Character not found")
    return {"deleted": True, "character_id": character_id}


# ---------------------------------------------------------------------------
# Storyboard & Individual Scene Editor
# ---------------------------------------------------------------------------

@app.post("/api/projects/{project_id}/generate-storyboard")
def generate_storyboard(project_id: str, payload: StoryboardRequest) -> dict[str, Any]:
    with get_db() as conn:
        proj = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if not proj:
            raise HTTPException(status_code=404, detail="Project not found")
        proj_dict = dict(proj)
        idea = (payload.idea if payload.idea is not None else proj_dict["idea"]).strip()
        if payload.idea is not None:
            conn.execute(
                "UPDATE projects SET idea = ?, updated_at = ? WHERE id = ?",
                (idea, _now(), project_id),
            )

        characters = _fetch_characters_by_ids(conn, payload.character_ids)
        style_preset = _get_style(proj_dict["style_id"])

        result = generate_storyboard_with_provider(
            title=proj_dict["title"],
            idea=idea,
            target_duration_sec=int(proj_dict["target_duration_sec"]),
            language=proj_dict["language"],
            style_preset=style_preset,
            custom_style_prompt=proj_dict["custom_style_prompt"],
            characters=characters,
            preferred_clip_sec=payload.preferred_clip_sec,
            story_provider=payload.story_provider,
        )

        if payload.replace_existing:
            conn.execute("DELETE FROM scenes WHERE project_id = ?", (project_id,))
            start_order = 0
        else:
            start_order = conn.execute(
                "SELECT COALESCE(MAX(scene_order) + 1, 0) FROM scenes WHERE project_id = ?",
                (project_id,),
            ).fetchone()[0]

        now = _now()
        for offset, s in enumerate(result["scenes"]):
            scene_id = f"scn_{uuid.uuid4().hex[:10]}"
            conn.execute(
                """
                INSERT INTO scenes (
                    id, project_id, scene_order, title, duration_sec,
                    visual_description, background, camera_movement,
                    animation_instructions, dialogue, narration, sound_effects,
                    character_ids_json, composed_prompt, transition,
                    asset_status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
                """,
                (
                    scene_id,
                    project_id,
                    start_order + offset,
                    s["title"],
                    s["duration_sec"],
                    s["visual_description"],
                    s["background"],
                    s["camera_movement"],
                    s["animation_instructions"],
                    s["dialogue"],
                    s["narration"],
                    s["sound_effects"],
                    json.dumps(s["character_ids"]),
                    s["composed_prompt"],
                    s["transition"],
                    now,
                    now,
                ),
            )

        conn.execute(
            """
            UPDATE projects
            SET story_summary = ?, story_ending = ?, status = 'storyboarded', updated_at = ?
            WHERE id = ?
            """,
            (result["story_summary"], result["story_ending"], now, project_id),
        )
        _recalc_project_duration(conn, project_id)

    return {
        "generation_mode": result["generation_mode"],
        "provider_used": result.get("provider_used", result["generation_mode"]),
        "fallback_reason": result.get("fallback_reason", ""),
        "plan": result["plan"],
        "project": get_project(project_id),
    }


@app.post("/api/projects/{project_id}/scenes", status_code=201)
def add_scene(project_id: str, payload: SceneCreate) -> dict[str, Any]:
    with get_db() as conn:
        proj = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if not proj:
            raise HTTPException(status_code=404, detail="Project not found")
        next_order = conn.execute(
            "SELECT COALESCE(MAX(scene_order) + 1, 0) FROM scenes WHERE project_id = ?",
            (project_id,),
        ).fetchone()[0]
        characters = _fetch_characters_by_ids(conn, payload.character_ids)
        style_preset = _get_style(proj["style_id"])
        composed = compose_scene_prompt(
            visual_description=payload.visual_description,
            background=payload.background,
            style_suffix=style_preset.get("prompt_suffix", ""),
            custom_style_prompt=proj["custom_style_prompt"],
            characters=characters,
        )
        scene_id = f"scn_{uuid.uuid4().hex[:10]}"
        now = _now()
        conn.execute(
            """
            INSERT INTO scenes (
                id, project_id, scene_order, title, duration_sec,
                visual_description, background, camera_movement,
                animation_instructions, dialogue, narration, sound_effects,
                character_ids_json, composed_prompt, transition,
                asset_status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
            """,
            (
                scene_id,
                project_id,
                next_order,
                payload.title.strip(),
                payload.duration_sec,
                payload.visual_description.strip(),
                payload.background.strip(),
                payload.camera_movement.strip(),
                payload.animation_instructions.strip(),
                payload.dialogue.strip(),
                payload.narration.strip(),
                payload.sound_effects.strip(),
                json.dumps(payload.character_ids),
                composed,
                payload.transition,
                now,
                now,
            ),
        )
        _recalc_project_duration(conn, project_id)
        row = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
    return _serialize_scene(row)


@app.patch("/api/scenes/{scene_id}")
def update_scene(scene_id: str, payload: SceneUpdate) -> dict[str, Any]:
    updates = payload.model_dump(exclude_unset=True)
    with get_db() as conn:
        existing = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Scene not found")
        proj = conn.execute("SELECT * FROM projects WHERE id = ?", (existing["project_id"],)).fetchone()
        merged = dict(existing)
        char_ids = updates.pop("character_ids", None)
        if char_ids is not None:
            updates["character_ids_json"] = json.dumps(char_ids)
            merged["character_ids_json"] = updates["character_ids_json"]
        merged.update(updates)

        try:
            active_char_ids = json.loads(merged.get("character_ids_json", "[]"))
        except json.JSONDecodeError:
            active_char_ids = []
        characters = _fetch_characters_by_ids(conn, active_char_ids)
        style_preset = _get_style(proj["style_id"])
        updates["composed_prompt"] = compose_scene_prompt(
            visual_description=merged.get("visual_description", ""),
            background=merged.get("background", ""),
            style_suffix=style_preset.get("prompt_suffix", ""),
            custom_style_prompt=proj["custom_style_prompt"],
            characters=characters,
        )
        updates["updated_at"] = _now()
        fields = ", ".join(f"{k} = ?" for k in updates.keys())
        conn.execute(f"UPDATE scenes SET {fields} WHERE id = ?", list(updates.values()) + [scene_id])
        _recalc_project_duration(conn, existing["project_id"])
        row = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
    return _serialize_scene(row)


@app.post("/api/scenes/{scene_id}/duplicate", status_code=201)
def duplicate_scene(scene_id: str) -> dict[str, Any]:
    with get_db() as conn:
        src = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
        if not src:
            raise HTTPException(status_code=404, detail="Scene not found")
        new_id = f"scn_{uuid.uuid4().hex[:10]}"
        new_order = int(src["scene_order"]) + 1
        conn.execute(
            "UPDATE scenes SET scene_order = scene_order + 1 WHERE project_id = ? AND scene_order >= ?",
            (src["project_id"], new_order),
        )
        now = _now()
        conn.execute(
            """
            INSERT INTO scenes (
                id, project_id, scene_order, title, duration_sec,
                visual_description, background, camera_movement,
                animation_instructions, dialogue, narration, sound_effects,
                character_ids_json, composed_prompt, transition,
                asset_status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
            """,
            (
                new_id,
                src["project_id"],
                new_order,
                f"{src['title']} (Copy)",
                src["duration_sec"],
                src["visual_description"],
                src["background"],
                src["camera_movement"],
                src["animation_instructions"],
                src["dialogue"],
                src["narration"],
                src["sound_effects"],
                src["character_ids_json"],
                src["composed_prompt"],
                src["transition"],
                now,
                now,
            ),
        )
        _recalc_project_duration(conn, src["project_id"])
        row = conn.execute("SELECT * FROM scenes WHERE id = ?", (new_id,)).fetchone()
    return _serialize_scene(row)


@app.post("/api/projects/{project_id}/scenes/reorder")
def reorder_scenes(project_id: str, payload: SceneReorderRequest) -> dict[str, Any]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id FROM scenes WHERE project_id = ?", (project_id,)
        ).fetchall()
        valid_ids = {r["id"] for r in rows}
        ordered = [sid for sid in payload.scene_ids if sid in valid_ids]
        missing = [r["id"] for r in rows if r["id"] not in ordered]
        final_order = ordered + missing
        now = _now()
        for idx, sid in enumerate(final_order):
            conn.execute(
                "UPDATE scenes SET scene_order = ?, updated_at = ? WHERE id = ?",
                (idx, now, sid),
            )
    return get_project(project_id)


@app.delete("/api/scenes/{scene_id}")
def delete_scene(scene_id: str) -> dict[str, Any]:
    with get_db() as conn:
        row = conn.execute("SELECT project_id FROM scenes WHERE id = ?", (scene_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Scene not found")
        project_id = row["project_id"]
        conn.execute("DELETE FROM scenes WHERE id = ?", (scene_id,))
        remaining = conn.execute(
            "SELECT id FROM scenes WHERE project_id = ? ORDER BY scene_order ASC",
            (project_id,),
        ).fetchall()
        for idx, r in enumerate(remaining):
            conn.execute("UPDATE scenes SET scene_order = ? WHERE id = ?", (idx, r["id"]))
        _recalc_project_duration(conn, project_id)
    return {"deleted": True, "scene_id": scene_id}


# ---------------------------------------------------------------------------
# Audio / Voice Generation (edge-tts MP3 + SRT)
# ---------------------------------------------------------------------------

def _generate_audio_for_scene_row(scene_row, project_lang: str, payload: AudioGenerateRequest) -> dict[str, Any]:
    parts = [str(scene_row["narration"] or "").strip()]
    if payload.include_dialogue and str(scene_row["dialogue"] or "").strip():
        parts.append(str(scene_row["dialogue"]).strip())
    spoken_text = " ".join(p for p in parts if p).strip()
    if not spoken_text:
        raise ValueError("Scene has no narration or dialogue text to speak.")

    project_id = scene_row["project_id"]
    scene_id = scene_row["id"]
    rel_mp3 = f"{project_id}/{scene_id}.mp3"
    rel_srt = f"{project_id}/{scene_id}.srt"
    audio_root = STORAGE_DIR / "audio"
    out_mp3 = audio_root / rel_mp3
    out_srt = audio_root / rel_srt

    result = synthesize_scene_audio(
        text=spoken_text,
        voice_profile=payload.voice_profile,
        language=project_lang,
        output_mp3=out_mp3,
        output_srt=out_srt,
        rate_percent=payload.rate_percent,
        pitch_hz=payload.pitch_hz,
        custom_voice=payload.custom_voice,
    )

    with get_db() as conn:
        conn.execute(
            "UPDATE scenes SET audio_path = ?, subtitle_path = ?, updated_at = ? WHERE id = ?",
            (rel_mp3, rel_srt, _now(), scene_id),
        )
        updated = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()

    return {
        "scene": _serialize_scene(updated),
        "audio": {
            **result,
            "audio_url": f"/media/audio/{rel_mp3}",
            "subtitle_url": f"/media/audio/{rel_srt}",
        },
    }


@app.post("/api/scenes/{scene_id}/generate-audio")
def generate_scene_audio(scene_id: str, payload: AudioGenerateRequest) -> dict[str, Any]:
    with get_db() as conn:
        scene_row = conn.execute("SELECT * FROM scenes WHERE id = ?", (scene_id,)).fetchone()
        if not scene_row:
            raise HTTPException(status_code=404, detail="Scene not found")
        proj_row = conn.execute(
            "SELECT language FROM projects WHERE id = ?", (scene_row["project_id"],)
        ).fetchone()
    project_lang = proj_row["language"] if proj_row else "en"
    try:
        return _generate_audio_for_scene_row(scene_row, project_lang, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Voice generation failed: {exc}") from exc


@app.post("/api/projects/{project_id}/generate-all-audio")
def generate_all_project_audio(project_id: str, payload: AudioGenerateRequest) -> dict[str, Any]:
    with get_db() as conn:
        proj_row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if not proj_row:
            raise HTTPException(status_code=404, detail="Project not found")
        scene_rows = conn.execute(
            "SELECT * FROM scenes WHERE project_id = ? ORDER BY scene_order ASC", (project_id,)
        ).fetchall()
    if not scene_rows:
        raise HTTPException(status_code=400, detail="Generate or add scenes first.")

    generated = 0
    errors: list[dict[str, str]] = []
    for row in scene_rows:
        try:
            _generate_audio_for_scene_row(row, proj_row["language"], payload)
            generated += 1
        except Exception as exc:
            errors.append({"scene_id": row["id"], "title": row["title"], "error": str(exc)})

    return {
        "generated_count": generated,
        "error_count": len(errors),
        "errors": errors,
        "project": get_project(project_id),
    }


# ---------------------------------------------------------------------------
# Generation Queue & Export Blueprint
# ---------------------------------------------------------------------------

@app.get("/api/jobs")
def get_jobs(project_id: str | None = Query(default=None)) -> dict[str, Any]:
    return {"jobs": list_jobs(project_id)}


@app.post("/api/projects/{project_id}/queue-generation", status_code=201)
def queue_generation(project_id: str, payload: QueueGenerationRequest) -> dict[str, Any]:
    proj = get_project(project_id)
    if not proj["scenes"]:
        raise HTTPException(status_code=400, detail="Generate or add at least one scene first.")
    try:
        jobs = enqueue_scene_jobs(
            project_id=project_id,
            job_type=payload.job_type,
            provider_id=payload.provider_id,
            scene_ids=payload.scene_ids,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"queued_count": len(jobs), "jobs": jobs}


@app.post("/api/jobs/{job_id}/retry")
def retry_generation_job(job_id: str) -> dict[str, Any]:
    job = retry_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.get("/api/projects/{project_id}/export-plan")
def get_export_plan(
    project_id: str,
    max_model_clip_sec: float = Query(5.0, ge=2.0, le=30.0),
) -> dict[str, Any]:
    proj = get_project(project_id)
    return build_export_plan(proj, proj["scenes"], max_model_clip_sec=max_model_clip_sec)


# ---------------------------------------------------------------------------
# Static Frontend PWA & Generated Media Serving
# ---------------------------------------------------------------------------

(STORAGE_DIR / "audio").mkdir(parents=True, exist_ok=True)
app.mount("/media/audio", StaticFiles(directory=str(STORAGE_DIR / "audio")), name="media_audio")
app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")
app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")


@app.get("/")
def serve_index():
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/manifest.json")
def serve_manifest():
    return FileResponse(str(FRONTEND_DIR / "manifest.json"))


@app.get("/sw.js")
def serve_sw():
    return FileResponse(str(FRONTEND_DIR / "sw.js"))
