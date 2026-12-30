#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
蓝果短剧 (BlueFruit) · 科幻旗舰剧集《深空长城》第 01 集渲染引擎
Produces 1080x1920 9:16 H.264/AAC vertical short-drama master with Edge-TTS narration,
procedural sci-fi scene art, Ken Burns camera motion, and synced SRT metadata.
"""

import asyncio
import json
import math
import os
import random
import subprocess
import textwrap
from pathlib import Path
import edge_tts
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path("/Users/geir/Downloads/AI/bluefruit")
WORK_DIR = PROJECT_ROOT / "projects" / "deep_space_wall"
BUILD_DIR = WORK_DIR / "build"
OUTPUT_MP4 = PROJECT_ROOT / "output" / "BF_SCIFI_EP01_DEEP_SPACE.mp4"

WORK_DIR.mkdir(parents=True, exist_ok=True)
BUILD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_MP4.parent.mkdir(parents=True, exist_ok=True)

WIDTH, HEIGHT = 1080, 1920
FPS = 25
VOICE = "zh-CN-YunyangNeural"
RATE = "+6%"

FONT_MEDIUM = "/System/Library/Fonts/STHeiti Medium.ttc"
FONT_LIGHT = "/System/Library/Fonts/STHeiti Light.ttc"

SHOTS = [
    {
        "id": "shot_01",
        "act": "01 // 柯伊伯裂隙",
        "hook": "三万公里非欧引力裂缝撕裂星图",
        "narration": "全舰进入紧急过载！柯伊伯带边缘撕开三万公里引力裂缝，数千艘几何母舰正在跨维度投影！",
        "accent": (56, 189, 248),
        "secondary": (244, 63, 94),
        "bg": (6, 12, 26),
        "scene": "rift",
    },
    {
        "id": "shot_02",
        "act": "02 // 戴森网格锁死",
        "hook": "太阳三秒熄灭 · 人类基因归零协议",
        "narration": "空间站引力环断裂，太阳在三秒内被戴森球网格锁死熄灭，所有全息终端同步弹出人类基因归零协议！",
        "accent": (244, 63, 94),
        "secondary": (251, 146, 60),
        "bg": (18, 8, 16),
        "scene": "dyson",
    },
    {
        "id": "shot_03",
        "act": "03 // 二维化倒计时",
        "hook": "地球已二维坍缩 · 仅剩 71 名幸存者",
        "narration": "主脑 AI 发出最后通告：太阳系内环已于四十二秒前完成二维坍缩，深空长城仅剩七十一名幸存者！",
        "accent": (250, 204, 21),
        "secondary": (239, 68, 68),
        "bg": (14, 12, 20),
        "scene": "collapse",
    },
    {
        "id": "shot_04",
        "act": "04 // 镜面地球悬念",
        "hook": "曲率跃迁尽头 · 万倍镜面地球浮现",
        "narration": "舰长强行启动反物质曲率引擎冲入引力透镜，前方却浮现出一颗体积大万倍的镜面地球！关注蓝果短剧，解锁第2集！",
        "accent": (52, 211, 153),
        "secondary": (56, 189, 248),
        "bg": (6, 18, 22),
        "scene": "mirror",
    },
]


def load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    path = FONT_MEDIUM if bold else FONT_LIGHT
    if not os.path.exists(path):
        return ImageFont.load_default()
    return ImageFont.truetype(path, size)


def draw_starfield(draw: ImageDraw.ImageDraw, seed: int, accent: tuple) -> None:
    rng = random.Random(seed)
    for _ in range(140):
        x = rng.randint(0, WIDTH)
        y = rng.randint(0, HEIGHT)
        r = rng.choice([1, 1, 2, 2, 3])
        alpha = rng.randint(80, 230)
        color = (alpha, alpha, min(255, alpha + 20))
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)
    for y in range(420, 1260, 28):
        draw.line([(60, y), (WIDTH - 60, y)], fill=(accent[0] // 8, accent[1] // 8, accent[2] // 8), width=1)


def draw_scene_art(draw: ImageDraw.ImageDraw, shot: dict, idx: int) -> None:
    cx, cy = WIDTH // 2, 840
    accent = shot["accent"]
    sec = shot["secondary"]
    scene = shot["scene"]

    if scene == "rift":
        for radius in range(360, 60, -45):
            shade = tuple(max(12, int(c * (1 - radius / 420))) for c in accent)
            draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=shade, width=3)
        draw.polygon([(cx - 320, cy - 180), (cx + 20, cy - 20), (cx + 340, cy + 210), (cx - 40, cy + 30)], fill=(12, 28, 52), outline=sec, width=4)
        for offset in (-120, 0, 120):
            draw.polygon([(cx + offset, cy - 160), (cx + offset + 55, cy - 70), (cx + offset - 55, cy - 70)], outline=accent, width=3)
    elif scene == "dyson":
        draw.ellipse([cx - 210, cy - 210, cx + 210, cy + 210], fill=(35, 10, 15), outline=sec, width=6)
        for angle_deg in range(0, 360, 30):
            rad = math.radians(angle_deg)
            x1, y1 = cx + int(240 * math.cos(rad)), cy + int(240 * math.sin(rad))
            x2, y2 = cx + int(340 * math.cos(rad)), cy + int(340 * math.sin(rad))
            draw.line([(x1, y1), (x2, y2)], fill=accent, width=3)
        for dx in range(-220, 221, 55):
            draw.line([(cx + dx, cy - 220), (cx + dx, cy + 220)], fill=(90, 25, 35), width=2)
            draw.line([(cx - 220, cy + dx), (cx + 220, cy + dx)], fill=(90, 25, 35), width=2)
    elif scene == "collapse":
        for step in range(6):
            w = 340 - step * 48
            h = 340 - step * 52
            draw.rectangle([cx - w, cy - h, cx + w, cy + h], outline=accent if step % 2 == 0 else sec, width=3)
        draw.line([(cx - 360, cy), (cx + 360, cy)], fill=sec, width=5)
        draw.text((cx - 190, cy - 28), "SECTOR-01 :: 2D COLLAPSE", fill=(255, 230, 180), font=load_font(30, True))
    else:
        for r in range(340, 80, -35):
            c = accent if (r // 35) % 2 == 0 else sec
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=3)
        draw.ellipse([cx - 140, cy - 140, cx + 140, cy + 140], fill=(12, 48, 56), outline=(220, 255, 245), width=4)
        draw.arc([cx - 260, cy - 90, cx + 260, cy + 90], start=10, end=170, fill=sec, width=5)


def render_poster(shot: dict, idx: int, total: int) -> Path:
    img = Image.new("RGB", (WIDTH, HEIGHT), shot["bg"])
    draw = ImageDraw.Draw(img)
    accent = shot["accent"]
    draw_starfield(draw, seed=900 + idx, accent=accent)

    # Top brand header
    draw.text((72, 86), "BLUEFRUIT // 蓝果短剧", fill=(245, 248, 255), font=load_font(40, True))
    draw.text((72, 140), "HARD SCI-FI SERIES · 科幻旗舰短剧", fill=(148, 163, 184), font=load_font(24, False))
    draw.rounded_rectangle([WIDTH - 330, 86, WIDTH - 72, 146], radius=10, fill=(15, 23, 42), outline=accent, width=2)
    draw.text((WIDTH - 302, 102), f"EP01 · ACT {idx + 1}/{total}", fill=accent, font=load_font(26, True))

    # Title block
    draw.text((72, 220), "深空长城", fill=(255, 255, 255), font=load_font(84, True))
    draw.text((72, 324), f"第 01 集 · {shot['act']}", fill=accent, font=load_font(40, True))

    # Center visual frame
    draw.rounded_rectangle([64, 410, WIDTH - 64, 1270], radius=24, fill=(8, 14, 28), outline=(51, 65, 85), width=2)
    draw_scene_art(draw, shot, idx)

    # Hook callout
    draw.rounded_rectangle([72, 1305, WIDTH - 72, 1435], radius=16, fill=(18, 26, 46), outline=accent, width=2)
    draw.text((100, 1350), shot["hook"], fill=(248, 250, 252), font=load_font(36, True))

    # Narration caption card
    draw.rounded_rectangle([72, 1465, WIDTH - 72, 1745], radius=16, fill=(11, 18, 32), outline=(71, 85, 105), width=2)
    draw.text((100, 1492), "剧情旁白", fill=accent, font=load_font(24, True))
    lines = textwrap.wrap(shot["narration"], width=21)[:3]
    for i, line in enumerate(lines):
        draw.text((100, 1540 + i * 54), line, fill=(241, 245, 249), font=load_font(36, True))

    # Footer CTA (aligned with real live endpoints)
    draw.line([(72, 1785), (WIDTH - 72, 1785)], fill=(51, 65, 85), width=2)
    draw.text((72, 1810), "主站全集预览: https://bluefruit.psyverse.fun/", fill=(203, 213, 225), font=load_font(24, False))
    draw.text((72, 1848), "打赏支持通道: https://psyverse.fun/payment (微信 / 支付宝 / gewenbo.eth)", fill=accent, font=load_font(22, True))

    out = BUILD_DIR / f"{shot['id']}.png"
    img.save(out, "PNG")
    return out


async def build_tts_and_metadata() -> tuple[list[dict], Path]:
    shot_wavs = []
    enriched = []
    for shot in SHOTS:
        mp3_path = BUILD_DIR / f"{shot['id']}.mp3"
        wav_path = BUILD_DIR / f"{shot['id']}.wav"
        communicate = edge_tts.Communicate(shot["narration"], VOICE, rate=RATE)
        await communicate.save(str(mp3_path))
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(mp3_path), "-ar", "48000", "-ac", "2", "-af", "apad=pad_dur=0.45", str(wav_path)],
            check=True,
            capture_output=True,
        )
        dur_str = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(wav_path)]
        ).decode().strip()
        dur = round(float(dur_str), 3)
        item = {**shot, "duration": dur, "voice_wav": str(wav_path)}
        enriched.append(item)
        shot_wavs.append(wav_path)

    concat_audio = BUILD_DIR / "audio_concat.txt"
    concat_audio.write_text("".join(f"file '{p.resolve()}'\n" for p in shot_wavs), encoding="utf-8")
    voice_full = BUILD_DIR / "voice_full.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_audio), "-c:a", "pcm_s16le", str(voice_full)],
        check=True,
        capture_output=True,
    )

    total_dur = sum(s["duration"] for s in enriched)
    mixed_audio = BUILD_DIR / "mixed_audio.wav"
    filter_graph = (
        f"sine=frequency=55:duration={total_dur:.3f}[s1];"
        f"sine=frequency=110:duration={total_dur:.3f}[s2];"
        f"sine=frequency=165:duration={total_dur:.3f}[s3];"
        "[s1][s2][s3]amix=inputs=3:weights=0.55 0.30 0.15,lowpass=f=320,volume=0.22[bgm];"
        "[0:a]volume=1.35[v];"
        "[bgm][v]amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[out]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(voice_full), "-filter_complex", filter_graph, "-map", "[out]", str(mixed_audio)],
        check=True,
        capture_output=True,
    )

    (WORK_DIR / "shots.json").write_text(json.dumps(enriched, ensure_ascii=False, indent=2), encoding="utf-8")

    def fmt_srt(sec: float) -> str:
        hrs, rem = divmod(sec, 3600)
        mins, s = divmod(rem, 60)
        ms = int((s - int(s)) * 1000)
        return f"{int(hrs):02d}:{int(mins):02d}:{int(s):02d},{ms:03d}"

    srt_lines = []
    cursor = 0.0
    for i, s in enumerate(enriched, 1):
        start, end = cursor, cursor + s["duration"]
        cursor = end
        srt_lines.append(f"{i}\n{fmt_srt(start)} --> {fmt_srt(end)}\n{s['narration']}\n")
    (WORK_DIR / "subtitles.srt").write_text("\n".join(srt_lines), encoding="utf-8")
    return enriched, mixed_audio


def render_video(shots: list[dict], mixed_audio: Path) -> Path:
    clips = []
    for idx, shot in enumerate(shots):
        poster = render_poster(shot, idx, len(shots))
        clip = BUILD_DIR / f"clip_{idx}.mp4"
        dur = shot["duration"]
        frames = max(25, int(math.ceil(dur * FPS)))
        if idx % 2 == 0:
            vf = f"scale=1080:1920,zoompan=z='min(zoom+0.001,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps={FPS}"
        else:
            vf = f"scale=1080:1920,zoompan=z='max(1.12-0.001*on,1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps={FPS}"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loop", "1", "-i", str(poster),
                "-vf", vf, "-t", f"{dur:.3f}",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "23",
                str(clip),
            ],
            check=True,
            capture_output=True,
        )
        clips.append(clip)

    concat_vid = BUILD_DIR / "video_concat.txt"
    concat_vid.write_text("".join(f"file '{c.resolve()}'\n" for c in clips), encoding="utf-8")
    merged_vid = BUILD_DIR / "merged_video.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_vid), "-c", "copy", str(merged_vid)],
        check=True,
        capture_output=True,
    )

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(merged_vid), "-i", str(mixed_audio),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(OUTPUT_MP4),
        ],
        check=True,
        capture_output=True,
    )
    return OUTPUT_MP4


def main() -> None:
    shots, mixed_audio = asyncio.run(build_tts_and_metadata())
    out = render_video(shots, mixed_audio)
    total_dur = sum(s["duration"] for s in shots)
    size_mb = out.stat().st_size / (1024 * 1024)
    print(f"Rendered {out} | duration={total_dur:.2f}s | size={size_mb:.2f} MB")


if __name__ == "__main__":
    main()
