# peet-transcribe

Transcribe วิดีโอ/เสียง + สร้าง caption ภาษาไทย พร้อม karaoke highlight

## Usage

```
/peet-transcribe <input> [options]
```

### Input formats
- ไฟล์ local: `.mp4`, `.mov`, `.mkv`, `.mp3`, `.wav`, `.m4a`
- URL: YouTube, TikTok (ดาวน์โหลดอัตโนมัติผ่าน yt-dlp)

### Options
- `--lang th` (default: auto-detect, ถ้าไทยให้ใช้ th)
- `--model large-v3` (default: large-v3 สำหรับภาษาไทย)
- `--karaoke` — สร้าง .ass subtitle แบบ karaoke highlight
- `--word-level` — timestamp ระดับคำ (default: on)
- `--translate` — แปลเป็นอังกฤษด้วย
- `--srt-only` — export แค่ .srt

## Workflow

1. **ตรวจ input** — ถ้าเป็น URL ให้ดาวน์โหลดด้วย yt-dlp ก่อน
2. **แยกเสียง** — ใช้ ffmpeg แยก audio track เป็น WAV 16kHz mono
3. **Transcribe** — ใช้ whisper-timestamped กับ model ที่เลือก
4. **สร้าง output** ทั้ง 3 format:
   - `.txt` — plain text transcript
   - `.srt` — subtitle พร้อม timestamp
   - `.json` — word-level timestamp data
5. **Karaoke** (ถ้าเปิด) — สร้าง `.ass` subtitle ที่ highlight ทีละคำ
6. **Save** ไปที่ `output/transcripts/` และ `output/captions/`

## Implementation

เรียก script: `scripts/transcribe.py`

```bash
python scripts/transcribe.py \
  --input "<file_or_url>" \
  --lang th \
  --model large-v3 \
  --karaoke \
  --output-dir output/transcripts
```

## Output Files

```
output/transcripts/{name}_transcript.txt
output/transcripts/{name}_transcript.json
output/captions/{name}.srt
output/captions/{name}_karaoke.ass
```

## Agent Instructions

เมื่อ user ขอ transcribe:

1. ตรวจว่า input เป็นไฟล์หรือ URL
2. ถ้าเป็น URL → run `yt-dlp -x --audio-format wav -o "output/transcripts/%(title)s.%(ext)s" "<url>"` ก่อน
3. Run `python scripts/transcribe.py` ด้วย parameter ที่เหมาะสม
4. แสดง summary: จำนวนคำ, ความยาว, ภาษาที่ตรวจพบ
5. ถามว่าต้องการแก้ไข transcript หรือไม่
6. ถ้า user ต้องการ karaoke → ตรวจว่า .ass ถูกสร้างแล้ว

## Dependencies
- whisper-timestamped
- yt-dlp
- ffmpeg
