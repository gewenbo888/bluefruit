#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render 1080x1920 9:16 Dark Magic EP01 master video for BlueFruit."""

import json
import math
import os
import random
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJECT_DIR = Path("/Users/geir/Downloads/AI/bluefruit/projects/mofa_forbidden_codex")
BUILD_DIR = PROJECT_DIR / "build"
FRAMES_DIR = BUILD_DIR / "frames"
CONFORMED_DIR = BUILD_DIR / "conformed_shots"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)
CONFORMED_DIR.mkdir(parents=True, exist_ok=True)

BGM_FILE = Path("/Users/geir/Downloads/AI/bluefruit/projects/mitochondria_drama/assets/cinematic_epic_bgm.mp3")
FINAL_MASTER = Path("/Users/geir/Downloads/AI/bluefruit/output/BF_MOFA_EP01_FORBIDDEN_CODEX.mp4")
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
FONT_ACT = load_font(28)
FONT_TAG = load_font(26)
FONT_LYRIC = load_font(40)
FONT_FOOTER = load_font(22)
FONT_HUD = load_font(20)

RNG = random.Random(2026120902)
EMBERS = [
    (RNG.randint(40, WIDTH - 40), RNG.randint(320, 1540), RNG.uniform(1.5, 4.5), RNG.randint(110, 240))
    for _ in range(130)
]


def wrap_cn(text: str, width: int = 21) -> list[str]:
    return textwrap.wrap(text, width=width)[:4]


def draw_hexagram(draw: ImageDraw.ImageDraw, cx: int, cy: int, radius: float, rot_deg: float, color: tuple, w: int = 3) -> None:
    for offset in (0, 60):
        pts = []
        for k in range(3):
            ang = math.radians(rot_deg + offset + k * 120)
            pts.append((cx + math.cos(ang) * radius, cy + math.sin(ang) * radius))
        draw.polygon(pts, outline=color, width=w)


def draw_scene_frame(shot: dict, frame_idx: int, total_frames: int) -> Image.Image:
    t = frame_idx / max(total_frames - 1, 1)
    accent = tuple(shot["accent"])
    sec = tuple(shot["secondary"])
    mode = shot["mode"]

    img = Image.new("RGB", (WIDTH, HEIGHT), (11, 7, 18))
    draw = ImageDraw.Draw(img)

    # Gothic violet-crimson vertical atmosphere gradient
    for y in range(290, 1560, 16):
        glow = max(0.0, 1.0 - abs(y - 910) / 650.0)
        c = (
            int(12 + accent[0] * glow * 0.14 + sec[0] * glow * 0.06),
            int(6 + accent[1] * glow * 0.08),
            int(22 + accent[2] * glow * 0.18),
        )
        draw.rectangle([0, y, WIDTH, y + 16], fill=c)

    # Rising arcane embers
    for ex, ey, rad, bright in EMBERS:
        py = 330 + ((ey - 330 - t * 240 * (rad * 0.35)) % 1200)
        px = ex + math.sin(t * 9.0 + ey * 0.02) * 14
        col = (min(255, int(bright * (accent[0] / 255.0 + 0.35))), int(bright * 0.35), min(255, int(bright * (sec[2] / 255.0 + 0.4))))
        draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=col)

    cx, cy = WIDTH // 2, 910

    if mode == "cathedral":
        # Gothic cathedral arches + rotating crimson hexagram storm
        for col_x in (140, 270, WIDTH - 270, WIDTH - 140):
            shake = int(math.sin(t * 24.0 + col_x) * 6 * t)
            draw.rectangle([col_x - 24 + shake, 470, col_x + 24 + shake, 1460], fill=(24, 15, 38), outline=(76, 45, 115), width=2)
        draw.arc([140, 390, WIDTH - 140, 960], start=180, end=360, fill=(109, 40, 217), width=4)
        for r, speed in ((340, 45), (275, -60), (200, 90)):
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=sec, width=2)
            draw_hexagram(draw, cx, cy, r * 0.92, t * speed, accent if r != 275 else sec, w=3)
        # Dragonbone staff silhouette
        draw.line([(cx, cy + 380), (cx, cy - 190)], fill=(226, 232, 240), width=6)
        flame_r = int(28 + 14 * math.sin(t * 18.0))
        draw.ellipse([cx - flame_r, cy - 220 - flame_r, cx + flame_r, cy - 220 + flame_r], fill=accent, outline=(255, 255, 255), width=3)

    elif mode == "chalice":
        # Cracked light-barrier + overflowing molten chalice + dark tentacles
        barrier_r = int(370 - 50 * t)
        draw.ellipse([cx - barrier_r, cy - barrier_r, cx + barrier_r, cy + barrier_r], outline=(253, 224, 71), width=3)
        for i in range(8):
            ang = math.radians(i * 45 + t * 30)
            x_end = cx + math.cos(ang) * (240 + 130 * t)
            y_end = cy + math.sin(ang) * (240 + 130 * t)
            draw.line([(cx, cy), (x_end, y_end)], fill=sec, width=4)
        # Chalice bowl & stem
        draw.polygon([(cx - 145, cy - 110), (cx + 145, cy - 110), (cx + 75, cy + 50), (cx - 75, cy + 50)], fill=(45, 18, 22), outline=accent, width=5)
        draw.rectangle([cx - 22, cy + 50, cx + 22, cy + 210], fill=(55, 22, 28), outline=accent, width=3)
        draw.polygon([(cx - 110, cy + 235), (cx + 110, cy + 235), (cx + 70, cy + 205), (cx - 70, cy + 205)], fill=(55, 22, 28), outline=accent, width=3)
        # Molten lava drips
        for lx in (-90, -35, 35, 90):
            drip_h = int(60 + ((t * 220 + abs(lx)) % 140))
            draw.line([(cx + lx, cy - 108), (cx + lx, cy - 108 + drip_h)], fill=(251, 146, 60), width=7)

    elif mode == "wings":
        # Demon wings unfurling behind shattered stained glass + falling papal mask
        for side in (-1, 1):
            for feather in range(5):
                span = 140 + feather * 68
                lift = int((120 + feather * 35) * (0.45 + 0.55 * t))
                pts = [
                    (cx, cy + 30),
                    (cx + side * span, cy - lift - 80),
                    (cx + side * (span - 30), cy - lift + 95),
                ]
                draw.polygon(pts, fill=(28, 10, 26), outline=accent, width=3)
        # Shattered papal mask dropping
        drop_y = int(cy - 110 + t * 230)
        draw.ellipse([cx - 75, drop_y - 95, cx + 75, drop_y + 95], fill=(226, 232, 240), outline=sec, width=4)
        draw.line([(cx - 35, drop_y - 50), (cx + 35, drop_y + 50)], fill=(15, 23, 42), width=5)
        draw.rectangle([cx - 220, cy + 250, cx + 220, cy + 315], fill=(34, 9, 20), outline=accent, width=2)
        draw.text((cx - 178, cy + 268), "ABYSS SEAL BROKEN", fill=(253, 164, 175), font=FONT_ACT)

    else:
        # Forbidden Codex final page opening + necromancy vortex
        for r in range(380, 70, -50):
            rot = t * (160 if r % 100 == 0 else -120)
            draw_hexagram(draw, cx, cy, r, rot, accent, w=2)
        # Open codex pages
        skew = int(20 * math.sin(t * 6.0))
        draw.polygon([(cx - 290, cy - 170), (cx - 12, cy - 140), (cx - 12, cy + 190), (cx - 290, cy + 150 + skew)], fill=(26, 16, 46), outline=accent, width=4)
        draw.polygon([(cx + 12, cy - 140), (cx + 290, cy - 170), (cx + 290, cy + 150 - skew), (cx + 12, cy + 190)], fill=(26, 16, 46), outline=accent, width=4)
        for row in range(-95, 130, 42):
            draw.line([(cx - 245, cy + row), (cx - 48, cy + row + 8)], fill=(196, 181, 253), width=3)
            draw.line([(cx + 48, cy + row + 8), (cx + 245, cy + row)], fill=sec, width=3)
        draw.rectangle([cx - 250, cy + 245, cx + 250, cy + 315], fill=(16, 18, 36), outline=sec, width=2)
        draw.text((cx - 205, cy + 265), "CODEX FINALIS // EP 02 SOON", fill=(167, 243, 208), font=FONT_ACT)

    # HUD telemetry lines
    draw.text((70, 355), f"REALM: CITADEL-07  |  FRAME {frame_idx + 1:03d}/{total_frames:03d}", fill=(167, 139, 250), font=FONT_HUD)
    draw.text((70, 388), "BLUEFRUIT 12-GPU DARK MAGIC PIPELINE · 9:16 MASTER", fill=(100, 116, 139), font=FONT_HUD)

    # Top brand header box
    draw.rectangle([0, 0, WIDTH, 315], fill=(10, 6, 18))
    draw.line([0, 315, WIDTH, 315], fill=(59, 28, 92), width=2)
    draw.text((64, 78), "蓝果短剧 · BLUEFRUIT", fill=(255, 255, 255), font=FONT_BRAND)
    draw.text((64, 138), "《禁忌法典：圣光背叛》 · 暗黑魔幻第 01 集", fill=(196, 181, 253), font=FONT_SUB)

    # Genre badge
    draw.rectangle([750, 80, 1016, 138], fill=(24, 13, 44), outline=accent, width=2)
    draw.text((774, 96), "第 01 集 · 魔幻", fill=accent, font=FONT_BADGE)

    # Act banner
    draw.rectangle([64, 212, WIDTH - 64, 286], fill=(24, 13, 44), outline=accent, width=2)
    draw.text((86, 233), shot["act"], fill=accent, font=FONT_ACT)
    draw.text((550, 235), shot["tagline"], fill=(241, 245, 249), font=FONT_TAG)

    # Bottom subtitle & conversion bar
    draw.rectangle([0, 1550, WIDTH, HEIGHT], fill=(10, 6, 18))
    draw.line([0, 1550, WIDTH, 1550], fill=(59, 28, 92), width=2)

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
    with open(PROJECT_DIR / "mofa_shots.json", "r", encoding="utf-8") as f:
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
