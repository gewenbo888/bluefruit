#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate 48kHz Edge-TTS voice tracks and SRT subtitles for BlueFruit Dark Magic EP01."""

import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

PROJECT_DIR = Path("/Users/geir/Downloads/AI/bluefruit/projects/mofa_forbidden_codex")
BUILD_DIR = PROJECT_DIR / "build"
BUILD_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "zh-CN-YunjianNeural"
RATE = "+4%"
PITCH = "-2Hz"

SHOTS_DATA = [
    {
        "id": "shot_01",
        "act": "00-09s 黄金开局 · 猩红六芒星",
        "tagline": "核心冲突 · 圣光大教堂崩塌",
        "text": "第七任教皇欺瞒世人三百年！十二根圣殿石柱在紫黑风暴中化为粉末，王都苍穹升起猩红六芒星法阵！",
        "mode": "cathedral",
        "accent": [192, 132, 252],
        "secondary": [244, 63, 94],
    },
    {
        "id": "shot_02",
        "act": "09-22s 圣光背叛 · 熔岩圣杯",
        "tagline": "秩序崩解 · 十万冤魂觉醒",
        "text": "所谓圣光之下，囚禁着十万名被献祭者的冤魂！骑士团铠甲在暗黑咒印下化为白灰，主教圣杯中流淌出滚烫熔岩！",
        "mode": "chalice",
        "accent": [251, 146, 60],
        "secondary": [168, 85, 247],
    },
    {
        "id": "shot_03",
        "act": "22-35s 情绪爆点 · 深渊真神",
        "tagline": "面具脱落 · 暗夜双翼展开",
        "text": "教皇面具轰然碎裂，暗夜恶魔的巨翼从圣母雕像后展开！既然你敢直视深渊，整座王都就一起陪葬吧！",
        "mode": "wings",
        "accent": [244, 63, 94],
        "secondary": [250, 204, 21],
    },
    {
        "id": "shot_04",
        "act": "35-48s 终极悬念 · 禁忌法典",
        "tagline": "终页开启 · 蓝果短剧出品",
        "text": "首席禁咒法师翻开禁忌法典最终页，全城魔力倒灌深渊！关注蓝果短剧主站，见证魔幻史诗第二集！",
        "mode": "codex",
        "accent": [167, 139, 250],
        "secondary": [52, 211, 153],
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

    with open(PROJECT_DIR / "mofa_shots.json", "w", encoding="utf-8") as f:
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
