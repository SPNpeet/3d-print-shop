# peet-tone

ตัดวิดีโอตามโทน/แนว/อารมณ์ — เลือก mood แล้ว Kit จัด pacing, SFX, caption style, เพลง, transition ให้หมด

## Usage

```
/peet-tone <input> --mood <mood> [options]
```

### Moods ที่รองรับ

| Mood | ลักษณะ | ตัวอย่างงาน |
|------|--------|------------|
| `funny` | ตลก, จังหวะเร็ว, zoom ตัด, SFX เยอะ | content ตลก, reaction, roast |
| `sad` | เศร้า, ช้า, fade, เพลงอ่อน | เล่าเรื่อง, อำลา, emotional |
| `hype` | มันส์, ตัดเร็วมาก, bass drop, flash | unboxing, reveal, flex |
| `dramatic` | ดราม่า, pause ยาว, zoom ช้า, tension | storytime, แฉ, ข่าว |
| `chill` | สบาย, lo-fi, ตัดช้า, pastel | vlog, cafe, travel |
| `horror` | สยอง, เงียบ→เสียงดัง, glitch, dark | เรื่องผี, creepy, mystery |
| `motivational` | สร้างแรงบันดาลใจ, build-up, epic | speech, workout, success |
| `trend-tiktok` | เทรนด์ TikTok ปัจจุบัน, hook 1วิ, ตัดจังหวะเพลง | ทุกประเภท |
| `trend-meme` | meme style, insert มุก, SFX ยุคใหม่ | meme, shitpost |
| `asmr` | เบา, เน้นเสียง, minimal cut, close-up | ASMR, review, unbox |
| `cinematic` | หนัง, letterbox, color grade เข้ม, orchestral | travel, short film |
| `educational` | สอน, ชัดเจน, highlight keyword, clean | สอนทำ, tutorial, explain |

### Options
- `--mood funny` — เลือกโทน (required)
- `--intensity 1-10` — ความเข้มของ effect (default: 7)
- `--auto-sfx` — ใส่ SFX อัตโนมัติตาม mood
- `--auto-music` — หาเพลงที่เข้า mood
- `--caption-style` — ปรับ caption style ตาม mood
- `--apply` — apply ทั้ง pipeline เลย (transcribe → cut → sfx → capcut)
- `--preview` — แสดง edit plan ก่อน apply
- `--custom-preset` — ใช้ preset JSON ที่สร้างเอง
- `--platform tiktok` — ปรับตาม platform (tiktok/reels/shorts/youtube)

## Workflow

1. **วิเคราะห์ footage** — run peet-analyze เพื่อเข้าใจ content
2. **โหลด mood preset** — อ่านค่า pacing, SFX map, caption style, music mood
3. **สร้าง Edit Plan** — แผนการตัดตาม mood:
   - Cut pacing (จังหวะตัด)
   - SFX placement (ตำแหน่ง SFX)
   - Caption style (รูปแบบ caption)
   - Music suggestion (แนวเพลง)
   - Transition style (รูปแบบ transition)
   - Color/mood keywords (สำหรับใช้ใน CapCut)
4. **Apply** — เรียก skill อื่นตาม edit plan
5. **เตรียม CapCut** — สร้าง guide เฉพาะ mood

## Mood Presets — รายละเอียด

### funny (ตลก)
```
Pacing: ตัดเร็ว 0.3-1.5s ต่อ shot
SFX: vine boom, fart, bruh, oof, bonk, record scratch, laugh track
Zoom: random zoom เข้าหน้า ตอนพูดมุก (2-3x zoom, 0.2s)
Caption: ใหญ่, bold, shake, สีสด, emoji
Music: comedic, silly, meme songs
Transition: jump cut, smash cut, whip pan
Speed: เร่งช่วงเล่าเรื่อง, ช้าตอน punchline
Extras: freeze frame + "ตอนนั้นเอง...", meme insert, reaction face overlay
```

### sad (เศร้า)
```
Pacing: ช้า 3-8s ต่อ shot, ปล่อย silence
SFX: piano note, rain, heartbeat ช้า, wind
Zoom: zoom ช้ามาก (1.02x/s), dolly in
Caption: เล็ก, บาง, fade in/out, สีขาว/เทา, ไม่มี emoji
Music: sad piano, acoustic, lo-fi sad, string
Transition: fade, cross dissolve, long fade to black
Speed: slow motion ช่วงสำคัญ (0.5-0.7x)
Extras: letterbox (cinematic bars), desaturate, vignette
```

### hype (มันส์)
```
Pacing: เร็วมาก 0.2-1.0s, sync กับ beat
SFX: bass drop, air horn, cash register, explosion, wow
Zoom: snap zoom เข้า-ออก ตาม beat
Caption: ใหญ่มาก, 3D, glow, shake, สีทอง/แดง, fire emoji
Music: trap, EDM, hype beat, bass-heavy
Transition: flash, glitch, zoom transition, whip
Speed: speed ramp (ช้า→เร็ว ตอน reveal)
Extras: screen shake, flash สีขาว, particles, money rain overlay
```

### dramatic (ดราม่า)
```
Pacing: สลับ ช้ายาว → ตัดเร็ว, build tension
SFX: boom, riser, reverse cymbal, dramatic sting, silence→boom
Zoom: push in ช้า ตอน reveal
Caption: serif font, เข้ม, fade, dramatic pause "...", สีแดง/ขาว
Music: dark orchestral, tension strings, drone
Transition: hard cut (silence), L-cut, smash cut to black
Speed: slo-mo ตอน climax, speed up ตอน build
Extras: black screen 0.5s ก่อน reveal, echo effect on voice
```

### chill (สบาย)
```
Pacing: ช้าสบาย 2-5s, smooth
SFX: minimal — soft click, gentle whoosh, nature sound
Zoom: ไม่ zoom หรือ zoom ช้ามาก
Caption: rounded font, pastel, soft shadow, ไม่ bold, lowercase vibe
Music: lo-fi hip hop, jazz, acoustic, bossa nova
Transition: smooth dissolve, soft cut, morph
Speed: ปกติ, ไม่เร่ง
Extras: film grain, warm color grade, soft vignette
```

### horror (สยอง)
```
Pacing: เงียบยาว → jump scare ตัดเร็ว
SFX: creak, whisper, static, scream, heartbeat เร็วขึ้น, door slam
Zoom: creep zoom (ช้ามากแล้ว snap), dutch angle
Caption: แดงเลือด, glitch, flicker, horror font, ตัวเอียง
Music: dark ambient, drone, reversed sound, dissonant
Transition: glitch, static, flash to black, blink cut
Speed: slightly slow (0.8x) → sudden normal speed
Extras: color: desaturate + boost contrast, VHS/static overlay, darkness
```

### trend-tiktok (เทรนด์ TikTok)
```
Pacing: hook ภายใน 1 วินาทีแรก, ตัดทุก 1-2s, ไม่มีช่วงเงียบ
SFX: ding (เน้นจุดสำคัญ), pop, whoosh สั้น, notification sound
Zoom: gentle zoom in ระหว่างพูด (1.05x), snap back ตอนเปลี่ยนประเด็น
Caption: CapCut auto caption style, ใหญ่ กลางจอ, highlight คำสำคัญ, สีตัดกัน
Music: trending sound, ตัดจังหวะเพลง
Transition: jump cut เป็นหลัก, occasional swipe
Speed: ปกติ, เร่งช่วง filler
Extras:
  - Hook: "สิ่งที่คนไม่รู้คือ..." / "3 เรื่องที่..." / ขึ้น text ก่อนพูด
  - Green screen CapCut overlay
  - End: CTA "Follow สำหรับ Part 2"
  - Trending format: split screen, duet style, POV
```

### trend-meme (มีม)
```
Pacing: ไม่แน่นอน — ปล่อยให้ meme timing ทำงาน
SFX: vine boom, taco bell, metal pipe, bruh, emotional damage, oof
Zoom: dramatic zoom ตอน punchline (3-5x, 0.1s)
Caption: impact font, ขาวขอบดำ, all caps, top+bottom text
Music: meme songs (curb your enthusiasm, coffin dance, astronomia)
Transition: hard cut, record scratch, windows error
Speed: freeze frame → resume, slo-mo fail
Extras: meme face overlay, to be continued, directed by robert b weide,
        windows XP shutdown, GTA wasted, among us
```

### cinematic (หนัง)
```
Pacing: ช้า 3-6s, deliberate
SFX: room tone, foley (เสียงจริง), subtle whoosh
Zoom: smooth push/pull, stabilized
Caption: minimal, subtitles style, ด้านล่าง, font สะอาด
Music: orchestral, ambient score, piano + strings
Transition: cut on action, match cut, fade
Speed: subtle slo-mo (0.85x) สำหรับ beauty shot
Extras: 2.35:1 letterbox, color grade (teal+orange / moody), anamorphic
```

### educational (สอน)
```
Pacing: ปานกลาง 2-4s, ชัดเจน
SFX: pop (เน้นจุด), ding (correct), buzz (wrong), click, whoosh สั้น
Zoom: zoom เข้าสิ่งที่กำลังอธิบาย
Caption: clean, highlight keyword สีต่าง, bullet points, numbered
Music: light upbeat, corporate, neutral
Transition: clean cut, slide, wipe
Speed: ปกติ, ไม่เร่ง
Extras: text overlay keyword, arrow/circle highlight, step indicator (1/5, 2/5...)
```

## Implementation

```bash
python scripts/tone_edit.py \
  --input "video.mp4" \
  --mood funny \
  --intensity 7 \
  --auto-sfx \
  --auto-music \
  --caption-style \
  --platform tiktok \
  --output-dir output/cuts
```

## Output Files

```
output/cuts/{name}_edit_plan.json        ← แผนการตัดตาม mood
output/cuts/{name}_{mood}.mp4            ← วิดีโอที่ตัดตาม mood (ถ้า --apply)
output/capcut-ready/_mood_guide.txt      ← guide สำหรับทำ mood ใน CapCut
output/capcut-ready/_sfx_mood_map.json   ← SFX placement ตาม mood
output/capcut-ready/_style_reference.json ← caption + color + transition reference
```

### Edit Plan JSON

```json
{
  "mood": "funny",
  "intensity": 7,
  "source": "video.mp4",
  "edit_plan": {
    "pacing": {
      "avg_shot_duration": 1.0,
      "min_shot": 0.3,
      "max_shot": 2.0,
      "cut_on_beat": true
    },
    "sfx_placements": [
      {"time": 3.2, "sfx": "vine_boom", "trigger": "punchline"},
      {"time": 8.5, "sfx": "record_scratch", "trigger": "topic_change"},
      {"time": 12.1, "sfx": "bruh", "trigger": "reaction"}
    ],
    "zoom_points": [
      {"time": 3.0, "zoom": 2.5, "duration": 0.2, "type": "snap"},
      {"time": 8.3, "zoom": 1.8, "duration": 0.3, "type": "snap"}
    ],
    "speed_changes": [
      {"start": 5.0, "end": 7.0, "speed": 1.5, "reason": "filler"},
      {"start": 11.8, "end": 12.5, "speed": 0.5, "reason": "punchline_slo_mo"}
    ],
    "caption_style": {
      "font": "bold sans-serif",
      "size": "large",
      "color": "#FFFFFF",
      "highlight_color": "#FFD700",
      "stroke": "#000000",
      "position": "center",
      "animation": "shake",
      "emoji": true
    },
    "music_query": "funny comedy silly upbeat",
    "music_mood": "comedic",
    "transitions": ["jump_cut", "smash_cut", "whip_pan"],
    "color_keywords": ["bright", "saturated", "warm"],
    "capcut_effects": ["Shake", "Zoom In", "Glitch"],
    "extras": ["freeze_frame", "meme_overlay", "reaction_zoom"]
  }
}
```

## Agent Instructions

1. ถ้า user บอกแค่ "ตัดให้ตลก" หรือ "ทำแนวเศร้า" → ใช้ mood ที่ตรง
2. ถ้า user ไม่ได้ระบุ mood → วิเคราะห์ content แล้วแนะนำ mood
3. แสดง edit plan ก่อน apply เสมอ (ยกเว้น user บอก --apply)
4. ถ้า user ต้องการปรับ → แก้ intensity หรือ toggle features
5. หลัง apply → สร้าง CapCut guide เฉพาะ mood
6. ถ้า user ขอ "เทรนด์ปัจจุบัน" → ใช้ trend-tiktok + อธิบาย format ที่กำลังฮิต
7. สามารถผสม mood ได้ เช่น "ตลกแต่มี dramatic reveal" → ใช้ funny base + dramatic section
8. Intensity 1-3 = subtle, 4-6 = moderate, 7-8 = strong, 9-10 = over the top

## CapCut Mood Guide

สำหรับแต่ละ mood จะสร้าง guide เฉพาะ:

### ตัวอย่าง: funny mood CapCut guide
```
1. Import video → V1
2. ตัด shot ให้สั้น 0.5-1.5s ตาม cutlist
3. Effects → Zoom In ตรงจุด punchline (ดู zoom_points)
4. SFX → วาง vine_boom, bruh ตามตำแหน่งใน _sfx_mood_map.json
5. Captions → Auto Caption → Style: Bold → สี: ขาว+เหลือง highlight
6. Speed → เร่ง 1.5x ช่วง filler, slo-mo 0.5x ตอน punchline
7. CapCut Effects: Body > Shake, Transition > Flash
8. Export 1080x1920 30fps
```

## Dependencies
- Python 3.10+
- (ใช้ dependencies ของ skill อื่นที่เรียกใน pipeline)
