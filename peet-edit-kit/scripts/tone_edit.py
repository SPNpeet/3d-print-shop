#!/usr/bin/env python3
"""
peet-tone backend — ตัดวิดีโอตามโทน/แนว/อารมณ์
สร้าง edit plan ตาม mood แล้ว apply ผ่าน skill อื่น
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

MOOD_PRESETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates", "tones")


def load_mood_preset(mood: str, custom_path: str = "") -> dict:
    """โหลด mood preset"""
    if custom_path and os.path.exists(custom_path):
        with open(custom_path, "r", encoding="utf-8") as f:
            return json.load(f)

    preset_path = os.path.join(MOOD_PRESETS_DIR, f"{mood}.json")
    if os.path.exists(preset_path):
        with open(preset_path, "r", encoding="utf-8") as f:
            return json.load(f)

    print(f"[peet-tone] Mood '{mood}' not found in presets, using built-in defaults")
    return get_builtin_preset(mood)


def get_builtin_preset(mood: str) -> dict:
    """Preset built-in สำหรับทุก mood"""
    presets = {
        "funny": {
            "mood": "funny",
            "label": "ตลก / Comedy",
            "pacing": {"avg_shot": 1.0, "min_shot": 0.3, "max_shot": 2.0, "cut_on_beat": True},
            "silence": {"threshold": -30, "min_silence": 0.3, "padding": 0.05},
            "sfx": {
                "categories": ["pop", "notification", "glitch"],
                "search_queries": ["vine boom", "bruh sound", "record scratch", "laugh track", "oof", "bonk"],
                "density": "high",
                "at_punchlines": True,
                "at_transitions": True
            },
            "zoom": {"enabled": True, "type": "snap", "scale": 2.5, "duration": 0.2, "trigger": "punchline"},
            "caption": {
                "font": "bold sans-serif",
                "size": "large",
                "color": "#FFFFFF",
                "highlight": "#FFD700",
                "stroke": "#000000",
                "stroke_width": 3,
                "position": "center",
                "animation": "shake",
                "emoji": True,
                "style_note": "CapCut: Auto Caption → Bold → Highlight คำสำคัญสีเหลือง"
            },
            "music": {
                "mood_query": "funny comedy silly meme upbeat",
                "energy": "high",
                "volume": 0.3
            },
            "transitions": ["jump_cut", "smash_cut", "whip_pan", "flash"],
            "speed": {
                "filler_speed": 1.5,
                "punchline_speed": 0.5,
                "use_speed_ramp": True
            },
            "color": {"keywords": ["bright", "saturated", "warm"], "capcut_filter": "Vivid"},
            "extras": ["freeze_frame", "meme_overlay", "reaction_zoom", "to_be_continued"],
            "capcut_effects": ["Body > Shake", "Zoom In", "Glitch Flash"]
        },
        "sad": {
            "mood": "sad",
            "label": "เศร้า / Emotional",
            "pacing": {"avg_shot": 5.0, "min_shot": 3.0, "max_shot": 10.0, "cut_on_beat": False},
            "silence": {"threshold": -40, "min_silence": 1.5, "padding": 0.3},
            "sfx": {
                "categories": ["ambient"],
                "search_queries": ["rain ambience", "sad piano note", "heartbeat slow", "wind gentle"],
                "density": "low",
                "at_punchlines": False,
                "at_transitions": False
            },
            "zoom": {"enabled": True, "type": "slow_push", "scale": 1.05, "duration": 5.0, "trigger": "continuous"},
            "caption": {
                "font": "thin serif",
                "size": "small",
                "color": "#CCCCCC",
                "highlight": "#FFFFFF",
                "stroke": "none",
                "stroke_width": 0,
                "position": "bottom",
                "animation": "fade",
                "emoji": False,
                "style_note": "CapCut: Subtitle style → Thin → Fade in/out → สีเทาอ่อน"
            },
            "music": {
                "mood_query": "sad piano emotional acoustic melancholy",
                "energy": "low",
                "volume": 0.4
            },
            "transitions": ["fade", "cross_dissolve", "fade_to_black"],
            "speed": {
                "filler_speed": 1.0,
                "punchline_speed": 0.6,
                "use_speed_ramp": False
            },
            "color": {"keywords": ["desaturated", "cool", "muted", "blue"], "capcut_filter": "Mono Cool"},
            "extras": ["letterbox", "vignette", "film_grain_subtle"],
            "capcut_effects": ["Fade", "Blur Background", "Cinematic Bars"]
        },
        "hype": {
            "mood": "hype",
            "label": "มันส์ / Hype",
            "pacing": {"avg_shot": 0.6, "min_shot": 0.2, "max_shot": 1.5, "cut_on_beat": True},
            "silence": {"threshold": -25, "min_silence": 0.2, "padding": 0.02},
            "sfx": {
                "categories": ["whoosh", "transition", "notification"],
                "search_queries": ["bass drop", "air horn", "cash register", "explosion", "wow", "hype siren"],
                "density": "very_high",
                "at_punchlines": True,
                "at_transitions": True
            },
            "zoom": {"enabled": True, "type": "snap", "scale": 3.0, "duration": 0.15, "trigger": "beat"},
            "caption": {
                "font": "extra bold",
                "size": "extra_large",
                "color": "#FFD700",
                "highlight": "#FF0000",
                "stroke": "#000000",
                "stroke_width": 5,
                "position": "center",
                "animation": "slam",
                "emoji": True,
                "style_note": "CapCut: 3D Text → Gold/Red → Slam animation → Fire emoji"
            },
            "music": {
                "mood_query": "trap hype beat bass drop EDM energy",
                "energy": "maximum",
                "volume": 0.5
            },
            "transitions": ["flash", "glitch", "zoom_transition", "whip"],
            "speed": {
                "filler_speed": 2.0,
                "punchline_speed": 0.3,
                "use_speed_ramp": True
            },
            "color": {"keywords": ["high_contrast", "vivid", "warm", "gold"], "capcut_filter": "Punch"},
            "extras": ["screen_shake", "flash_white", "particles", "money_rain"],
            "capcut_effects": ["Shake", "Flash", "Zoom Pulse", "Glitch"]
        },
        "dramatic": {
            "mood": "dramatic",
            "label": "ดราม่า / Dramatic",
            "pacing": {"avg_shot": 3.0, "min_shot": 0.5, "max_shot": 8.0, "cut_on_beat": False},
            "silence": {"threshold": -35, "min_silence": 0.8, "padding": 0.2},
            "sfx": {
                "categories": ["whoosh", "ambient"],
                "search_queries": ["dramatic boom", "riser tension", "reverse cymbal", "dramatic sting", "deep impact"],
                "density": "medium",
                "at_punchlines": True,
                "at_transitions": False
            },
            "zoom": {"enabled": True, "type": "slow_push", "scale": 1.15, "duration": 3.0, "trigger": "tension"},
            "caption": {
                "font": "serif bold",
                "size": "medium",
                "color": "#FFFFFF",
                "highlight": "#FF3333",
                "stroke": "#000000",
                "stroke_width": 2,
                "position": "center",
                "animation": "fade",
                "emoji": False,
                "style_note": "CapCut: Serif → Fade → สีขาว highlight แดง → ใช้ ... pause"
            },
            "music": {
                "mood_query": "dark orchestral tension dramatic suspense strings",
                "energy": "building",
                "volume": 0.35
            },
            "transitions": ["hard_cut", "smash_to_black", "l_cut"],
            "speed": {
                "filler_speed": 1.0,
                "punchline_speed": 0.4,
                "use_speed_ramp": True
            },
            "color": {"keywords": ["dark", "contrast", "shadow", "desaturated"], "capcut_filter": "Drama"},
            "extras": ["black_pause_05s", "echo_voice", "split_screen_reveal"],
            "capcut_effects": ["Dramatic Zoom", "Fade to Black", "Echo"]
        },
        "chill": {
            "mood": "chill",
            "label": "สบาย / Chill",
            "pacing": {"avg_shot": 3.5, "min_shot": 2.0, "max_shot": 6.0, "cut_on_beat": False},
            "silence": {"threshold": -38, "min_silence": 1.0, "padding": 0.2},
            "sfx": {
                "categories": ["ambient", "ui"],
                "search_queries": ["soft click", "gentle whoosh", "nature bird", "cafe ambience"],
                "density": "minimal",
                "at_punchlines": False,
                "at_transitions": True
            },
            "zoom": {"enabled": False, "type": "none", "scale": 1.0, "duration": 0, "trigger": "none"},
            "caption": {
                "font": "rounded sans",
                "size": "small",
                "color": "#F5E6D3",
                "highlight": "#A8D8EA",
                "stroke": "none",
                "stroke_width": 0,
                "position": "bottom",
                "animation": "typewriter",
                "emoji": False,
                "style_note": "CapCut: Rounded font → Pastel → Typewriter → ไม่ bold"
            },
            "music": {
                "mood_query": "lo-fi hip hop jazz chill acoustic bossa nova",
                "energy": "low",
                "volume": 0.35
            },
            "transitions": ["dissolve", "soft_cut", "morph"],
            "speed": {"filler_speed": 1.0, "punchline_speed": 1.0, "use_speed_ramp": False},
            "color": {"keywords": ["warm", "pastel", "soft", "golden_hour"], "capcut_filter": "Warm Vintage"},
            "extras": ["film_grain", "soft_vignette"],
            "capcut_effects": ["Dissolve", "Light Leak"]
        },
        "horror": {
            "mood": "horror",
            "label": "สยอง / Horror",
            "pacing": {"avg_shot": 4.0, "min_shot": 0.1, "max_shot": 15.0, "cut_on_beat": False},
            "silence": {"threshold": -45, "min_silence": 2.0, "padding": 0.0},
            "sfx": {
                "categories": ["glitch", "ambient"],
                "search_queries": ["creak door", "whisper creepy", "static noise", "scream horror", "heartbeat fast", "bang loud"],
                "density": "sparse_then_dense",
                "at_punchlines": True,
                "at_transitions": False
            },
            "zoom": {"enabled": True, "type": "creep", "scale": 1.3, "duration": 8.0, "trigger": "tension_build"},
            "caption": {
                "font": "distorted",
                "size": "medium",
                "color": "#CC0000",
                "highlight": "#FFFFFF",
                "stroke": "none",
                "stroke_width": 0,
                "position": "center",
                "animation": "glitch_flicker",
                "emoji": False,
                "style_note": "CapCut: Horror font → Glitch animation → สีแดงเลือด → flicker"
            },
            "music": {
                "mood_query": "dark ambient horror drone creepy reversed",
                "energy": "building_dread",
                "volume": 0.25
            },
            "transitions": ["glitch", "static", "flash_to_black", "blink_cut"],
            "speed": {"filler_speed": 0.85, "punchline_speed": 1.0, "use_speed_ramp": False},
            "color": {"keywords": ["desaturated", "dark", "high_contrast", "cold"], "capcut_filter": "Dark"},
            "extras": ["vhs_overlay", "static_glitch", "darkness_vignette", "inverted_flash"],
            "capcut_effects": ["Glitch", "VHS", "Flash Black", "Distortion"]
        },
        "motivational": {
            "mood": "motivational",
            "label": "สร้างแรงบันดาลใจ / Motivational",
            "pacing": {"avg_shot": 2.5, "min_shot": 1.0, "max_shot": 5.0, "cut_on_beat": True},
            "silence": {"threshold": -32, "min_silence": 0.5, "padding": 0.1},
            "sfx": {
                "categories": ["whoosh", "transition", "notification"],
                "search_queries": ["epic riser", "cinematic boom", "inspire chime", "success fanfare", "build up"],
                "density": "medium",
                "at_punchlines": True,
                "at_transitions": True
            },
            "zoom": {"enabled": True, "type": "smooth_push", "scale": 1.2, "duration": 2.0, "trigger": "key_message"},
            "caption": {
                "font": "bold sans-serif",
                "size": "large",
                "color": "#FFFFFF",
                "highlight": "#FFD700",
                "stroke": "#000000",
                "stroke_width": 3,
                "position": "center",
                "animation": "scale_up",
                "emoji": True,
                "style_note": "CapCut: Bold → Scale animation → Gold highlight → keyword เด่นชัด"
            },
            "music": {
                "mood_query": "epic motivational cinematic inspirational uplifting orchestral",
                "energy": "building_to_peak",
                "volume": 0.4
            },
            "transitions": ["smooth_cut", "light_flash", "scale_transition"],
            "speed": {"filler_speed": 1.2, "punchline_speed": 0.7, "use_speed_ramp": True},
            "color": {"keywords": ["warm", "golden", "bright", "high_contrast"], "capcut_filter": "Golden Hour"},
            "extras": ["light_leak", "lens_flare", "particle_rise"],
            "capcut_effects": ["Light Leak", "Zoom Smooth", "Glow"]
        },
        "trend-tiktok": {
            "mood": "trend-tiktok",
            "label": "เทรนด์ TikTok",
            "pacing": {"avg_shot": 1.5, "min_shot": 0.5, "max_shot": 3.0, "cut_on_beat": True},
            "silence": {"threshold": -28, "min_silence": 0.3, "padding": 0.05},
            "sfx": {
                "categories": ["pop", "notification", "ui"],
                "search_queries": ["ding notification", "pop short", "whoosh quick", "tap click"],
                "density": "high",
                "at_punchlines": True,
                "at_transitions": True
            },
            "zoom": {"enabled": True, "type": "gentle_push", "scale": 1.08, "duration": 3.0, "trigger": "continuous"},
            "caption": {
                "font": "CapCut default bold",
                "size": "large",
                "color": "#FFFFFF",
                "highlight": "#00FF88",
                "stroke": "#000000",
                "stroke_width": 3,
                "position": "center",
                "animation": "word_by_word",
                "emoji": True,
                "style_note": "CapCut: Auto Caption → Trending template → highlight keyword → word-by-word"
            },
            "music": {
                "mood_query": "trending tiktok viral sound popular",
                "energy": "medium_high",
                "volume": 0.3
            },
            "transitions": ["jump_cut", "swipe"],
            "speed": {"filler_speed": 1.3, "punchline_speed": 1.0, "use_speed_ramp": False},
            "color": {"keywords": ["natural", "slightly_warm", "clean"], "capcut_filter": "Natural"},
            "extras": ["hook_first_second", "cta_end", "green_screen_overlay"],
            "hook_templates": [
                "สิ่งที่คนไม่รู้คือ...",
                "3 เรื่องที่ต้องรู้เกี่ยวกับ...",
                "ทำไม {topic} ถึง...",
                "ถ้าคุณยังทำแบบนี้อยู่...",
                "POV: เมื่อคุณ...",
                "นี่คือเหตุผลที่..."
            ],
            "capcut_effects": ["Zoom In Gentle", "Auto Caption"]
        },
        "trend-meme": {
            "mood": "trend-meme",
            "label": "มีม / Meme",
            "pacing": {"avg_shot": 1.5, "min_shot": 0.1, "max_shot": 5.0, "cut_on_beat": False},
            "silence": {"threshold": -30, "min_silence": 0.3, "padding": 0.05},
            "sfx": {
                "categories": ["pop", "glitch", "notification"],
                "search_queries": ["vine boom", "taco bell sfx", "metal pipe", "emotional damage", "oof roblox", "bruh"],
                "density": "chaotic",
                "at_punchlines": True,
                "at_transitions": False
            },
            "zoom": {"enabled": True, "type": "dramatic_snap", "scale": 4.0, "duration": 0.1, "trigger": "punchline"},
            "caption": {
                "font": "impact",
                "size": "extra_large",
                "color": "#FFFFFF",
                "highlight": "#FFFFFF",
                "stroke": "#000000",
                "stroke_width": 5,
                "position": "top_and_bottom",
                "animation": "none",
                "emoji": True,
                "style_note": "Impact font → ขาวขอบดำ → ALL CAPS → top+bottom classic meme"
            },
            "music": {
                "mood_query": "meme curb your enthusiasm coffin dance astronomia",
                "energy": "variable",
                "volume": 0.4
            },
            "transitions": ["hard_cut", "record_scratch", "windows_error"],
            "speed": {"filler_speed": 1.0, "punchline_speed": 0.3, "use_speed_ramp": True},
            "color": {"keywords": ["deep_fried", "saturated", "raw"], "capcut_filter": "none"},
            "extras": ["freeze_frame", "to_be_continued", "directed_by", "gta_wasted", "windows_shutdown"],
            "capcut_effects": ["Zoom Snap", "Freeze", "Glitch"]
        },
        "asmr": {
            "mood": "asmr",
            "label": "ASMR",
            "pacing": {"avg_shot": 6.0, "min_shot": 3.0, "max_shot": 15.0, "cut_on_beat": False},
            "silence": {"threshold": -50, "min_silence": 3.0, "padding": 0.5},
            "sfx": {
                "categories": ["ambient"],
                "search_queries": [],
                "density": "none",
                "at_punchlines": False,
                "at_transitions": False
            },
            "zoom": {"enabled": True, "type": "very_slow_push", "scale": 1.03, "duration": 10.0, "trigger": "continuous"},
            "caption": {
                "font": "thin sans",
                "size": "tiny",
                "color": "#AAAAAA",
                "highlight": "#FFFFFF",
                "stroke": "none",
                "stroke_width": 0,
                "position": "bottom",
                "animation": "fade",
                "emoji": False,
                "style_note": "CapCut: Minimal → Tiny → Fade → แทบไม่เห็น หรือไม่ใส่ก็ได้"
            },
            "music": {"mood_query": "", "energy": "none", "volume": 0},
            "transitions": ["dissolve", "fade"],
            "speed": {"filler_speed": 1.0, "punchline_speed": 0.8, "use_speed_ramp": False},
            "color": {"keywords": ["natural", "warm", "soft_light"], "capcut_filter": "Soft Warm"},
            "extras": ["audio_boost", "noise_reduction"],
            "capcut_effects": ["Dissolve"]
        },
        "cinematic": {
            "mood": "cinematic",
            "label": "หนัง / Cinematic",
            "pacing": {"avg_shot": 4.0, "min_shot": 2.0, "max_shot": 8.0, "cut_on_beat": False},
            "silence": {"threshold": -38, "min_silence": 1.0, "padding": 0.2},
            "sfx": {
                "categories": ["ambient", "whoosh"],
                "search_queries": ["room tone", "foley footstep", "subtle whoosh", "ambient wind"],
                "density": "minimal",
                "at_punchlines": False,
                "at_transitions": True
            },
            "zoom": {"enabled": True, "type": "smooth_dolly", "scale": 1.1, "duration": 4.0, "trigger": "scene"},
            "caption": {
                "font": "clean sans",
                "size": "small",
                "color": "#FFFFFF",
                "highlight": "#FFFFFF",
                "stroke": "#000000",
                "stroke_width": 1,
                "position": "bottom",
                "animation": "fade",
                "emoji": False,
                "style_note": "CapCut: Cinema subtitle style → ด้านล่าง → สะอาด"
            },
            "music": {
                "mood_query": "cinematic orchestral ambient score piano strings",
                "energy": "medium",
                "volume": 0.3
            },
            "transitions": ["cut_on_action", "match_cut", "fade"],
            "speed": {"filler_speed": 1.0, "punchline_speed": 0.85, "use_speed_ramp": False},
            "color": {"keywords": ["teal_orange", "filmic", "moody", "contrast"], "capcut_filter": "Cinematic"},
            "extras": ["letterbox_235", "anamorphic_flare"],
            "capcut_effects": ["Cinematic Bars", "Color Grade Teal/Orange", "Film Grain"]
        },
        "educational": {
            "mood": "educational",
            "label": "สอน / Educational",
            "pacing": {"avg_shot": 3.0, "min_shot": 1.5, "max_shot": 5.0, "cut_on_beat": False},
            "silence": {"threshold": -33, "min_silence": 0.5, "padding": 0.1},
            "sfx": {
                "categories": ["pop", "notification", "ui"],
                "search_queries": ["pop emphasize", "ding correct", "buzz wrong", "click ui", "whoosh short"],
                "density": "medium",
                "at_punchlines": True,
                "at_transitions": True
            },
            "zoom": {"enabled": True, "type": "focus", "scale": 1.5, "duration": 1.0, "trigger": "key_point"},
            "caption": {
                "font": "clean sans-serif",
                "size": "medium",
                "color": "#FFFFFF",
                "highlight": "#00CC66",
                "stroke": "#000000",
                "stroke_width": 2,
                "position": "center",
                "animation": "word_highlight",
                "emoji": False,
                "style_note": "CapCut: Clean → Highlight keyword สีเขียว → Numbered steps"
            },
            "music": {
                "mood_query": "light upbeat corporate background positive",
                "energy": "light",
                "volume": 0.2
            },
            "transitions": ["clean_cut", "slide", "wipe"],
            "speed": {"filler_speed": 1.0, "punchline_speed": 1.0, "use_speed_ramp": False},
            "color": {"keywords": ["clean", "bright", "natural"], "capcut_filter": "Clean"},
            "extras": ["text_overlay_keyword", "arrow_highlight", "step_indicator", "bullet_points"],
            "capcut_effects": ["Text Pop", "Arrow", "Highlight Box"]
        },
    }

    return presets.get(mood, presets["trend-tiktok"])


def analyze_for_tone(input_path: str) -> dict:
    """วิเคราะห์ video เบื้องต้นสำหรับ tone planning"""
    import subprocess
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_format", "-show_streams",
        input_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        probe = json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"duration": 0, "fps": 30}

    video_stream = next(
        (s for s in probe.get("streams", []) if s["codec_type"] == "video"), {}
    )
    duration = float(probe.get("format", {}).get("duration", 0))
    try:
        fps = eval(video_stream.get("r_frame_rate", "30/1"))
    except Exception:
        fps = 30

    return {"duration": duration, "fps": fps}


def generate_edit_plan(input_path: str, preset: dict, intensity: int, video_info: dict) -> dict:
    """สร้าง edit plan จาก mood preset"""
    duration = video_info.get("duration", 0)
    pacing = preset.get("pacing", {})
    avg_shot = pacing.get("avg_shot", 2.0)

    intensity_scale = intensity / 7.0

    sfx_placements = []
    sfx_config = preset.get("sfx", {})
    if sfx_config.get("density") in ("high", "very_high", "chaotic"):
        interval = max(1.0, avg_shot)
    elif sfx_config.get("density") == "medium":
        interval = max(3.0, avg_shot * 2)
    elif sfx_config.get("density") == "sparse_then_dense":
        interval = max(5.0, avg_shot * 3)
    else:
        interval = duration + 1

    t = interval
    sfx_idx = 0
    queries = sfx_config.get("search_queries", [])
    while t < duration and queries:
        sfx_placements.append({
            "time": round(t, 2),
            "sfx_query": queries[sfx_idx % len(queries)],
            "category": sfx_config.get("categories", ["pop"])[0]
        })
        sfx_idx += 1
        t += interval * (1.0 / intensity_scale)

    zoom_points = []
    zoom_config = preset.get("zoom", {})
    if zoom_config.get("enabled"):
        zoom_interval = max(3.0, avg_shot * 3)
        t = zoom_interval
        while t < duration:
            zoom_points.append({
                "time": round(t, 2),
                "zoom": round(zoom_config.get("scale", 1.5) * min(intensity_scale, 1.3), 2),
                "duration": zoom_config.get("duration", 0.3),
                "type": zoom_config.get("type", "snap")
            })
            t += zoom_interval

    speed_changes = []
    speed_config = preset.get("speed", {})
    if speed_config.get("use_speed_ramp") and duration > 10:
        speed_changes.append({
            "start": round(duration * 0.7, 2),
            "end": round(duration * 0.8, 2),
            "speed": speed_config.get("punchline_speed", 0.5)
        })

    num_cuts = max(1, int(duration / avg_shot))
    silence_config = preset.get("silence", {})

    plan = {
        "mood": preset.get("mood"),
        "mood_label": preset.get("label"),
        "intensity": intensity,
        "source": input_path,
        "duration": duration,
        "estimated_cuts": num_cuts,
        "edit_plan": {
            "pacing": pacing,
            "silence_removal": silence_config,
            "sfx_placements": sfx_placements,
            "zoom_points": zoom_points,
            "speed_changes": speed_changes,
            "caption_style": preset.get("caption", {}),
            "music": preset.get("music", {}),
            "transitions": preset.get("transitions", []),
            "color": preset.get("color", {}),
            "extras": preset.get("extras", []),
            "capcut_effects": preset.get("capcut_effects", [])
        }
    }

    if "hook_templates" in preset:
        plan["edit_plan"]["hook_templates"] = preset["hook_templates"]

    return plan


def generate_capcut_mood_guide(plan: dict, output_dir: str):
    """สร้าง CapCut guide เฉพาะ mood"""
    mood = plan.get("mood", "unknown")
    label = plan.get("mood_label", mood)
    ep = plan.get("edit_plan", {})

    guide = f"""# CapCut Mood Guide — {label}
# สร้างโดย Peet Edit Kit (peet-tone)
# Mood: {mood} | Intensity: {plan.get('intensity', 7)}/10

## Timeline Setup

### Pacing
- Average shot: {ep.get('pacing', {}).get('avg_shot', 2)}s
- ตัดทุก {ep.get('pacing', {}).get('avg_shot', 2)} วินาที โดยประมาณ
- Cut on beat: {'YES — ตัดตามจังหวะเพลง' if ep.get('pacing', {}).get('cut_on_beat') else 'ไม่จำเป็น'}

### Caption Style
"""
    caption = ep.get("caption_style", {})
    guide += f"""- Font: {caption.get('font', 'default')}
- Size: {caption.get('size', 'medium')}
- Color: {caption.get('color', '#FFFFFF')} | Highlight: {caption.get('highlight', '#FFD700')}
- Position: {caption.get('position', 'center')}
- Animation: {caption.get('animation', 'none')}
- CapCut tip: {caption.get('style_note', '')}
"""

    guide += f"""
### SFX Placement
"""
    for sfx in ep.get("sfx_placements", [])[:15]:
        guide += f"- {sfx['time']}s → {sfx.get('sfx_query', 'sfx')} [{sfx.get('category', '')}]\n"

    guide += f"""
### Zoom Points
"""
    for z in ep.get("zoom_points", [])[:10]:
        guide += f"- {z['time']}s → {z['type']} zoom {z['zoom']}x ({z['duration']}s)\n"

    guide += f"""
### Speed Changes
"""
    for s in ep.get("speed_changes", []):
        guide += f"- {s['start']}s - {s['end']}s → {s['speed']}x\n"
    if not ep.get("speed_changes"):
        guide += "- ไม่มี speed change\n"

    guide += f"""
### Transitions
{', '.join(ep.get('transitions', ['cut']))}

### Color / Filter
- Keywords: {', '.join(ep.get('color', {}).get('keywords', []))}
- CapCut filter: {ep.get('color', {}).get('capcut_filter', 'none')}

### Music
- Search: {ep.get('music', {}).get('mood_query', '')}
- Energy: {ep.get('music', {}).get('energy', 'medium')}
- Volume: {ep.get('music', {}).get('volume', 0.3)}

### CapCut Effects to Apply
"""
    for eff in ep.get("capcut_effects", []):
        guide += f"- {eff}\n"

    guide += f"""
### Extras / Special
"""
    for extra in ep.get("extras", []):
        guide += f"- {extra}\n"

    if "hook_templates" in ep:
        guide += "\n### Hook Templates (เลือกใช้)\n"
        for hook in ep["hook_templates"]:
            guide += f'- "{hook}"\n'

    guide += f"""
## Step-by-Step CapCut Workflow

1. Import video → V1 track
2. ตัดตาม pacing ({ep.get('pacing', {}).get('avg_shot', 2)}s/shot)
3. ใส่ Auto Caption → ปรับ style ตาม mood
4. Import SFX → วางตามตำแหน่งใน sfx_placements
5. ใส่ zoom effect ตาม zoom_points
6. ปรับ speed ตาม speed_changes
7. ใส่ transitions: {', '.join(ep.get('transitions', ['cut'])[:3])}
8. Apply filter: {ep.get('color', {}).get('capcut_filter', 'none')}
9. ใส่ effects: {', '.join(ep.get('capcut_effects', [])[:3])}
10. Import music (search: {ep.get('music', {}).get('mood_query', '')[:30]}...)
11. ปรับ music volume: {ep.get('music', {}).get('volume', 0.3)}
12. Review & Export
"""

    guide_path = os.path.join(output_dir, "_mood_guide.txt")
    with open(guide_path, "w", encoding="utf-8") as f:
        f.write(guide)
    print(f"[peet-tone] CapCut mood guide: {guide_path}")


def save_style_reference(plan: dict, output_dir: str):
    """Save style reference JSON"""
    ep = plan.get("edit_plan", {})
    ref = {
        "mood": plan.get("mood"),
        "caption_style": ep.get("caption_style", {}),
        "color": ep.get("color", {}),
        "transitions": ep.get("transitions", []),
        "capcut_effects": ep.get("capcut_effects", []),
        "extras": ep.get("extras", [])
    }
    path = os.path.join(output_dir, "_style_reference.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(ref, f, ensure_ascii=False, indent=2)
    print(f"[peet-tone] Style reference: {path}")


def run_pipeline(plan: dict, input_path: str, output_dir: str):
    """Run full pipeline ตาม mood"""
    ep = plan.get("edit_plan", {})
    scripts_dir = os.path.dirname(__file__)

    print("\n[peet-tone] Running pipeline...")

    silence = ep.get("silence_removal", {})
    cut_cmd = [
        sys.executable, os.path.join(scripts_dir, "clean_cut.py"),
        "--input", input_path,
        "--silence-threshold", str(silence.get("threshold", -35)),
        "--min-silence", str(silence.get("min_silence", 0.5)),
        "--padding", str(silence.get("padding", 0.1)),
        "--output-dir", os.path.join(output_dir, "..", "cuts")
    ]
    print(f"[peet-tone] Step 1: Clean cut...")
    subprocess.run(cut_cmd, capture_output=True, text=True)

    music_config = ep.get("music", {})
    if music_config.get("mood_query"):
        find_cmd = [
            sys.executable, os.path.join(scripts_dir, "find_assets.py"),
            "--query", music_config["mood_query"],
            "--type", "sfx",
            "--count", "5",
            "--output-dir", os.path.join(output_dir, "..", "assets")
        ]
        print(f"[peet-tone] Step 2: Finding assets for mood...")
        subprocess.run(find_cmd, capture_output=True, text=True)

    print(f"[peet-tone] Step 3: Preparing CapCut...")
    name = Path(input_path).stem
    cut_file = os.path.join(output_dir, "..", "cuts", f"{name}_clean.mp4")
    actual_input = cut_file if os.path.exists(cut_file) else input_path

    capcut_dir = os.path.join(output_dir, "..", "capcut-ready")
    os.makedirs(capcut_dir, exist_ok=True)

    generate_capcut_mood_guide(plan, capcut_dir)
    save_style_reference(plan, capcut_dir)

    sfx_map = {"mood": plan.get("mood"), "placements": ep.get("sfx_placements", [])}
    sfx_map_path = os.path.join(capcut_dir, "_sfx_mood_map.json")
    with open(sfx_map_path, "w", encoding="utf-8") as f:
        json.dump(sfx_map, f, ensure_ascii=False, indent=2)

    print(f"[peet-tone] Pipeline complete!")


def display_plan(plan: dict):
    """แสดง edit plan"""
    mood = plan.get("mood", "unknown")
    label = plan.get("mood_label", mood)
    ep = plan.get("edit_plan", {})
    intensity = plan.get("intensity", 7)

    bar = "#" * intensity + "." * (10 - intensity)

    print(f"\n{'='*60}")
    print(f"  EDIT PLAN — {label}")
    print(f"  Intensity: [{bar}] {intensity}/10")
    print(f"  Duration: {plan.get('duration', 0):.1f}s")
    print(f"{'='*60}")

    print(f"\n  Pacing: ~{ep.get('pacing', {}).get('avg_shot', 2)}s/shot")
    print(f"  Est. cuts: {plan.get('estimated_cuts', 0)}")
    print(f"  Cut on beat: {ep.get('pacing', {}).get('cut_on_beat', False)}")

    print(f"\n  SFX: {len(ep.get('sfx_placements', []))} placements")
    for sfx in ep.get("sfx_placements", [])[:5]:
        print(f"    {sfx['time']}s → {sfx.get('sfx_query', '')}")
    if len(ep.get("sfx_placements", [])) > 5:
        print(f"    ... +{len(ep['sfx_placements'])-5} more")

    print(f"\n  Zoom: {len(ep.get('zoom_points', []))} points")
    print(f"  Speed ramp: {'yes' if ep.get('speed_changes') else 'no'}")

    caption = ep.get("caption_style", {})
    print(f"\n  Caption: {caption.get('font', 'default')} / {caption.get('size', 'medium')}")
    print(f"  Caption animation: {caption.get('animation', 'none')}")

    print(f"\n  Music: {ep.get('music', {}).get('mood_query', 'none')[:40]}")
    print(f"  Transitions: {', '.join(ep.get('transitions', [])[:3])}")
    print(f"  Color: {ep.get('color', {}).get('capcut_filter', 'none')}")
    print(f"  Extras: {', '.join(ep.get('extras', [])[:4])}")
    print(f"  CapCut effects: {', '.join(ep.get('capcut_effects', [])[:3])}")
    print(f"\n{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(description="Peet Edit Kit — Tone/Mood Editor")
    parser.add_argument("--input", required=True, help="Input video file")
    parser.add_argument("--mood", required=True, help="Mood preset name")
    parser.add_argument("--intensity", type=int, default=7, choices=range(1, 11), help="Effect intensity 1-10")
    parser.add_argument("--auto-sfx", action="store_true", help="Auto-place SFX")
    parser.add_argument("--auto-music", action="store_true", help="Find music for mood")
    parser.add_argument("--caption-style", action="store_true", help="Apply caption style")
    parser.add_argument("--apply", action="store_true", help="Apply full pipeline")
    parser.add_argument("--preview", action="store_true", help="Preview edit plan only")
    parser.add_argument("--custom-preset", default="", help="Custom preset JSON path")
    parser.add_argument("--platform", default="tiktok", choices=["tiktok", "reels", "shorts", "youtube"])
    parser.add_argument("--output-dir", default="output/cuts", help="Output directory")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"[ERROR] Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)

    preset = load_mood_preset(args.mood, args.custom_preset)
    video_info = analyze_for_tone(args.input)
    plan = generate_edit_plan(args.input, preset, args.intensity, video_info)

    plan_path = os.path.join(args.output_dir, f"{Path(args.input).stem}_edit_plan.json")
    with open(plan_path, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
    print(f"[peet-tone] Edit plan saved: {plan_path}")

    display_plan(plan)

    if args.preview:
        print("[peet-tone] Preview mode — plan saved but not applied")
        return

    if args.apply:
        run_pipeline(plan, args.input, args.output_dir)
    else:
        capcut_dir = os.path.join(os.path.dirname(args.output_dir), "capcut-ready")
        os.makedirs(capcut_dir, exist_ok=True)
        generate_capcut_mood_guide(plan, capcut_dir)
        save_style_reference(plan, capcut_dir)

        sfx_map = {"mood": plan.get("mood"), "placements": plan.get("edit_plan", {}).get("sfx_placements", [])}
        sfx_map_path = os.path.join(capcut_dir, "_sfx_mood_map.json")
        with open(sfx_map_path, "w", encoding="utf-8") as f:
            json.dump(sfx_map, f, ensure_ascii=False, indent=2)

    print("[peet-tone] Done!")


if __name__ == "__main__":
    main()
