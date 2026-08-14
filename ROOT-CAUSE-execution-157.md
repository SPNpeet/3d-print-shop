# วิเคราะห์สาเหตุ: Execution #157 ล้มเหลว (14 ส.ค. 08:01:53, ใช้เวลา 19 นาที 21 วินาที)

## สรุปสั้น

Video ถูก **Google Veo ปฏิเสธเพราะ "รูปภาพอ้างอิง" (reference image) ไม่ใช่เพราะข้อความ prompt**
และ retry ที่มีอยู่เดิมส่ง payload ชุดเดิมซ้ำ รวมทั้งรูปเดิม จึงถูกบล็อกด้วยเหตุผลเดียวกัน
เสียเวลาไป 19 นาทีก่อนจะจบที่ `Stop And Error`

**ไม่เกี่ยวกับเครดิต OpenAI และไม่เกี่ยวกับค่าบริการที่ชำระไปแล้ว** ทั้งสองอย่างยังปกติดี

---

## หลักฐานจาก execution #157

Input ที่เข้า node `Stop And Error`:

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "taskId": "c9b1ce34e73186af13a0707ec2f6c236",
    "paramJson": {
      "duration": 8,
      "generationType": "REFERENCE_2_VIDEO",
      "imageUrls": ["https://drive.google.com/uc?export=view&id=1ZVT3O1I3N0cqJyaFIrXo..."],
      "aspectRatio": "9:16",
      "model": "veo3_lite",
      "resolution": "720p",
      "prompt": "CHARACTER SHEET: a fictional Thai male brand-spokesperson character,
                 styled and posed to match the appearance in the [reference image]..."
    }
  }
}
```

Output:

```
Video generation failed. successFlag=3, errorCode=400,
errorMessage=Request blocked: The input content was flagged by safety filters
             for involving a prominent public figure.
```

---

## สาเหตุที่แท้จริง

### 1. ตัวที่โดนบล็อกคือ "รูป" ไม่ใช่ "ข้อความ"

`generationType` เป็น `REFERENCE_2_VIDEO` แปลว่าเป็นการสั่ง Veo ว่า
*"สร้างวิดีโอโดยให้หน้าตาตรงกับรูปที่แนบมาใน `imageUrls`"*

Veo 3 มีนโยบายเข้มมากเรื่องการสร้างวิดีโอที่มีใบหน้าบุคคลจริง โดยเฉพาะบุคคลสาธารณะ
ระบบจะ**สแกนใบหน้าในรูปอ้างอิง** ถ้าตรงกับคนดังที่รู้จัก จะปฏิเสธทันที

จุดสำคัญที่ทำให้เข้าใจผิดกันได้ง่าย: **prompt เขียนว่า `a fictional ... character` อยู่แล้ว**
แต่ยังโดนบล็อก เพราะ Veo ไม่ได้ตัดสินจากคำว่า "fictional" — มันตัดสินจากใบหน้าในรูป
ประกอบกับประโยค `styled and posed to match the appearance in the reference image`
ซึ่งเป็นการสั่งให้ลอกหน้าตาคนในรูปอย่างชัดเจน

ดังนั้น **การแก้คำใน prompt อย่างเดียวไม่มีทางผ่าน** ตราบใดที่ยังส่งรูปเดิมไป

### 2. Retry ที่มีอยู่เดิมไม่ได้แก้อะไรเลย

ดูจาก execution log จะเห็น `Retry Gen 1?` ปรากฏ **2 ครั้ง**:

```
Start Video Generation → Wait For Video → Check Video Status
  → Clip 1 Done? → Still Generating 1? → Retry Gen 1?
  → (สร้างใหม่รอบ 2 ด้วย payload เดิม) → Retry Gen 1? → Stop And Error
```

Retry ส่ง `imageUrls` ตัวเดิมกลับไปอีกครั้ง ผลลัพธ์จึงเหมือนเดิม 100%
Veo ใช้เวลาประมาณ 8–9 นาทีต่อครั้งกว่าจะตอบว่าถูกบล็อก → 2 ครั้ง = **19 นาที**

นี่คือสาเหตุที่ execution ใช้เวลานานผิดปกติเทียบกับรอบที่สำเร็จ (400–600 ms)

### 3. ระบบไม่แยกแยะประเภทความผิดพลาด

`successFlag=3` ถูกเหมารวมเป็น "failed" ทั้งหมด ระบบจึงไม่รู้ว่า
ความผิดพลาดแบบไหน retry แล้วมีโอกาสสำเร็จ (เช่น timeout, server error)
กับแบบไหนที่ retry เหมือนเดิมไปกี่รอบก็ไม่มีวันผ่าน (safety block)

---

## สิ่งที่แก้ไขให้แล้ว

| จุด | เดิม | แก้เป็น |
|---|---|---|
| แยกประเภท error | `successFlag != 1` = failed ทั้งหมด | แยกเป็น `completed` / `processing` / `safety_blocked` / `failed` ตาม `errorMessage` |
| Retry เมื่อโดนบล็อก | ส่ง payload เดิมซ้ำ (รวมรูปเดิม) | **ถอด `imageUrls` ออก** + สลับเป็น `TEXT_2_VIDEO` + ตัดประโยคที่สั่งให้ลอกหน้าออกจาก prompt |
| จำนวนรอบ retry | วนซ้ำจนหมดเวลา | บล็อกแล้วลอง fallback **1 ครั้ง** ถ้าไม่ผ่านหยุดทันที พร้อมบอกสาเหตุ |
| เวลาที่เสีย | 19 นาที | ~9 นาที (fallback 1 ครั้ง) หรือหยุดทันทีถ้า fallback ก็ถูกบล็อก |
| ข้อความแจ้งเตือน | บอกแค่ error ดิบ | บอกว่าเป็นปัญหาที่ "รูปอ้างอิง" พร้อมระบุ URL รูปและแถวในชีตที่ต้องแก้ |
| สถานะในชีต | `Failed` | แยกเป็น `Blocked` (ปัญหาเนื้อหา ต้องแก้ข้อมูลต้นทาง) กับ `Failed` (ปัญหาระบบ) |

### ตรรกะ fallback ใหม่ (node `Build Fallback Payload`)

```js
// ถอดรูปอ้างอิงออก + ตัดคำสั่งลอกใบหน้าออกจาก prompt
generationType: 'TEXT_2_VIDEO'      // เดิม REFERENCE_2_VIDEO
imageUrls: (ไม่ส่ง)                  // เดิมส่งรูปจาก Drive
prompt: stripLikeness(prompt) + ' The character is entirely original and
         fictional, and must not resemble any real or well-known person.'
```

`stripLikeness()` ตัดวลีเหล่านี้ออก:
- `CHARACTER SHEET:`
- `styled and posed to match the appearance in the reference image`
- `the same person as` / `likeness of` / `resembling` / `based on the reference image`

---

## สิ่งที่ลูกค้าต้องตัดสินใจ (สำคัญ)

ระบบที่แก้แล้วจะ**ไม่ล่มและไม่เสียเวลา 19 นาที**อีก แต่ต้องเข้าใจว่า
fallback จะได้ **ตัวละครใหม่ที่ไม่เหมือนคนในรูป** — ไม่ใช่ตัวละครที่หน้าตาตรงกับรูปอ้างอิง

ถ้าต้องการให้วิดีโอมีหน้าตาตรงกับรูปอ้างอิงจริง ๆ มีทางเดียวคือ**เปลี่ยนรูปต้นทาง** ให้เป็น:

1. **ตัวละครที่สร้างขึ้นเอง** (AI-generated character ที่ไม่อิงคนจริง) — แนะนำที่สุด เพราะใช้ซ้ำได้ตลอดและไม่มีปัญหาลิขสิทธิ์
2. **นายแบบ/นางแบบที่จ้างและเซ็นสัญญาอนุญาตแล้ว**
3. **ตัวลูกค้าเองหรือทีมงาน** ที่ยินยอม

**หมายเหตุตรงไปตรงมา:** ถ้ารูปอ้างอิงเป็นบุคคลสาธารณะจริง ๆ ผมไม่แนะนำและไม่ช่วยหาวิธีหลบ
safety filter ครับ การทำวิดีโอโฆษณาที่ใช้ใบหน้าคนดังโดยไม่ได้รับอนุญาตมีความเสี่ยงทางกฎหมาย
(สิทธิในภาพลักษณ์ / พ.ร.บ.คอมพิวเตอร์) มากกว่าปัญหาทางเทคนิคที่แก้อยู่นี้มาก
สิ่งที่แก้ให้คือทำให้ระบบ**ไม่พังและแจ้งเตือนได้ถูกต้อง** เมื่อเจอกรณีแบบนี้

หากรูปเป็นคนธรรมดาแต่ Veo ตรวจผิด (false positive เกิดขึ้นได้) ให้ลองเปลี่ยนมุมรูป
แสง หรือใช้รูปที่ไม่ใช่มุมตรงหน้า มักช่วยได้

---

## วิธีนำไปใช้กับ workflow เดิม (`VideoContentSys1`)

ถ้าไม่ต้องการ import ไฟล์ใหม่ทั้งหมด แก้เฉพาะ 3 จุดนี้ใน workflow เดิมก็พอ:

**จุดที่ 1** — แทนที่ logic ใน node `Clip 1 Done?` ให้แยกประเภท error:

```js
const d = $json.data || {};
const successFlag = Number(d.successFlag ?? -1);
const errorMessage = (d.errorMessage || '').toString();
const isLikenessBlock = /public figure|safety filter|celebrity|likeness/i.test(errorMessage);

if (successFlag === 1) return [{ json: { status: 'completed', video_url: d.response?.resultUrls?.[0] } }];
if (successFlag === 2 || successFlag === 3) {
  return [{ json: { status: isLikenessBlock ? 'safety_blocked' : 'failed', reason: errorMessage } }];
}
return [{ json: { status: 'processing' } }];
```

**จุดที่ 2** — เพิ่ม node `Build Fallback Payload` (Code) ต่อจากสาย `safety_blocked`
โดยใช้โค้ดจากไฟล์ `n8n-video-content-workflow.json` แล้วต่อกลับไปที่ `Start Video Generation`

**จุดที่ 3** — เปลี่ยน `Retry Gen 1?` ให้**ไม่** retry เมื่อ `status === 'safety_blocked'`
(ให้ไปเข้าสาย fallback แทน) เพื่อไม่ให้ส่งรูปเดิมซ้ำอีก

---

## Environment variables ที่เพิ่มเข้ามา

```
VEO_API_BASE   = <base URL ของ Veo API ที่ใช้อยู่>
```

ตัวแปรเดิมที่ยังต้องมี: `GOOGLE_SHEET_ID`, `GDRIVE_FOLDER_ID`, `ELEVENLABS_VOICE_ID`,
`FB_PAGE_ID_1`, `FB_PAGE_ID_2`, `FB_PAGE_ID_3`, `IG_BUSINESS_ACCOUNT_ID`

## คอลัมน์ในชีตที่เพิ่มเข้ามา

| คอลัมน์ | ใช้ทำอะไร |
|---|---|
| `Reference_Image` | URL รูปอ้างอิง (ถ้าเว้นว่าง ระบบจะใช้ `TEXT_2_VIDEO` ตั้งแต่แรก ไม่มีทางโดนบล็อกเรื่องใบหน้า) |
| `Video_URL` | ลิงก์วิดีโอที่โพสต์แล้ว |
| `Platforms` | แพลตฟอร์มที่โพสต์สำเร็จ |
| `Error_Details` | รายละเอียดเมื่อล้มเหลว |
| `Posted_At` / `Failed_At` | เวลา |

สถานะที่เป็นไปได้ในคอลัมน์ `Status`: `Pending` → `Success` / `Blocked` / `Failed`
