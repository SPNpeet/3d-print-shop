#!/usr/bin/env python3
"""
peet-find-assets backend — ค้นหาและดาวน์โหลด SFX / เพลง / meme จากแหล่งฟรี
พร้อมบันทึก license
"""

import argparse
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path


def search_pixabay_audio(query: str, asset_type: str, count: int, duration_range: str = "") -> list:
    """ค้นหาจาก Pixabay (ไม่ต้อง API key)"""
    print(f"[peet-find-assets] Searching Pixabay for: {query}")

    search_url = f"https://pixabay.com/sound-effects/search/{urllib.parse.quote(query)}/"
    if asset_type == "music":
        search_url = f"https://pixabay.com/music/search/{urllib.parse.quote(query)}/"

    results = []
    results.append({
        "source": "pixabay.com",
        "title": f"{query} (Pixabay)",
        "search_url": search_url,
        "license": "Pixabay License",
        "attribution_required": False,
        "note": "ค้นหาและดาวน์โหลดจาก URL ด้านบน — Pixabay License อนุญาตใช้ commercial ได้"
    })

    return results


def search_freesound(query: str, count: int, api_key: str = "") -> list:
    """ค้นหาจาก Freesound.org"""
    if not api_key:
        api_key = os.environ.get("FREESOUND_API_KEY", "")

    if not api_key:
        return [{
            "source": "freesound.org",
            "title": f"{query} (Freesound)",
            "search_url": f"https://freesound.org/search/?q={urllib.parse.quote(query)}",
            "license": "CC0 / CC-BY",
            "note": "ตั้ง FREESOUND_API_KEY เพื่อดาวน์โหลดอัตโนมัติ หรือค้นหาจาก URL"
        }]

    url = (
        f"https://freesound.org/apiv2/search/text/"
        f"?query={urllib.parse.quote(query)}"
        f"&page_size={count}"
        f"&fields=id,name,duration,license,url,previews"
        f"&token={api_key}"
    )

    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())

        results = []
        for item in data.get("results", []):
            results.append({
                "source": "freesound.org",
                "id": item["id"],
                "title": item["name"],
                "duration": round(item.get("duration", 0), 1),
                "license": item.get("license", "unknown"),
                "url": item.get("url", ""),
                "preview_url": item.get("previews", {}).get("preview-hq-mp3", ""),
                "attribution_required": "by" in item.get("license", "").lower()
            })
        return results
    except Exception as e:
        print(f"[peet-find-assets] Freesound API error: {e}")
        return []


def search_mixkit(query: str, asset_type: str) -> list:
    """ค้นหาจาก Mixkit"""
    base = "https://mixkit.co"
    if asset_type == "sfx":
        search_url = f"{base}/free-sound-effects/search/?q={urllib.parse.quote(query)}"
    elif asset_type == "music":
        search_url = f"{base}/free-stock-music/search/?q={urllib.parse.quote(query)}"
    else:
        search_url = f"{base}/free-sound-effects/search/?q={urllib.parse.quote(query)}"

    return [{
        "source": "mixkit.co",
        "title": f"{query} (Mixkit)",
        "search_url": search_url,
        "license": "Mixkit License",
        "attribution_required": False,
        "note": "ดาวน์โหลดฟรี ไม่ต้อง attribution"
    }]


def search_local_sfx(query: str, sfx_dir: str) -> list:
    """ค้นหาจาก local sfx-pack"""
    results = []
    query_lower = query.lower()
    keywords = query_lower.split()

    for root, dirs, files in os.walk(sfx_dir):
        category = os.path.basename(root)
        for f in files:
            if f.lower().endswith((".mp3", ".wav", ".ogg")):
                name_lower = f.lower()
                cat_lower = category.lower()
                if any(kw in name_lower or kw in cat_lower for kw in keywords):
                    results.append({
                        "source": "local sfx-pack",
                        "title": f,
                        "path": os.path.join(root, f),
                        "category": category,
                        "license": "included",
                        "attribution_required": False
                    })

    return results


def search_meme(query: str) -> list:
    """ค้นหา meme assets"""
    tenor_key = os.environ.get("TENOR_API_KEY", "")

    results = [{
        "source": "tenor.com",
        "title": f"{query} (Tenor)",
        "search_url": f"https://tenor.com/search/{urllib.parse.quote(query)}-gifs",
        "license": "Tenor API Terms",
        "note": "GIF/video memes — ตั้ง TENOR_API_KEY เพื่อดาวน์โหลดอัตโนมัติ"
    }]

    if tenor_key:
        try:
            url = (
                f"https://tenor.googleapis.com/v2/search"
                f"?q={urllib.parse.quote(query)}"
                f"&key={tenor_key}"
                f"&limit=5"
            )
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode())

            for item in data.get("results", []):
                media = item.get("media_formats", {})
                gif_url = media.get("gif", {}).get("url", "")
                results.append({
                    "source": "tenor.com",
                    "id": item.get("id"),
                    "title": item.get("content_description", query),
                    "url": gif_url,
                    "license": "Tenor API Terms",
                    "attribution_required": True,
                    "attribution_text": "Via Tenor"
                })
        except Exception as e:
            print(f"[peet-find-assets] Tenor API error: {e}")

    return results


def download_file(url: str, output_path: str) -> bool:
    """ดาวน์โหลดไฟล์"""
    try:
        print(f"[peet-find-assets] Downloading: {url}")
        urllib.request.urlretrieve(url, output_path)
        print(f"[peet-find-assets] Saved: {output_path}")
        return True
    except Exception as e:
        print(f"[peet-find-assets] Download failed: {e}")
        return False


def update_license_log(output_dir: str, file_info: dict):
    """อัพเดท license log"""
    log_path = os.path.join(output_dir, "_licenses.json")
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            log = json.load(f)
    else:
        log = {"files": []}

    log["files"].append(file_info)

    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)

    attr_path = os.path.join(output_dir, "_attribution.txt")
    with open(attr_path, "a", encoding="utf-8") as f:
        if file_info.get("attribution_required"):
            f.write(f"- {file_info.get('filename', 'unknown')}: {file_info.get('attribution_text', file_info.get('source', ''))}\n")


def display_results(results: list, asset_type: str):
    """แสดงผลการค้นหา"""
    print(f"\n{'='*60}")
    print(f"[peet-find-assets] Found {len(results)} results ({asset_type})")
    print(f"{'='*60}")
    for i, r in enumerate(results, 1):
        print(f"\n  [{i}] {r.get('title', 'N/A')}")
        print(f"      Source: {r.get('source', 'N/A')}")
        print(f"      License: {r.get('license', 'N/A')}")
        if r.get("duration"):
            print(f"      Duration: {r['duration']}s")
        if r.get("search_url"):
            print(f"      URL: {r['search_url']}")
        if r.get("path"):
            print(f"      Path: {r['path']}")
        if r.get("note"):
            print(f"      Note: {r['note']}")
        if r.get("attribution_required"):
            print(f"      ⚠ Attribution required")
    print(f"\n{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(description="Peet Edit Kit — Find Assets")
    parser.add_argument("--query", required=True, help="Search query")
    parser.add_argument("--type", default="all", choices=["sfx", "music", "meme", "all"])
    parser.add_argument("--count", type=int, default=5, help="Number of results")
    parser.add_argument("--duration", default="", help="Duration range (e.g., 0-5)")
    parser.add_argument("--license", default="any-free", choices=["cc0", "cc-by", "any-free"])
    parser.add_argument("--download", action="store_true", help="Download results")
    parser.add_argument("--category", default="", help="SFX category")
    parser.add_argument("--format", default="mp3", choices=["mp3", "wav", "ogg"])
    parser.add_argument("--sfx-dir", default="sfx-pack", help="Local SFX directory")
    parser.add_argument("--output-dir", default="output/assets", help="Output directory")
    args = parser.parse_args()

    for subdir in ["sfx", "music", "meme"]:
        os.makedirs(os.path.join(args.output_dir, subdir), exist_ok=True)

    all_results = []

    effective_query = args.query
    if args.category:
        effective_query = f"{args.category} {args.query}"

    if args.type in ("sfx", "all"):
        local = search_local_sfx(effective_query, args.sfx_dir)
        all_results.extend(local)
        all_results.extend(search_pixabay_audio(effective_query, "sfx", args.count))
        all_results.extend(search_mixkit(effective_query, "sfx"))
        all_results.extend(search_freesound(effective_query, args.count))

    if args.type in ("music", "all"):
        all_results.extend(search_pixabay_audio(effective_query, "music", args.count))
        all_results.extend(search_mixkit(effective_query, "music"))

    if args.type in ("meme", "all"):
        all_results.extend(search_meme(effective_query))

    if args.license == "cc0":
        all_results = [r for r in all_results if "cc0" in r.get("license", "").lower() or r.get("source") == "local sfx-pack"]
    elif args.license == "cc-by":
        all_results = [r for r in all_results if "cc" in r.get("license", "").lower() or r.get("source") == "local sfx-pack"]

    display_results(all_results[:args.count * 3], args.type)

    if args.download:
        for r in all_results:
            if r.get("preview_url") or r.get("url"):
                url = r.get("preview_url") or r.get("url")
                ext = args.format
                if url.endswith(".gif"):
                    ext = "gif"
                subdir = "sfx" if args.type == "sfx" else ("music" if args.type == "music" else "meme")
                filename = f"{r.get('title', 'unknown')[:50]}.{ext}".replace(" ", "_")
                output_path = os.path.join(args.output_dir, subdir, filename)

                if download_file(url, output_path):
                    update_license_log(args.output_dir, {
                        "filename": filename,
                        "source": r.get("source", ""),
                        "source_url": r.get("url", r.get("search_url", "")),
                        "license": r.get("license", "unknown"),
                        "author": r.get("author", "unknown"),
                        "attribution_required": r.get("attribution_required", False),
                        "attribution_text": r.get("attribution_text", "")
                    })

    print("[peet-find-assets] Done!")


if __name__ == "__main__":
    main()
