# peet-capcut

Workflow สำหรับเตรียมงานเข้า CapCut Desktop + จัดการ project structure

## Usage

```
/peet-capcut <action> [options]
```

### Actions

#### `prepare` — เตรียมไฟล์เข้า CapCut
```
/peet-capcut prepare --input video.mp4 --srt captions.srt --sfx whoosh.mp3
```

#### `import-srt` — แปลง SRT เป็น format ที่ CapCut อ่านง่าย
```
/peet-capcut import-srt --srt output/captions/video.srt
```

#### `sfx-layout` — จัด SFX ตามจังหวะตัด
```
/peet-capcut sfx-layout --cutlist output/cuts/video_cutlist.json --sfx-dir sfx-pack/
```

#### `overlay-prep` — เตรียม overlay/cutout สำหรับ CapCut
```
/peet-capcut overlay-prep --cutout output/cutouts/person.png --position bottom-right
```

#### `project-template` — สร้าง project structure สำหรับ CapCut
```
/peet-capcut project-template --name "my-video" --ratio 9:16
```

#### `export-guide` — สร้าง step-by-step guide สำหรับทำใน CapCut
```
/peet-capcut export-guide --analysis output/analysis/video_report.json
```

## Workflow

### Prepare (รวมทุกอย่างเข้า CapCut)
1. คัดลอกไฟล์ทั้งหมดไปที่ `output/capcut-ready/`
2. จัดโฟลเดอร์ตาม type: video/, audio/, captions/, overlays/
3. Rename ไฟล์ให้เป็นระบบ (ลำดับที่ชัดเจน)
4. สร้าง `_import_guide.txt` — คำแนะนำลำดับการ import เข้า CapCut
5. สร้าง `_timeline_map.json` — แผนผัง timeline

### SFX Layout
1. อ่าน cutlist จาก clean-cut
2. จับคู่ SFX กับ transition point
3. สร้าง `_sfx_map.json` — ตำแหน่ง SFX บน timeline
4. คัดลอก SFX ไฟล์ที่ใช้ไปที่ capcut-ready/audio/

### Export Guide
1. อ่าน analysis report
2. สร้าง step-by-step MarkDown guide
3. รวม: ลำดับ import, timeline layout, effect suggestions, export settings

## Implementation

```bash
python scripts/capcut_prep.py \
  --action prepare \
  --input "video.mp4" \
  --srt "output/captions/video.srt" \
  --sfx-dir "sfx-pack/" \
  --output-dir "output/capcut-ready"
```

## Output Files

```
output/capcut-ready/
├── video/          ← source video files
├── audio/          ← SFX + music files
├── captions/       ← SRT/ASS files
├── overlays/       ← cutout + overlay images
├── _import_guide.txt
├── _timeline_map.json
└── _sfx_map.json
```

## CapCut Import Workflow (Manual Steps)

```
1. เปิด CapCut Desktop → New Project (9:16 สำหรับ Reels/TikTok)
2. Import ไฟล์จาก output/capcut-ready/video/
3. ลาก video ลง timeline
4. Import SRT จาก output/capcut-ready/captions/ → Auto Captions
5. Import SFX จาก output/capcut-ready/audio/ → วางตามตำแหน่งใน _sfx_map.json
6. Import overlays จาก output/capcut-ready/overlays/ → วางเป็น track ด้านบน
7. ปรับ timing ตาม _timeline_map.json
8. Export: 1080x1920, 30fps, High Quality
```

## Agent Instructions

1. ถ้า user ขอเตรียมงาน CapCut → ตรวจว่ามี files พร้อมจาก skill อื่น
2. ถ้ายังไม่มี → แนะนำ run skill ที่จำเป็นก่อน (transcribe, clean-cut, etc.)
3. Run prepare → แสดง summary ไฟล์ที่เตรียมไว้
4. ถ้า user ต้องการ SFX → run sfx-layout ด้วย
5. แสดง import guide ให้ user ทำตามใน CapCut
6. ถ้า user ถามเรื่อง CapCut settings → ตอบจาก export-guide

## Dependencies
- ffmpeg (สำหรับ transcode ถ้าจำเป็น)
- Python 3.10+
