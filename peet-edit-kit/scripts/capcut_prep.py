#!/usr/bin/env python3
"""
peet-capcut backend — เตรียมงานเข้า CapCut Desktop
จัดโฟลเดอร์ สร้าง timeline map สร้าง import guide
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path


def prepare_project(
    input_files: list,
    srt_file: str,
    sfx_dir: str,
    output_dir: str,
    ratio: str = "9:16",
    name: str = "project"
):
    """เตรียมไฟล์ทั้งหมดเข้า CapCut"""
    print(f"[peet-capcut] Preparing project: {name}")

    dirs = {
        "video": os.path.join(output_dir, "video"),
        "audio": os.path.join(output_dir, "audio"),
        "captions": os.path.join(output_dir, "captions"),
        "overlays": os.path.join(output_dir, "overlays"),
    }
    for d in dirs.values():
        os.makedirs(d, exist_ok=True)

    file_manifest = {"video": [], "audio": [], "captions": [], "overlays": []}

    for i, f in enumerate(input_files):
        if not os.path.exists(f):
            print(f"[WARN] File not found: {f}")
            continue

        ext = Path(f).suffix.lower()
        if ext in (".mp4", ".mov", ".mkv", ".avi"):
            dest = os.path.join(dirs["video"], f"{i+1:02d}_{Path(f).name}")
            shutil.copy2(f, dest)
            file_manifest["video"].append(dest)
        elif ext in (".mp3", ".wav", ".ogg", ".m4a"):
            dest = os.path.join(dirs["audio"], f"{i+1:02d}_{Path(f).name}")
            shutil.copy2(f, dest)
            file_manifest["audio"].append(dest)
        elif ext in (".png", ".jpg", ".webp"):
            dest = os.path.join(dirs["overlays"], f"{i+1:02d}_{Path(f).name}")
            shutil.copy2(f, dest)
            file_manifest["overlays"].append(dest)

    if srt_file and os.path.exists(srt_file):
        dest = os.path.join(dirs["captions"], Path(srt_file).name)
        shutil.copy2(srt_file, dest)
        file_manifest["captions"].append(dest)

        ass_file = srt_file.replace(".srt", "_karaoke.ass")
        if os.path.exists(ass_file):
            dest = os.path.join(dirs["captions"], Path(ass_file).name)
            shutil.copy2(ass_file, dest)
            file_manifest["captions"].append(dest)

    if sfx_dir and os.path.exists(sfx_dir):
        for root, _, files in os.walk(sfx_dir):
            for f in files:
                if f.lower().endswith((".mp3", ".wav", ".ogg")):
                    src = os.path.join(root, f)
                    category = os.path.basename(root)
                    dest = os.path.join(dirs["audio"], f"sfx_{category}_{f}")
                    shutil.copy2(src, dest)
                    file_manifest["audio"].append(dest)

    manifest_path = os.path.join(output_dir, "_file_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(file_manifest, f, ensure_ascii=False, indent=2)

    generate_import_guide(output_dir, file_manifest, ratio, name)
    print(f"[peet-capcut] Project ready at: {output_dir}")
    return file_manifest


def generate_import_guide(output_dir: str, manifest: dict, ratio: str, name: str):
    """สร้าง step-by-step import guide"""
    ratio_map = {
        "9:16": ("1080x1920", "TikTok / Reels / Shorts"),
        "16:9": ("1920x1080", "YouTube / Landscape"),
        "1:1": ("1080x1080", "Instagram Feed"),
        "4:5": ("1080x1350", "Instagram Portrait"),
    }
    res, platform = ratio_map.get(ratio, ("1080x1920", "Custom"))

    guide = f"""# CapCut Import Guide — {name}
# สร้างโดย Peet Edit Kit

## Step 1: สร้าง Project
- เปิด CapCut Desktop
- New Project → ตั้งชื่อ "{name}"
- ตั้ง Canvas: {ratio} ({res}) สำหรับ {platform}

## Step 2: Import Video
"""
    for f in manifest.get("video", []):
        guide += f"- Import: {os.path.basename(f)}\n"
    guide += "- ลาก video ลง Main Track (V1)\n"

    guide += "\n## Step 3: Import Captions\n"
    for f in manifest.get("captions", []):
        fname = os.path.basename(f)
        if fname.endswith(".srt"):
            guide += f"- Import SRT: {fname} → Text > Import Subtitle\n"
        elif fname.endswith(".ass"):
            guide += f"- Karaoke ASS: {fname} → ใช้เป็น reference สำหรับ manual caption\n"

    guide += "\n## Step 4: Import Audio / SFX\n"
    for f in manifest.get("audio", []):
        fname = os.path.basename(f)
        if "sfx_" in fname:
            guide += f"- SFX: {fname} → วางใน Audio Track ตรงจุด transition\n"
        else:
            guide += f"- Audio: {fname} → วางใน Audio Track (A2)\n"

    guide += "\n## Step 5: Import Overlays\n"
    for f in manifest.get("overlays", []):
        guide += f"- Overlay: {os.path.basename(f)} → วางใน Track V2 (เหนือ video)\n"

    guide += f"""
## Step 6: Adjust & Export
- ปรับ timing ของแต่ละ element
- ดู _timeline_map.json สำหรับตำแหน่งที่แนะนำ
- Export: {res}, 30fps, High Quality (H.264)
- Bitrate: 15-20 Mbps สำหรับ {platform}

## Tips
- ใช้ CapCut Auto Caption สำหรับ style ที่ต้องการ
- SFX ควรวางตรงจุดตัด (transition point)
- Overlay cutout วางเป็น layer บนสุด
- ถ้าใช้ karaoke style → ทำ manual caption ตาม timing ใน .ass file
"""

    guide_path = os.path.join(output_dir, "_import_guide.txt")
    with open(guide_path, "w", encoding="utf-8") as f:
        f.write(guide)
    print(f"[peet-capcut] Import guide: {guide_path}")


def create_sfx_layout(cutlist_path: str, sfx_dir: str, output_dir: str):
    """จัด SFX ตามจังหวะตัด"""
    print("[peet-capcut] Creating SFX layout from cutlist...")

    with open(cutlist_path, "r", encoding="utf-8") as f:
        cutlist = json.load(f)

    sfx_files = {}
    if os.path.exists(sfx_dir):
        for root, _, files in os.walk(sfx_dir):
            category = os.path.basename(root)
            for f in files:
                if f.lower().endswith((".mp3", ".wav", ".ogg")):
                    sfx_files.setdefault(category, []).append(os.path.join(root, f))

    sfx_map = {"transitions": [], "sfx_dir": sfx_dir}
    segments = cutlist.get("segments", [])

    for i in range(1, len(segments)):
        cut_point = segments[i]["start"]
        category = "whoosh" if i % 3 == 0 else ("pop" if i % 3 == 1 else "transition")
        available = sfx_files.get(category, sfx_files.get("whoosh", []))

        sfx_map["transitions"].append({
            "time": round(cut_point, 2),
            "suggested_category": category,
            "suggested_file": available[i % len(available)] if available else None,
            "segment_index": i
        })

    sfx_map_path = os.path.join(output_dir, "_sfx_map.json")
    with open(sfx_map_path, "w", encoding="utf-8") as f:
        json.dump(sfx_map, f, ensure_ascii=False, indent=2)
    print(f"[peet-capcut] SFX map: {sfx_map_path}")
    return sfx_map


def create_timeline_map(manifest: dict, output_dir: str):
    """สร้าง timeline map"""
    timeline = {
        "tracks": {
            "V1_main_video": [os.path.basename(f) for f in manifest.get("video", [])],
            "V2_overlays": [os.path.basename(f) for f in manifest.get("overlays", [])],
            "A1_original_audio": "from V1",
            "A2_music_sfx": [os.path.basename(f) for f in manifest.get("audio", [])],
            "T1_captions": [os.path.basename(f) for f in manifest.get("captions", [])]
        },
        "notes": [
            "V1 = main video track",
            "V2 = overlay/cutout track (เหนือ V1)",
            "A1 = original audio จาก video",
            "A2 = SFX + background music",
            "T1 = subtitle/caption track"
        ]
    }

    path = os.path.join(output_dir, "_timeline_map.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(timeline, f, ensure_ascii=False, indent=2)
    print(f"[peet-capcut] Timeline map: {path}")


def main():
    parser = argparse.ArgumentParser(description="Peet Edit Kit — CapCut Prep")
    parser.add_argument("--action", required=True,
                        choices=["prepare", "sfx-layout", "overlay-prep", "project-template", "export-guide"])
    parser.add_argument("--input", nargs="*", default=[], help="Input files")
    parser.add_argument("--srt", default="", help="SRT subtitle file")
    parser.add_argument("--sfx-dir", default="sfx-pack", help="SFX directory")
    parser.add_argument("--cutlist", default="", help="Cutlist JSON (for sfx-layout)")
    parser.add_argument("--name", default="project", help="Project name")
    parser.add_argument("--ratio", default="9:16", help="Aspect ratio")
    parser.add_argument("--output-dir", default="output/capcut-ready", help="Output directory")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    if args.action == "prepare":
        manifest = prepare_project(
            args.input, args.srt, args.sfx_dir,
            args.output_dir, args.ratio, args.name
        )
        create_timeline_map(manifest, args.output_dir)

    elif args.action == "sfx-layout":
        if not args.cutlist:
            print("[ERROR] --cutlist required for sfx-layout", file=sys.stderr)
            sys.exit(1)
        create_sfx_layout(args.cutlist, args.sfx_dir, args.output_dir)

    elif args.action == "project-template":
        os.makedirs(os.path.join(args.output_dir, "video"), exist_ok=True)
        os.makedirs(os.path.join(args.output_dir, "audio"), exist_ok=True)
        os.makedirs(os.path.join(args.output_dir, "captions"), exist_ok=True)
        os.makedirs(os.path.join(args.output_dir, "overlays"), exist_ok=True)
        generate_import_guide(args.output_dir, {"video": [], "audio": [], "captions": [], "overlays": []}, args.ratio, args.name)

    print("[peet-capcut] Done!")


if __name__ == "__main__":
    main()
