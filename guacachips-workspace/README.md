# Guacachips Workspace

This workspace contains custom scripts and reference files separate from the upstream neutts-air repository. This allows pulling updates from the original repo without merge conflicts.

## Structure

```
guacachips-workspace/
├── scripts/
│   ├── encode_reference.py    # Create .pt files from audio
│   └── generate_audio.py      # Generate audio using .pt files
├── references/                # Your voice reference files (gitignored)
│   ├── myvoice.mp3
│   ├── myvoice.txt
│   └── myvoice.pt
└── output/                    # Generated audio files
```

## Setup

1. Install workspace dependencies:
```bash
cd guacachips-workspace
pip install -r requirements.txt
```

2. Add your voice reference files to `references/`:
   - Audio file: `myvoice.mp3` (or .wav)
   - Text transcript: `myvoice.txt` (what's said in the audio)

3. The `references/` folder is gitignored to keep your voice data private.

## Usage

### 1. Encode Reference Audio (One-time setup)

Convert audio to `.pt` file for faster generation:

```bash
cd guacachips-workspace/scripts
python encode_reference.py --ref_audio ../references/myvoice.mp3
```

This creates `myvoice.pt` in the same folder as the audio file.

### 2. Generate Audio

**Two modes available:**

#### Server Mode (Recommended - Fast ⚡)

Load models once, generate multiple times quickly (~5-8s per generation):

```bash
cd guacachips-workspace/scripts

# Start server (takes 30-45s to load models)
./start_server.sh

# Generate audio (fast! ~5-8s)
python generate_client.py \
    --text "Your text here" \
    --ref_codes ../references/myvoice.pt \
    --ref_text ../references/myvoice.txt \
    --output ../output/generated.wav

# Stop server when done
./stop_server.sh
```

**Benefits:**
- ✅ Fast generation after startup (~5-8s instead of 30-45s)
- ✅ Generate multiple audios without reloading models
- ✅ Uses ~5GB RAM while running

#### Standalone Mode (Simple)

No server needed, but slower (~30-45s per generation):

```bash
cd guacachips-workspace/scripts
python generate_audio.py \
    --text "Your text here" \
    --ref_codes ../references/myvoice.pt \
    --ref_text ../references/myvoice.txt \
    --output ../output/generated.wav
```

**Use when:**
- One-off generation
- Don't want server running
- Limited RAM available

## Adding New Voices

1. Place audio file in `references/` (e.g., `voice2.mp3`)
2. Create matching text file with transcript (e.g., `voice2.txt`)
3. Encode it: `python scripts/encode_reference.py --ref_audio references/voice2.mp3`
4. Generate: Use the new `.pt` and `.txt` files with `generate_audio.py`

## Git Workflow

```bash
# Pull upstream updates from original neuphonic repo
git fetch upstream
git merge upstream/main

# Push your workspace changes to your fork
git add guacachips-workspace/
git commit -m "Update workspace scripts"
git push origin main
```

## Benefits of This Structure

- ✅ Pull upstream updates without conflicts
- ✅ Keep custom code organized
- ✅ Easy to backup your voices and scripts
- ✅ Reference files stay private (gitignored)
- ✅ Clear separation of concerns
