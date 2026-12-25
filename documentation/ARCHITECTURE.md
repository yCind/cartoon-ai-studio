# Architecture — Cartoon AI Studio

## 1. High-Level Design

Cartoon AI Studio uses a **modular, phone-first client-server architecture** running locally on Termux (`127.0.0.1:8000`):

```
[Android Browser / PWA (HTML + CSS + JS, EN/AR RTL)]
                       │  REST JSON API
                       ▼
           [FastAPI Backend (backend/main.py)]
      ┌────────────┬────────────┬──────────────┐
      ▼            ▼            ▼              ▼
story_generator  character_   ai_engine      video_engine
(duration math   studio       (adapters +    (FFmpeg clip
+ storyboard)    (identity    job queue)     assembly &
                  tokens)                    exact duration)
                       │
                       ▼
              [audio_engine (TTS)]
                       │
                       ▼
          [SQLite DB + storage/ files]
```

## 2. What Runs on Android (Termux) vs External Compute

| Feature | Runs on Android Phone? | Notes |
|---|---|---|
| Web UI / PWA (dark, responsive, EN/AR RTL) | **Yes** | Lightweight vanilla HTML/CSS/JS, zero heavy build step |
| FastAPI server + SQLite database | **Yes** | Very low RAM (<60 MB) |
| Exact duration calculator & storyboard planner | **Yes** | Pure Python, instant |
| Character Consistency bible & prompt tokens | **Yes** | Stored in SQLite, injected into every scene prompt |
| Scene editor (edit, reorder, duplicate, trim) | **Yes** | Edits individual scenes without rebuilding everything |
| Generation job queue & retry tracking | **Yes** | SQLite-backed, survives restarts |
| Neural TTS (`edge-tts` — AR/EN/FR) | **Yes (needs internet)** | Streams MP3 + SRT from Microsoft Edge read-aloud service, no API key |
| Offline Neural TTS (Piper via Termux) | **Yes (offline)** | Uses `piper-tts-for-termux` binary + small voice model |
| FFmpeg assembly (720p/1080p MP4, transitions, audio mix, subtitles, Ken Burns motion) | **Yes** | Runs locally on CPU via Termux `ffmpeg` package |
| AI Story Writing (LLMs) | **External API / PC** | Free tiers: Groq, OpenRouter (`:free`), Gemini AI Studio, or Ollama on PC |
| AI Image Generation (Stable Diffusion / FLUX) | **External API / GPU** | Cloudflare Workers AI (10k free neurons/day), AI Horde (volunteer GPUs), or ComfyUI on PC/Colab/Kaggle |
| True AI Text-to-Video (Wan 2.2, LTX-2.5, HunyuanVideo 1.5, AnimateDiff) | **External GPU required** | Needs 12–40+ GB VRAM; connect via `COMFYUI_SERVER_URL` |

## 3. Realistic Free-Tier AI Landscape (Verified Dec 2026)

1. **Story / Script LLMs (Bring Your Own Free Key):**
   - **Groq** (`console.groq.com`): No credit card. Free tier is **10 RPM / 100 RPD per model** (8k TPM / 200k TPD). Very fast.
   - **OpenRouter** (`openrouter.ai`): Free `:free` models (~50 req/day without deposit).
   - **Google Gemini API** (`aistudio.google.com`): Rate-limited `$0` prototyping tier.
   - **Ollama**: 100% free & unlimited if you have a PC/laptop server.
2. **Image Generation:**
   - **Cloudflare Workers AI**: **10,000 free Neurons/day** (resets daily, no credit card, hard-stops with no surprise bill). ~100–170 FLUX.1-schnell images/day.
   - **AI Horde**: Community volunteer GPUs. Free anonymous key (`0000000000`) works with no signup (slower queue, ~50s per 512×512 image).
   - **Pollinations.ai**: Moved to API keys at `enter.pollinations.ai` (`gen.pollinations.ai`). Old unauthenticated endpoint is heavily capped/watermarked.
   - **Hugging Face Note**: Hugging Face removed its free Inference API tier in 2026 (now paid credits / PRO), though the Hub & two ZeroGPU Spaces remain free.
3. **Video Generation:**
   - No unlimited free cloud text-to-video API exists.
   - **Free local motion:** Use AI scene keyframes + **FFmpeg Ken Burns motion, crossfades, camera pans, dialogue, music & subtitles** directly on your phone.
   - **Open-weight video:** Connect an external ComfyUI instance running **Wan 2.2 / Wan 2.1**, **LTX-2.5**, **HunyuanVideo 1.5**, **CogVideoX-1.5**, or **AnimateDiff**.

## 4. Exact Duration Guarantee

Never silently shorten a video:
- Every project stores `target_duration_sec` (e.g. `15`, `30`, `60`, `180`, `300`, `600`, `1200`, or custom).
- `story_generator/planner.py` divides `target_duration_sec` into clip chunks sized for realistic cartoon pacing (typically `4–8s` per scene; long 10–20 min videos are split into sequential clips and assembled via FFmpeg `concat`).
- The sum of all scene durations ALWAYS equals `target_duration_sec` (`sum(scene.duration_sec) == target_duration_sec`), verified automatically and displayed in the UI.
- If an external video model only supports e.g. 5-second clips, longer scenes are automatically segmented into multiple clips (`ceil(scene.duration / max_clip_sec)`) before assembly.

## 5. Character Consistency Strategy

Each saved character has a **Character DNA profile**:
- Fixed seed, species/body proportions, face shape, eyes, hair, clothing, signature palette, accessories, expression defaults, and optional reference image path.
- `character_studio/consistency.py` generates a **deterministic identity block** injected identically into every scene prompt featuring that character.
- In Phase 3 (ComfyUI / IP-Adapter / ControlNet), the character's saved `reference_image_path` is passed directly to image-to-image / IP-Adapter nodes.
