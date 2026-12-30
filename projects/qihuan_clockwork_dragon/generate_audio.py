#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate 48kHz Edge-TTS voice tracks and SRT subtitles for BlueFruit High Fantasy EP01."""

import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

PROJECT_DIR = Path("/Users/geir/Downloads/AI/bluefruit/projects/qihuan_clockwork_dragon")
BUILD_DIR = PROJECT_DIR / "build"
BUILD_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "zh-CN-YunxiNeural"
RATE = "+5%"
PITCH = "+0Hz"

SHOTS_DATA = [
    {
        "id": "shot_01",
        "act": "00-10s 黄金开局 · 发条巨龙",
        "tagline": "核心冲突 · 九万米浮空防线",
        "text": "九万米浮空大陆边缘，青铜发条齿轮与巨龙肋骨咬合轰鸣！只要发条还在转动，天穹诸神就别想踏入人间一步！",
        "mode": "sky_continent",
        "accent": [245, 158, 11],
        "secondary": [56, 189, 248],
    },
    {
        "id": "shot_02",
        "act": "10-22s 天空圣城 · 光刃倾泻",
        "tagline": "战局危殆 · 源石核心裂痕",
        "text": "云海深处升起纯净光晶体圣城，万千光刃天使倾泻而下！发条巨龙的动力核心出现裂痕，蓝色源石能量如瀑布倾泻！",
        "mode": "sanctuary_city",
        "accent": [56, 189, 248],
        "secondary": [250, 204, 21],
    },
    {
        "id": "shot_03",
        "act": "22-35s 情绪爆点 · 凡铁逆神",
        "tagline": "神经接驳 · 孤注一掷逆转",
        "text": "天界审判官冷笑：凡人拼凑的破铜烂铁，也敢抗衡诸神之怒？驯兽师扯断自身神经接驳线，直接刺入巨龙心脏！",
        "mode": "dragon_core",
        "accent": [251, 146, 60],
        "secondary": [34, 211, 238],
    },
    {
        "id": "shot_04",
        "act": "35-46s 终极悬念 · 超新星突击",
        "tagline": "蓝焰贯天 · 蓝果短剧出品",
        "text": "机械巨龙爆发出刺目超新星蓝焰，直冲天空圣城主炮口！关注蓝果短剧主站，见证奇幻史诗第二集！",
        "mode": "supernova_dive",
        "accent": [34, 211, 238],
        "secondary": [250, 204, 21],
    },
]


def fmt_srt(t: float) -> str:
    hrs = int(t // 3600)
    mins = int((t % 3600) // 60)
    secs = int(t % 60)
    msecs = int((t - int(t)) * 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{msecs:03d}"


async def main() -> None:
    for shot in SHOTS_DATA:
        out_mp3 = BUILD_DIR / f"{shot['id']}_voice.mp3"
        out_wav = BUILD_DIR / f"{shot['id']}_voice.wav"

        communicate = edge_tts.Communicate(shot["text"], VOICE, rate=RATE, pitch=PITCH)
        await communicate.save(str(out_mp3))

        subprocess.run(
            ["ffmpeg", "-y", "-i", str(out_mp3), "-ar", "48000", "-ac", "2", str(out_wav)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )

        dur = float(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "default=noprint_wrappers=1:nokey=1",
                    str(out_wav),
                ]
            )
            .decode()
            .strip()
        )
        shot["voice_duration"] = round(dur, 3)
        shot["duration"] = round(dur + 0.45, 3)
        shot["voice_wav"] = str(out_wav)
        print(f"{shot['id']}: voice={dur:.2f}s padded={shot['duration']:.2f}s")

    with open(PROJECT_DIR / "qihuan_shots.json", "w", encoding="utf-8") as f:
        json.dump(SHOTS_DATA, f, ensure_ascii=False, indent=2)

    srt_path = PROJECT_DIR / "subtitles.srt"
    with open(srt_path, "w", encoding="utf-8") as f:
        cur = 0.0
        for idx, shot in enumerate(SHOTS_DATA, start=1):
            start = cur
            end = start + shot["duration"]
            cur = end
            f.write(f"{idx}\n{fmt_srt(start)} --> {fmt_srt(end)}\n{shot['text']}\n\n")

    print(f"Total duration: {sum(s['duration'] for s in SHOTS_DATA):.2f}s")


if __name__ == "__main__":
    asyncio.run(main())
