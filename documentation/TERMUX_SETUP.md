# Beginner Guide: Termux & GitHub Setup

Follow these steps one at a time on your Android phone.

## Step 1: Install Termux (from F-Droid, not Play Store)
1. Download **Termux** from F-Droid (`https://f-droid.org`).
2. Open Termux and run:
   ```bash
   pkg update -y && pkg upgrade -y
   pkg install -y python git ffmpeg
   ```

## Step 2: Create a GitHub Repository
1. Go to `https://github.com/new` in your phone browser.
2. Name it `cartoon-ai-studio`.
3. Leave it **Public** (or **Private** if you prefer). Do **not** check "Add a README" if uploading an existing folder.
4. Create a Personal Access Token (Settings → Developer settings → Personal access tokens → Fine-grained or Classic with `repo` permission) for pushing from Termux.

## Step 3: Clone / Initialize Project in Termux
```bash
termux-setup-storage
mkdir -p ~/projects && cd ~/projects
git clone https://github.com/<YOUR_USERNAME>/cartoon-ai-studio.git
cd cartoon-ai-studio
```

## Step 4: Run the Setup Script
```bash
chmod +x setup_termux.sh
./setup_termux.sh
```

## Step 5: Start the Studio
```bash
source .venv/bin/activate
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000` in Chrome or Firefox on your phone.

## Step 6: Save Your Progress to GitHub
```bash
git status            # Check .env is NOT listed!
git add .
git commit -m "Phase 1: Cartoon AI Studio MVP foundation"
git push origin main
```

> **Never commit `.env` or API keys!** The included `.gitignore` already blocks `.env` and `storage/`.
