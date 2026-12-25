"""FFmpeg export planner and exact-duration segmenter.

Computes exact output dimensions (16:9, 9:16, 1:1, 4:3 at 720p/1080p),
subdivides long scenes if a video model limits clip length, and builds
the deterministic FFmpeg concat command used in Phase 4.
"""
from __future__ import annotations

import math
import shutil
from typing import Any


RESOLUTION_MAP: dict[tuple[str, str], tuple[int, int]] = {
    ("16:9", "720p"): (1280, 720),
    ("16:9", "1080p"): (1920, 1080),
    ("9:16", "720p"): (720, 1280),
    ("9:16", "1080p"): (1080, 1920),
    ("1:1", "720p"): (720, 720),
    ("1:1", "1080p"): (1080, 1080),
    ("4:3", "720p"): (960, 720),
    ("4:3", "1080p"): (1440, 1080),
}


def detect_ffmpeg() -> dict[str, Any]:
    path = shutil.which("ffmpeg")
    return {
        "installed": path is not None,
        "path": path or "",
        "install_hint": "Run in Termux: pkg install ffmpeg" if not path else "Ready for local MP4 assembly.",
    }


def resolve_dimensions(aspect_ratio: str, resolution: str) -> tuple[int, int]:
    return RESOLUTION_MAP.get((aspect_ratio, resolution), (1280, 720))


def build_export_plan(
    project: dict[str, Any],
    scenes: list[dict[str, Any]],
    max_model_clip_sec: float = 5.0,
) -> dict[str, Any]:
    """Generate an honest FFmpeg assembly plan matching the exact target duration."""
    width, height = resolve_dimensions(
        project.get("aspect_ratio", "16:9"),
        project.get("resolution", "720p"),
    )
    target_sec = int(project.get("target_duration_sec", 0))
    total_scene_sec = round(sum(float(s.get("duration_sec", 0)) for s in scenes), 2)

    segments: list[dict[str, Any]] = []
    missing_assets = 0
    for s in scenes:
        dur = float(s.get("duration_sec", 0))
        chunks = max(1, math.ceil(dur / max_model_clip_sec))
        chunk_dur = round(dur / chunks, 2)
        has_visual = bool(s.get("video_path") or s.get("image_path"))
        if not has_visual:
            missing_assets += 1
        segments.append(
            {
                "scene_id": s["id"],
                "scene_order": s["scene_order"],
                "title": s["title"],
                "duration_sec": dur,
                "model_chunks_needed": chunks,
                "chunk_duration_sec": chunk_dur,
                "camera_movement": s.get("camera_movement", "slow zoom in"),
                "transition": s.get("transition", "crossfade"),
                "has_visual": has_visual,
                "has_audio": bool(s.get("audio_path")),
            }
        )

    ffmpeg_info = detect_ffmpeg()
    ready_to_render = ffmpeg_info["installed"] and len(scenes) > 0 and missing_assets == 0

    return {
        "project_id": project["id"],
        "output_format": "mp4 (H.264 / AAC)",
        "width": width,
        "height": height,
        "fps": 24,
        "target_duration_sec": target_sec,
        "planned_duration_sec": total_scene_sec,
        "exact_duration_match": abs(total_scene_sec - target_sec) < 0.01,
        "ffmpeg": ffmpeg_info,
        "scene_count": len(scenes),
        "missing_visual_assets": missing_assets,
        "ready_to_render": ready_to_render,
        "status_message": (
            "Ready to render MP4 with FFmpeg."
            if ready_to_render
            else (
                "Install FFmpeg first (pkg install ffmpeg)."
                if not ffmpeg_info["installed"]
                else f"{missing_assets} scene(s) still need generated image/video assets before final MP4 render."
            )
        ),
        "segments": segments,
    }
