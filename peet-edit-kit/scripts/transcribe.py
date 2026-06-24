#!/usr/bin/env python3
"""
peet-transcribe backend — ถอดเสียง + caption ภาษาไทย + karaoke highlight
ใช้ whisper-timestamped สำหรับ word-level timestamps
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from datetime import timedelta


def download_url(url: str, output_dir: str) -> str:
    """ดาวน์โหลดจาก URL ด้วย yt-dlp"""
    print(f"[peet-transcribe] Downloading from URL: {url}")
    cmd = [
        "yt-dlp", "-x", "--audio-format", "wav",
        "--audio-quality", "0",
        "-o", os.path.join(output_dir, "%(title)s.%(ext)s"),
        "--print", "after_move:filepath",
        url
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[ERROR] yt-dlp failed: {result.stderr}", file=sys.stderr)
        sys.exit(1)
    filepath = result.stdout.strip().split("\n")[-1]
    print(f"[peet-transcribe] Downloaded: {filepath}")
    return filepath


def extract_audio(input_path: str, output_dir: str) -> str:
    """แยก audio จากวิดีโอเป็น WAV 16kHz mono"""
    name = Path(input_path).stem
    wav_path = os.path.join(output_dir, f"{name}_audio.wav")
    print(f"[peet-transcribe] Extracting audio to: {wav_path}")
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vn", "-acodec", "pcm_s16le",
        "-ar", "16000", "-ac", "1",
        wav_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[ERROR] ffmpeg failed: {result.stderr}", file=sys.stderr)
        sys.exit(1)
    return wav_path


def transcribe_audio(wav_path: str, lang: str, model_name: str) -> dict:
    """ถอดเสียงด้วย whisper-timestamped"""
    print(f"[peet-transcribe] Transcribing with model={model_name}, lang={lang}")
    import whisper_timestamped as whisper

    model = whisper.load_model(model_name)
    audio = whisper.load_audio(wav_path)

    kwargs = {"beam_size": 5, "vad": True}
    if lang and lang != "auto":
        kwargs["language"] = lang

    result = whisper.transcribe(model, audio, **kwargs)
    return result


def format_timestamp_srt(seconds: float) -> str:
    """แปลงวินาทีเป็น format SRT"""
    td = timedelta(seconds=seconds)
    hours = int(td.total_seconds() // 3600)
    minutes = int((td.total_seconds() % 3600) // 60)
    secs = int(td.total_seconds() % 60)
    millis = int((td.total_seconds() % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def format_timestamp_ass(seconds: float) -> str:
    """แปลงวินาทีเป็น format ASS"""
    td = timedelta(seconds=seconds)
    hours = int(td.total_seconds() // 3600)
    minutes = int((td.total_seconds() % 3600) // 60)
    secs = int(td.total_seconds() % 60)
    centis = int((td.total_seconds() % 1) * 100)
    return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"


def save_transcript_txt(result: dict, output_path: str):
    """Save plain text transcript"""
    with open(output_path, "w", encoding="utf-8") as f:
        for segment in result["segments"]:
            f.write(segment["text"].strip() + "\n")
    print(f"[peet-transcribe] Saved: {output_path}")


def save_transcript_json(result: dict, output_path: str):
    """Save word-level JSON transcript"""
    output = {
        "language": result.get("language", "unknown"),
        "duration": result["segments"][-1]["end"] if result["segments"] else 0,
        "segments": []
    }
    for seg in result["segments"]:
        segment_data = {
            "start": seg["start"],
            "end": seg["end"],
            "text": seg["text"].strip(),
            "words": []
        }
        for word in seg.get("words", []):
            segment_data["words"].append({
                "text": word["text"],
                "start": word["start"],
                "end": word["end"],
                "confidence": word.get("confidence", 0)
            })
        output["segments"].append(segment_data)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"[peet-transcribe] Saved: {output_path}")


def save_srt(result: dict, output_path: str):
    """Save SRT subtitle"""
    with open(output_path, "w", encoding="utf-8") as f:
        for i, seg in enumerate(result["segments"], 1):
            start = format_timestamp_srt(seg["start"])
            end = format_timestamp_srt(seg["end"])
            text = seg["text"].strip()
            f.write(f"{i}\n{start} --> {end}\n{text}\n\n")
    print(f"[peet-transcribe] Saved: {output_path}")


def save_karaoke_ass(result: dict, output_path: str):
    """Save ASS subtitle with karaoke highlight"""
    header = """[Script Info]
Title: Peet Edit Kit Karaoke
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,60,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,30,30,60,1
Style: Karaoke,Arial,60,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,30,30,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(header)
        for seg in result["segments"]:
            start = format_timestamp_ass(seg["start"])
            end = format_timestamp_ass(seg["end"])
            karaoke_text = ""
            words = seg.get("words", [])
            if words:
                for word in words:
                    duration_cs = int((word["end"] - word["start"]) * 100)
                    karaoke_text += f"{{\\kf{duration_cs}}}{word['text']}"
            else:
                karaoke_text = seg["text"].strip()
            f.write(f"Dialogue: 0,{start},{end},Karaoke,,0,0,0,,{karaoke_text}\n")
    print(f"[peet-transcribe] Saved: {output_path}")


def print_summary(result: dict):
    """แสดง summary"""
    total_words = sum(len(seg.get("words", [])) for seg in result["segments"])
    duration = result["segments"][-1]["end"] if result["segments"] else 0
    lang = result.get("language", "unknown")
    print(f"\n{'='*50}")
    print(f"[peet-transcribe] Summary")
    print(f"  Language: {lang}")
    print(f"  Duration: {timedelta(seconds=int(duration))}")
    print(f"  Segments: {len(result['segments'])}")
    print(f"  Words: {total_words}")
    print(f"{'='*50}\n")


def main():
    parser = argparse.ArgumentParser(description="Peet Edit Kit — Transcribe")
    parser.add_argument("--input", required=True, help="Input file or URL")
    parser.add_argument("--lang", default="auto", help="Language (default: auto)")
    parser.add_argument("--model", default="large-v3", help="Whisper model")
    parser.add_argument("--karaoke", action="store_true", help="Generate karaoke ASS")
    parser.add_argument("--srt-only", action="store_true", help="Only generate SRT")
    parser.add_argument("--translate", action="store_true", help="Translate to English")
    parser.add_argument("--output-dir", default="output/transcripts", help="Output directory")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    captions_dir = os.path.join(os.path.dirname(args.output_dir), "captions")
    os.makedirs(captions_dir, exist_ok=True)

    input_path = args.input
    is_url = input_path.startswith("http://") or input_path.startswith("https://")
    if is_url:
        input_path = download_url(input_path, args.output_dir)

    name = Path(input_path).stem

    audio_ext = Path(input_path).suffix.lower()
    if audio_ext in (".wav", ".mp3", ".m4a", ".flac", ".ogg"):
        wav_path = input_path
        if audio_ext != ".wav":
            wav_path = extract_audio(input_path, args.output_dir)
    else:
        wav_path = extract_audio(input_path, args.output_dir)

    result = transcribe_audio(wav_path, args.lang, args.model)

    if not args.srt_only:
        save_transcript_txt(result, os.path.join(args.output_dir, f"{name}_transcript.txt"))
        save_transcript_json(result, os.path.join(args.output_dir, f"{name}_transcript.json"))

    save_srt(result, os.path.join(captions_dir, f"{name}.srt"))

    if args.karaoke:
        save_karaoke_ass(result, os.path.join(captions_dir, f"{name}_karaoke.ass"))

    print_summary(result)

    if wav_path != input_path and os.path.exists(wav_path):
        os.remove(wav_path)

    print("[peet-transcribe] Done!")


if __name__ == "__main__":
    main()
