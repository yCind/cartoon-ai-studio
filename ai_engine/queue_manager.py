"""SQLite-backed generation job queue with honest statuses & retry tracking."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from ai_engine.registry import get_provider
from backend.database import get_db


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def enqueue_scene_jobs(
    project_id: str,
    job_type: str,
    provider_id: str,
    scene_ids: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Create generation jobs for selected (or all) project scenes.

    Crucially, if a provider is NOT configured (missing API key or GPU URL),
    the job is honestly marked 'needs_provider' with exact setup instructions
    instead of pretending generation succeeded.
    """
    provider = get_provider(provider_id)
    if not provider:
        raise ValueError(f"Unknown provider_id: {provider_id}")

    with get_db() as conn:
        if scene_ids:
            placeholders = ",".join("?" for _ in scene_ids)
            rows = conn.execute(
                f"SELECT id, title FROM scenes WHERE project_id = ? AND id IN ({placeholders}) ORDER BY scene_order",
                [project_id, *scene_ids],
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT id, title FROM scenes WHERE project_id = ? ORDER BY scene_order",
                (project_id,),
            ).fetchall()

        now = _now()
        created: list[dict[str, Any]] = []
        for row in rows:
            job_id = f"job_{uuid.uuid4().hex[:10]}"
            if provider["configured"]:
                status = "queued"
                msg = (
                    f"Queued for '{provider['name']}'. Live adapter execution "
                    f"unlocks in the next development step."
                )
            else:
                status = "needs_provider"
                msg = f"Provider not configured yet. {provider['setup_hint']}"

            conn.execute(
                """
                INSERT INTO generation_jobs
                (id, project_id, scene_id, job_type, provider_id, status, progress, attempts, max_attempts, message, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, 0, 0, 3, ?, ?, ?)
                """,
                (job_id, project_id, row["id"], job_type, provider_id, status, msg, now, now),
            )
            created.append(
                {
                    "id": job_id,
                    "project_id": project_id,
                    "scene_id": row["id"],
                    "scene_title": row["title"],
                    "job_type": job_type,
                    "provider_id": provider_id,
                    "status": status,
                    "progress": 0,
                    "attempts": 0,
                    "max_attempts": 3,
                    "message": msg,
                    "created_at": now,
                    "updated_at": now,
                }
            )
    return created


def list_jobs(project_id: str | None = None) -> list[dict[str, Any]]:
    with get_db() as conn:
        if project_id:
            rows = conn.execute(
                """
                SELECT j.*, s.title AS scene_title
                FROM generation_jobs j
                LEFT JOIN scenes s ON s.id = j.scene_id
                WHERE j.project_id = ?
                ORDER BY j.created_at DESC
                """,
                (project_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT j.*, s.title AS scene_title
                FROM generation_jobs j
                LEFT JOIN scenes s ON s.id = j.scene_id
                ORDER BY j.created_at DESC
                LIMIT 200
                """
            ).fetchall()
    return [dict(r) for r in rows]


def retry_job(job_id: str) -> dict[str, Any] | None:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM generation_jobs WHERE id = ?", (job_id,)).fetchone()
        if not row:
            return None
        provider = get_provider(row["provider_id"])
        now = _now()
        attempts = int(row["attempts"]) + 1
        if provider and provider["configured"]:
            new_status = "queued"
            msg = f"Re-queued (attempt {attempts})."
        else:
            new_status = "needs_provider"
            hint = provider["setup_hint"] if provider else "Configure provider in .env."
            msg = f"Still missing provider setup. {hint}"

        conn.execute(
            """
            UPDATE generation_jobs
            SET status = ?, attempts = ?, message = ?, updated_at = ?
            WHERE id = ?
            """,
            (new_status, attempts, msg, now, job_id),
        )
        updated = conn.execute("SELECT * FROM generation_jobs WHERE id = ?", (job_id,)).fetchone()
        return dict(updated)
