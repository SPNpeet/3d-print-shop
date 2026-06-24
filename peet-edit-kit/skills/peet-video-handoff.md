# peet-video-handoff

บันทึกและใช้ซ้ำ pattern งานตัดวิดีโอ — save workflow ที่ทำซ้ำบ่อยเป็น template

## Usage

```
/peet-video-handoff <action> [options]
```

### Actions

#### `save` — บันทึก pattern ปัจจุบัน
```
/peet-video-handoff save --name "talking-head-thai" --description "งาน talking head ภาษาไทย"
```

#### `apply` — ใช้ pattern ที่บันทึกไว้กับไฟล์ใหม่
```
/peet-video-handoff apply --template "talking-head-thai" --input new_video.mp4
```

#### `list` — แสดง template ทั้งหมด
```
/peet-video-handoff list
```

#### `show` — แสดงรายละเอียด template
```
/peet-video-handoff show --template "talking-head-thai"
```

#### `export` — export template เป็น JSON (แชร์ได้)
```
/peet-video-handoff export --template "talking-head-thai"
```

#### `import` — import template จาก JSON
```
/peet-video-handoff import --file template.json
```

## Template Structure

```json
{
  "name": "talking-head-thai",
  "description": "งาน talking head ภาษาไทย ตัดเงียบ + caption + SFX",
  "created": "2025-01-15",
  "version": 1,
  "steps": [
    {
      "order": 1,
      "skill": "peet-transcribe",
      "params": {"lang": "th", "model": "large-v3", "karaoke": true}
    },
    {
      "order": 2,
      "skill": "peet-analyze",
      "params": {"full": true}
    },
    {
      "order": 3,
      "skill": "peet-clean-cut",
      "params": {"silence_threshold": -35, "padding": 0.1}
    },
    {
      "order": 4,
      "skill": "peet-find-assets",
      "params": {"type": "sfx", "query": "whoosh transition pop"}
    },
    {
      "order": 5,
      "skill": "peet-capcut",
      "params": {"action": "prepare", "ratio": "9:16"}
    }
  ],
  "settings": {
    "output_ratio": "9:16",
    "target_platform": "tiktok",
    "language": "th",
    "sfx_categories": ["whoosh", "pop", "notification"]
  }
}
```

## Workflow

### Save
1. รวบรวม skill calls + parameters ที่ใช้ใน session ปัจจุบัน
2. ให้ user ตั้งชื่อ + description
3. Save เป็น JSON ใน `templates/`
4. บันทึก settings ที่ใช้ (ratio, platform, language)

### Apply
1. อ่าน template JSON
2. แสดง steps ทั้งหมดให้ user ตรวจ
3. Run แต่ละ step ตามลำดับ (ถาม user ก่อนแต่ละ step ถ้าต้องการ)
4. รายงาน progress + results

## Implementation

```bash
# Save template
python scripts/video_handoff.py \
  --action save \
  --name "talking-head-thai" \
  --description "งาน talking head ภาษาไทย" \
  --steps '[...]' \
  --output-dir templates/

# Apply template
python scripts/video_handoff.py \
  --action apply \
  --template templates/talking-head-thai.json \
  --input new_video.mp4
```

## Output Files

```
templates/{name}.json    ← template file
```

## Built-in Templates

Kit มาพร้อม template สำเร็จรูป:

1. **talking-head-thai** — งานพูด ภาษาไทย, ตัดเงียบ, caption, SFX
2. **vlog-cut** — vlog หลาย scene, scene detect, rough cut
3. **product-review** — review สินค้า, cutout สินค้า, overlay

## Agent Instructions

1. ถ้า user ทำงานตัดซ้ำ ๆ → แนะนำให้ save เป็น template
2. ก่อน apply → แสดง steps ทั้งหมดให้ user confirm
3. ระหว่าง apply → รายงาน progress ทุก step
4. หลัง apply → แสดง summary output ทั้งหมด
5. ถ้า user แก้ parameter ระหว่าง apply → ถามว่าจะ update template ด้วยไหม

## Dependencies
- Python 3.10+
- (ใช้ dependencies ของ skill อื่นที่อยู่ใน template)
