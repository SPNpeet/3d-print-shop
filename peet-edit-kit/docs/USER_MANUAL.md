# Peet Edit Kit — User Manual

## คู่มือการใช้งาน สำหรับงานวิดีโอสั้นร่วมกับ AI Agent

---

## สารบัญ

1. [ภาพรวม](#ภาพรวม)
2. [การติดตั้ง](#การติดตั้ง)
3. [เริ่มต้นใช้งาน](#เริ่มต้นใช้งาน)
4. [Skills ทั้ง 7 ตัว](#skills-ทั้ง-7-ตัว)
5. [Workflow ตัวอย่าง](#workflow-ตัวอย่าง)
6. [การใช้งานกับ CapCut Desktop](#การใช้งานกับ-capcut-desktop)
7. [SFX Pack](#sfx-pack)
8. [Templates & Handoff](#templates--handoff)
9. [FAQ](#faq)
10. [Troubleshooting](#troubleshooting)

---

## ภาพรวม

Peet Edit Kit เป็น **workflow toolkit** สำหรับงานวิดีโอสั้น ออกแบบมาให้ใช้ร่วมกับ **AI agent** เช่น:

- **Claude Code** (Anthropic)
- **Codex CLI** (OpenAI)
- **Gemini CLI** (Google)
- **OpenCode**
- **Aider**
- หรือ agent ตัวอื่นที่อ่าน project instructions / skills ได้

### ทำอะไรได้บ้าง

| ความสามารถ | Skill |
|-----------|-------|
| ถอดเสียงภาษาไทย + karaoke caption | `peet-transcribe` |
| ตัดช่วงเงียบ + rough cut | `peet-clean-cut` |
| วิเคราะห์ footage (scene, motion, text, audio) | `peet-analyze` |
| ลบพื้นหลัง → cutout โปร่งใส | `peet-cutout` |
| หา SFX / เพลง / meme ฟรี | `peet-find-assets` |
| เตรียมงานเข้า CapCut Desktop | `peet-capcut` |
| บันทึก/ใช้ซ้ำ pattern งานตัด | `peet-video-handoff` |

### สิ่งที่ Kit นี้ **ไม่ใช่**

- ไม่ใช่แอปกดปุ่มเดียวจบ
- ไม่ใช่ video editor (ใช้ร่วมกับ CapCut Desktop หรือ editor อื่น)
- ไม่ใช่ GUI app — เป็น **workflow kit สำหรับ AI agent**

---

## การติดตั้ง

### macOS

1. Double-click `installers/install-mac.command`
2. รอจนเสร็จ (5-15 นาที ขึ้นกับ internet)
3. Done!

### Windows

1. Double-click `installers/install-win.bat`
2. อาจต้อง "Run as Administrator" ถ้า install ไม่ผ่าน
3. รอจนเสร็จ
4. Done!

### Manual Install

```bash
# 1. Install ffmpeg
# macOS:
brew install ffmpeg
# Windows:
winget install ffmpeg
# Linux:
sudo apt install ffmpeg

# 2. Install Python packages
pip install whisper-timestamped yt-dlp rembg onnxruntime \
    Pillow librosa soundfile opencv-python-headless requests numpy
```

### Requirements

| Requirement | Minimum | Recommended |
|------------|---------|-------------|
| OS | macOS 12+ / Windows 10+ | macOS 14+ / Windows 11 |
| Python | 3.10 | 3.11+ |
| RAM | 8 GB | 16 GB+ |
| Storage | 5 GB (สำหรับ model) | 10 GB+ |
| GPU | ไม่จำเป็น | NVIDIA GPU (เร็วขึ้นมาก) |

---

## เริ่มต้นใช้งาน

### Step 1: เปิด Agent

```bash
# Claude Code
cd peet-edit-kit
claude

# Codex
cd peet-edit-kit
codex

# หรือ agent อื่นที่อ่าน CLAUDE.md ได้
```

### Step 2: ใช้ Skill

พิมพ์คำสั่งใน agent:

```
ช่วย transcribe วิดีโอ video.mp4 เป็นภาษาไทย
```

หรือใช้ skill โดยตรง:

```
/peet-transcribe video.mp4 --lang th --karaoke
```

### Step 3: ดู Output

ทุก output จะอยู่ใน `output/` directory:

```
output/
├── transcripts/   ← transcript files
├── captions/      ← subtitle files
├── cuts/          ← ตัดแล้ว
├── cutouts/       ← ลบพื้นหลังแล้ว
├── assets/        ← SFX/music/meme ที่โหลดมา
├── analysis/      ← analysis reports
└── capcut-ready/  ← ไฟล์พร้อมเข้า CapCut
```

---

## Skills ทั้ง 7 ตัว

### 1. peet-transcribe

**ถอดเสียง + caption ภาษาไทย + karaoke highlight**

```bash
# Basic transcribe
/peet-transcribe video.mp4

# ภาษาไทย + karaoke
/peet-transcribe video.mp4 --lang th --karaoke

# จาก YouTube
/peet-transcribe https://youtube.com/watch?v=xxx --lang th

# จาก TikTok
/peet-transcribe https://tiktok.com/@user/video/xxx
```

Output:
- `output/transcripts/{name}_transcript.txt` — plain text
- `output/transcripts/{name}_transcript.json` — word-level timestamps
- `output/captions/{name}.srt` — subtitle
- `output/captions/{name}_karaoke.ass` — karaoke highlight

### 2. peet-clean-cut

**ตัดช่วงเงียบ + rough cut**

```bash
# ตัดเงียบ
/peet-clean-cut video.mp4

# ปรับ threshold
/peet-clean-cut video.mp4 --silence-threshold -30 --padding 0.15

# Rough cut (ต้อง transcribe ก่อน)
/peet-clean-cut video.mp4 --rough-cut --transcript output/transcripts/video_transcript.json

# Preview ก่อนตัด
/peet-clean-cut video.mp4 --preview
```

### 3. peet-analyze

**วิเคราะห์ footage ก่อนตัด**

```bash
# Full analysis
/peet-analyze video.mp4

# เฉพาะ scene detection
/peet-analyze video.mp4 --scenes

# เฉพาะ audio
/peet-analyze video.mp4 --audio

# พร้อม thumbnails
/peet-analyze video.mp4 --full --thumbnails
```

### 4. peet-cutout

**ลบพื้นหลัง → cutout โปร่งใส**

```bash
# ภาพ
/peet-cutout photo.jpg

# คน (ลบพื้นหลัง)
/peet-cutout person.jpg --type person --edge-refine

# วิดีโอ (ใช้เวลานาน)
/peet-cutout video.mp4 --video-out --type person

# แค่ช่วงสั้น
/peet-cutout video.mp4 --video-out --start 5 --end 15

# Batch
/peet-cutout photos/ --batch
```

### 5. peet-find-assets

**หา SFX / เพลง / meme ฟรี**

```bash
# หา SFX
/peet-find-assets "whoosh transition" --type sfx

# หาเพลง
/peet-find-assets "upbeat lo-fi" --type music --duration 60-120

# หา meme
/peet-find-assets "surprised face" --type meme

# โหลดเลย
/peet-find-assets "pop notification" --type sfx --download

# เฉพาะ CC0
/peet-find-assets "swoosh" --type sfx --license cc0
```

### 6. peet-capcut

**เตรียมงานเข้า CapCut Desktop**

```bash
# เตรียมทุกอย่าง
/peet-capcut prepare --input video.mp4 --srt output/captions/video.srt

# จัด SFX ตามจังหวะตัด
/peet-capcut sfx-layout --cutlist output/cuts/video_cutlist.json

# สร้าง project template
/peet-capcut project-template --name "my-reel" --ratio 9:16
```

### 7. peet-video-handoff

**บันทึก/ใช้ซ้ำ pattern งานตัด**

```bash
# ดู templates ที่มี
/peet-video-handoff list

# ใช้ template
/peet-video-handoff apply --template talking-head-thai --input new_video.mp4

# บันทึก template ใหม่
/peet-video-handoff save --name "my-workflow" --description "งานตัดประจำ"
```

---

## Workflow ตัวอย่าง

### Workflow 1: งาน Talking Head ภาษาไทย → TikTok

```
1. /peet-transcribe video.mp4 --lang th --karaoke
2. /peet-analyze video.mp4 --full
3. /peet-clean-cut video.mp4 --rough-cut --transcript output/transcripts/video_transcript.json
4. /peet-find-assets "whoosh pop notification" --type sfx --download
5. /peet-capcut prepare --input output/cuts/video_clean.mp4 --srt output/captions/video.srt --sfx-dir sfx-pack/
6. เปิด CapCut → ทำตาม output/capcut-ready/_import_guide.txt
```

### Workflow 2: Product Review + Cutout

```
1. /peet-analyze review.mp4 --full
2. /peet-transcribe review.mp4 --lang th
3. /peet-cutout product_photo.jpg --type object --edge-refine
4. /peet-clean-cut review.mp4
5. /peet-capcut prepare --input output/cuts/review_clean.mp4
```

### Workflow 3: ข้อความหลังตัว (Viral Style)

```
1. /peet-cutout video.mp4 --video-out --type person --start 0 --end 10
2. เปิด CapCut:
   - Track V1: original video
   - Track V2: text layer ("ข้อความที่ต้องการ")
   - Track V3: cutout MOV (เหนือ text)
   → ข้อความจะโผล่ "หลังตัว" person
```

---

## การใช้งานกับ CapCut Desktop

### Recommended Settings

| Setting | TikTok/Reels | YouTube |
|---------|-------------|---------|
| Resolution | 1080x1920 | 1920x1080 |
| FPS | 30 | 30 |
| Ratio | 9:16 | 16:9 |
| Bitrate | 15-20 Mbps | 20-30 Mbps |
| Audio | AAC 192kbps | AAC 256kbps |

### Import Order (สำคัญ)

1. Video files → V1 track
2. Captions (SRT) → Auto Captions
3. Audio/SFX → A2 track
4. Overlays/Cutouts → V2 track

### Caption Style Tips

- ใช้ CapCut Auto Caption สำหรับ style สวย ๆ
- Import .srt เป็น base → ปรับ style ใน CapCut
- Karaoke style: ดู timing จาก .ass file → ทำ manual highlight ใน CapCut

---

## SFX Pack

`sfx-pack/` มี 7 หมวดหมู่:

| หมวด | ใช้ตอนไหน |
|------|----------|
| whoosh | transition ระหว่าง scene |
| pop | text popup, element ปรากฏ |
| transition | cut ระหว่าง shot |
| notification | alert, ding, bell |
| glitch | error effect, digital glitch |
| ui | click, tap, toggle |
| ambient | room tone, background |

เติมไฟล์จริงด้วย:
```
/peet-find-assets "whoosh" --type sfx --download --category whoosh
```

---

## Templates & Handoff

### Built-in Templates

1. **talking-head-thai** — พูดภาษาไทย → ตัดเงียบ → caption → SFX → CapCut
2. **vlog-cut** — vlog หลาย scene → analyze → rough cut
3. **product-review** — review สินค้า → cutout → overlay

### สร้าง Template เอง

บอก agent:
```
ช่วย save workflow ที่เพิ่งทำเป็น template ชื่อ "my-daily-reel"
```

### แชร์ Template

```
/peet-video-handoff export --template my-daily-reel
→ ได้ JSON file แชร์ให้คนอื่นได้
```

---

## FAQ

**Q: ต้องมี GPU ไหม?**
A: ไม่จำเป็น แต่ถ้ามี NVIDIA GPU จะเร็วขึ้นมาก (โดยเฉพาะ transcribe + cutout)

**Q: ใช้กับ agent ตัวอื่นนอกจาก Claude Code ได้ไหม?**
A: ได้ ทุก agent ที่อ่าน markdown instructions ได้ (Codex, Gemini CLI, Aider, ฯลฯ)

**Q: Transcribe ภาษาอื่นได้ไหม?**
A: ได้ ใช้ `--lang en` สำหรับอังกฤษ, `--lang ja` สำหรับญี่ปุ่น, ฯลฯ (รองรับ 99 ภาษา)

**Q: Video cutout ช้ามาก?**
A: ปกติสำหรับ CPU ลอง: ใช้ `--start` `--end` ทำแค่ช่วงสั้น, ลด FPS ด้วย `--fps 15`

**Q: CapCut อ่าน .ass (karaoke) ได้เลยไหม?**
A: CapCut ไม่รองรับ .ass โดยตรง — ใช้ .srt import แล้วปรับ style ใน CapCut, ดู timing จาก .ass file

---

## ไฟล์ใหญ่ (เกิน 100MB / 1GB+)

ไฟล์วิดีโอดิบมักใหญ่มากจนส่งทาง chat/email ไม่ได้ ใช้ `peet-transfer` ช่วย:

### ดูขนาด + คำแนะนำก่อน
```
/peet-transfer big_video.mp4 --mode info
```

### บีบอัดให้ส่งได้ (เช่น เหลือ ≤100MB)
```
/peet-transfer big_video.mp4 --mode compress --target-size 100 --codec h265 --two-pass
```
คำนวณ bitrate จากความยาว → ได้ขนาดใกล้เป้าหมายโดยคุณภาพดีสุด

### แบ่งเป็นชิ้น (สำหรับ email หรือปลายทางจำกัดขนาด)
```
/peet-transfer big_video.mp4 --mode split --chunk-size 24
```
ได้ไฟล์ `.part` หลายชิ้น + สคริปต์ `_rejoin.sh` (mac) / `_rejoin.bat` (windows) ส่งไปด้วยกัน ปลายทางรันสคริปต์รวมกลับ

### อัปโหลด cloud ฟรี → ได้ลิงก์ (รองรับ 1GB+)
```
/peet-transfer big_video.mp4 --mode upload --service auto
```
| Service | Max | อายุลิงก์ |
|---------|-----|----------|
| GoFile | ไม่จำกัด* | จนกว่าไม่มีคนโหลด |
| transfer.sh | 10 GB | 14 วัน |
| Litterbox | 1 GB | 1h-3d |

⚠ ไฟล์ถูกอัปขึ้นเซิร์ฟเวอร์สาธารณะ — อย่าอัปเนื้อหาส่วนตัว/ลับ (ถ้าลับให้ใช้ compress+split แทน)

### ตัดต่อไฟล์ใหญ่ในเครื่อง (ไม่ต้องส่ง)
```
/peet-transfer big_video.mp4 --mode proxy
```
สร้างไฟล์ 720p เล็กไว้ตัดใน CapCut → ตอน export relink ไฟล์ต้นฉบับ full quality

### เลือกวิธีไหนดี?

| สถานการณ์ | วิธี |
|-----------|------|
| ไฟล์ > 1GB ส่งให้คนอื่น | `upload` (GoFile) |
| ส่งทาง chat (≤100MB) | `compress --target-size 100` |
| Email จำกัด 25MB | `split --chunk-size 24` |
| แค่ตัดต่อในเครื่อง | `proxy` |
| คงคุณภาพเต็มแต่เล็กลง | `compress --codec h265 --two-pass` |

> หมายเหตุ: ไฟล์ใน `output/` ถูก gitignore ไว้แล้ว ไม่ commit เข้า git (GitHub จำกัด 100MB/ไฟล์)

---

## Troubleshooting

### "ffmpeg not found"
```bash
# macOS
brew install ffmpeg

# Windows
winget install ffmpeg
# หรือ choco install ffmpeg
```

### "No module named 'whisper_timestamped'"
```bash
pip install whisper-timestamped
```

### "CUDA out of memory" (GPU)
ใช้ model เล็กลง: `--model medium` แทน `--model large-v3`

### "rembg ช้ามาก"
ปกติสำหรับ CPU — ติดตั้ง GPU support:
```bash
pip install onnxruntime-gpu  # ต้องมี CUDA
```

### Installer ไม่ทำงาน (macOS)
```bash
chmod +x installers/install-mac.command
```

### Installer ไม่ทำงาน (Windows)
คลิกขวา → "Run as Administrator"

---

*Peet Edit Kit — Made for creators who work with AI*
