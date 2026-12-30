#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render 1080x1920 9:16 hard sci-fi EP01 master video for BlueFruit."""

import json
import math
import os
import random
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJECT_DIR = Path("/Users/geir/Downloads/AI/bluefruit/projects/scifi_dyson_drama")
BUILD_DIR = PROJECT_DIR / "build"
FRAMES_DIR = BUILD_DIR / "frames"
CONFORMED_DIR = BUILD_DIR / "conformed_shots"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)
CONFORMED_DIR.mkdir(parents=True, exist_ok=True)

BGM_FILE = Path("/Users/geir/Downloads/AI/bluefruit/projects/mitochondria_drama/assets/cinematic_epic_bgm.mp3")
FINAL_MASTER = Path("/Users/geir/Downloads/AI/bluefruit/output/BF_SCIFI_EP01_DYSON.mp4")
FINAL_MASTER.parent.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT = 1080, 1920
FPS = 25

FONT_CANDIDATES = [
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)


def load_font(size: int):
    if FONT_PATH:
        return ImageFont.truetype(FONT_PATH, size)
    return ImageFont.load_default()


FONT_BRAND = load_font(42)
FONT_SUB = load_font(24)
FONT_BADGE = load_font(24)
FONT_ACT = load_font(30)
FONT_TAG = load_font(28)
FONT_LYRIC = load_font(40)
FONT_FOOTER = load_font(22)
FONT_HUD = load_font(20)

RNG = random.Random(20261209)
STARS = [
    (RNG.randint(0, WIDTH), RNG.randint(240, 1560), RNG.uniform(0.6, 2.6), RNG.randint(120, 255))
    for _ in range(180)
]


def wrap_cn(text: str, width: int = 21) -> list[str]:
    return textwrap.wrap(text, width=width)[:4]


def draw_scene_frame(shot: dict, frame_idx: int, total_frames: int) -> Image.Image:
    t = frame_idx / max(total_frames - 1, 1)
    accent = tuple(shot["accent"])
    mode = shot["mode"]

    img = Image.new("RGB", (WIDTH, HEIGHT), (6, 9, 18))
    draw = ImageDraw.Draw(img)

    # Subtle vertical sci-fi gradient backdrop
    for y in range(280, 1580, 16):
        glow = max(0.0, 1.0 - abs(y - 900) / 680.0)
        c = (
            int(6 + accent[0] * glow * 0.14),
            int(10 + accent[1] * glow * 0.14),
            int(20 + accent[2] * glow * 0.18),
        )
        draw.rectangle([0, y, WIDTH, y + 16], fill=c)

    # Parallax starfield
    drift_x = t * 48.0
    for sx, sy, rad, bright in STARS:
        px = (sx - drift_x * (rad * 0.5)) % WIDTH
        twinkle = int(bright * (0.7 + 0.3 * math.sin(t * 10.0 + sx)))
        col = (twinkle, twinkle, min(255, twinkle + 25))
        draw.ellipse([px - rad, sy - rad, px + rad, sy + rad], fill=col)

    cx, cy = WIDTH // 2, 910

    # Central animated Dyson sphere / sci-fi geometry
    if mode == "rift":
        # Expanding gravity rift + Dyson lattice locking onto sun
        for r in range(280, 60, -24):
            pulse = 1.0 + 0.05 * math.sin(t * 8.0 + r)
            rr = int(r * pulse)
            draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=accent, width=2)
        sun_r = int(140 * (1.0 - 0.35 * t))
        draw.ellipse([cx - sun_r, cy - sun_r, cx + sun_r, cy + sun_r], fill=(255, 165, 60), outline=(255, 230, 160), width=4)
        # Geodesic Dyson grid closing in
        for deg in range(0, 360, 20):
            ang = math.radians(deg + t * 55.0)
            x1 = cx + math.cos(ang) * 320
            y1 = cy + math.sin(ang) * 320
            x2 = cx + math.cos(ang + 0.35) * (170 - 50 * t)
            y2 = cy + math.sin(ang + 0.35) * (170 - 50 * t)
            draw.line([x1, y1, x2, y2], fill=accent, width=2)
        # Diagonal dimension tear
        tear_w = int(6 + 18 * t)
        draw.line([140, cy + 220, WIDTH - 140, cy - 220], fill=(224, 242, 254), width=tear_w)
    elif mode == "alert":
        # Red alert radar + collapsing solar telemetry
        flash = 0.55 + 0.45 * math.sin(t * 16.0)
        alert_col = (int(248 * flash), int(70 * flash), int(70 * flash))
        for r in [120, 210, 300, 390]:
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=alert_col, width=3)
        ang = t * 4.5 * math.pi
        draw.line([cx, cy, cx + math.cos(ang) * 390, cy + math.sin(ang) * 390], fill=(255, 140, 140), width=4)
        draw.rectangle([cx - 260, cy - 70, cx + 260, cy + 70], fill=(38, 10, 14), outline=(248, 113, 113), width=3)
        draw.text((cx - 190, cy - 38), "SOLAR OUTPUT: 2.0%", fill=(255, 190, 190), font=FONT_ACT)
        draw.text((cx - 175, cy + 12), "SURVIVORS: 71 / 8.0B", fill=(248, 113, 113), font=FONT_SUB)
    elif mode == "core":
        # Antimatter overdrive reactor spinning at high velocity
        for i in range(6):
            r = 120 + i * 48
            start_deg = (t * 220 * (1 if i % 2 == 0 else -1) + i * 35) % 360
            draw.arc([cx - r, cy - r, cx + r, cy + r], start=start_deg, end=start_deg + 240, fill=accent, width=5)
        core_r = int(75 + 28 * abs(math.sin(t * 12.0)))
        draw.ellipse([cx - core_r, cy - core_r, cx + core_r, cy + core_r], fill=(254, 240, 138), outline=(255, 255, 255), width=4)
        for deg in range(0, 360, 30):
            ang = math.radians(deg + t * 140)
            draw.line([cx + math.cos(ang) * core_r, cy + math.sin(ang) * core_r, cx + math.cos(ang) * 410, cy + math.sin(ang) * 410], fill=(253, 224, 71), width=2)
    else:
        # Mirror Earth beyond the lens
        for r in [360, 300, 240]:
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(52, 211, 153), width=2)
        draw.ellipse([cx - 210, cy - 210, cx + 210, cy + 210], fill=(12, 42, 48), outline=(110, 231, 183), width=4)
        for offset in range(-150, 160, 50):
            draw.arc([cx - 200, cy + offset - 35, cx + 200, cy + offset + 35], start=0, end=180, fill=(52, 211, 153), width=2)
        draw.rectangle([cx - 280, cy + 250, cx + 280, cy + 325], fill=(8, 24, 20), outline=accent, width=2)
        draw.text((cx - 245, cy + 272), "PROCESS STATUS: REDUNDANT", fill=(167, 243, 208), font=FONT_ACT)

    # HUD telemetry lines
    draw.text((70, 355), f"SECTOR: KUIPER-09  |  FRAME {frame_idx + 1:03d}/{total_frames:03d}", fill=(148, 163, 184), font=FONT_HUD)
    draw.text((70, 388), "BLUEFRUIT 12-GPU SCI-FI PIPELINE · 9:16 MASTER", fill=(100, 116, 139), font=FONT_HUD)

    # Top brand header box
    draw.rectangle([0, 0, WIDTH, 315], fill=(6, 9, 18))
    draw.line([0, 315, WIDTH, 315], fill=(30, 41, 59), width=2)
    draw.text((64, 78), "蓝果短剧 · BLUEFRUIT", fill=(255, 255, 255), font=FONT_BRAND)
    draw.text((64, 138), "《戴森球工程：寂静纪元》 · 硬核科幻第 01 集", fill=(148, 163, 184), font=FONT_SUB)

    # Genre badge
    draw.rectangle([750, 80, 1016, 138], fill=(15, 23, 42), outline=accent, width=2)
    draw.text((774, 96), "第 01 集 · 科幻", fill=accent, font=FONT_BADGE)

    # Act banner
    draw.rectangle([64, 212, WIDTH - 64, 286], fill=(15, 23, 42), outline=accent, width=2)
    draw.text((90, 232), shot["act"], fill=accent, font=FONT_ACT)
    draw.text((545, 234), shot["tagline"], fill=(241, 245, 249), font=FONT_TAG)

    # Bottom subtitle & conversion bar
    draw.rectangle([0, 1550, WIDTH, HEIGHT], fill=(6, 9, 18))
    draw.line([0, 1550, WIDTH, 1550], fill=(30, 41, 59), width=2)

    lines = wrap_cn(shot["text"], width=21)
    y_sub = 1588
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=FONT_LYRIC)
        tw = bbox[2] - bbox[0]
        tx = (WIDTH - tw) // 2
        draw.text((tx + 2, y_sub + 2), line, fill=(0, 0, 0), font=FONT_LYRIC)
        draw.text((tx, y_sub), line, fill=(254, 240, 138), font=FONT_LYRIC)
        y_sub += 54

    footer = "bluefruit.psyverse.fun · 商务合作/打赏 psyverse.fun/payment"
    fbbox = draw.textbbox((0, 0), footer, font=FONT_FOOTER)
    fw = fbbox[2] - fbbox[0]
    draw.text(((WIDTH - fw) // 2, 1848), footer, fill=(52, 211, 153), font=FONT_FOOTER)

    return img


def main() -> None:
    with open(PROJECT_DIR / "dyson_shots.json", "r", encoding="utf-8") as f:
        shots = json.load(f)

    conformed = []
    preview_saved = False

    for shot in shots:
        sid = shot["id"]
        dur = shot["duration"]
        n_frames = max(1, int(round(dur * FPS)))
        shot_frames_dir = FRAMES_DIR / sid
        shot_frames_dir.mkdir(parents=True, exist_ok=True)

        print(f"Rendering {n_frames} frames for {sid} ({dur:.2f}s)...")
        for i in range(n_frames):
            img = draw_scene_frame(shot, i, n_frames)
            out_png = shot_frames_dir / f"frame_{i:04d}.png"
            img.save(out_png)
            if not preview_saved and i == n_frames // 2:
                img.save(PROJECT_DIR / "master_preview_frame.jpg", quality=92)
                preview_saved = True

        out_shot = CONFORMED_DIR / f"{sid}_final.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                str(FPS),
                "-i",
                str(shot_frames_dir / "frame_%04d.png"),
                "-i",
                shot["voice_wav"],
                "-t",
                f"{dur:.3f}",
                "-af",
                "apad",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "20",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-shortest",
                str(out_shot),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        conformed.append(out_shot)
        print(f"  done: {out_shot.name}")

    concat_file = BUILD_DIR / "shots_concat.txt"
    with open(concat_file, "w", encoding="utf-8") as f:
        for p in conformed:
            f.write(f"file '{p}'\n")

    merged_video = BUILD_DIR / "merged_video.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(merged_video)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    if BGM_FILE.exists():
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(merged_video),
                "-stream_loop",
                "-1",
                "-i",
                str(BGM_FILE),
                "-filter_complex",
                "[0:a]volume=1.0[v];[1:a]volume=0.16[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2[a]",
                "-map",
                "0:v",
                "-map",
                "[a]",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-movflags",
                "+faststart",
                str(FINAL_MASTER),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(merged_video), "-c", "copy", "-movflags", "+faststart", str(FINAL_MASTER)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    print(f"Master ready: {FINAL_MASTER} ({FINAL_MASTER.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    main()
