"""End-to-end verification tests for Cartoon AI Studio Phase 1 MVP."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Use isolated temp DB for clean testing
tmp_dir = tempfile.TemporaryDirectory()
os.environ["STORAGE_DIR"] = tmp_dir.name
os.environ["DATABASE_PATH"] = str(Path(tmp_dir.name) / "test.db")

from fastapi.testclient import TestClient  # noqa: E402
from backend.main import app  # noqa: E402
from story_generator.planner import calculate_duration_plan  # noqa: E402


def run_tests() -> None:
    # 1. Exact duration planner invariant across presets + custom
    for target in (15, 30, 60, 180, 300, 600, 1200, 47):
        plan = calculate_duration_plan(target, preferred_clip_seconds=5.0)
        assert plan["total_planned_sec"] == target, f"Mismatch for {target}: {plan}"
        assert sum(plan["scene_durations"]) == target
        assert plan["exact_match"] is True
    print("[PASS] Exact duration planner verified for 15s..20m + custom (47s).")

    # 2. FastAPI end-to-end lifecycle
    with TestClient(app) as client:
        # Health & static frontend
        r = client.get("/api/health")
        assert r.status_code == 200 and r.json()["status"] == "ok"
        assert client.get("/").status_code == 200
        assert client.get("/css/styles.css").status_code == 200
        assert client.get("/js/app.js").status_code == 200

        # Styles (10 presets) & voices
        styles = client.get("/api/styles").json()["styles"]
        assert len(styles) == 10, f"Expected 10 styles, got {len(styles)}"
        voices = client.get("/api/voices").json()["voices"]
        assert "child_neutral" in voices

        # Providers honesty check
        providers = client.get("/api/providers").json()["providers"]
        by_id = {p["id"]: p for p in providers}
        assert by_id["local_planner"]["configured"] is True
        assert by_id["cloudflare_flux"]["configured"] is False
        assert by_id["comfyui_video"]["configured"] is False

        # Character Studio consistency
        c = client.post(
            "/api/characters",
            json={
                "name": "Bramble",
                "species_type": "young rabbit",
                "facial_features": "round amber eyes",
                "clothing": "teal scarf",
                "seed": 777,
            },
        )
        assert c.status_code == 201
        char = c.json()
        assert "Bramble" in char["consistency_prompt"]
        assert "ref-seed:777" in char["consistency_prompt"]

        # Create Project (exact 30s, Arabic, 9:16)
        p = client.post(
            "/api/projects",
            json={
                "title": "أرنوب والتنين الصديق",
                "idea": "أرنب صغير يكتشف غابة سحرية ويلتقي بتنين لطيف",
                "style_id": "watercolor",
                "target_duration_sec": 30,
                "aspect_ratio": "9:16",
                "resolution": "720p",
                "language": "ar",
            },
        )
        assert p.status_code == 201
        pid = p.json()["id"]

        # Generate exact-duration storyboard casting Bramble
        sb = client.post(
            f"/api/projects/{pid}/generate-storyboard",
            json={"character_ids": [char["id"]], "preferred_clip_sec": 5},
        )
        assert sb.status_code == 200
        proj_data = sb.json()["project"]
        assert proj_data["actual_duration_sec"] == 30
        assert proj_data["exact_duration_match"] is True
        assert len(proj_data["scenes"]) == 6
        assert "ref-seed:777" in proj_data["scenes"][0]["composed_prompt"]

        # Edit individual scene without regenerating all
        s0 = proj_data["scenes"][0]["id"]
        edited = client.patch(
            f"/api/scenes/{s0}",
            json={"title": "Edited Opening", "duration_sec": 6},
        )
        assert edited.status_code == 200
        assert edited.json()["title"] == "Edited Opening"

        # Duplicate & delete & reorder
        dup = client.post(f"/api/scenes/{s0}/duplicate")
        assert dup.status_code == 201
        dup_id = dup.json()["id"]
        assert client.delete(f"/api/scenes/{dup_id}").status_code == 200

        ids = [s["id"] for s in client.get(f"/api/projects/{pid}").json()["scenes"]]
        reordered = client.post(
            f"/api/projects/{pid}/scenes/reorder",
            json={"scene_ids": list(reversed(ids))},
        )
        assert reordered.status_code == 200
        assert reordered.json()["scenes"][0]["id"] == ids[-1]

        # Honest generation queue (unconfigured provider -> needs_provider)
        q = client.post(
            f"/api/projects/{pid}/queue-generation",
            json={"job_type": "image", "provider_id": "cloudflare_flux"},
        )
        assert q.status_code == 201
        assert q.json()["jobs"][0]["status"] == "needs_provider"

        # Export plan check (9:16 720p -> 720x1280)
        exp = client.get(f"/api/projects/{pid}/export-plan").json()
        assert exp["width"] == 720 and exp["height"] == 1280
        assert exp["ready_to_render"] is False

        # Phase 2: honest fallback when requesting groq without API key
        fb = client.post(
            f"/api/projects/{pid}/generate-storyboard",
            json={"character_ids": [char["id"]], "preferred_clip_sec": 5, "story_provider": "groq"},
        )
        assert fb.status_code == 200
        fb_json = fb.json()
        assert fb_json["provider_used"] == "local_planner"
        assert "GROQ_API_KEY" in fb_json["fallback_reason"]
        assert fb_json["project"]["exact_duration_match"] is True

        # Phase 2: voice presets include Algerian Arabic
        assert "algerian_friendly" in voices
        assert voices["algerian_friendly"]["edge_ar"] == "ar-DZ-AminaNeural"
        assert voices["algerian_male"]["edge_ar"] == "ar-DZ-IsmaelNeural"

        # Cleanup
        assert client.delete(f"/api/projects/{pid}").status_code == 200
        assert client.delete(f"/api/characters/{char['id']}").status_code == 200

    tmp_dir.cleanup()
    print("[PASS] All Phase 1 & Phase 2 FastAPI, SQLite, Consistency, LLM Fallback, Voices, Queue, and Export Plan tests passed!")


if __name__ == "__main__":
    run_tests()
