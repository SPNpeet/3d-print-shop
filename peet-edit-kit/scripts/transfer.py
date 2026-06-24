#!/usr/bin/env python3
"""
peet-transfer backend — จัดการและส่งไฟล์วิดีโอขนาดใหญ่
compress / proxy / split / upload
"""

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path


def get_file_size_mb(path: str) -> float:
    """ขนาดไฟล์เป็น MB"""
    return os.path.getsize(path) / (1024 * 1024)


def get_duration(path: str) -> float:
    """ความยาววิดีโอ (วินาที)"""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-show_entries", "format=duration",
        "-of", "csv=p=0", path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return float(result.stdout.strip())
    except ValueError:
        return 0.0


def get_video_info(path: str) -> dict:
    """ข้อมูลวิดีโอ"""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_format", "-show_streams", path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        probe = json.loads(result.stdout)
    except json.JSONDecodeError:
        return {}

    video = next((s for s in probe.get("streams", []) if s["codec_type"] == "video"), {})
    audio = next((s for s in probe.get("streams", []) if s["codec_type"] == "audio"), {})

    return {
        "size_mb": round(get_file_size_mb(path), 1),
        "duration": round(float(probe.get("format", {}).get("duration", 0)), 1),
        "width": int(video.get("width", 0)),
        "height": int(video.get("height", 0)),
        "video_codec": video.get("codec_name", "unknown"),
        "audio_codec": audio.get("codec_name", "none"),
        "bitrate_kbps": round(int(probe.get("format", {}).get("bit_rate", 0)) / 1000)
    }


def mode_info(input_path: str, output_dir: str):
    """แสดงข้อมูลไฟล์ + แนะนำวิธีส่ง"""
    info = get_video_info(input_path)
    size = info.get("size_mb", 0)

    print(f"\n{'='*60}")
    print(f"  FILE INFO — {os.path.basename(input_path)}")
    print(f"{'='*60}")
    print(f"  Size: {size} MB ({size/1024:.2f} GB)")
    print(f"  Duration: {info.get('duration', 0)}s ({info.get('duration', 0)/60:.1f} min)")
    print(f"  Resolution: {info.get('width')}x{info.get('height')}")
    print(f"  Video codec: {info.get('video_codec')}")
    print(f"  Bitrate: {info.get('bitrate_kbps')} kbps")

    print(f"\n  คำแนะนำการส่ง:")
    recommendations = []
    if size > 1024:
        recommendations.append("ไฟล์ > 1GB → upload (GoFile) ได้ลิงก์ หรือ split เป็นชิ้น")
        recommendations.append("ถ้าจะส่งทาง chat → compress --target-size 100 ก่อน")
        recommendations.append("ถ้าแค่ตัดต่อเอง → proxy (ตัดบนไฟล์เล็ก)")
    elif size > 100:
        recommendations.append("ไฟล์ 100MB-1GB → compress --target-size 100 หรือ upload")
        recommendations.append("ส่งทาง email → split --chunk-size 24")
    else:
        recommendations.append(f"ไฟล์ {size}MB → ส่งตรงได้เลยทาง cloud/chat ส่วนใหญ่")

    for i, r in enumerate(recommendations, 1):
        print(f"    {i}. {r}")
    print(f"{'='*60}\n")

    info_path = os.path.join(output_dir, f"{Path(input_path).stem}_transfer_info.json")
    info["recommendations"] = recommendations
    with open(info_path, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    print(f"[peet-transfer] Info saved: {info_path}")
    return info


def mode_compress(
    input_path: str,
    output_dir: str,
    target_size: float,
    resolution: int,
    codec: str,
    two_pass: bool,
    keep_audio: bool
):
    """บีบอัดให้ได้ขนาดเป้าหมาย"""
    info = get_video_info(input_path)
    duration = info.get("duration", 0)
    orig_size = info.get("size_mb", 0)

    if duration <= 0:
        print("[ERROR] Cannot determine duration", file=sys.stderr)
        sys.exit(1)

    name = Path(input_path).stem
    output_path = os.path.join(output_dir, f"{name}_compressed.mp4")

    audio_bitrate_k = 192 if keep_audio else 128
    # target bitrate (kbps) = (target_MB * 8192) / duration - audio
    total_bitrate_k = (target_size * 8192) / duration
    video_bitrate_k = max(100, int(total_bitrate_k - audio_bitrate_k))

    vcodec = "libx265" if codec == "h265" else "libx264"

    print(f"\n[peet-transfer] Compressing...")
    print(f"  Original: {orig_size} MB → Target: {target_size} MB")
    print(f"  Video bitrate: {video_bitrate_k} kbps | Codec: {vcodec}")
    print(f"  Resolution: {resolution}p | 2-pass: {two_pass}")

    scale_filter = f"scale=-2:{resolution}"

    if two_pass:
        null_out = "NUL" if os.name == "nt" else "/dev/null"
        passlog = os.path.join(output_dir, f"{name}_2pass")
        print("  Pass 1/2...")
        cmd1 = [
            "ffmpeg", "-y", "-i", input_path,
            "-vf", scale_filter,
            "-c:v", vcodec, "-b:v", f"{video_bitrate_k}k",
            "-pass", "1", "-passlogfile", passlog,
            "-an", "-f", "mp4", null_out
        ]
        subprocess.run(cmd1, capture_output=True)

        print("  Pass 2/2...")
        cmd2 = [
            "ffmpeg", "-y", "-i", input_path,
            "-vf", scale_filter,
            "-c:v", vcodec, "-b:v", f"{video_bitrate_k}k",
            "-pass", "2", "-passlogfile", passlog,
            "-c:a", "aac", "-b:a", f"{audio_bitrate_k}k",
            output_path
        ]
        result = subprocess.run(cmd2, capture_output=True, text=True)

        for ext in ("-0.log", "-0.log.mbtree", ".log", ".log.mbtree"):
            for p in (passlog + ext, passlog + ext):
                if os.path.exists(p):
                    os.remove(p)
    else:
        cmd = [
            "ffmpeg", "-y", "-i", input_path,
            "-vf", scale_filter,
            "-c:v", vcodec, "-b:v", f"{video_bitrate_k}k",
            "-c:a", "aac", "-b:a", f"{audio_bitrate_k}k",
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)

    if not os.path.exists(output_path):
        print(f"[ERROR] Compression failed: {result.stderr[-300:]}", file=sys.stderr)
        sys.exit(1)

    new_size = get_file_size_mb(output_path)
    reduction = (1 - new_size / orig_size) * 100 if orig_size else 0

    print(f"\n{'='*60}")
    print(f"  COMPRESSED")
    print(f"  {orig_size} MB → {new_size:.1f} MB (ลด {reduction:.0f}%)")
    print(f"  Output: {output_path}")
    print(f"{'='*60}\n")
    return output_path


def mode_proxy(input_path: str, output_dir: str, resolution: int):
    """สร้างไฟล์ proxy เล็กสำหรับตัดต่อ"""
    name = Path(input_path).stem
    output_path = os.path.join(output_dir, f"{name}_proxy.mp4")

    print(f"\n[peet-transfer] Creating editing proxy ({resolution}p)...")
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vf", f"scale=-2:{resolution}",
        "-c:v", "libx264", "-crf", "28", "-preset", "fast",
        "-c:a", "aac", "-b:a", "128k",
        output_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if not os.path.exists(output_path):
        print(f"[ERROR] Proxy failed: {result.stderr[-300:]}", file=sys.stderr)
        sys.exit(1)

    new_size = get_file_size_mb(output_path)
    orig_size = get_file_size_mb(input_path)

    print(f"\n{'='*60}")
    print(f"  PROXY CREATED")
    print(f"  Original: {orig_size:.1f} MB → Proxy: {new_size:.1f} MB")
    print(f"  Output: {output_path}")
    print(f"\n  วิธีใช้:")
    print(f"    1. ตัดต่อด้วยไฟล์ proxy นี้ใน CapCut/editor")
    print(f"    2. ตอน export → relink กลับไฟล์ต้นฉบับ (full quality)")
    print(f"    3. CapCut: Replace footage หรือใช้ proxy mode")
    print(f"{'='*60}\n")
    return output_path


def mode_split(input_path: str, output_dir: str, chunk_size: float):
    """แบ่งไฟล์เป็นชิ้นย่อยตามขนาด (byte-level split)"""
    name = Path(input_path).stem
    total_size = get_file_size_mb(input_path)
    chunk_bytes = int(chunk_size * 1024 * 1024)
    num_chunks = math.ceil(total_size / chunk_size)

    print(f"\n[peet-transfer] Splitting {total_size:.1f} MB into {num_chunks} chunks of ≤{chunk_size} MB...")

    parts = []
    with open(input_path, "rb") as f:
        idx = 1
        while True:
            chunk = f.read(chunk_bytes)
            if not chunk:
                break
            part_path = os.path.join(output_dir, f"{name}_part{idx:03d}{Path(input_path).suffix}.part")
            with open(part_path, "wb") as pf:
                pf.write(chunk)
            parts.append(os.path.basename(part_path))
            print(f"  Created: {os.path.basename(part_path)} ({len(chunk)/1024/1024:.1f} MB)")
            idx += 1

    original_name = Path(input_path).name
    # rejoin script — bash
    sh_path = os.path.join(output_dir, f"{name}_rejoin.sh")
    with open(sh_path, "w") as f:
        f.write("#!/bin/bash\n")
        f.write("# รวมไฟล์กลับเป็นต้นฉบับ — รันในโฟลเดอร์ที่มีไฟล์ .part ทุกชิ้น\n")
        f.write(f'cat {name}_part*{Path(input_path).suffix}.part > "{original_name}"\n')
        f.write(f'echo "Rejoined: {original_name}"\n')
    os.chmod(sh_path, 0o755)

    # rejoin script — windows
    bat_path = os.path.join(output_dir, f"{name}_rejoin.bat")
    with open(bat_path, "w") as f:
        f.write("@echo off\n")
        f.write("REM รวมไฟล์กลับเป็นต้นฉบับ — รันในโฟลเดอร์ที่มีไฟล์ .part ทุกชิ้น\n")
        f.write(f'copy /b {name}_part*{Path(input_path).suffix}.part "{original_name}"\n')
        f.write(f'echo Rejoined: {original_name}\n')
        f.write("pause\n")

    print(f"\n{'='*60}")
    print(f"  SPLIT COMPLETE — {len(parts)} parts")
    print(f"  Rejoin (Mac/Linux): bash {os.path.basename(sh_path)}")
    print(f"  Rejoin (Windows):   {os.path.basename(bat_path)}")
    print(f"\n  ⚠ ส่งไฟล์ .part ทุกชิ้น + สคริปต์ rejoin ไปด้วยกัน")
    print(f"  ปลายทางรันสคริปต์เพื่อรวมกลับเป็น {original_name}")
    print(f"{'='*60}\n")

    manifest = {
        "original": original_name,
        "total_size_mb": round(total_size, 1),
        "num_parts": len(parts),
        "parts": parts,
        "rejoin_mac": os.path.basename(sh_path),
        "rejoin_win": os.path.basename(bat_path)
    }
    with open(os.path.join(output_dir, f"{name}_split_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)


def mode_upload(input_path: str, output_dir: str, service: str):
    """อัปโหลดไป cloud ฟรี"""
    import requests

    size = get_file_size_mb(input_path)
    name = Path(input_path).name

    print(f"\n[peet-transfer] Uploading {name} ({size:.1f} MB)...")
    print(f"  ⚠ ไฟล์จะถูกอัปขึ้นเซิร์ฟเวอร์สาธารณะ — อย่าอัปเนื้อหาส่วนตัว/ลับ")

    services_order = []
    if service == "auto":
        if size > 1024:
            services_order = ["gofile", "transfersh"]
        elif size > 200:
            services_order = ["litterbox", "transfersh", "gofile"]
        else:
            services_order = ["transfersh", "litterbox", "0x0", "catbox"]
    else:
        services_order = [service]

    link = None
    used_service = None

    for svc in services_order:
        try:
            print(f"  Trying {svc}...")
            if svc == "gofile":
                link = upload_gofile(input_path)
            elif svc == "litterbox":
                link = upload_litterbox(input_path)
            elif svc == "transfersh":
                link = upload_transfersh(input_path)
            elif svc == "0x0":
                link = upload_0x0(input_path)
            elif svc == "catbox":
                link = upload_catbox(input_path)

            if link:
                used_service = svc
                break
        except Exception as e:
            print(f"    {svc} failed: {e}")
            continue

    if not link:
        print(f"\n[ERROR] Upload failed on all services.")
        print(f"  ลองใช้ --mode split หรือ --mode compress แทน")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"  UPLOADED via {used_service}")
    print(f"  Link: {link}")
    print(f"{'='*60}\n")

    link_path = os.path.join(output_dir, f"{Path(input_path).stem}_upload_link.txt")
    with open(link_path, "w", encoding="utf-8") as f:
        f.write(f"File: {name}\nSize: {size:.1f} MB\nService: {used_service}\nLink: {link}\n")
    print(f"[peet-transfer] Link saved: {link_path}")
    return link


def upload_gofile(path: str) -> str:
    import requests
    srv = requests.get("https://api.gofile.io/servers", timeout=30).json()
    server = srv["data"]["servers"][0]["name"]
    with open(path, "rb") as f:
        resp = requests.post(f"https://{server}.gofile.io/contents/uploadfile",
                             files={"file": f}, timeout=None).json()
    return resp["data"]["downloadPage"]


def upload_litterbox(path: str) -> str:
    import requests
    with open(path, "rb") as f:
        resp = requests.post(
            "https://litterbox.catbox.moe/resources/internals/api.php",
            data={"reqtype": "fileupload", "time": "72h"},
            files={"fileToUpload": f}, timeout=None
        )
    return resp.text.strip()


def upload_transfersh(path: str) -> str:
    import requests
    name = Path(path).name
    with open(path, "rb") as f:
        resp = requests.put(f"https://transfer.sh/{name}", data=f, timeout=None)
    return resp.text.strip()


def upload_0x0(path: str) -> str:
    import requests
    with open(path, "rb") as f:
        resp = requests.post("https://0x0.st", files={"file": f},
                            headers={"User-Agent": "peet-edit-kit/1.0"}, timeout=None)
    return resp.text.strip()


def upload_catbox(path: str) -> str:
    import requests
    with open(path, "rb") as f:
        resp = requests.post(
            "https://catbox.moe/user/api.php",
            data={"reqtype": "fileupload"},
            files={"fileToUpload": f}, timeout=None
        )
    return resp.text.strip()


def main():
    parser = argparse.ArgumentParser(description="Peet Edit Kit — Transfer large files")
    parser.add_argument("--input", required=True, help="Input file")
    parser.add_argument("--mode", required=True,
                        choices=["info", "compress", "proxy", "split", "upload"])
    parser.add_argument("--target-size", type=float, default=100, help="Target size MB (compress)")
    parser.add_argument("--chunk-size", type=float, default=100, help="Chunk size MB (split)")
    parser.add_argument("--service", default="auto", help="Upload service")
    parser.add_argument("--resolution", type=int, default=720, help="Resolution (proxy/compress)")
    parser.add_argument("--codec", default="h264", choices=["h264", "h265"])
    parser.add_argument("--two-pass", action="store_true", help="2-pass encoding")
    parser.add_argument("--keep-audio-quality", action="store_true", help="Keep audio quality")
    parser.add_argument("--output-dir", default="output/transfer", help="Output directory")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"[ERROR] Input not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)

    if args.mode == "info":
        mode_info(args.input, args.output_dir)
    elif args.mode == "compress":
        mode_compress(args.input, args.output_dir, args.target_size,
                      args.resolution, args.codec, args.two_pass, args.keep_audio_quality)
    elif args.mode == "proxy":
        mode_proxy(args.input, args.output_dir, args.resolution)
    elif args.mode == "split":
        mode_split(args.input, args.output_dir, args.chunk_size)
    elif args.mode == "upload":
        mode_upload(args.input, args.output_dir, args.service)

    print("[peet-transfer] Done!")


if __name__ == "__main__":
    main()
