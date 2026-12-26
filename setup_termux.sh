#!/data/data/com.termux/files/usr/bin/bash
set -e

echo "=========================================="
echo "  Cartoon AI Studio - Termux Setup"
echo "=========================================="

echo "[1/5] Updating Termux packages..."
pkg update -y && pkg upgrade -y

echo "[2/5] Installing Python, Git, and FFmpeg..."
pkg install -y python git ffmpeg

echo "[3/5] Creating Python virtual environment..."
if [ ! -d ".venv" ]; then
  python -m venv .venv
fi
source .venv/bin/activate

echo "[4/5] Installing Python dependencies (Termux prebuilt wheels)..."
pip install --upgrade pip
if ! pip install --prefer-binary --extra-index-url https://termux-user-repository.github.io/pypi/ -r requirements.txt; then
  echo ""
  echo "Fallback: installing Termux precompiled pydantic-core first..."
  pip install --prefer-binary --extra-index-url https://termux-user-repository.github.io/pypi/ pydantic-core
  pip install --prefer-binary -r requirements.txt
fi

echo "[5/5] Creating local .env file (if missing)..."
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Created .env from .env.example (edit it to add optional free API keys)."
fi

mkdir -p storage/projects storage/characters storage/exports storage/audio

echo ""
echo "Setup complete!"
echo "To start Cartoon AI Studio:"
echo "  source .venv/bin/activate"
echo "  uvicorn backend.main:app --host 127.0.0.1 --port 8000"
echo "Then open in your Android browser: http://127.0.0.1:8000"
