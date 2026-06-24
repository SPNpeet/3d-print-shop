#!/usr/bin/env python3
"""
peet-director backend — sub-agent ตัวกำกับ
รับคลิปยาว วิเคราะห์ ถาม user แล้วสั่ง pipeline ทั้งหมด
"""

import argparse
import glob
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SCRIPTS_DIR = os.path.dirname(__file__)

MOOD_SUGGESTIONS = {
    "talking_head": ["funny", "educational", "dramatic", "trend-tiktok"],
    "vlog": ["chill", "cinematic", "trend-tiktok"],
    "review": ["hype", "educational", "trend-tiktok"],
    "asmr_like": ["asmr", "chill"],
    "group": ["funny", "hype", "trend-meme"],
    "general": ["trend-tiktok", "funny", "chill", "educational"],
}


def collect_inputs(input_paths: list) -> list:
    """รวบรวม input files"""
    files = []
    for path in input_paths:
        if path.startswith("http://") or path.startswith("https://"):
            print(f"[peet-director] Downloading: {path}")
            dl_dir = os.path.join("output", "transcripts")
            os.makedirs(dl_dir, exist_ok=True)
            cmd = [
                "yt-dlp", "-o", os.path.join(dl_dir, "%(title)s.%(ext)s"),
                "--print", "after_move:filepath", path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                dl_path = result.stdout.strip().split("\n")[-1]
                files.append(dl_path)
                print(f"[peet-director] Downloaded: {dl_path}")
            else:
                print(f"[peet-director] Download failed: {result.stderr[:200]}")
        elif os.path.isdir(path):
            for ext in ("*.mp4", "*.mov", "*.mkv", "*.avi", "*.webm"):
                files.extend(sorted(glob.glob(os.path.join(path, ext))))
            print(f"[peet-director] Found {len(files)} files in {path}")
        elif os.path.isfile(path):
            files.append(path)
        else:
            print(f"[peet-director] Not found: {path}")

    return files


def analyze_all(files: list) -> list:
    """วิเคราะห์ทุกไฟล์"""
    reports = []
    for f in files:
        print(f"\n[peet-director] Analyzing: {os.path.basename(f)}")
        cmd = [
            sys.executable, os.path.join(SCRIPTS_DIR, "analyze.py"),
            "--input", f, "--full",
            "--output-dir", "output/analysis"
        ]
        subprocess.run(cmd, capture_output=True, text=True)

        name = Path(f).stem
        report_path = os.path.join("output", "analysis", f"{name}_report.json")
        if os.path.exists(report_path):
            with open(report_path, "r", encoding="utf-8") as fh:
                reports.append(json.load(fh))
        else:
            reports.append({"source": f, "duration": 0})

    return reports


def detect_content_type(report: dict) -> str:
    """ตรวจ content type จาก analysis"""
    scenes = report.get("scenes", [])
    audio = report.get("audio", {})
    motion = report.get("motion_profile", {})
    duration = report.get("duration", 0)

    num_scenes = len(scenes)
    avg_motion = motion.get("avg_intensity", 0) if isinstance(motion, dict) else 0
    silence_pct = audio.get("silence_pct", 0) if isinstance(audio, dict) else 0

    if num_scenes <= 3 and avg_motion < 15 and silence_pct < 20:
        return "talking_head"
    if num_scenes > 10 and avg_motion > 20:
        return "vlog"
    if silence_pct > 40 and avg_motion < 10:
        return "asmr_like"
    if num_scenes <= 5 and avg_motion < 30:
        return "review"
    return "general"


def suggest_mood(content_type: str) -> list:
    """แนะนำ mood ตาม content type"""
    return MOOD_SUGGESTIONS.get(content_type, MOOD_SUGGESTIONS["general"])


def create_director_plan(
    files: list,
    reports: list,
    output_mode: str,
    mood: str,
    platform: str,
    intensity: int = 7
) -> dict:
    """สร้าง director plan"""
    total_duration = sum(r.get("duration", 0) for r in reports)
    content_types = [detect_content_type(r) for r in reports]

    plan = {
        "created": datetime.now().isoformat(),
        "files": [os.path.basename(f) for f in files],
        "total_files": len(files),
        "total_duration": round(total_duration, 1),
        "content_types": content_types,
        "output_mode": output_mode,
        "mood": mood,
        "platform": platform,
        "intensity": intensity,
        "pipeline": []
    }

    plan["pipeline"].append({
        "step": 1,
        "skill": "peet-transcribe",
        "description": "ถอดเสียงทุกไฟล์",
        "params": {"lang": "th", "model": "large-v3", "karaoke": True}
    })

    plan["pipeline"].append({
        "step": 2,
        "skill": "peet-clean-cut",
        "description": "ตัดช่วงเงียบ + rough cut",
        "params": {"rough_cut": True}
    })

    plan["pipeline"].append({
        "step": 3,
        "skill": "peet-tone",
        "description": f"Apply mood: {mood}",
        "params": {"mood": mood, "intensity": intensity, "auto_sfx": True}
    })

    plan["pipeline"].append({
        "step": 4,
        "skill": "peet-find-assets",
        "description": f"หา SFX + เพลง สำหรับ mood: {mood}",
        "params": {"type": "sfx", "download": True}
    })

    if output_mode == "merge" and len(files) > 1:
        plan["pipeline"].append({
            "step": 5,
            "skill": "merge",
            "description": "รวมคลิปทั้งหมดเป็นคลิปเดียว",
            "params": {"transition": mood}
        })

    if output_mode == "multi":
        plan["pipeline"].append({
            "step": 5,
            "skill": "split",
            "description": f"แบ่งเป็นคลิปสั้นหลายตัว",
            "params": {
                "max_duration": 60 if platform in ("tiktok", "shorts") else 90,
                "platform": platform
            }
        })

    plan["pipeline"].append({
        "step": len(plan["pipeline"]) + 1,
        "skill": "peet-capcut",
        "description": "เตรียมทุกอย่างเข้า CapCut Desktop",
        "params": {
            "action": "prepare",
            "ratio": "9:16" if platform in ("tiktok", "reels", "shorts") else "16:9"
        }
    })

    return plan


def execute_pipeline(plan: dict, files: list, log_path: str):
    """Execute pipeline ตาม plan"""
    log_lines = [f"Director Pipeline Log — {datetime.now().isoformat()}\n"]
    log_lines.append(f"Files: {', '.join(plan['files'])}")
    log_lines.append(f"Mood: {plan['mood']} | Mode: {plan['output_mode']} | Platform: {plan['platform']}\n")

    for step in plan.get("pipeline", []):
        skill = step.get("skill", "")
        desc = step.get("description", "")
        params = step.get("params", {})
        step_num = step.get("step", 0)

        print(f"\n{'─'*50}")
        print(f"[peet-director] Step {step_num}: {desc}")
        log_lines.append(f"\n--- Step {step_num}: {skill} ---")
        log_lines.append(f"Description: {desc}")

        script_map = {
            "peet-transcribe": "transcribe.py",
            "peet-clean-cut": "clean_cut.py",
            "peet-tone": "tone_edit.py",
            "peet-find-assets": "find_assets.py",
            "peet-cutout": "cutout.py",
            "peet-capcut": "capcut_prep.py",
        }

        script_name = script_map.get(skill)
        if not script_name:
            if skill == "merge":
                merge_clips(files, plan.get("mood", "chill"))
                log_lines.append("Merged clips")
                continue
            elif skill == "split":
                split_clips(files, params)
                log_lines.append("Split into short clips")
                continue
            else:
                log_lines.append(f"Skipped: no script for {skill}")
                continue

        for f in files:
            cmd = [sys.executable, os.path.join(SCRIPTS_DIR, script_name)]

            if skill == "peet-tone":
                cmd.extend(["--input", f, "--mood", params.get("mood", "trend-tiktok")])
                cmd.extend(["--intensity", str(params.get("intensity", 7))])
            elif skill == "peet-find-assets":
                from tone_edit import get_builtin_preset
                preset = get_builtin_preset(plan.get("mood", "trend-tiktok"))
                music_query = preset.get("music", {}).get("mood_query", "upbeat")
                cmd.extend(["--query", music_query, "--type", "sfx", "--count", "5"])
            elif skill == "peet-capcut":
                name = Path(f).stem
                cut_file = os.path.join("output", "cuts", f"{name}_clean.mp4")
                actual = cut_file if os.path.exists(cut_file) else f
                cmd.extend(["--action", "prepare", "--input", actual])
                cmd.extend(["--ratio", params.get("ratio", "9:16")])
            else:
                cmd.extend(["--input", f])
                for k, v in params.items():
                    if isinstance(v, bool):
                        if v:
                            cmd.append(f"--{k.replace('_', '-')}")
                    else:
                        cmd.extend([f"--{k.replace('_', '-')}", str(v)])

            print(f"  Running: {os.path.basename(f)}")
            result = subprocess.run(cmd, capture_output=True, text=True)

            status = "OK" if result.returncode == 0 else "FAIL"
            log_lines.append(f"  {os.path.basename(f)}: {status}")

            if result.returncode != 0 and result.stderr:
                log_lines.append(f"    Error: {result.stderr[:200]}")
            if result.stdout:
                last = result.stdout.strip().split("\n")[-1]
                print(f"    {last}")

    with open(log_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log_lines))
    print(f"\n[peet-director] Log saved: {log_path}")


def merge_clips(files: list, mood: str):
    """รวมหลายคลิปเป็นคลิปเดียว"""
    if len(files) < 2:
        return

    print("[peet-director] Merging clips...")
    concat_list = os.path.join("output", "cuts", "_concat_list.txt")

    with open(concat_list, "w") as f:
        for clip in files:
            name = Path(clip).stem
            cut_file = os.path.join("output", "cuts", f"{name}_clean.mp4")
            actual = cut_file if os.path.exists(cut_file) else clip
            f.write(f"file '{os.path.abspath(actual)}'\n")

    output = os.path.join("output", "cuts", "merged_output.mp4")
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", concat_list,
        "-c:v", "libx264", "-crf", "18",
        "-c:a", "aac", "-b:a", "192k",
        output
    ]
    subprocess.run(cmd, capture_output=True)
    print(f"[peet-director] Merged: {output}")


def split_clips(files: list, params: dict):
    """แบ่งคลิปยาวเป็นหลายคลิปสั้น"""
    max_dur = params.get("max_duration", 60)

    for f in files:
        name = Path(f).stem
        cut_file = os.path.join("output", "cuts", f"{name}_clean.mp4")
        actual = cut_file if os.path.exists(cut_file) else f

        cmd = [
            "ffprobe", "-v", "quiet",
            "-show_entries", "format=duration",
            "-of", "csv=p=0", actual
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        try:
            duration = float(result.stdout.strip())
        except ValueError:
            continue

        if duration <= max_dur:
            print(f"[peet-director] {name}: already short ({duration:.0f}s)")
            continue

        num_parts = int(duration / max_dur) + 1
        print(f"[peet-director] Splitting {name} into {num_parts} parts...")

        for i in range(num_parts):
            start = i * max_dur
            part_output = os.path.join("output", "cuts", f"{name}_part{i+1}.mp4")
            cmd = [
                "ffmpeg", "-y",
                "-ss", str(start),
                "-i", actual,
                "-t", str(max_dur),
                "-c:v", "libx264", "-crf", "18",
                "-c:a", "aac", "-b:a", "192k",
                part_output
            ]
            subprocess.run(cmd, capture_output=True)
            print(f"  Part {i+1}: {part_output}")


def display_summary(plan: dict, reports: list):
    """แสดง summary ก่อน execute"""
    print(f"\n{'='*60}")
    print(f"  DIRECTOR PLAN")
    print(f"{'='*60}")
    print(f"  Files: {plan['total_files']}")
    print(f"  Total duration: {plan['total_duration']:.0f}s ({plan['total_duration']/60:.1f} min)")
    print(f"  Content types: {', '.join(plan['content_types'])}")
    print(f"  Output mode: {plan['output_mode']}")
    print(f"  Mood: {plan['mood']}")
    print(f"  Platform: {plan['platform']}")
    print(f"  Intensity: {plan['intensity']}/10")

    print(f"\n  Pipeline ({len(plan['pipeline'])} steps):")
    for step in plan["pipeline"]:
        print(f"    {step['step']}. [{step['skill']}] {step['description']}")

    suggestions = suggest_mood(plan["content_types"][0] if plan["content_types"] else "general")
    if plan["mood"] not in suggestions:
        print(f"\n  Tip: สำหรับ {plan['content_types'][0]} แนะนำ mood: {', '.join(suggestions)}")

    print(f"\n{'='*60}\n")


def interactive_questions(files: list, reports: list) -> dict:
    """ถาม user (สำหรับ --ask mode) — output เป็น JSON สำหรับ agent ใช้"""
    total_duration = sum(r.get("duration", 0) for r in reports)
    content_types = [detect_content_type(r) for r in reports]
    primary_type = content_types[0] if content_types else "general"

    questions = {
        "total_duration": round(total_duration, 1),
        "total_files": len(files),
        "detected_content_type": primary_type,
        "suggested_moods": suggest_mood(primary_type),
        "questions": [
            {
                "id": "output_mode",
                "question": f"คลิปนี้ยาว {total_duration:.0f}s ({total_duration/60:.1f} min) — อยากได้แบบไหน?",
                "options": [
                    {"value": "short", "label": "คลิปสั้น (< 60s สำหรับ TikTok/Reels)"},
                    {"value": "long", "label": "คลิปยาว (YouTube)"},
                    {"value": "multi", "label": "ตัดเป็นหลายคลิปสั้น (series)"},
                ]
            },
            {
                "id": "mood",
                "question": "อยากได้โทนไหน?",
                "options": [
                    {"value": "funny", "label": "ตลก — จังหวะเร็ว SFX เยอะ"},
                    {"value": "sad", "label": "เศร้า — ช้า อารมณ์ เพลงอ่อน"},
                    {"value": "hype", "label": "มันส์ — ตัดเร็ว bass drop"},
                    {"value": "dramatic", "label": "ดราม่า — tension pause reveal"},
                    {"value": "chill", "label": "สบาย — lo-fi pastel"},
                    {"value": "horror", "label": "สยอง — เงียบ→ดัง dark"},
                    {"value": "trend-tiktok", "label": "เทรนด์ TikTok — hook 1วิ"},
                    {"value": "trend-meme", "label": "มีม — vine boom insert มุก"},
                    {"value": "educational", "label": "สอน — clean highlight keyword"},
                    {"value": "cinematic", "label": "หนัง — letterbox color grade"},
                    {"value": "motivational", "label": "แรงบันดาลใจ — build-up epic"},
                    {"value": "asmr", "label": "ASMR — เบา minimal เน้นเสียง"},
                ],
                "suggested": suggest_mood(primary_type)
            },
            {
                "id": "platform",
                "question": "Platform ไหน?",
                "options": [
                    {"value": "tiktok", "label": "TikTok (9:16, < 60s)"},
                    {"value": "reels", "label": "Instagram Reels (9:16, < 90s)"},
                    {"value": "shorts", "label": "YouTube Shorts (9:16, < 60s)"},
                    {"value": "youtube", "label": "YouTube (16:9)"},
                    {"value": "general", "label": "ทั่วไป"},
                ]
            }
        ]
    }

    if len(files) > 1:
        questions["questions"][0]["options"].append(
            {"value": "merge", "label": "รวมหลายคลิปเป็นอันเดียว"}
        )

    return questions


def main():
    parser = argparse.ArgumentParser(description="Peet Edit Kit — Director")
    parser.add_argument("--input", nargs="+", required=True, help="Input files/URLs/directories")
    parser.add_argument("--auto", action="store_true", help="Auto mode (no questions)")
    parser.add_argument("--ask", action="store_true", help="Ask mode (default)")
    parser.add_argument("--short", action="store_true", help="Output short clip")
    parser.add_argument("--long", action="store_true", help="Output long clip")
    parser.add_argument("--multi", action="store_true", help="Split into multiple shorts")
    parser.add_argument("--merge", action="store_true", help="Merge multiple clips")
    parser.add_argument("--mood", default="", help="Mood preset")
    parser.add_argument("--platform", default="tiktok", help="Target platform")
    parser.add_argument("--intensity", type=int, default=7, help="Effect intensity 1-10")
    parser.add_argument("--output-dir", default="output", help="Output directory")
    args = parser.parse_args()

    for subdir in ["transcripts", "captions", "cuts", "cutouts", "assets", "analysis", "capcut-ready", "director"]:
        os.makedirs(os.path.join(args.output_dir, subdir), exist_ok=True)

    print(f"\n{'='*60}")
    print(f"  PEET DIRECTOR — Sub-Agent ตัวกำกับ")
    print(f"{'='*60}\n")

    files = collect_inputs(args.input)
    if not files:
        print("[ERROR] No input files found")
        sys.exit(1)

    print(f"[peet-director] Found {len(files)} file(s)")

    print("\n[peet-director] Phase 1: Analyzing footage...")
    reports = analyze_all(files)

    output_mode = "short"
    if args.short:
        output_mode = "short"
    elif args.long:
        output_mode = "long"
    elif args.multi:
        output_mode = "multi"
    elif args.merge:
        output_mode = "merge"

    mood = args.mood
    if not mood:
        content_type = detect_content_type(reports[0]) if reports else "general"
        suggestions = suggest_mood(content_type)
        mood = suggestions[0]

    if not args.auto:
        print("\n[peet-director] Phase 2: Generating questions for agent...")
        questions = interactive_questions(files, reports)
        questions_path = os.path.join(args.output_dir, "director", "questions.json")
        with open(questions_path, "w", encoding="utf-8") as f:
            json.dump(questions, f, ensure_ascii=False, indent=2)
        print(f"[peet-director] Questions saved: {questions_path}")
        print("[peet-director] Agent should read questions.json and ask user")

        if not args.mood:
            print(f"\n[peet-director] Suggested mood: {mood}")
            print(f"  (Based on content type: {detect_content_type(reports[0]) if reports else 'unknown'})")
            print(f"  Other options: {', '.join(suggest_mood(detect_content_type(reports[0]) if reports else 'general'))}")

    print(f"\n[peet-director] Phase 3: Creating plan...")
    plan = create_director_plan(files, reports, output_mode, mood, args.platform, args.intensity)

    plan_path = os.path.join(args.output_dir, "director", "director_plan.json")
    with open(plan_path, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)

    display_summary(plan, reports)

    if args.auto:
        print("[peet-director] Phase 4: Executing pipeline...")
        log_path = os.path.join(args.output_dir, "director", "director_log.txt")
        execute_pipeline(plan, files, log_path)

        print(f"\n{'='*60}")
        print(f"  DIRECTOR COMPLETE")
        print(f"{'='*60}")
        print(f"  Output: {args.output_dir}/")
        print(f"  Plan: {plan_path}")
        print(f"  Log: {log_path}")
        print(f"  CapCut guide: output/capcut-ready/_mood_guide.txt")
        print(f"{'='*60}\n")
    else:
        print("[peet-director] Plan ready — agent should confirm with user before executing")
        print(f"  To execute: python scripts/director.py --input {' '.join(args.input)} --auto --mood {mood}")

    print("[peet-director] Done!")


if __name__ == "__main__":
    main()
