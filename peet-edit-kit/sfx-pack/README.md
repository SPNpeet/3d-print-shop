# SFX Pack — Peet Edit Kit

Sound effect collection จัดหมวดหมู่สำหรับใช้กับ CapCut workflow

## หมวดหมู่

| Folder | ใช้ตอนไหน | ตัวอย่าง |
|--------|----------|---------|
| `whoosh/` | Transition ระหว่าง scene, swipe | swoosh, slide, air |
| `pop/` | Text popup, element ปรากฏ, emphasize | bubble pop, boing, plop |
| `transition/` | Cut ระหว่าง shot, scene change | tape stop, reverse, riser |
| `notification/` | Alert, highlight, attention | ding, bell, chime |
| `glitch/` | Error effect, digital, tech | static, byte, corrupt |
| `ui/` | Click, tap, interaction | click, toggle, switch |
| `ambient/` | Background, room tone, mood | room, wind, city |

## วิธีเติมไฟล์

### อัตโนมัติ (ผ่าน agent)
```
/peet-find-assets "whoosh" --type sfx --download --category whoosh
/peet-find-assets "pop bubble" --type sfx --download --category pop
/peet-find-assets "notification ding" --type sfx --download --category notification
```

### Manual
วางไฟล์ `.mp3` / `.wav` / `.ogg` ลงในโฟลเดอร์ที่เหมาะสม

## License
ไฟล์ที่ดาวน์โหลดผ่าน peet-find-assets จะมี license log อยู่ที่ `output/assets/_licenses.json`
ตรวจสอบ license ก่อนใช้ commercial เสมอ
