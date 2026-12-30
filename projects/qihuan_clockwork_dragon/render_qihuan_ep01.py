#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render 1080x1920 9:16 High Fantasy & Myth EP01 master video for BlueFruit."""

import json
import math
import os
import random
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJECT_DIR = Path("/Users/geir/Downloads/AI/bluefruit/projects/qihuan_clockwork_dragon")
BUILD_DIR = PROJECT_DIR / "build"
FRAMES_DIR = BUILD_DIR / "frames"
CONFORMED_DIR = BUILD_DIR / "conformed_shots"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)
CONFORMED_DIR.mkdir(parents=True, exist_ok=True)

BGM_FILE = Path("/Users/geir/Downloads/AI/bluefruit/projects/mitochondria_drama/assets/cinematic_epic_bgm.mp3")
FINAL_MASTER = Path("/Users/geir/Downloads/AI/bluefruit/output/BF_QIHUAN_EP01_CLOCKWORK_DRAGON.mp4")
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

RNG = random.Random(2026121001)
CLOUDS = [
    (RNG.randint(40, WIDTH - 40), RNG.randint(420, 1480), RNG.randint(90, 220), RNG.randint(24, 52), RNG.uniform(0.4, 1.1))
    for _ in range(28)
]
STEAM_MOTES = [
    (RNG.randint(40, WIDTH - 40), RNG.randint(340, 1520), RNG.uniform(2.0, 5.0), RNG.randint(120, 240))
    for _ in range(110)
]


def wrap_cn(text: str, width: int = 21) -> list[str]:
    return textwrap.wrap(text, width=width)[:4]


def draw_gear(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: float, teeth: int, rot_deg: float, outline: tuple, fill: tuple) -> None:
    pts = []
    inner_r = radius * 0.84
    outer_r = radius * 1.03
    steps = teeth * 4
    for i in range(steps):
        ang = math.radians(rot_deg + (360.0 * i / steps))
        r = outer_r if (i % 4 in (1, 2)) else inner_r
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(pts, fill=fill, outline=outline, width=3)
    hub_r = radius * 0.34
    draw.ellipse([cx - hub_r, cy - hub_r, cx + hub_r, cy + hub_r], fill=(12, 20, 36), outline=outline, width=3)


def draw_scene_frame(shot: dict, frame_idx: int, total_frames: int) -> Image.Image:
    t = frame_idx / max(total_frames - 1, 1)
    accent = tuple(shot["accent"])
    sec = tuple(shot["secondary"])
    mode = shot["mode"]

    # High-altitude golden-hour steampunk sky backdrop
    img = Image.new("RGB", (WIDTH, HEIGHT), (10, 18, 34))
    draw = ImageDraw.Draw(img)

    for y in range(290, 1560, 16):
        norm = (y - 290) / 1270.0
        glow = max(0.0, 1.0 - abs(y - 890) / 620.0)
        c = (
            int(14 + 34 * (1.0 - norm) + accent[0] * glow * 0.14),
            int(22 + 24 * (1.0 - norm) + sec[1] * glow * 0.08),
            int(44 + 28 * norm + sec[2] * glow * 0.14),
        )
        draw.rectangle([0, y, WIDTH, y + 16], fill=c)

    # Drifting sky-sea cloud bands & golden steam motes
    for cx0, cy0, cw, ch, speed in CLOUDS:
        px = ((cx0 + t * 180 * speed) % (WIDTH + 240)) - 120
        draw.ellipse([px - cw // 2, cy0 - ch // 2, px + cw // 2, cy0 + ch // 2], fill=(24, 38, 62))

    for sx, sy, rad, bright in STEAM_MOTES:
        py = 330 + ((sy - 330 - t * 210 * (rad * 0.35)) % 1200)
        px = sx + math.sin(t * 7.0 + sy * 0.02) * 16
        col = (
            min(255, int(bright * (accent[0] / 255.0 + 0.3))),
            min(255, int(bright * (accent[1] / 255.0 + 0.25))),
            min(255, int(bright * (sec[2] / 255.0 + 0.45))),
        )
        draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=col)

    cx, cy = WIDTH // 2, 910

    if mode == "sky_continent":
        # Floating continent silhouette + meshed bronze clockwork gears + mechanical dragon wings
        draw.polygon(
            [(130, cy + 250), (WIDTH - 130, cy + 250), (WIDTH - 220, cy + 390), (cx + 40, cy + 455), (210, cy + 380)],
            fill=(30, 41, 59),
            outline=accent,
            width=3,
        )
        draw_gear(draw, cx - 140, cy - 40, 175, 14, t * 75, accent, (46, 30, 16))
        draw_gear(draw, cx + 155, cy + 20, 135, 12, -t * 97 + 15, accent, (46, 30, 16))
        draw_gear(draw, cx + 10, cy - 205, 95, 10, t * 130, sec, (19, 38, 56))
        # Bronze clockwork dragon wing struts & glowing eye
        for side in (-1, 1):
            for rib in range(4):
                span = 160 + rib * 75
                lift = int(85 + rib * 42 + 18 * math.sin(t * 10 + rib))
                draw.line([(cx, cy - 20), (cx + side * span, cy - lift - 85)], fill=accent, width=6)
                draw.line([(cx + side * span, cy - lift - 85), (cx + side * (span - 45), cy + 45)], fill=sec, width=3)
        draw.polygon([(cx - 42, cy - 90), (cx + 42, cy - 90), (cx, cy - 175)], fill=(71, 46, 20), outline=accent, width=4)
        draw.ellipse([cx - 12, cy - 135, cx + 12, cy - 111], fill=sec)

    elif mode == "sanctuary_city":
        # Sky Sanctuary crystal spires + cascading golden light-blades + cracked source-stone core
        for idx, offset in enumerate((-210, -105, 0, 105, 210)):
            h_spire = 260 - abs(offset) // 2
            sx = cx + offset
            draw.polygon(
                [(sx - 38, cy - 160), (sx + 38, cy - 160), (sx + 18, cy - 160 - h_spire), (sx - 18, cy - 160 - h_spire)],
                fill=(22, 54, 82),
                outline=sec if idx % 2 else accent,
                width=3,
            )
        # Cascading light blades
        for k in range(9):
            bx = 160 + k * 95
            by = int(520 + ((t * 560 + k * 90) % 620))
            draw.line([(bx, by), (bx - 24, by + 115)], fill=(254, 240, 138), width=5)
        # Cracked source-stone core
        core_r = 125
        draw.ellipse([cx - core_r, cy + 85 - core_r, cx + core_r, cy + 85 + core_r], fill=(12, 42, 66), outline=accent, width=5)
        draw.line([(cx - 55, cy + 25), (cx + 12, cy + 88), (cx - 28, cy + 165)], fill=(248, 113, 113), width=5)
        # Cascading blue source-stone liquid
        for lx in (-42, -14, 14, 42):
            drop_len = int(90 + ((t * 260 + abs(lx)) % 140))
            draw.line([(cx + lx, cy + 195), (cx + lx, cy + 195 + drop_len)], fill=accent, width=7)

    elif mode == "dragon_core":
        # Neural tether snapping + energy surge into clockwork dragon heart
        pulse = 1.0 + 0.14 * math.sin(t * 20.0)
        for ring in (250, 180, 115):
            r = int(ring * pulse)
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=sec if ring == 180 else accent, width=3)
        draw_gear(draw, cx, cy, 150, 14, t * 140, accent, (36, 26, 18))
        # Snapped neural tethers converging on core
        for side in (-1, 1):
            for wire in range(3):
                wy = cy - 150 + wire * 120
                draw.line([(cx + side * 380, wy), (cx + side * 95, cy + wire * 18 - 20)], fill=sec, width=5)
                spark_x = cx + side * int(380 - 285 * ((t * 2.4 + wire * 0.25) % 1.0))
                spark_y = wy + int((cy + wire * 18 - 20 - wy) * ((t * 2.4 + wire * 0.25) % 1.0))
                draw.ellipse([spark_x - 10, spark_y - 10, spark_x + 10, spark_y + 10], fill=(255, 255, 255))
        draw.rectangle([cx - 230, cy + 275, cx + 230, cy + 340], fill=(28, 18, 12), outline=accent, width=2)
        draw.text((cx - 190, cy + 295), "NEURAL LINK OVERDRIVE", fill=(253, 186, 116), font=FONT_ACT)

    else:
        # Supernova blue-flame dive toward Sky Sanctuary main cannon
        for r in range(380, 60, -48):
            rot = t * (190 if r % 96 == 0 else -140)
            draw_gear(draw, cx, cy - 60, r * 0.65, 12, rot, accent, (10, 26, 44))
        # Blue-flame shockwave cone
        flame_spread = int(120 + 180 * t)
        draw.polygon(
            [(cx, cy - 290), (cx - flame_spread, cy + 220), (cx + flame_spread, cy + 220)],
            fill=(14, 74, 110),
            outline=accent,
            width=4,
        )
        draw.polygon(
            [(cx, cy - 250), (cx - flame_spread // 2, cy + 170), (cx + flame_spread // 2, cy + 170)],
            fill=(56, 189, 248),
            outline=(255, 255, 255),
            width=3,
        )
        draw.rectangle([cx - 265, cy + 265, cx + 265, cy + 335], fill=(12, 24, 42), outline=sec, width=2)
        draw.text((cx - 212, cy + 286), "SUPERNOVA // EP 02 SOON", fill=(186, 230, 253), font=FONT_ACT)

    # HUD telemetry lines
    draw.text((70, 355), f"SKYLINE: +90,000M  |  FRAME {frame_idx + 1:03d}/{total_frames:03d}", fill=(125, 211, 252), font=FONT_HUD)
    draw.text((70, 388), "BLUEFRUIT 12-GPU HIGH FANTASY PIPELINE · 9:16 MASTER", fill=(148, 163, 184), font=FONT_HUD)

    # Top brand header box
    draw.rectangle([0, 0, WIDTH, 315], fill=(8, 14, 28))
    draw.line([0, 315, WIDTH, 315], fill=(42, 68, 108), width=2)
    draw.text((64, 78), "蓝果短剧 · BLUEFRUIT", fill=(255, 255, 255), font=FONT_BRAND)
    draw.text((64, 138), "《天穹发条龙：浮空圣城》 · 奇幻第 01 集", fill=(186, 230, 253), font=FONT_SUB)

    # Genre badge
    draw.rectangle([750, 80, 1016, 138], fill=(16, 30, 56), outline=accent, width=2)
    draw.text((774, 96), "第 01 集 · 奇幻", fill=accent, font=FONT_BADGE)

    # Act banner
    draw.rectangle([64, 212, WIDTH - 64, 286], fill=(16, 30, 56), outline=accent, width=2)
    draw.text((86, 233), shot["act"], fill=accent, font=FONT_ACT)
    draw.text((550, 235), shot["tagline"], fill=(241, 245, 249), font=FONT_TAG)

    # Bottom subtitle & conversion bar
    draw.rectangle([0, 1550, WIDTH, HEIGHT], fill=(8, 14, 28))
    draw.line([0, 1550, WIDTH, 1550], fill=(42, 68, 108), width=2)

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
    with open(PROJECT_DIR / "qihuan_shots.json", "r", encoding="utf-8") as f:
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
