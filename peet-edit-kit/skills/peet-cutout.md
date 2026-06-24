# peet-cutout

ลบพื้นหลัง → สร้าง cutout โปร่งใส สำหรับใช้เป็น overlay ใน editor ไหนก็ได้

## Usage

```
/peet-cutout <input> [options]
```

### Input
- ไฟล์ภาพ: `.jpg`, `.png`, `.webp`
- ไฟล์วิดีโอ: `.mp4`, `.mov`, `.mkv` (process ทีละ frame)
- โฟลเดอร์: process ทุกไฟล์ในโฟลเดอร์

### Options
- `--type auto` — auto/person/object/text (default: auto)
- `--format png` — output format: png/webp/mov (mov = video with alpha)
- `--quality high` — low/medium/high (tradeoff: speed vs quality)
- `--edge-refine` — refine ขอบให้เรียบขึ้น
- `--resize 1080` — resize output (width in px, keep aspect ratio)
- `--sync-source` — sync ตำแหน่ง/ขนาดกับ source video (สำหรับ overlay)
- `--batch` — process ทั้งโฟลเดอร์
- `--video-out` — export เป็น MOV with alpha channel (สำหรับวิดีโอ)
- `--fps 30` — FPS สำหรับ video output
- `--start 0` — เวลาเริ่ม (วินาที) สำหรับ video
- `--end 0` — เวลาจบ (วินาที, 0 = ถึงจบ)

## Workflow

### Image Cutout
1. โหลดภาพด้วย Pillow
2. ใช้ rembg ลบพื้นหลัง (model: u2net / isnet-general-use)
3. Edge refinement (optional) — smooth ขอบด้วย feathering
4. Resize (optional)
5. Save เป็น PNG with alpha

### Video Cutout
1. Extract frames ด้วย ffmpeg
2. Process แต่ละ frame ด้วย rembg
3. Edge refinement + consistency check ระหว่าง frames
4. Reassemble เป็น MOV with alpha (ProRes 4444) หรือ WebM (VP9 alpha)
5. Sync metadata (duration, fps) กับ source

### Batch Processing
1. Scan โฟลเดอร์หา image/video files
2. Process ทีละไฟล์
3. รายงาน progress

## Implementation

```bash
# Single image
python scripts/cutout.py \
  --input "photo.jpg" \
  --type auto \
  --format png \
  --edge-refine \
  --output-dir output/cutouts

# Video cutout
python scripts/cutout.py \
  --input "video.mp4" \
  --video-out \
  --fps 30 \
  --format mov \
  --output-dir output/cutouts

# Batch
python scripts/cutout.py \
  --input "photos/" \
  --batch \
  --format png \
  --output-dir output/cutouts
```

## Output Files

```
output/cutouts/{name}_cutout.png          ← image cutout
output/cutouts/{name}_cutout.mov          ← video cutout (ProRes 4444)
output/cutouts/{name}_cutout_webm.webm    ← video cutout (VP9 alpha)
output/cutouts/{name}_mask.png            ← alpha mask (สำหรับ manual edit)
```

## Use Cases

### Viral Style — ข้อความหลังตัว
1. `/peet-cutout person.mp4 --video-out --type person`
2. ใน CapCut: วาง text layer → วาง cutout layer ทับ → ข้อความโผล่หลังตัว

### Product Overlay
1. `/peet-cutout product.jpg --type object --edge-refine`
2. วาง cutout เป็น overlay ใน editor

### Transparent Overlay for Streaming
1. `/peet-cutout webcam.mp4 --video-out --type person --resize 480`
2. ใช้เป็น overlay ใน OBS/Streamlabs

## Agent Instructions

1. ตรวจ input type (image/video/folder)
2. แนะนำ `--type` ที่เหมาะสม (person สำหรับคน, object สำหรับสินค้า)
3. สำหรับวิดีโอ → เตือนว่าใช้เวลานาน ถามว่าจะทำทั้งคลิปหรือแค่ช่วงสั้น
4. แสดง preview (ถ้าเป็นภาพ) หรือ sample frame (ถ้าเป็นวิดีโอ)
5. ถ้าจะใช้ใน CapCut → แนะนำ run `/peet-capcut overlay-prep` ต่อ
6. เก็บ mask ไว้เผื่อ user ต้องการแก้ขอบเอง

## Dependencies
- rembg
- onnxruntime
- pillow
- ffmpeg
- opencv-python-headless (สำหรับ edge refinement)
