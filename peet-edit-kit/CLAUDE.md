# Peet Edit Kit — Agent Video Workflow Toolkit

> Workflow kit สำหรับงานวิดีโอสั้น ใช้ร่วมกับ AI agent (Claude Code, Codex, Gemini CLI, OpenCode ฯลฯ)

## Quick Start

```bash
# macOS
double-click installers/install-mac.command

# Windows
double-click installers/install-win.bat

# หรือติดตั้งเอง
pip install whisper-timestamped yt-dlp rembg onnxruntime pillow librosa soundfile opencv-python-headless
brew install ffmpeg  # macOS
# Windows: choco install ffmpeg
```

## Skills (10 ตัว)

| Skill | คำสั่ง | หน้าที่ |
|-------|--------|---------|
| peet-director | `/peet-director <file>` | **Sub-agent ตัวกำกับ** — รับคลิปยาว วิเคราะห์ ถามโทน ตัดรวมให้หมด |
| peet-transcribe | `/peet-transcribe <file-or-url>` | ถอดเสียง + caption ภาษาไทย + karaoke highlight |
| peet-clean-cut | `/peet-clean-cut <file>` | ตัดเงียบ, rough cut, export MP4 |
| peet-analyze | `/peet-analyze <file>` | วิเคราะห์ footage: scene detect, motion, on-screen text |
| peet-tone | `/peet-tone <file> --mood <mood>` | ตัดตามโทน/แนว: ตลก เศร้า hype dramatic chill horror เทรนด์ TikTok meme cinematic สอน |
| peet-transfer | `/peet-transfer <file> --mode <mode>` | จัดการ/ส่งไฟล์ใหญ่ (>100MB, 1GB+): compress, proxy, split, upload ฟรี |
| peet-capcut | `/peet-capcut <action>` | เตรียมงานเข้า CapCut Desktop |
| peet-video-handoff | `/peet-video-handoff <action>` | บันทึก/ใช้ซ้ำ pattern งานตัด |
| peet-cutout | `/peet-cutout <file>` | ลบพื้นหลัง → cutout โปร่งใส |
| peet-find-assets | `/peet-find-assets <query>` | หา SFX / เพลง / meme จากแหล่งฟรี |

### peet-transfer — ส่งไฟล์ใหญ่

เมื่อ user มีไฟล์ใหญ่เกิน 100MB หรือ 1GB+ ที่ต้องส่ง/แชร์:
- `compress` — บีบอัดให้ได้ขนาดเป้าหมาย (2-pass, h265)
- `proxy` — สร้างไฟล์เล็กสำหรับตัดต่อ แล้ว relink ของจริงตอน export
- `split` — แบ่งเป็นชิ้น ≤ ขนาดที่กำหนด + สคริปต์ rejoin (mac/win)
- `upload` — อัปโหลด GoFile/transfer.sh/litterbox ฟรี ได้ลิงก์ (รองรับ 1GB+)

เริ่มด้วย `--mode info` เพื่อดูขนาดไฟล์ + คำแนะนำเสมอ

### peet-director — ตัวกำกับอัตโนมัติ

เมื่อ user ส่งคลิปมาโดยไม่ระบุรายละเอียด ให้ใช้ peet-director:
1. วิเคราะห์ footage อัตโนมัติ
2. ถาม user 3 คำถาม: อยากได้สั้น/ยาว? โทนไหน? Platform ไหน?
3. วางแผน pipeline ทั้งหมด
4. Execute ทุก step ให้ — transcribe → cut → tone → sfx → capcut
5. ถ้าหลายคลิป → ถามว่ารวมหรือแยก

ตัวอย่าง: user พิมพ์ "ตัดคลิปนี้ให้หน่อย" → ใช้ director ถาม mood แล้วจัดการให้

## Tone/Mood Presets (12 แนว)

| Mood | ลักษณะ |
|------|--------|
| `funny` | ตลก จังหวะเร็ว zoom SFX เยอะ |
| `sad` | เศร้า ช้า fade เพลงอ่อน |
| `hype` | มันส์ ตัดเร็วมาก bass drop flash |
| `dramatic` | ดราม่า pause ยาว tension |
| `chill` | สบาย lo-fi ตัดช้า pastel |
| `horror` | สยอง เงียบ→ดัง glitch dark |
| `motivational` | สร้างแรงบันดาลใจ build-up epic |
| `trend-tiktok` | เทรนด์ TikTok hook 1วิ ตัดจังหวะ |
| `trend-meme` | meme insert มุก vine boom |
| `asmr` | เบา เน้นเสียง minimal |
| `cinematic` | หนัง letterbox color grade |
| `educational` | สอน highlight keyword clean |

## Output Structure

```
output/
├── transcripts/   ← ไฟล์ .txt .srt .json จาก transcribe
├── captions/      ← .srt .ass (karaoke) จาก transcribe
├── cuts/          ← MP4 ที่ตัดแล้วจาก clean-cut
├── cutouts/       ← PNG/MOV โปร่งใสจาก cutout
├── assets/        ← SFX, เพลง, meme ที่โหลดมา
├── analysis/      ← JSON report จาก analyze
└── capcut-ready/  ← ไฟล์ที่เตรียมเข้า CapCut
```

## SFX Pack

`sfx-pack/` มี placeholder สำหรับ sound effect 7 หมวด — ใช้ `/peet-find-assets` เพื่อเติมไฟล์จริง หรือวางไฟล์เองได้เลย

## Dependencies

- Python 3.10+
- ffmpeg (ต้องอยู่ใน PATH)
- whisper-timestamped (transcribe)
- yt-dlp (download YouTube/TikTok)
- rembg + onnxruntime (background removal)
- librosa + soundfile (audio analysis)
- opencv-python-headless (motion detect, scene detect, OCR prep)
- pillow (image processing)

## Conventions

- ทุก output ลงใน `output/` subdirectory ที่เหมาะสม
- ชื่อไฟล์ output: `{source_name}_{timestamp}_{type}.{ext}`
- Transcripts เก็บทั้ง .txt (plain), .srt (subtitle), .json (word-level)
- Captions .ass รองรับ karaoke highlight
- Analysis report เป็น JSON อ่านง่ายสำหรับ agent
- Templates เก็บ pattern งานตัดที่ save ไว้ใช้ซ้ำ
