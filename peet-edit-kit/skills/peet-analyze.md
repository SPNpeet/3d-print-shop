# peet-analyze

วิเคราะห์ footage ก่อนตัด — scene detect, motion analysis, on-screen text, audio levels — สร้าง context ให้ agent เข้าใจวิดีโอ

## Usage

```
/peet-analyze <input> [options]
```

### Options
- `--full` — วิเคราะห์ทุกอย่าง (default)
- `--scenes` — scene detection เท่านั้น
- `--motion` — motion analysis เท่านั้น
- `--text` — on-screen text detection เท่านั้น
- `--audio` — audio analysis เท่านั้น
- `--thumbnails` — extract key frames
- `--interval 2` — ระยะห่างระหว่าง frame ที่วิเคราะห์ (วินาที)
- `--summary` — สร้าง summary แบบ agent-readable

## Workflow

### Scene Detection
1. ใช้ OpenCV เปรียบเทียบ histogram ระหว่าง frames
2. หา cut points ที่มีการเปลี่ยนแปลงมาก
3. บันทึก timestamp + thumbnail ของแต่ละ scene

### Motion Analysis
1. ใช้ optical flow (OpenCV) วัดการเคลื่อนไหว
2. จำแนก: static, slow pan, fast motion, shake
3. ให้คะแนน motion intensity 0-100 ทุก segment

### On-Screen Text Detection (Local)
1. Extract frames ตาม interval
2. ใช้ OpenCV preprocessing (threshold, denoise)
3. ตรวจหาบริเวณที่มี text (contour detection + heuristic)
4. บันทึก bounding box + timestamp
5. ไม่ต้องใช้ OCR cloud — ใช้ local heuristic เพื่อระบุตำแหน่งข้อความ

### Audio Analysis
1. ใช้ librosa วิเคราะห์ audio
2. หาช่วง: เงียบ, พูด, เพลง, noise
3. วัด loudness (LUFS), peak levels
4. ตรวจ clipping

## Implementation

```bash
python scripts/analyze.py \
  --input "video.mp4" \
  --full \
  --interval 2 \
  --thumbnails \
  --output-dir output/analysis
```

## Output Files

```
output/analysis/{name}_report.json         ← full analysis report
output/analysis/{name}_scenes.json         ← scene list + timestamps
output/analysis/{name}_summary.txt         ← agent-readable summary
output/analysis/thumbnails/{name}_*.jpg    ← key frame thumbnails
```

### Report JSON Structure

```json
{
  "source": "video.mp4",
  "duration": 125.4,
  "resolution": "1920x1080",
  "fps": 30,
  "scenes": [
    {"start": 0.0, "end": 15.2, "type": "talking_head", "motion": 12},
    {"start": 15.2, "end": 23.8, "type": "b_roll", "motion": 67}
  ],
  "audio": {
    "loudness_lufs": -16.2,
    "peak_db": -1.5,
    "silence_pct": 8.3,
    "has_clipping": false
  },
  "text_regions": [
    {"time": 5.0, "bbox": [100, 50, 400, 80], "confidence": 0.85}
  ],
  "motion_profile": {
    "avg_intensity": 34,
    "segments": [...]
  },
  "recommendations": [
    "ช่วง 0:45-0:52 มี camera shake สูง — พิจารณา stabilize",
    "Audio peak ใกล้ 0dB ที่ 1:23 — อาจ clip"
  ]
}
```

## Agent Instructions

1. Run analysis ก่อน clean-cut เสมอ (ถ้า user ไม่ได้ analyze มาก่อน)
2. อ่าน report JSON แล้วสรุปให้ user เป็นภาษาไทย
3. แนะนำ action ถัดไปตาม analysis (เช่น ตัดช่วง shake, ปรับ audio)
4. ถ้า user ขอ footage summary → อ่าน `_summary.txt`
5. ใช้ scene data ช่วย rough cut ใน peet-clean-cut

## Dependencies
- opencv-python-headless
- librosa
- ffmpeg
