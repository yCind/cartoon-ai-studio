# REST API Reference (Phase 1 MVP)

Base URL: `http://127.0.0.1:8000`

Interactive Swagger docs are automatically available at `/docs`.

## System & Catalog
- `GET /api/health` — Server status, FFmpeg detection, active DB path, counts.
- `GET /api/styles` — All 10 original animation style presets (EN + AR).
- `GET /api/providers` — Modular AI provider catalog with honest availability & free-tier limits.
- `GET /api/duration-plan?target_seconds=60&clip_seconds=5` — Preview exact scene count & duration distribution.

## Projects
- `GET /api/projects` — List all projects.
- `POST /api/projects` — Create a new project.
- `GET /api/projects/{project_id}` — Get project with ordered scenes & exact duration summary.
- `PATCH /api/projects/{project_id}` — Update title, style, duration, aspect ratio, resolution, language.
- `DELETE /api/projects/{project_id}` — Delete project and its scenes/jobs.

## Storyboard & Individual Scene Editor
- `POST /api/projects/{project_id}/generate-storyboard` — Generate full storyboard matching `target_duration_sec` exactly. Supports `story_provider`: `auto`, `local_planner`, `groq`, `gemini`, `openrouter`, `ollama` (honest fallback if key missing or quota hit).
- `POST /api/projects/{project_id}/scenes` — Add a custom scene.
- `PATCH /api/scenes/{scene_id}` — Edit an individual scene (without regenerating the project).
- `POST /api/scenes/{scene_id}/duplicate` — Duplicate a scene.
- `POST /api/projects/{project_id}/scenes/reorder` — Reorder scenes by ID array.
- `DELETE /api/scenes/{scene_id}` — Delete a scene.

## Voice & Audio Generation (Phase 2 — `edge-tts`)
- `GET /api/voices` — Multilingual voice presets (English, Arabic incl. Algeria/Saudi/Egypt, French).
- `POST /api/scenes/{scene_id}/generate-audio` — Generate MP3 audio + SRT subtitle file with adjustable `rate_percent` and `pitch_hz`.
- `POST /api/projects/{project_id}/generate-all-audio` — Generate voice MP3 + SRT for every scene in a project.
- `GET /media/audio/{project_id}/{filename}` — Stream generated MP3 audio or download SRT subtitles.

## Character Studio (Consistency Library)
- `GET /api/characters` — List saved reusable characters.
- `POST /api/characters` — Create a new character with deterministic consistency token.
- `PATCH /api/characters/{character_id}` — Update character appearance & regenerate consistency block.
- `DELETE /api/characters/{character_id}` — Delete a character.

## Generation Queue & Export Blueprint
- `GET /api/jobs` — List generation queue jobs (filterable by `project_id`).
- `POST /api/projects/{project_id}/queue-generation` — Enqueue honest generation jobs (marks `needs_provider` if no API key/server configured).
- `POST /api/jobs/{job_id}/retry` — Retry a failed/blocked job.
- `GET /api/projects/{project_id}/export-plan` — Inspect exact FFmpeg assembly plan, clip segments, and readiness check.
