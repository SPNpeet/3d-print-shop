# Peet Edit Kit — Video Tutorial & Setup Guide

## วิดีโอสอน Setup + ภาพรวมการใช้งาน

> ไกด์นี้ใช้เป็น script สำหรับทำวิดีโอสอน หรืออ่านเป็น step-by-step guide

---

## Part 1: Installation (2-3 นาที)

### Scene 1: แนะนำ Peet Edit Kit

```
"Peet Edit Kit คือ workflow toolkit สำหรับงานวิดีโอสั้น
ใช้ร่วมกับ AI agent เช่น Claude Code, Codex, Gemini CLI

ไม่ใช่แอปกดปุ่มเดียวจบ — เป็น skills ที่ให้ AI ช่วยทำ
ตั้งแต่ถอดเสียง ตัดเงียบ ลบพื้นหลัง หา SFX ไปจนถึงเตรียมงานเข้า CapCut"
```

### Scene 2: ติดตั้ง

```
"ติดตั้งง่ายมาก — Double-click ไฟล์เดียวจบ"

macOS: แสดง double-click install-mac.command
Windows: แสดง double-click install-win.bat

"รอสักครู่ให้ติดตั้ง Python packages + ffmpeg
ถ้ามี Python กับ ffmpeg อยู่แล้วจะเร็วมาก"

แสดงหน้าจอ verification ที่ขึ้น [OK] ทุกตัว
```

### Scene 3: เปิด Agent

```
"เปิด terminal → cd เข้า peet-edit-kit → พิมพ์ claude (หรือ agent ที่ใช้)

Agent จะอ่าน CLAUDE.md แล้วรู้จัก skills ทั้ง 7 ตัวเลย"

แสดง: cd peet-edit-kit && claude
```

---

## Part 2: Basic Workflow — Talking Head (5-7 นาที)

### Scene 4: Transcribe

```
"เริ่มจาก transcribe วิดีโอภาษาไทย"

พิมพ์ใน agent:
> ช่วย transcribe video.mp4 เป็นภาษาไทย พร้อม karaoke caption

แสดง output:
- transcript.txt
- transcript.json (word-level)
- video.srt
- video_karaoke.ass

"ได้ทั้ง plain text, SRT, และ karaoke ASS ในคำสั่งเดียว"
```

### Scene 5: Analyze

```
"ก่อนตัด มาวิเคราะห์ footage กันก่อน"

> /peet-analyze video.mp4 --full --thumbnails

แสดง: analysis report
- scene breakdown
- audio levels
- motion profile
- recommendations

"Agent จะบอกเลยว่าช่วงไหนควรตัด ช่วงไหน audio มีปัญหา"
```

### Scene 6: Clean Cut

```
"ตัดช่วงเงียบออก"

> /peet-clean-cut video.mp4 --rough-cut --transcript output/transcripts/video_transcript.json

แสดง: summary
- Original: 5:30
- After cut: 3:45
- Removed: 1:45 (32%)

"ตัดได้ 32% ของเวลาทั้งหมด ได้ video ที่กระชับขึ้นมาก"
```

### Scene 7: Find SFX

```
"หา sound effect มาใส่"

> /peet-find-assets "whoosh pop notification" --type sfx --download

แสดง: search results + download
- license info
- attribution check

"ทุกไฟล์ที่โหลดมาจะมี license log ไว้เช็คเสมอ"
```

### Scene 8: Prepare for CapCut

```
"เตรียมทุกอย่างเข้า CapCut"

> /peet-capcut prepare --input output/cuts/video_clean.mp4 --srt output/captions/video.srt

แสดง: capcut-ready folder structure
- video/
- audio/ (with SFX)
- captions/
- _import_guide.txt

"ได้ import guide บอกลำดับการ import ใน CapCut ทีละ step"
```

---

## Part 3: Advanced — Cutout + Overlay (3-5 นาที)

### Scene 9: Background Removal

```
"ลบพื้นหลัง สำหรับทำ overlay"

> /peet-cutout person.jpg --type person --edge-refine

แสดง: before/after
- original vs cutout (PNG โปร่งใส)
- mask image

"สำหรับวิดีโอก็ได้ แต่จะใช้เวลานานกว่า"
```

### Scene 10: Viral Style — ข้อความหลังตัว

```
"ทำ effect ข้อความโผล่หลังตัว (viral style)"

1. /peet-cutout video.mp4 --video-out --type person --start 0 --end 5
2. ใน CapCut:
   - V1: original video
   - V2: text "ข้อความที่ต้องการ"
   - V3: cutout MOV
   → ข้อความโผล่หลังตัว!

แสดง: ผลลัพธ์ใน CapCut
```

---

## Part 4: Templates & Reuse (2-3 นาที)

### Scene 11: Save Template

```
"ถ้าทำ workflow นี้บ่อย save เป็น template"

> /peet-video-handoff save --name "talking-head-thai" --description "งาน talking head ภาษาไทย"

"ครั้งหน้าแค่:"
> /peet-video-handoff apply --template talking-head-thai --input new_video.mp4

"ทุก step run อัตโนมัติ!"
```

### Scene 12: สรุป

```
"Peet Edit Kit มี 7 skills:
1. transcribe — ถอดเสียง + caption
2. clean-cut — ตัดเงียบ
3. analyze — วิเคราะห์ footage
4. cutout — ลบพื้นหลัง
5. find-assets — หา SFX/เพลง/meme
6. capcut — เตรียมงาน CapCut
7. video-handoff — save/apply pattern

ใช้กับ AI agent ไหนก็ได้
ติดตั้งง่าย double-click
ลองเลย!"
```

---

## Timestamps (สำหรับ YouTube description)

```
0:00 — แนะนำ Peet Edit Kit
0:30 — ติดตั้ง (macOS/Windows)
2:00 — เปิด AI Agent
3:00 — Transcribe ภาษาไทย + Karaoke
5:00 — วิเคราะห์ Footage
6:00 — Clean Cut ตัดเงียบ
7:30 — หา SFX ฟรี
9:00 — เตรียมงาน CapCut
10:00 — ลบพื้นหลัง (Cutout)
11:30 — Viral Style: ข้อความหลังตัว
13:00 — Save & Reuse Template
14:00 — สรุป
```

---

## Thumbnail Ideas

1. แสดง CapCut timeline + AI agent terminal side-by-side
2. "7 AI Skills สำหรับวิดีโอสั้น" as text overlay
3. Before/after: raw footage → edited with captions + SFX markers
