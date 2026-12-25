# Cartoon AI Studio

A **free-first, open-source, mobile-friendly AI cartoon video creation studio** designed to run cleanly on **Android (Termux)** while connecting to optional free/external AI compute for heavy generation.

> **Honesty first:** Android phones cannot run large text-to-video diffusion models locally. Cartoon AI Studio splits work realistically:
> - **Your Phone (Termux):** Story & duration planning, Character Consistency library, storyboard editor, SQLite storage, voice synthesis (`edge-tts` / Piper), and **FFmpeg** clip assembly into exact-duration MP4 videos.
> - **Optional External / Free APIs:** Story LLM expansion (Groq / OpenRouter / Gemini free tiers), image generation (Cloudflare Workers AI free daily quota, AI Horde volunteer GPUs, or your own ComfyUI server on PC/Colab/Kaggle), and optional AI video generation via ComfyUI (`Wan 2.2`, `LTX-2.5`, `HunyuanVideo 1.5`, `AnimateDiff`).

---

## Project Structure

```
cartoon-ai-studio/
├── frontend/            # Mobile-first dark PWA (EN + Arabic RTL)
├── backend/             # FastAPI server, config, SQLite DB, schemas
├── ai_engine/           # Modular provider adapters, honest registry, job queue
├── story_generator/     # Exact-duration scene planner & storyboard builder
├── character_studio/    # Reusable character bible & consistency tokens
├── audio_engine/        # Free TTS engine adapter (edge-tts & Piper CLI)
├── video_engine/        # FFmpeg exact-duration assembler (pan/zoom/concat)
├── assets/              # 10 original animation styles & app icon
├── storage/             # Gitignored local database & generated media
├── documentation/       # Architecture, Termux setup, API reference
├── tests/               # Automated module & API tests
├── requirements.txt     # Lightweight Termux-safe Python deps
├── .env.example         # Optional free API keys (never commit .env!)
└── setup_termux.sh      # Termux installation script
```

## Quick Start (Termux on Android)

```bash
chmod +x setup_termux.sh
./setup_termux.sh
source .venv/bin/activate
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` in your Android browser (Chrome/Firefox).

## Documentation

- [Architecture & Android vs Cloud Split](documentation/ARCHITECTURE.md)
- [Beginner Termux + GitHub Setup Guide](documentation/TERMUX_SETUP.md)
- [REST API Reference](documentation/API.md)

## Roadmap

- **Phase 1 (Current MVP):** Project manager, exact duration calculator & storyboard planner (never shortens duration), 10 original animation styles, Character Consistency Library, scene editor (add/edit/duplicate/reorder/delete), provider status registry, generation job queue, EN/AR RTL mobile PWA.
- **Phase 2:** Live free AI story expansion (Groq / OpenRouter / Gemini) & free TTS voice generation (`edge-tts` EN/AR/FR + SRT subtitles).
- **Phase 3:** Image generation adapters (Cloudflare Workers AI, AI Horde, ComfyUI) + character reference prompt/sheet workflow.
- **Phase 4:** Full FFmpeg MP4 rendering (Ken Burns camera motion, crossfade transitions, audio mixing, subtitles, 16:9 / 9:16 / 1:1 exports) + multi-track timeline editor.
- **Phase 5:** External ComfyUI video adapter (`Wan 2.2`, `AnimateDiff`, `LTX-2.5`).
