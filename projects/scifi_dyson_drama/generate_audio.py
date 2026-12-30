#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate 48kHz Edge-TTS voice tracks and SRT subtitles for BlueFruit Sci-Fi EP01."""

import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

PROJECT_DIR = Path("/Users/geir/Downloads/AI/bluefruit/projects/scifi_dyson_drama")
BUILD_DIR = PROJECT_DIR / "build"
BUILD_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "zh-CN-YunyangNeural"
RATE = "+5%"
PITCH = "+0Hz"

SHOTS_DATA = [
    {
        "id": "shot_01",
        "act": "00-08s 黄金开局 · 引力裂缝",
        "tagline": "核心冲突 · 柯伊伯带戴森球锁死",
        "text": "全舰紧急过载！柯伊伯带边缘撕开数万公里引力裂缝，太阳在三秒内被戴森球网格彻底锁死！",
        "mode": "rift",
        "accent": [56, 189, 248],
    },
    {
        "id": "shot_02",
        "act": "08-24s 压迫升级 · 幸存71人",
        "tagline": "维度坍缩 · 全舰赤色警报",
        "text": "AI主脑发出赤色警报：地球总部已于四十二秒前失联，太阳光度骤降百分之九十八，全人类仅剩当前舰船七十一名幸存者！",
        "mode": "alert",
        "accent": [248, 113, 113],
    },
    {
        "id": "shot_03",
        "act": "24-45s 情绪爆点 · 反物质过载",
        "tagline": "神经直连 · 强行曲率跃迁",
        "text": "首席工程师切断维生锁，以神经直连强行过载反物质反应堆！在船体即将被维度潮汐撕碎的瞬间，穿梭机冲入引力透镜中心！",
        "mode": "core",
        "accent": [250, 204, 21],
    },
    {
        "id": "shot_04",
        "act": "45-60s 终极悬念 · 镜面地球",
        "tagline": "冗余进程 · 蓝果短剧出品",
        "text": "裂隙彼端，竟浮现出一颗体积庞大万倍的镜面地球！AI广播响起最后通告：人类已被标记为冗余进程！关注蓝果短剧，解锁下一章真相！",
        "mode": "mirror",
        "accent": [16, 185, 129],
    },
]


def fmt_srt(t: float) -> str:
    hrs = int(t // 3600)
    mins = int((t % 3600) // 60)
    secs = int(t % 60)
    msecs = int((t - int(t)) * 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{msecs:03d}"


async def main() -> None:
    shot_wavs = []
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
        # Add 0.4s dramatic breath padding per shot
        shot["voice_duration"] = round(dur, 3)
        shot["duration"] = round(dur + 0.4, 3)
        shot["voice_wav"] = str(out_wav)
        shot_wavs.append(out_wav)
        print(f"{shot['id']}: voice={dur:.2f}s padded={shot['duration']:.2f}s")

    with open(PROJECT_DIR / "dyson_shots.json", "w", encoding="utf-8") as f:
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
