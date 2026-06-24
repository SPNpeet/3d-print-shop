#!/usr/bin/env python3
"""
peet-clean-cut backend — ตัดช่วงเงียบ + rough cut + export MP4
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def detect_silence(input_path: str, threshold: float, min_silence: float) -> list:
    """ตรวจหาช่วงเงียบด้วย ffmpeg silencedetect"""
    print(f"[peet-clean-cut] Detecting silence (threshold={threshold}dB, min={min_silence}s)")
    cmd = [
        "ffmpeg", "-i", input_path,
        "-af", f"silencedetect=noise={threshold}dB:d={min_silence}",
        "-f", "null", "-"
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stderr

    silences = []
    current_start = None
    for line in output.split("\n"):
        if "silence_start:" in line:
            try:
                current_start = float(line.split("silence_start:")[1].strip().split()[0])
            except (ValueError, IndexError):
                pass
        elif "silence_end:" in line and current_start is not None:
            try:
                parts = line.split("silence_end:")[1].strip().split()
                end = float(parts[0])
                silences.append({"start": current_start, "end": end})
                current_start = None
            except (ValueError, IndexError):
                pass

    print(f"[peet-clean-cut] Found {len(silences)} silent segments")
    return silences


def get_duration(input_path: str) -> float:
    """หาความยาววิดีโอ"""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-show_entries", "format=duration",
        "-of", "csv=p=0",
        input_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return float(result.stdout.strip())


def build_keep_segments(duration: float, silences: list, padding: float) -> list:
    """สร้าง list ของ segment ที่จะเก็บ"""
    if not silences:
        return [{"start": 0, "end": duration}]

    segments = []
    current_pos = 0

    for silence in silences:
        seg_end = silence["start"] + padding
        if seg_end > current_pos:
            segments.append({"start": current_pos, "end": min(seg_end, duration)})
        current_pos = max(silence["end"] - padding, current_pos)

    if current_pos < duration:
        segments.append({"start": current_pos, "end": duration})

    merged = []
    for seg in segments:
        if seg["end"] - seg["start"] < 0.05:
            continue
        if merged and seg["start"] - merged[-1]["end"] < 0.05:
            merged[-1]["end"] = seg["end"]
        else:
            merged.append(seg)

    return merged


def rough_cut_analysis(transcript_path: str) -> list:
    """วิเคราะห์ transcript หา take ซ้ำ/พูดผิด"""
    print(f"[peet-clean-cut] Analyzing transcript for rough cut...")
    with open(transcript_path, "r", encoding="utf-8") as f:
        transcript = json.load(f)

    remove_segments = []
    segments = transcript.get("segments", [])

    for i in range(len(segments) - 1):
        current = segments[i]["text"].strip()
        next_seg = segments[i + 1]["text"].strip()

        if len(current) < 3:
            remove_segments.append({
                "start": segments[i]["start"],
                "end": segments[i]["end"],
                "reason": "too_short"
            })
            continue

        current_words = set(current.lower().split())
        next_words = set(next_seg.lower().split())
        if current_words and next_words:
            overlap = len(current_words & next_words) / max(len(current_words), 1)
            if overlap > 0.6 and len(current) < len(next_seg):
                remove_segments.append({
                    "start": segments[i]["start"],
                    "end": segments[i]["end"],
                    "reason": "duplicate_take",
                    "overlap": round(overlap, 2)
                })

    print(f"[peet-clean-cut] Found {len(remove_segments)} segments to remove")
    return remove_segments


def export_segments(input_path: str, segments: list, output_path: str, quality: str):
    """Export segments ด้วย ffmpeg concat"""
    print(f"[peet-clean-cut] Exporting {len(segments)} segments...")

    filter_parts = []
    for i, seg in enumerate(segments):
        filter_parts.append(
            f"[0:v]trim=start={seg['start']}:end={seg['end']},setpts=PTS-STARTPTS[v{i}];"
            f"[0:a]atrim=start={seg['start']}:end={seg['end']},asetpts=PTS-STARTPTS[a{i}];"
        )

    concat_v = "".join(f"[v{i}]" for i in range(len(segments)))
    concat_a = "".join(f"[a{i}]" for i in range(len(segments)))
    filter_parts.append(
        f"{concat_v}concat=n={len(segments)}:v=1:a=0[outv];"
        f"{concat_a}concat=n={len(segments)}:v=0:a=1[outa]"
    )

    filter_complex = "".join(filter_parts)

    quality_presets = {
        "low": ["-crf", "28", "-preset", "fast"],
        "medium": ["-crf", "23", "-preset", "medium"],
        "high": ["-crf", "18", "-preset", "slow"],
        "lossless": ["-crf", "0", "-preset", "veryslow"],
    }
    q_args = quality_presets.get(quality, quality_presets["high"])

    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-filter_complex", filter_complex,
        "-map", "[outv]", "-map", "[outa]",
        "-c:v", "libx264", *q_args,
        "-c:a", "aac", "-b:a", "192k",
        output_path
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[ERROR] ffmpeg export failed: {result.stderr}", file=sys.stderr)
        sys.exit(1)

    print(f"[peet-clean-cut] Exported: {output_path}")


def print_summary(original_duration: float, segments: list, output_path: str):
    """แสดง summary"""
    kept_duration = sum(s["end"] - s["start"] for s in segments)
    removed = original_duration - kept_duration
    pct = (removed / original_duration * 100) if original_duration > 0 else 0

    size_mb = os.path.getsize(output_path) / (1024 * 1024) if os.path.exists(output_path) else 0

    print(f"\n{'='*50}")
    print(f"[peet-clean-cut] Summary")
    print(f"  Original:  {original_duration:.1f}s")
    print(f"  After cut: {kept_duration:.1f}s")
    print(f"  Removed:   {removed:.1f}s ({pct:.1f}%)")
    print(f"  Segments:  {len(segments)}")
    print(f"  File size: {size_mb:.1f} MB")
    print(f"{'='*50}\n")


def main():
    parser = argparse.ArgumentParser(description="Peet Edit Kit — Clean Cut")
    parser.add_argument("--input", required=True, help="Input video file")
    parser.add_argument("--silence-threshold", type=float, default=-35, help="Silence threshold (dB)")
    parser.add_argument("--min-silence", type=float, default=0.5, help="Minimum silence duration (s)")
    parser.add_argument("--padding", type=float, default=0.1, help="Padding around cuts (s)")
    parser.add_argument("--rough-cut", action="store_true", help="Enable rough cut mode")
    parser.add_argument("--transcript", help="Transcript JSON (for rough-cut)")
    parser.add_argument("--speed", type=float, default=1.0, help="Playback speed")
    parser.add_argument("--quality", default="high", choices=["low", "medium", "high", "lossless"])
    parser.add_argument("--preview", action="store_true", help="Preview only, don't export")
    parser.add_argument("--output-dir", default="output/cuts", help="Output directory")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"[ERROR] Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)
    name = Path(args.input).stem
    duration = get_duration(args.input)

    silences = detect_silence(args.input, args.silence_threshold, args.min_silence)
    segments = build_keep_segments(duration, silences, args.padding)

    if args.rough_cut:
        if not args.transcript:
            print("[ERROR] --transcript required for rough-cut mode", file=sys.stderr)
            sys.exit(1)
        remove_segs = rough_cut_analysis(args.transcript)
        for rs in remove_segs:
            segments = [
                s for s in segments
                if not (s["start"] >= rs["start"] and s["end"] <= rs["end"])
            ]

    cutlist_path = os.path.join(args.output_dir, f"{name}_cutlist.json")
    with open(cutlist_path, "w", encoding="utf-8") as f:
        json.dump({
            "source": args.input,
            "original_duration": duration,
            "segments": segments,
            "settings": {
                "silence_threshold": args.silence_threshold,
                "min_silence": args.min_silence,
                "padding": args.padding,
                "rough_cut": args.rough_cut
            }
        }, f, ensure_ascii=False, indent=2)
    print(f"[peet-clean-cut] Cutlist saved: {cutlist_path}")

    if args.preview:
        print("[peet-clean-cut] Preview mode — not exporting")
        print_summary(duration, segments, "")
        return

    output_path = os.path.join(args.output_dir, f"{name}_clean.mp4")
    export_segments(args.input, segments, output_path, args.quality)
    print_summary(duration, segments, output_path)

    removed_path = os.path.join(args.output_dir, f"{name}_removed.json")
    with open(removed_path, "w", encoding="utf-8") as f:
        json.dump({"silences": silences, "source": args.input}, f, ensure_ascii=False, indent=2)

    print("[peet-clean-cut] Done!")


if __name__ == "__main__":
    main()
