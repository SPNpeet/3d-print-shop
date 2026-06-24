#!/usr/bin/env python3
"""
peet-cutout backend — ลบพื้นหลัง สร้าง cutout โปร่งใส
รองรับ image + video + batch
"""

import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image
from rembg import remove, new_session
import numpy as np


SUPPORTED_IMAGES = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}
SUPPORTED_VIDEOS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}


def get_rembg_model(cutout_type: str) -> str:
    """เลือก model ตาม type"""
    models = {
        "auto": "u2net",
        "person": "u2net_human_seg",
        "object": "isnet-general-use",
        "text": "u2net",
    }
    return models.get(cutout_type, "u2net")


def process_image(
    input_path: str,
    output_dir: str,
    cutout_type: str = "auto",
    edge_refine: bool = False,
    resize_width: int = 0,
    save_mask: bool = True,
) -> str:
    """ลบพื้นหลังจากภาพ"""
    name = Path(input_path).stem
    print(f"[peet-cutout] Processing image: {input_path}")

    model_name = get_rembg_model(cutout_type)
    session = new_session(model_name)

    img = Image.open(input_path).convert("RGBA")
    result = remove(img, session=session)

    if edge_refine:
        result = refine_edges(result)

    if resize_width > 0:
        ratio = resize_width / result.width
        new_height = int(result.height * ratio)
        result = result.resize((resize_width, new_height), Image.LANCZOS)

    output_path = os.path.join(output_dir, f"{name}_cutout.png")
    result.save(output_path, "PNG")
    print(f"[peet-cutout] Saved: {output_path}")

    if save_mask:
        alpha = result.split()[-1]
        mask_path = os.path.join(output_dir, f"{name}_mask.png")
        alpha.save(mask_path, "PNG")
        print(f"[peet-cutout] Mask saved: {mask_path}")

    return output_path


def refine_edges(img: Image.Image) -> Image.Image:
    """Refine ขอบด้วย feathering"""
    import cv2

    arr = np.array(img)
    alpha = arr[:, :, 3]

    alpha = cv2.GaussianBlur(alpha, (3, 3), 0)

    _, alpha = cv2.threshold(alpha, 10, 255, cv2.THRESH_BINARY)
    alpha = cv2.GaussianBlur(alpha, (5, 5), 1)

    arr[:, :, 3] = alpha
    return Image.fromarray(arr)


def process_video(
    input_path: str,
    output_dir: str,
    cutout_type: str = "auto",
    edge_refine: bool = False,
    fps: int = 30,
    output_format: str = "mov",
    start: float = 0,
    end: float = 0,
    resize_width: int = 0,
) -> str:
    """ลบพื้นหลังจากวิดีโอ"""
    name = Path(input_path).stem
    print(f"[peet-cutout] Processing video: {input_path}")

    with tempfile.TemporaryDirectory() as tmpdir:
        frames_dir = os.path.join(tmpdir, "frames")
        output_frames_dir = os.path.join(tmpdir, "output_frames")
        os.makedirs(frames_dir)
        os.makedirs(output_frames_dir)

        cmd = ["ffmpeg", "-y", "-i", input_path]
        if start > 0:
            cmd.extend(["-ss", str(start)])
        if end > 0:
            cmd.extend(["-to", str(end)])
        cmd.extend(["-r", str(fps), os.path.join(frames_dir, "frame_%06d.png")])
        subprocess.run(cmd, capture_output=True)

        frame_files = sorted(glob.glob(os.path.join(frames_dir, "frame_*.png")))
        total = len(frame_files)
        print(f"[peet-cutout] Processing {total} frames...")

        model_name = get_rembg_model(cutout_type)
        session = new_session(model_name)

        for i, frame_path in enumerate(frame_files):
            if (i + 1) % 30 == 0 or i == 0:
                print(f"[peet-cutout] Frame {i+1}/{total}")

            img = Image.open(frame_path).convert("RGBA")
            result = remove(img, session=session)

            if edge_refine:
                result = refine_edges(result)
            if resize_width > 0:
                ratio = resize_width / result.width
                new_height = int(result.height * ratio)
                result = result.resize((resize_width, new_height), Image.LANCZOS)

            output_frame = os.path.join(output_frames_dir, f"frame_{i:06d}.png")
            result.save(output_frame, "PNG")

        if output_format == "mov":
            output_path = os.path.join(output_dir, f"{name}_cutout.mov")
            cmd = [
                "ffmpeg", "-y",
                "-framerate", str(fps),
                "-i", os.path.join(output_frames_dir, "frame_%06d.png"),
                "-c:v", "prores_ks", "-profile:v", "4444",
                "-pix_fmt", "yuva444p10le",
                output_path
            ]
        else:
            output_path = os.path.join(output_dir, f"{name}_cutout_webm.webm")
            cmd = [
                "ffmpeg", "-y",
                "-framerate", str(fps),
                "-i", os.path.join(output_frames_dir, "frame_%06d.png"),
                "-c:v", "libvpx-vp9",
                "-pix_fmt", "yuva420p",
                "-b:v", "2M",
                output_path
            ]

        subprocess.run(cmd, capture_output=True)
        print(f"[peet-cutout] Saved: {output_path}")
        return output_path


def process_batch(
    input_dir: str,
    output_dir: str,
    cutout_type: str = "auto",
    edge_refine: bool = False,
    resize_width: int = 0,
):
    """Batch process ทั้งโฟลเดอร์"""
    print(f"[peet-cutout] Batch processing: {input_dir}")
    files = []
    for ext in SUPPORTED_IMAGES:
        files.extend(glob.glob(os.path.join(input_dir, f"*{ext}")))

    print(f"[peet-cutout] Found {len(files)} images")
    for f in files:
        process_image(f, output_dir, cutout_type, edge_refine, resize_width)


def main():
    parser = argparse.ArgumentParser(description="Peet Edit Kit — Cutout")
    parser.add_argument("--input", required=True, help="Input file, URL, or directory")
    parser.add_argument("--type", default="auto", choices=["auto", "person", "object", "text"])
    parser.add_argument("--format", default="png", choices=["png", "webp", "mov", "webm"])
    parser.add_argument("--quality", default="high", choices=["low", "medium", "high"])
    parser.add_argument("--edge-refine", action="store_true", help="Refine edges")
    parser.add_argument("--resize", type=int, default=0, help="Resize width (0 = no resize)")
    parser.add_argument("--batch", action="store_true", help="Batch mode")
    parser.add_argument("--video-out", action="store_true", help="Video output with alpha")
    parser.add_argument("--fps", type=int, default=30, help="FPS for video")
    parser.add_argument("--start", type=float, default=0, help="Start time (seconds)")
    parser.add_argument("--end", type=float, default=0, help="End time (seconds)")
    parser.add_argument("--output-dir", default="output/cutouts", help="Output directory")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    if args.batch:
        process_batch(args.input, args.output_dir, args.type, args.edge_refine, args.resize)
    elif args.video_out or Path(args.input).suffix.lower() in SUPPORTED_VIDEOS:
        fmt = "mov" if args.format in ("png", "mov") else "webm"
        process_video(
            args.input, args.output_dir, args.type,
            args.edge_refine, args.fps, fmt,
            args.start, args.end, args.resize
        )
    else:
        process_image(
            args.input, args.output_dir, args.type,
            args.edge_refine, args.resize
        )

    print("[peet-cutout] Done!")


if __name__ == "__main__":
    main()
