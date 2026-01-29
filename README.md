# Video Tools

Python scripts for downloading videos and transcribing them to text using GPU acceleration.

## Requirements

- Python 3.8+
- FFmpeg (system dependency)
- NVIDIA GPU with CUDA support (for GPU-accelerated transcription)

## Installation

### Option A: Automated Setup (Recommended)

Run the setup script which installs Miniconda (if needed) and creates the conda environment:

```bash
cd ~/video-tools
./setup.sh
```

After installation, activate the environment:

```bash
conda activate video-tools
```

### Option B: Manual Conda Setup

If you already have conda installed:

```bash
cd ~/video-tools
conda env create -f environment.yml
conda activate video-tools
```

### Option C: Manual pip Installation

If you prefer pip (requires Python 3.8+ and pip installed):

```bash
# Install FFmpeg first
sudo apt install ffmpeg

# Install Python dependencies
pip install -r requirements.txt

# Install PyTorch with CUDA support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124
```

## Scripts

### 1. download_video.py - Video Downloader

Downloads videos from URLs (YouTube, Vimeo, and many other platforms) using yt-dlp.

**Usage:**

```bash
# Download as MP4 (default)
python download_video.py https://www.youtube.com/watch?v=VIDEO_ID

# Download as AVI
python download_video.py -f avi https://www.youtube.com/watch?v=VIDEO_ID

# Specify output directory
python download_video.py -o ~/Videos https://www.youtube.com/watch?v=VIDEO_ID

# Custom filename
python download_video.py -n my_video https://www.youtube.com/watch?v=VIDEO_ID
```

**Options:**

| Option | Description |
|--------|-------------|
| `-o, --output-dir` | Output directory (default: current directory) |
| `-f, --format` | Output format: `mp4` or `avi` (default: mp4) |
| `-n, --name` | Custom output filename (without extension) |

### 2. transcribe_video.py - Video/Audio Transcription

Transcribes video or audio files to text using OpenAI Whisper with GPU acceleration.

**Usage:**

```bash
# Basic transcription (uses 'medium' model)
python transcribe_video.py video.mp4

# Use larger model for better accuracy
python transcribe_video.py -m large-v3 video.mp4

# Output as SRT subtitles
python transcribe_video.py -f srt video.mp4

# Translate to English
python transcribe_video.py --translate video.mp4

# Specify source language
python transcribe_video.py -l ja video.mp4

# Check GPU status
python transcribe_video.py --check-gpu

# List available models
python transcribe_video.py --list-models
```

**Options:**

| Option | Description |
|--------|-------------|
| `-o, --output` | Output transcript file |
| `-m, --model` | Whisper model: `tiny`, `base`, `small`, `medium`, `large`, `large-v2`, `large-v3` |
| `-l, --language` | Source language code (auto-detect if not specified) |
| `-f, --format` | Output format: `txt`, `srt`, `vtt`, `json` |
| `--translate` | Translate to English instead of transcribe |
| `-v, --verbose` | Print transcription progress |
| `--check-gpu` | Check GPU/CUDA availability |
| `--list-models` | List available Whisper models |

**Model Recommendations:**

| Model | Parameters | Speed | Accuracy | VRAM Required |
|-------|------------|-------|----------|---------------|
| tiny | 39M | Fastest | Low | ~1 GB |
| base | 74M | Fast | Basic | ~1 GB |
| small | 244M | Medium | Good | ~2 GB |
| medium | 769M | Slow | Better | ~5 GB |
| large-v3 | 1550M | Slowest | Best | ~10 GB |

## Example Workflow

Download a video and transcribe it:

```bash
# Download video
python download_video.py -o ~/Videos https://www.youtube.com/watch?v=VIDEO_ID

# Transcribe to text
python transcribe_video.py ~/Videos/video_title.mp4

# Or generate subtitles
python transcribe_video.py -f srt ~/Videos/video_title.mp4
```

## GPU Acceleration

The transcription script automatically detects and uses your NVIDIA GPU for faster processing. To verify GPU detection:

```bash
python transcribe_video.py --check-gpu
```

Expected output for your system:
```
GPU detected: NVIDIA RTX PRO 1000 Blackwell
GPU memory: X.X GB
CUDA version: 13.0
```
