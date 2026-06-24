#!/bin/bash
# ═══════════════════════════════════════════════════════════
# Peet Edit Kit — macOS Installer
# Double-click ไฟล์นี้เพื่อติดตั้ง dependencies ทั้งหมด
# ═══════════════════════════════════════════════════════════

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  🎬 Peet Edit Kit — macOS Installer"
echo "═══════════════════════════════════════════════════════"
echo ""

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
KIT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$KIT_DIR"

echo -e "${CYAN}[1/6] Checking system requirements...${NC}"

# Check macOS version
sw_vers -productVersion
echo ""

# Check/install Homebrew
if ! command -v brew &> /dev/null; then
    echo -e "${YELLOW}Homebrew not found. Installing...${NC}"
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

    # Add to PATH for Apple Silicon
    if [[ -f /opt/homebrew/bin/brew ]]; then
        eval "$(/opt/homebrew/bin/brew shellenv)"
        echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
    fi
else
    echo -e "${GREEN}Homebrew: OK${NC}"
fi

# Check/install Python
echo -e "\n${CYAN}[2/6] Checking Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${YELLOW}Python not found. Installing via Homebrew...${NC}"
    brew install python@3.11
else
    PYVER=$(python3 --version 2>&1)
    echo -e "${GREEN}$PYVER${NC}"
fi

# Check/install ffmpeg
echo -e "\n${CYAN}[3/6] Checking ffmpeg...${NC}"
if ! command -v ffmpeg &> /dev/null; then
    echo -e "${YELLOW}ffmpeg not found. Installing via Homebrew...${NC}"
    brew install ffmpeg
else
    FFVER=$(ffmpeg -version 2>&1 | head -1)
    echo -e "${GREEN}$FFVER${NC}"
fi

# Install Python dependencies
echo -e "\n${CYAN}[4/6] Installing Python packages...${NC}"
echo "This may take a few minutes for first-time setup..."
echo ""

pip3 install --upgrade pip

pip3 install \
    whisper-timestamped \
    yt-dlp \
    rembg \
    onnxruntime \
    Pillow \
    librosa \
    soundfile \
    opencv-python-headless \
    requests \
    numpy

echo -e "${GREEN}Python packages installed!${NC}"

# Download Whisper model
echo -e "\n${CYAN}[5/6] Pre-downloading Whisper model (large-v3)...${NC}"
echo "This is ~3GB and needed for Thai transcription."
echo "Press Enter to download now, or Ctrl+C to skip and download later."
read -r

python3 -c "
import whisper_timestamped as whisper
print('Downloading large-v3 model...')
whisper.load_model('large-v3')
print('Model ready!')
" 2>/dev/null || echo -e "${YELLOW}Model download skipped — will download on first use${NC}"

# Verify installation
echo -e "\n${CYAN}[6/6] Verifying installation...${NC}"
echo ""

ALL_OK=true

check_cmd() {
    if command -v "$1" &> /dev/null; then
        echo -e "  ${GREEN}✓${NC} $1"
    else
        echo -e "  ${RED}✗${NC} $1 — not found"
        ALL_OK=false
    fi
}

check_py() {
    if python3 -c "import $1" 2>/dev/null; then
        echo -e "  ${GREEN}✓${NC} $1"
    else
        echo -e "  ${RED}✗${NC} $1 — not installed"
        ALL_OK=false
    fi
}

echo "System tools:"
check_cmd python3
check_cmd ffmpeg
check_cmd ffprobe

echo ""
echo "Python packages:"
check_py whisper_timestamped
check_py yt_dlp
check_py rembg
check_py PIL
check_py librosa
check_py soundfile
check_py cv2
check_py numpy
check_py requests

echo ""
if $ALL_OK; then
    echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}  ✓ Installation complete! All dependencies ready.${NC}"
    echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
else
    echo -e "${YELLOW}═══════════════════════════════════════════════════════${NC}"
    echo -e "${YELLOW}  Some packages are missing. Check errors above.${NC}"
    echo -e "${YELLOW}═══════════════════════════════════════════════════════${NC}"
fi

echo ""
echo "Kit location: $KIT_DIR"
echo ""
echo "Quick start:"
echo "  1. Open your AI agent (Claude Code, Codex, etc.)"
echo "  2. Point it to: $KIT_DIR"
echo "  3. Ask: '/peet-transcribe my_video.mp4'"
echo ""
echo "Read the manual: docs/USER_MANUAL.md"
echo ""

read -p "Press Enter to close..."
