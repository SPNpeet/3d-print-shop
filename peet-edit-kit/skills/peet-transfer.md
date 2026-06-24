# peet-transfer

จัดการและส่งไฟล์วิดีโอขนาดใหญ่ (เกิน 100MB / 1GB+) — บีบอัด, แบ่งชิ้น, อัปโหลดผ่านบริการฟรี

## ปัญหาที่แก้

ไฟล์วิดีโอดิบมักใหญ่มาก:
- คลิป 4K 10 นาที ≈ 2-5 GB
- ส่งทาง LINE/Messenger/Email ไม่ได้ (จำกัด 25-100MB)
- อัปโหลด CapCut / cloud ช้า
- Git push ไม่ได้ (GitHub จำกัด 100MB/ไฟล์)

## Usage

```
/peet-transfer <input> --mode <mode> [options]
```

### Modes

#### `compress` — บีบอัดให้เล็กลง (สำหรับส่ง/พรีวิว)
```
/peet-transfer big_video.mp4 --mode compress --target-size 100
```
ลดขนาดให้ไม่เกิน target (MB) โดยคงคุณภาพดีที่สุด

#### `proxy` — สร้างไฟล์ proxy เล็กสำหรับตัดต่อ (แล้วค่อย relink ของจริง)
```
/peet-transfer big_video.mp4 --mode proxy
```
สร้าง 720p low-bitrate สำหรับตัดใน CapCut/Premiere แล้ว swap กลับตอน export

#### `split` — แบ่งไฟล์เป็นชิ้นย่อย (สำหรับส่งทีละชิ้น)
```
/peet-transfer big_video.mp4 --mode split --chunk-size 100
```
แบ่งเป็นไฟล์ละ ≤ chunk-size (MB) + สร้างสคริปต์ rejoin

#### `upload` — อัปโหลดไป cloud ฟรี แล้วได้ลิงก์
```
/peet-transfer big_video.mp4 --mode upload --service auto
```
อัปโหลดไป transfer service ฟรี (รองรับไฟล์ใหญ่) → ได้ลิงก์ดาวน์โหลด

#### `info` — ดูข้อมูลไฟล์ + แนะนำวิธีส่ง
```
/peet-transfer big_video.mp4 --mode info
```

### Options
- `--target-size 100` — ขนาดเป้าหมาย (MB) สำหรับ compress
- `--chunk-size 100` — ขนาดต่อชิ้น (MB) สำหรับ split
- `--service auto` — บริการอัปโหลด: auto/transfersh/0x0/litterbox/gofile
- `--resolution 720` — ความละเอียด proxy/compress (480/720/1080)
- `--codec h264` — codec: h264/h265 (h265 เล็กกว่า ~40% แต่ช้ากว่า)
- `--two-pass` — ใช้ 2-pass encoding (คุณภาพดีขึ้นที่ขนาดเท่ากัน)
- `--keep-audio-quality` — ไม่ลดคุณภาพเสียง

## บริการอัปโหลดฟรี (รองรับไฟล์ใหญ่)

| Service | Max Size | อายุลิงก์ | ต้องสมัคร | หมายเหตุ |
|---------|----------|----------|----------|----------|
| **GoFile** | ไม่จำกัด* | จนกว่าไม่มีคนโหลด | ไม่ | ดีสุดสำหรับ 1GB+ |
| **Litterbox** | 1 GB | 1h-3d | ไม่ | ชั่วคราว เร็ว |
| **transfer.sh** | 10 GB | 14 วัน | ไม่ | คลาสสิก เสถียร |
| **0x0.st** | 512 MB | ผันแปร | ไม่ | เล็ก เร็ว |
| **catbox.moe** | 200 MB | ถาวร | ไม่ | ถาวร |

\* GoFile รองรับไฟล์ใหญ่มากแบบไม่จำกัดในทางปฏิบัติ

## Decision Guide — เลือกวิธีไหน

```
ไฟล์ > 1 GB ต้องส่งให้คนอื่น
  → upload (GoFile) ได้ลิงก์ หรือ split ถ้าปลายทางรับ chunk

ไฟล์ 100-500 MB ส่งทาง chat
  → compress --target-size 100 ก่อน แล้วส่งตรง
  → หรือ upload (litterbox/transfer.sh)

แค่ต้องการตัดต่อไฟล์ใหญ่ในเครื่อง (ไม่ต้องส่ง)
  → proxy (ตัดบนไฟล์เล็ก แล้ว relink)

ปลายทางจำกัดขนาดต่อไฟล์เข้ม (เช่น email 25MB)
  → split --chunk-size 24

ต้องคงคุณภาพเต็ม แต่ลดขนาด
  → compress --codec h265 --two-pass
```

## Implementation

```bash
python scripts/transfer.py \
  --input "big_video.mp4" \
  --mode compress \
  --target-size 100 \
  --codec h265 \
  --two-pass \
  --output-dir output/transfer
```

## Output Files

```
output/transfer/{name}_compressed.mp4         ← จาก compress
output/transfer/{name}_proxy.mp4              ← จาก proxy
output/transfer/{name}_part001.mp4 ...        ← จาก split
output/transfer/{name}_rejoin.sh / .bat       ← สคริปต์รวมไฟล์กลับ
output/transfer/{name}_upload_link.txt        ← ลิงก์จาก upload
output/transfer/{name}_transfer_info.json     ← ข้อมูล + คำแนะนำ
```

## How Compression Targets Size

คำนวณ bitrate จาก target size:
```
target_bitrate = (target_size_MB × 8192) / duration_seconds - audio_bitrate
```
แล้วใช้ 2-pass encoding เพื่อให้ได้ขนาดใกล้เป้าหมายที่สุดโดยคุณภาพดีสุด

## Agent Instructions

1. **เช็คขนาดไฟล์ก่อนเสมอ** — run `--mode info` เพื่อดูขนาด + duration
2. ถ้า user แค่บอก "ส่งไฟล์ใหญ่" → ถามว่า:
   - ส่งให้ใคร/ทางไหน? (chat/email/cloud/ตัดต่อเอง)
   - ปลายทางจำกัดขนาดเท่าไหร่?
3. แนะนำ mode ตาม Decision Guide
4. สำหรับ **upload** → เตือน user ว่าไฟล์จะถูกอัปขึ้นเซิร์ฟเวอร์สาธารณะ (privacy)
   - ถ้าเป็นเนื้อหาส่วนตัว/ลับ → แนะนำ compress+split แทน หรือใช้ password (gofile)
5. สำหรับ **compress** → แสดง before/after size + ประเมินคุณภาพ
6. สำหรับ **split** → อธิบายวิธี rejoin ปลายทาง (รันสคริปต์ที่แนบ)
7. ถ้าไฟล์ > 1GB และจะ compress → เตือนว่าใช้เวลานาน, แนะนำ h264 (เร็วกว่า) ถ้ารีบ

## ⚠️ เรื่อง Git / GitHub

ไฟล์วิดีโอ **ไม่ควร commit เข้า git** (GitHub จำกัด 100MB/ไฟล์):
- output/ ถูก gitignore ไว้แล้ว (ยกเว้น .gitkeep)
- ถ้าจำเป็นต้องเก็บใน repo → ใช้ Git LFS:
  ```
  git lfs install
  git lfs track "*.mp4"
  ```
- แต่แนะนำเก็บไฟล์ใหญ่นอก git แล้วใช้ upload mode แชร์ลิงก์แทน

## Dependencies
- ffmpeg (compress, proxy, split)
- requests (upload)
- Python 3.10+
