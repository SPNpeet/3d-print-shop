# peet-find-assets

ค้นหาและดาวน์โหลด SFX / เพลง / meme จากแหล่งฟรี พร้อมเช็ค license

## Usage

```
/peet-find-assets <query> [options]
```

### Options
- `--type sfx` — ประเภท: sfx/music/meme/all (default: all)
- `--count 5` — จำนวนผลลัพธ์ (default: 5)
- `--duration 0-5` — ช่วงความยาว (วินาที, สำหรับ SFX/music)
- `--license cc0` — filter license: cc0/cc-by/any-free (default: any-free)
- `--download` — ดาวน์โหลดเลย (default: แสดงรายการก่อน)
- `--category whoosh` — หมวด SFX: whoosh/pop/transition/notification/glitch/ui/ambient
- `--format mp3` — format ที่ต้องการ: mp3/wav/ogg

## Free Sources

### SFX
1. **Freesound.org** — CC0/CC-BY SFX library (ต้อง API key ฟรี)
2. **Pixabay Audio** — Royalty-free SFX
3. **Mixkit** — Free SFX, no attribution needed
4. **Local sfx-pack/** — SFX ที่เตรียมไว้ใน kit

### Music
1. **Pixabay Music** — Royalty-free background music
2. **Free Music Archive** — CC licensed music
3. **Mixkit Music** — Free music tracks

### Meme Assets
1. **Tenor** — GIF/video memes (ต้อง API key ฟรี)
2. **Imgflip** — Meme templates
3. **Local search** — หาจาก keyword ใน free sources

## Workflow

1. **Parse query** — แยกประเภท + keyword
2. **Search sources** — ค้นหาจากแหล่งฟรีตามลำดับ priority
3. **Filter** — กรองตาม duration, license, format
4. **Display results** — แสดงรายการพร้อม license info
5. **Download** (ถ้าเลือก) — โหลดไฟล์ไปที่ `output/assets/`
6. **License log** — บันทึก license + attribution ที่ต้องใส่

## Implementation

```bash
# Search SFX
python scripts/find_assets.py \
  --query "whoosh transition" \
  --type sfx \
  --count 5 \
  --license cc0 \
  --output-dir output/assets

# Download music
python scripts/find_assets.py \
  --query "upbeat lo-fi" \
  --type music \
  --download \
  --duration "60-120" \
  --output-dir output/assets

# Search meme
python scripts/find_assets.py \
  --query "surprised face" \
  --type meme \
  --count 3 \
  --output-dir output/assets
```

## Output Files

```
output/assets/sfx/          ← downloaded SFX files
output/assets/music/        ← downloaded music files
output/assets/meme/         ← downloaded meme files/GIFs
output/assets/_licenses.json  ← license info สำหรับทุกไฟล์ที่โหลด
output/assets/_attribution.txt ← attribution text (copy-paste ได้)
```

### License Log Structure

```json
{
  "files": [
    {
      "filename": "whoosh_01.mp3",
      "source": "freesound.org",
      "source_url": "https://freesound.org/s/123456",
      "license": "CC0",
      "author": "username",
      "attribution_required": false,
      "attribution_text": ""
    },
    {
      "filename": "upbeat_lofi.mp3",
      "source": "pixabay.com",
      "license": "Pixabay License",
      "author": "artist_name",
      "attribution_required": false,
      "attribution_text": "Music by artist_name from Pixabay"
    }
  ]
}
```

## SFX Pack Integration

Kit มี `sfx-pack/` directory ที่จัดหมวดหมู่ไว้แล้ว:

```
sfx-pack/
├── whoosh/        ← เสียง swoosh, slide
├── pop/           ← เสียง pop, bubble
├── transition/    ← เสียง transition, cut
├── notification/  ← เสียง ding, bell, alert
├── glitch/        ← เสียง glitch, error
├── ui/            ← เสียง click, tap, toggle
└── ambient/       ← เสียง ambient, room tone
```

ใช้ `--download` เพื่อเติมไฟล์จริงเข้า sfx-pack/ หรือ output/assets/

## Agent Instructions

1. ถ้า user ขอ SFX → ค้นหาจาก local sfx-pack/ ก่อน → ถ้าไม่มี → ค้น online
2. **เช็ค license เสมอ** — แสดง license ก่อนดาวน์โหลด
3. ถ้า CC-BY → เตือนว่าต้องใส่ attribution
4. ถ้า user จะใช้ commercial → filter เฉพาะ CC0 หรือ royalty-free
5. หลังดาวน์โหลด → ถามว่าจะ copy ไป sfx-pack/ หรือใช้ใน capcut-ready/
6. อัพเดท `_licenses.json` ทุกครั้งที่โหลดไฟล์ใหม่
7. แนะนำ SFX ที่เหมาะกับ cut point จาก analysis (ถ้ามี)

## API Keys (Optional)

บาง source ต้องใช้ API key ฟรี:
- **Freesound**: สมัครที่ freesound.org/apiv2/apply
- **Tenor**: สมัครที่ tenor.com/developer/keyregistration

ตั้งค่าใน environment variable:
```bash
export FREESOUND_API_KEY="your_key"
export TENOR_API_KEY="your_key"
```

ถ้าไม่มี API key → ใช้ Pixabay + Mixkit (ไม่ต้อง key)

## Dependencies
- requests
- yt-dlp (สำหรับบาง source)
- ffmpeg (สำหรับ convert format)
