# Peet Edit Kit — Requirements & Installation Guide

## System Requirements

### Minimum
- **OS**: macOS 12 (Monterey) / Windows 10 / Ubuntu 20.04+
- **Python**: 3.10+
- **RAM**: 8 GB
- **Storage**: 5 GB (สำหรับ Whisper model + dependencies)
- **Internet**: จำเป็นสำหรับติดตั้ง + ดาวน์โหลด model ครั้งแรก

### Recommended
- **OS**: macOS 14+ / Windows 11
- **Python**: 3.11+
- **RAM**: 16 GB+
- **GPU**: NVIDIA GPU with CUDA 11.8+ (สำหรับ transcribe/cutout เร็ว)
- **Storage**: 10 GB+

## Dependencies

### System Tools

| Tool | Version | Purpose | Install |
|------|---------|---------|---------|
| Python | 3.10+ | Runtime | python.org |
| ffmpeg | 6.0+ | Audio/video processing | brew/winget/apt |
| ffprobe | (มากับ ffmpeg) | Media analysis | (มากับ ffmpeg) |

### Python Packages

| Package | Version | Purpose | Size |
|---------|---------|---------|------|
| whisper-timestamped | latest | Thai transcription + word timestamps | ~50 MB + model ~3 GB |
| yt-dlp | latest | Download YouTube/TikTok | ~15 MB |
| rembg | latest | Background removal | ~30 MB + model ~170 MB |
| onnxruntime | latest | ML inference | ~100 MB |
| Pillow | latest | Image processing | ~5 MB |
| librosa | latest | Audio analysis | ~20 MB |
| soundfile | latest | Audio I/O | ~5 MB |
| opencv-python-headless | latest | Video/image processing | ~50 MB |
| requests | latest | HTTP downloads | ~1 MB |
| numpy | latest | Numerical operations | ~30 MB |

### Optional

| Package | Purpose |
|---------|---------|
| onnxruntime-gpu | GPU acceleration (ต้อง CUDA) |
| torch + cuda | GPU acceleration สำหรับ Whisper |

## Installation

### Option 1: Double-Click Installer (Recommended)

**macOS:**
```
Double-click: installers/install-mac.command
```

**Windows:**
```
Double-click: installers/install-win.bat
```

### Option 2: Manual Install

```bash
# 1. Install system tools
# macOS
brew install python@3.11 ffmpeg

# Windows
winget install Python.Python.3.11
winget install Gyan.FFmpeg

# Linux
sudo apt update && sudo apt install python3 python3-pip ffmpeg

# 2. Install Python packages
pip install whisper-timestamped yt-dlp rembg onnxruntime \
    Pillow librosa soundfile opencv-python-headless requests numpy

# 3. (Optional) Pre-download Whisper model
python -c "import whisper_timestamped as whisper; whisper.load_model('large-v3')"

# 4. (Optional) GPU support
pip install onnxruntime-gpu  # NVIDIA CUDA
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Option 3: Virtual Environment

```bash
cd peet-edit-kit
python -m venv .venv

# macOS/Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

## Verification

ตรวจสอบว่าติดตั้งครบ:

```bash
# System tools
python3 --version
ffmpeg -version
ffprobe -version

# Python packages
python3 -c "
import whisper_timestamped; print('whisper: OK')
import yt_dlp; print('yt-dlp: OK')
import rembg; print('rembg: OK')
from PIL import Image; print('Pillow: OK')
import librosa; print('librosa: OK')
import soundfile; print('soundfile: OK')
import cv2; print('opencv: OK')
import numpy; print('numpy: OK')
import requests; print('requests: OK')
print('All OK!')
"
```

## Optional API Keys

บาง feature ต้องการ API key ฟรี (ไม่บังคับ):

| Service | Purpose | Get Key |
|---------|---------|---------|
| Freesound | SFX search/download | freesound.org/apiv2/apply |
| Tenor | Meme GIF search | tenor.com/developer/keyregistration |

ตั้งค่า:
```bash
# macOS/Linux — เพิ่มใน ~/.zshrc หรือ ~/.bashrc
export FREESOUND_API_KEY="your_key"
export TENOR_API_KEY="your_key"

# Windows — ตั้งใน System Environment Variables
# หรือ: setx FREESOUND_API_KEY "your_key"
```

## Disk Space

| Component | Size |
|-----------|------|
| Kit files | ~500 KB |
| Python packages | ~300 MB |
| Whisper large-v3 model | ~3 GB |
| rembg u2net model | ~170 MB |
| **Total** | **~3.5 GB** |
