#!/usr/bin/env python3
"""
peet-video-handoff backend — บันทึกและใช้ซ้ำ pattern งานตัดวิดีโอ
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def save_template(name: str, description: str, steps: list, settings: dict, output_dir: str) -> str:
    """บันทึก template"""
    os.makedirs(output_dir, exist_ok=True)

    template = {
        "name": name,
        "description": description,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "version": 1,
        "steps": steps,
        "settings": settings
    }

    safe_name = name.replace(" ", "-").lower()
    path = os.path.join(output_dir, f"{safe_name}.json")

    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            existing = json.load(f)
        template["version"] = existing.get("version", 0) + 1

    with open(path, "w", encoding="utf-8") as f:
        json.dump(template, f, ensure_ascii=False, indent=2)

    print(f"[peet-video-handoff] Template saved: {path} (v{template['version']})")
    return path


def list_templates(template_dir: str):
    """แสดง template ทั้งหมด"""
    if not os.path.exists(template_dir):
        print("[peet-video-handoff] No templates found")
        return

    templates = []
    for f in os.listdir(template_dir):
        if f.endswith(".json"):
            path = os.path.join(template_dir, f)
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            templates.append(data)

    if not templates:
        print("[peet-video-handoff] No templates found")
        return

    print(f"\n{'='*60}")
    print(f"[peet-video-handoff] Templates ({len(templates)})")
    print(f"{'='*60}")
    for t in templates:
        print(f"\n  {t['name']} (v{t.get('version', 1)})")
        print(f"    {t.get('description', '')}")
        print(f"    Created: {t.get('created', 'unknown')}")
        print(f"    Steps: {len(t.get('steps', []))}")
        for i, step in enumerate(t.get("steps", []), 1):
            print(f"      {i}. {step.get('skill', 'unknown')}")
    print(f"\n{'='*60}\n")


def show_template(template_path: str):
    """แสดงรายละเอียด template"""
    with open(template_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"\n{'='*60}")
    print(f"Template: {data['name']} (v{data.get('version', 1)})")
    print(f"Description: {data.get('description', '')}")
    print(f"Created: {data.get('created', 'unknown')}")
    print(f"{'='*60}")

    print("\nSteps:")
    for i, step in enumerate(data.get("steps", []), 1):
        print(f"  {i}. {step.get('skill', 'unknown')}")
        params = step.get("params", {})
        for k, v in params.items():
            print(f"     --{k}: {v}")

    settings = data.get("settings", {})
    if settings:
        print("\nSettings:")
        for k, v in settings.items():
            print(f"  {k}: {v}")

    print(f"\n{'='*60}\n")


def apply_template(template_path: str, input_file: str):
    """ใช้ template กับไฟล์ใหม่"""
    with open(template_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"\n[peet-video-handoff] Applying template: {data['name']}")
    print(f"  Input: {input_file}")
    print(f"  Steps: {len(data.get('steps', []))}")

    steps = data.get("steps", [])
    for i, step in enumerate(steps, 1):
        skill = step.get("skill", "")
        params = step.get("params", {})

        print(f"\n{'─'*40}")
        print(f"  Step {i}/{len(steps)}: {skill}")
        print(f"  Params: {json.dumps(params, ensure_ascii=False)}")

        script_map = {
            "peet-transcribe": "scripts/transcribe.py",
            "peet-analyze": "scripts/analyze.py",
            "peet-clean-cut": "scripts/clean_cut.py",
            "peet-cutout": "scripts/cutout.py",
            "peet-find-assets": "scripts/find_assets.py",
            "peet-capcut": "scripts/capcut_prep.py",
        }

        script = script_map.get(skill)
        if not script:
            print(f"  [SKIP] Unknown skill: {skill}")
            continue

        cmd = ["python", script, "--input", input_file]
        for k, v in params.items():
            if isinstance(v, bool):
                if v:
                    cmd.append(f"--{k.replace('_', '-')}")
            else:
                cmd.extend([f"--{k.replace('_', '-')}", str(v)])

        print(f"  Running: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"  [ERROR] {result.stderr[:200]}")
        else:
            print(f"  [OK] Completed")
            if result.stdout:
                last_lines = result.stdout.strip().split("\n")[-3:]
                for line in last_lines:
                    print(f"    {line}")

    print(f"\n{'='*60}")
    print(f"[peet-video-handoff] Template '{data['name']}' applied successfully!")
    print(f"{'='*60}\n")


def export_template(template_path: str, output_path: str = ""):
    """Export template เป็น JSON"""
    with open(template_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not output_path:
        output_path = f"{data['name'].replace(' ', '-').lower()}_export.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"[peet-video-handoff] Exported: {output_path}")


def import_template(file_path: str, template_dir: str):
    """Import template จาก JSON"""
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    required = ["name", "steps"]
    for key in required:
        if key not in data:
            print(f"[ERROR] Missing required key: {key}", file=sys.stderr)
            sys.exit(1)

    safe_name = data["name"].replace(" ", "-").lower()
    dest = os.path.join(template_dir, f"{safe_name}.json")
    os.makedirs(template_dir, exist_ok=True)

    with open(dest, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"[peet-video-handoff] Imported: {dest}")


def main():
    parser = argparse.ArgumentParser(description="Peet Edit Kit — Video Handoff")
    parser.add_argument("--action", required=True,
                        choices=["save", "list", "show", "apply", "export", "import"])
    parser.add_argument("--name", default="", help="Template name")
    parser.add_argument("--description", default="", help="Template description")
    parser.add_argument("--steps", default="[]", help="Steps JSON array")
    parser.add_argument("--settings", default="{}", help="Settings JSON object")
    parser.add_argument("--template", default="", help="Template name or path")
    parser.add_argument("--input", default="", help="Input file (for apply)")
    parser.add_argument("--file", default="", help="JSON file (for import)")
    parser.add_argument("--output-dir", default="templates", help="Templates directory")
    args = parser.parse_args()

    if args.action == "save":
        steps = json.loads(args.steps)
        settings = json.loads(args.settings)
        save_template(args.name, args.description, steps, settings, args.output_dir)

    elif args.action == "list":
        list_templates(args.output_dir)

    elif args.action == "show":
        path = args.template
        if not path.endswith(".json"):
            path = os.path.join(args.output_dir, f"{path}.json")
        show_template(path)

    elif args.action == "apply":
        path = args.template
        if not path.endswith(".json"):
            path = os.path.join(args.output_dir, f"{path}.json")
        apply_template(path, args.input)

    elif args.action == "export":
        path = args.template
        if not path.endswith(".json"):
            path = os.path.join(args.output_dir, f"{path}.json")
        export_template(path)

    elif args.action == "import":
        import_template(args.file, args.output_dir)

    print("[peet-video-handoff] Done!")


if __name__ == "__main__":
    main()
