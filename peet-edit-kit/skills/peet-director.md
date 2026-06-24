# peet-director

Sub-agent ตัวกำกับ — รับคลิปยาว แล้วช่วยวิเคราะห์ ถาม user เลือกโทน ตัดรวมคลิป จัดการ pipeline ทั้งหมดให้

## Usage

```
/peet-director <input> [options]
```

### Input
- ไฟล์วิดีโอยาว (5+ นาที)
- หลายไฟล์: `/peet-director clip1.mp4 clip2.mp4 clip3.mp4`
- โฟลเดอร์: `/peet-director footage/`
- URL: YouTube/TikTok link

### Options
- `--auto` — ให้ director ตัดสินใจทุกอย่างเอง (ไม่ถาม)
- `--ask` — ถาม user ทุก step (default)
- `--short` — ตัดเป็นคลิปสั้น (< 60s สำหรับ TikTok/Reels)
- `--long` — ตัดเป็นคลิปยาว (YouTube)
- `--multi` — ตัดจากคลิปเดียวเป็นหลายคลิปสั้น
- `--merge` — รวมหลายคลิปเป็นคลิปเดียว
- `--mood <mood>` — ระบุ mood ล่วงหน้า (ข้าม mood selection)
- `--platform tiktok` — target platform

## Director Workflow

### Phase 1: วิเคราะห์ (Auto)
```
1. รับ input → ตรวจว่าเป็นไฟล์/หลายไฟล์/โฟลเดอร์/URL
2. ถ้า URL → ดาวน์โหลดด้วย yt-dlp
3. Run peet-analyze --full สำหรับทุกไฟล์
4. สรุป: ความยาว, จำนวน scene, ภาษา, content type
```

### Phase 2: ถาม User (ถ้าไม่ได้ใช้ --auto)
```
Director จะถาม user 3 คำถาม:

Q1: "คลิปนี้ยาว {duration} — อยากได้แบบไหน?"
   - คลิปสั้น (< 60s สำหรับ TikTok/Reels/Shorts)
   - คลิปยาว (2-10 นาที สำหรับ YouTube)
   - ตัดเป็นหลายคลิปสั้น (series)
   - รวมหลายคลิปเป็นอันเดียว

Q2: "อยากได้โทนไหน?"
   - ตลก (funny) — จังหวะเร็ว SFX เยอะ มุก
   - เศร้า (sad) — ช้า อารมณ์ เพลงอ่อน
   - มันส์ (hype) — ตัดเร็ว bass drop flash
   - ดราม่า (dramatic) — tension pause reveal
   - สบาย (chill) — lo-fi ช้า pastel
   - สยอง (horror) — เงียบ→ดัง glitch dark
   - เทรนด์ TikTok (trend-tiktok) — hook 1วิ เทรนด์ปัจจุบัน
   - มีม (trend-meme) — vine boom insert มุก
   - สอน (educational) — clean highlight keyword
   - หนัง (cinematic) — letterbox color grade
   - แรงบันดาลใจ (motivational) — build-up epic
   - ASMR — เบา minimal เน้นเสียง

Q3: "Platform ไหน?"
   - TikTok (9:16, < 60s)
   - Instagram Reels (9:16, < 90s)
   - YouTube Shorts (9:16, < 60s)
   - YouTube (16:9, ไม่จำกัด)
   - ทั่วไป
```

### Phase 3: วางแผนตัด
```
1. เลือก segment ที่ดีที่สุดจาก analysis
2. ถ้า --short → เลือก highlight moments
3. ถ้า --multi → แบ่ง scene groups เป็นคลิปแยก
4. ถ้า --merge → วาง timeline รวมหลายไฟล์
5. สร้าง cut plan + mood edit plan
6. แสดง plan ให้ user confirm
```

### Phase 4: Execute Pipeline
```
สั่ง skills ตามลำดับ:

1. peet-transcribe → ถอดเสียง
2. peet-clean-cut → ตัดเงียบ + rough cut
3. peet-tone → apply mood/โทน
4. peet-cutout → ลบพื้นหลัง (ถ้าจำเป็น)
5. peet-find-assets → หา SFX/เพลง ตาม mood
6. peet-capcut → เตรียมเข้า CapCut
7. peet-video-handoff → save pattern (ถ้า user ต้องการ)
```

### Phase 5: Merge/Compile (ถ้าหลายคลิป)
```
ถ้ามีหลาย input หรือ --multi:
1. สร้าง concat list สำหรับ ffmpeg
2. ใส่ transition ระหว่างคลิป ตาม mood
3. Merge เป็น output เดียว (หรือหลายไฟล์)
4. Sync SFX + caption ข้าม segment
```

### Phase 6: Deliver
```
1. สรุป output ทั้งหมดให้ user
2. แสดง CapCut import guide
3. ถามว่า save เป็น template ไหม
4. ถ้า --multi → แสดง list คลิปสั้นทั้งหมดที่ตัดได้
```

## Implementation

```bash
python scripts/director.py \
  --input "long_video.mp4" \
  --ask \
  --output-dir output/
```

## Smart Features

### Auto-Detect Content Type
วิเคราะห์จาก footage แล้วแนะนำ mood:
- เห็นหน้าคน + พูดเยอะ → talking head → แนะนำ: funny / educational / dramatic
- หลาย scene + outdoor → vlog → แนะนำ: chill / cinematic
- สินค้า + close-up → review → แนะนำ: hype / educational
- เงียบ + close-up → ASMR → แนะนำ: asmr
- หลายคน + เสียงดัง → group → แนะนำ: funny / hype

### Smart Clip Selection (สำหรับคลิปยาว → สั้น)
1. หา "highlight moments" จาก audio peaks + motion spikes
2. หาช่วงที่มี text on-screen (มักเป็นจุดสำคัญ)
3. เลือก best opening (hook) จาก 10 วินาทีแรก
4. ถ้าไม่มี hook ดี → สร้าง hook จากช่วง highlight
5. ตัดให้พอดี platform limit

### Multi-Clip Series
ถ้าคลิปยาว 10+ นาที + user เลือก --multi:
1. แบ่งตาม scene groups (3-5 scenes/clip)
2. แต่ละ clip มี hook ของตัวเอง
3. Clip สุดท้ายมี CTA ("Follow สำหรับ Part ถัดไป")
4. ตั้งชื่อ: {name}_part1.mp4, {name}_part2.mp4, ...

### Smart Merge
ถ้าหลายไฟล์ + --merge:
1. วิเคราะห์ทุกไฟล์
2. จัดลำดับตาม: เวลาถ่าย / content flow / user preference
3. ใส่ transition ระหว่างไฟล์ (ตาม mood)
4. Normalize audio ข้ามไฟล์
5. สร้าง unified caption

## Agent Instructions

### เมื่อ user ส่งคลิปยาวมาโดยไม่ระบุ mood:
```
1. Run peet-analyze อัตโนมัติ
2. ถาม user 3 คำถาม (Q1-Q3 ข้างบน)
3. วางแผน → แสดง plan → ถาม confirm
4. Execute pipeline
5. แสดง output + CapCut guide
```

### เมื่อ user ส่งหลายคลิป:
```
1. ถามว่า "อยากรวมเป็นคลิปเดียว หรือตัดแยก?"
2. ถ้ารวม → merge workflow
3. ถ้าแยก → run pipeline ต่อคลิป
4. ถ้าไม่แน่ใจ → วิเคราะห์แล้วแนะนำ
```

### เมื่อ user บอกแค่ "ตัดให้หน่อย" หรือ "ช่วยตัดคลิปนี้":
```
1. ตรวจความยาว
2. ถ้า > 5 นาที → ถามว่าอยากได้สั้นหรือยาว
3. ถ้า < 2 นาที → ถามแค่ mood
4. วิเคราะห์ content → แนะนำ mood
5. ให้ user confirm แล้ว execute
```

### เมื่อ user บอก mood ชัดเจน:
```
"ตัดให้ตลก" → mood=funny, ข้าม Q2
"ทำแนวเศร้า" → mood=sad, ข้าม Q2
"ทำเป็นเทรนด์ TikTok" → mood=trend-tiktok, platform=tiktok, ข้าม Q2+Q3
```

## Output

```
output/
├── transcripts/{name}_transcript.*
├── captions/{name}.*
├── cuts/{name}_clean.mp4
├── cuts/{name}_edit_plan.json
├── cuts/{name}_{mood}.mp4            ← ถ้า --apply
├── cuts/{name}_part1.mp4             ← ถ้า --multi
├── cuts/{name}_part2.mp4
├── cutouts/                          ← ถ้ามี cutout
├── assets/                           ← SFX + music
├── analysis/{name}_report.json
├── capcut-ready/
│   ├── _import_guide.txt
│   ├── _mood_guide.txt
│   ├── _sfx_mood_map.json
│   └── _style_reference.json
└── director/
    ├── {name}_director_plan.json     ← full plan ที่ director สร้าง
    └── {name}_director_log.txt       ← log ของทุก step
```

## Dependencies
- ใช้ dependencies ทุกตัวจาก skill อื่น (เป็น orchestrator)
- Python 3.10+
