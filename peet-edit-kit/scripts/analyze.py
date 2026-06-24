#!/usr/bin/env python3
"""
peet-analyze backend — วิเคราะห์ footage: scene detect, motion, on-screen text, audio
สร้าง context ให้ agent เข้าใจวิดีโอ
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np


def get_video_info(input_path: str) -> dict:
    """ดึงข้อมูลวิดีโอพื้นฐาน"""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_format", "-show_streams",
        input_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    probe = json.loads(result.stdout)

    video_stream = next(
        (s for s in probe.get("streams", []) if s["codec_type"] == "video"), {}
    )
    return {
        "duration": float(probe.get("format", {}).get("duration", 0)),
        "width": int(video_stream.get("width", 0)),
        "height": int(video_stream.get("height", 0)),
        "fps": eval(video_stream.get("r_frame_rate", "30/1")),
        "codec": video_stream.get("codec_name", "unknown"),
        "size_mb": round(int(probe.get("format", {}).get("size", 0)) / 1048576, 1)
    }


def detect_scenes(input_path: str, threshold: float = 30.0) -> list:
    """Scene detection ด้วย histogram comparison"""
    print("[peet-analyze] Detecting scenes...")
    cap = cv2.VideoCapture(input_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    scenes = []
    prev_hist = None
    scene_start = 0.0
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % int(fps / 2) == 0:
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            hist = cv2.calcHist([hsv], [0, 1], None, [50, 60], [0, 180, 0, 256])
            cv2.normalize(hist, hist)

            if prev_hist is not None:
                diff = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CHISQR)
                if diff > threshold:
                    current_time = frame_idx / fps
                    scenes.append({
                        "start": round(scene_start, 2),
                        "end": round(current_time, 2),
                        "duration": round(current_time - scene_start, 2)
                    })
                    scene_start = current_time

            prev_hist = hist
        frame_idx += 1

    total_time = frame_idx / fps
    if scene_start < total_time:
        scenes.append({
            "start": round(scene_start, 2),
            "end": round(total_time, 2),
            "duration": round(total_time - scene_start, 2)
        })

    cap.release()
    print(f"[peet-analyze] Found {len(scenes)} scenes")
    return scenes


def analyze_motion(input_path: str, interval: float = 2.0) -> dict:
    """Motion analysis ด้วย optical flow"""
    print("[peet-analyze] Analyzing motion...")
    cap = cv2.VideoCapture(input_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_interval = max(1, int(fps * interval))

    prev_gray = None
    motion_segments = []
    frame_idx = 0
    intensities = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % frame_interval == 0:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray = cv2.resize(gray, (320, 180))

            if prev_gray is not None:
                flow = cv2.calcOpticalFlowFarneback(
                    prev_gray, gray, None,
                    pyr_scale=0.5, levels=3, winsize=15,
                    iterations=3, poly_n=5, poly_sigma=1.2, flags=0
                )
                mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
                intensity = float(np.mean(mag))
                intensities.append(intensity)

                current_time = frame_idx / fps
                motion_type = "static"
                if intensity > 5:
                    motion_type = "fast_motion"
                elif intensity > 2:
                    motion_type = "slow_pan"
                elif intensity > 0.5:
                    motion_type = "slight"

                motion_segments.append({
                    "time": round(current_time, 2),
                    "intensity": round(intensity, 2),
                    "type": motion_type
                })

            prev_gray = gray
        frame_idx += 1

    cap.release()

    avg_intensity = round(float(np.mean(intensities)), 2) if intensities else 0
    print(f"[peet-analyze] Average motion intensity: {avg_intensity}")

    return {
        "avg_intensity": avg_intensity,
        "max_intensity": round(float(np.max(intensities)), 2) if intensities else 0,
        "segments": motion_segments
    }


def detect_text_regions(input_path: str, interval: float = 2.0) -> list:
    """On-screen text detection (local, ไม่ใช้ OCR cloud)"""
    print("[peet-analyze] Detecting on-screen text regions...")
    cap = cv2.VideoCapture(input_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_interval = max(1, int(fps * interval))

    text_regions = []
    frame_idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % frame_interval == 0:
            current_time = frame_idx / fps
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # MSER for text-like regions
            mser = cv2.MSER_create()
            mser.setMinArea(100)
            mser.setMaxArea(5000)
            regions, _ = mser.detectRegions(gray)

            if len(regions) > 10:
                hulls = [cv2.convexHull(r.reshape(-1, 1, 2)) for r in regions]
                merged_boxes = []
                for hull in hulls:
                    x, y, w, h = cv2.boundingRect(hull)
                    aspect = w / max(h, 1)
                    if 1.5 < aspect < 15 and w > 30:
                        merged_boxes.append([x, y, x + w, y + h])

                if merged_boxes:
                    confidence = min(1.0, len(merged_boxes) / 20)
                    text_regions.append({
                        "time": round(current_time, 2),
                        "regions_count": len(merged_boxes),
                        "confidence": round(confidence, 2),
                        "bboxes": merged_boxes[:5]
                    })

        frame_idx += 1

    cap.release()
    print(f"[peet-analyze] Found text in {len(text_regions)} frames")
    return text_regions


def analyze_audio(input_path: str) -> dict:
    """Audio analysis: loudness, peaks, silence"""
    print("[peet-analyze] Analyzing audio...")
    import librosa
    import soundfile as sf

    wav_tmp = input_path + "_tmp_analysis.wav"
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vn", "-acodec", "pcm_s16le", "-ar", "22050", "-ac", "1",
        wav_tmp
    ]
    subprocess.run(cmd, capture_output=True)

    y, sr = librosa.load(wav_tmp, sr=22050)
    os.remove(wav_tmp)

    rms = librosa.feature.rms(y=y)[0]
    rms_db = 20 * np.log10(rms + 1e-10)
    peak_db = float(20 * np.log10(np.max(np.abs(y)) + 1e-10))
    avg_db = float(np.mean(rms_db))

    silence_threshold = -40
    silence_frames = np.sum(rms_db < silence_threshold)
    silence_pct = round(float(silence_frames / len(rms_db) * 100), 1)

    has_clipping = bool(np.any(np.abs(y) > 0.99))

    lufs_approx = avg_db - 0.691

    return {
        "loudness_lufs_approx": round(lufs_approx, 1),
        "peak_db": round(peak_db, 1),
        "avg_db": round(avg_db, 1),
        "silence_pct": silence_pct,
        "has_clipping": has_clipping,
        "duration": round(len(y) / sr, 2)
    }


def extract_thumbnails(input_path: str, scenes: list, output_dir: str, name: str):
    """Extract key frame thumbnails"""
    thumb_dir = os.path.join(output_dir, "thumbnails")
    os.makedirs(thumb_dir, exist_ok=True)
    print(f"[peet-analyze] Extracting {len(scenes)} thumbnails...")

    for i, scene in enumerate(scenes):
        time = scene["start"] + (scene.get("duration", 1) / 2)
        output = os.path.join(thumb_dir, f"{name}_{i:03d}.jpg")
        cmd = [
            "ffmpeg", "-y", "-ss", str(time),
            "-i", input_path,
            "-vframes", "1", "-q:v", "3",
            output
        ]
        subprocess.run(cmd, capture_output=True)


def generate_recommendations(info: dict, scenes: list, motion: dict, audio: dict) -> list:
    """สร้างคำแนะนำจาก analysis"""
    recs = []

    if audio.get("has_clipping"):
        recs.append("พบ audio clipping — ลดระดับเสียงก่อน export หรือใช้ limiter")
    if audio.get("loudness_lufs_approx", 0) > -10:
        recs.append("เสียงดังเกินไป — target LUFS ควรอยู่ที่ -14 ถึง -16")
    if audio.get("loudness_lufs_approx", 0) < -24:
        recs.append("เสียงเบาเกินไป — เพิ่ม gain หรือ normalize")
    if audio.get("silence_pct", 0) > 15:
        recs.append(f"มีช่วงเงียบ {audio['silence_pct']}% — ใช้ /peet-clean-cut ตัดช่วงเงียบ")

    for seg in motion.get("segments", []):
        if seg.get("intensity", 0) > 8:
            recs.append(f"ช่วง {seg['time']}s มี motion สูงมาก — อาจเป็น camera shake ควร stabilize")
            break

    if len(scenes) > 20:
        recs.append("มีมากกว่า 20 scenes — พิจารณา rough cut เพื่อลด")

    return recs


def generate_summary(info: dict, scenes: list, motion: dict, audio: dict, text_regions: list) -> str:
    """สร้าง agent-readable summary"""
    lines = [
        f"Video Analysis Summary: {info.get('source', 'unknown')}",
        f"Duration: {info['duration']:.1f}s | Resolution: {info['width']}x{info['height']} | FPS: {info['fps']}",
        f"Scenes: {len(scenes)} | Avg motion: {motion['avg_intensity']}",
        f"Audio: {audio.get('loudness_lufs_approx', 'N/A')} LUFS | Peak: {audio.get('peak_db', 'N/A')} dB | Silence: {audio.get('silence_pct', 0)}%",
        f"Text regions detected in {len(text_regions)} frames",
        "",
        "Scene breakdown:"
    ]
    for i, scene in enumerate(scenes[:20]):
        lines.append(f"  [{i+1}] {scene['start']:.1f}s - {scene['end']:.1f}s ({scene.get('duration', 0):.1f}s)")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Peet Edit Kit — Analyze")
    parser.add_argument("--input", required=True, help="Input video file")
    parser.add_argument("--full", action="store_true", help="Full analysis")
    parser.add_argument("--scenes", action="store_true", help="Scene detection only")
    parser.add_argument("--motion", action="store_true", help="Motion analysis only")
    parser.add_argument("--text", action="store_true", help="Text detection only")
    parser.add_argument("--audio", action="store_true", help="Audio analysis only")
    parser.add_argument("--thumbnails", action="store_true", help="Extract thumbnails")
    parser.add_argument("--interval", type=float, default=2.0, help="Analysis interval (seconds)")
    parser.add_argument("--output-dir", default="output/analysis", help="Output directory")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"[ERROR] Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)
    name = Path(args.input).stem

    do_all = args.full or not (args.scenes or args.motion or args.text or args.audio)

    info = get_video_info(args.input)
    info["source"] = args.input

    scenes_data = []
    motion_data = {}
    text_data = []
    audio_data = {}

    if do_all or args.scenes:
        scenes_data = detect_scenes(args.input)
    if do_all or args.motion:
        motion_data = analyze_motion(args.input, args.interval)
    if do_all or args.text:
        text_data = detect_text_regions(args.input, args.interval)
    if do_all or args.audio:
        audio_data = analyze_audio(args.input)

    if args.thumbnails and scenes_data:
        extract_thumbnails(args.input, scenes_data, args.output_dir, name)

    recommendations = generate_recommendations(info, scenes_data, motion_data, audio_data)

    report = {
        "source": args.input,
        "duration": info["duration"],
        "resolution": f"{info['width']}x{info['height']}",
        "fps": info["fps"],
        "codec": info["codec"],
        "size_mb": info["size_mb"],
        "scenes": scenes_data,
        "audio": audio_data,
        "text_regions": text_data,
        "motion_profile": motion_data,
        "recommendations": recommendations
    }

    report_path = os.path.join(args.output_dir, f"{name}_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"[peet-analyze] Report saved: {report_path}")

    if scenes_data:
        scenes_path = os.path.join(args.output_dir, f"{name}_scenes.json")
        with open(scenes_path, "w", encoding="utf-8") as f:
            json.dump(scenes_data, f, ensure_ascii=False, indent=2)

    summary = generate_summary(info, scenes_data, motion_data, audio_data, text_data)
    summary_path = os.path.join(args.output_dir, f"{name}_summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(summary)
    print(f"[peet-analyze] Summary saved: {summary_path}")

    print(f"\n{'='*50}")
    print(summary)
    if recommendations:
        print("\nRecommendations:")
        for r in recommendations:
            print(f"  • {r}")
    print(f"{'='*50}\n")

    print("[peet-analyze] Done!")


if __name__ == "__main__":
    main()
