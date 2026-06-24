# peet-clean-cut

ตัดช่วงเงียบ (silence removal) และ rough cut สำหรับงานพูด — export เป็น MP4

## Usage

```
/peet-clean-cut <input> [options]
```

### Options
- `--silence-threshold -35` — dB threshold สำหรับตรวจเงียบ (default: -35)
- `--min-silence 0.5` — ความยาวขั้นต่ำของช่วงเงียบ (วินาที)
- `--padding 0.1` — เว้นระยะก่อน/หลังตัด (วินาที)
- `--rough-cut` — ตัด take ซ้ำ/พูดผิดออก (ใช้ transcript)
- `--speed 1.0` — ปรับความเร็ว output
- `--format mp4` — format output (mp4/mov/mkv)
- `--quality high` — preset quality (low/medium/high/lossless)
- `--preview` — สร้าง preview timeline ก่อนตัดจริง

## Workflow

### Silence Removal
1. **วิเคราะห์ audio** — ใช้ ffmpeg + librosa หาช่วงเงียบ
2. **สร้าง cut list** — รายการ segment ที่จะเก็บ (JSON)
3. **Preview** (optional) — แสดง timeline ให้ user ตรวจก่อน
4. **Export** — ใช้ ffmpeg concat segments → MP4

### Rough Cut (ตัด take ซ้ำ)
1. **ต้องมี transcript** — ถ้าไม่มี ให้ run `/peet-transcribe` ก่อน
2. **วิเคราะห์ transcript** — หาประโยคที่พูดซ้ำ/ไม่สมบูรณ์
3. **เลือก best take** — เก็บ take ที่ยาวที่สุด/ชัดที่สุด
4. **สร้าง cut list** — รวมกับ silence removal
5. **Export** — เหมือนข้างบน

## Implementation

```bash
# Silence removal
python scripts/clean_cut.py \
  --input "video.mp4" \
  --silence-threshold -35 \
  --min-silence 0.5 \
  --padding 0.1 \
  --output-dir output/cuts

# Rough cut (ต้องมี transcript)
python scripts/clean_cut.py \
  --input "video.mp4" \
  --rough-cut \
  --transcript "output/transcripts/video_transcript.json" \
  --output-dir output/cuts
```

## Output Files

```
output/cuts/{name}_clean.mp4
output/cuts/{name}_cutlist.json       ← cut list สำหรับ review
output/cuts/{name}_removed.json      ← ส่วนที่ตัดออก (สำหรับ undo)
```

## Agent Instructions

1. ตรวจว่ามีไฟล์ input อยู่จริง
2. ถ้า user ขอ rough-cut → ตรวจว่ามี transcript (ถ้าไม่มี → แนะนำ `/peet-transcribe` ก่อน)
3. Run script ด้วย parameter ที่เหมาะสม
4. แสดง summary: ความยาว original vs ตัดแล้ว, จำนวน cuts, ขนาดไฟล์
5. ถ้า user ต้องการ preview → แสดง cutlist ก่อนตัดจริง
6. หลังตัด → ถามว่าต้องการปรับ threshold หรือ padding ไหม

## Dependencies
- ffmpeg
- librosa
- soundfile
