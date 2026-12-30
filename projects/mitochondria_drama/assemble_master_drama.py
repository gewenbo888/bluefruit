import os
import sys
import json
import subprocess
import textwrap
from pathlib import Path

PROJECT_DIR = Path("/Users/geir/Downloads/AI/bluefruit/projects/mitochondria_drama")
BUILD_DIR = PROJECT_DIR / "build"
AI_VIDEOS_DIR = BUILD_DIR / "ai_videos"
CONFORMED_DIR = BUILD_DIR / "conformed_shots"
CONFORMED_DIR.mkdir(parents=True, exist_ok=True)

ASSETS_DIR = PROJECT_DIR / "assets"
BGM_FILE = ASSETS_DIR / "cinematic_epic_bgm.mp3"
FINAL_MASTER = Path("/Users/geir/Downloads/AI/bluefruit/output/BF_KEPU_EP01_MITOCHONDRIA.mp4")
FINAL_MASTER.parent.mkdir(parents=True, exist_ok=True)

FONT_PATH = "/System/Library/Fonts/Hiragino Sans GB.ttc"
if not os.path.exists(FONT_PATH):
    FONT_PATH = "/System/Library/Fonts/STHeiti Light.ttc"

with open(PROJECT_DIR / "mitochondria_shots.json", "r", encoding="utf-8") as f:
    SHOTS = json.load(f)

def conform_shot(shot, idx, total):
    shot_id = shot["id"]
    duration = shot["duration"]
    raw_video = AI_VIDEOS_DIR / f"{shot_id}_raw.mp4"
    voice_wav = Path(shot["voice_wav"])
    output_shot = CONFORMED_DIR / f"{shot_id}_final.mp4"

    print(f"🎬 正在渲染分镜 {idx+1}/{total}: {shot_id} (时长: {duration:.2f}s)...")
    
    act_title = shot["act"].replace(":", "\\:").replace("'", "\\'")
    tagline = shot["tagline"].replace(":", "\\:").replace("'", "\\'")
    
    # Wrap subtitles cleanly without truncating long narration lines
    lines = textwrap.wrap(shot["text"], width=20)[:6]

    # Top brand bar (ASCII/CJK-safe, no missing emoji boxes)
    top_brand = "蓝果短剧 · BLUEFRUIT"
    top_sub = "12-Node GPU Distributed Pipeline · 远古入侵与能量停战"

    # Crop bottom 108px of raw 1792x1024 AI clips to eliminate corner watermark cleanly
    vf_filters = [
        "[0:v]fps=25,crop=iw:ih-108:0:0,split=2[raw_bg][raw_main]",
        "[raw_bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[bg]",
        "[raw_main]scale=1080:-2,pad=1080:1200:0:(1200-ih)/2:color=black@0.6[main]",
        "[bg][main]overlay=0:360[comp]",
        "[comp]drawbox=x=0:y=0:w=1080:h=320:color=black@0.75:t=fill[top_box]",
        f"[top_box]drawtext=fontfile='{FONT_PATH}':text='{top_brand}':fontsize=46:fontcolor=white:x=80:y=90:shadowcolor=black:shadowx=2:shadowy=2[t1]",
        f"[t1]drawtext=fontfile='{FONT_PATH}':text='{top_sub}':fontsize=26:fontcolor=0xA0A0B4:x=80:y=155[t2]",
        "[t2]drawbox=x=760:y=85:w=240:h=60:color=0x10B981@0.2:t=fill,drawbox=x=760:y=85:w=240:h=60:color=0x10B981:t=2[t3]",
        f"[t3]drawtext=fontfile='{FONT_PATH}':text='第 01 集 · 科普':fontsize=26:fontcolor=0x10B981:x=790:y=102[t4]",
        "[t4]drawbox=x=60:y=230:w=960:h=70:color=black@0.6:t=fill,drawbox=x=60:y=230:w=960:h=70:color=0xFFD54F:t=2[act_box]",
        f"[act_box]drawtext=fontfile='{FONT_PATH}':text='{act_title}':fontsize=32:fontcolor=0xFFD54F:x=90:y=248[act_txt]",
        f"[act_txt]drawtext=fontfile='{FONT_PATH}':text='{tagline}':fontsize=30:fontcolor=white:x=520:y=250[act_full]",
        "[act_full]drawbox=x=0:y=1520:w=1080:h=400:color=black@0.86:t=fill[sub_bg]"
    ]

    prev_label = "sub_bg"
    base_y = 1548 if len(lines) >= 5 else 1575
    step_y = 48 if len(lines) >= 5 else 54
    font_sz = 36 if len(lines) >= 5 else 40
    for i, raw_line in enumerate(lines):
        safe_line = raw_line.replace(":", "\\:").replace("'", "\\'")
        next_label = f"s{i+1}"
        y_pos = base_y + i * step_y
        vf_filters.append(
            f"[{prev_label}]drawtext=fontfile='{FONT_PATH}':text='{safe_line}':fontsize={font_sz}:fontcolor=0xFFEE58:x=(w-text_w)/2:y={y_pos}:bordercolor=black:borderw=4[{next_label}]"
        )
        prev_label = next_label

    footer_text = "蓝果短剧 bluefruit.psyverse.fun · 赞赏 psyverse.fun/payment · 工程包 psyverse.fun/pay#arsenal"
    vf_filters.append(
        f"[{prev_label}]drawtext=fontfile='{FONT_PATH}':text='{footer_text}':fontsize=20:fontcolor=0x10B981:x=(w-text_w)/2:y=1858[vfinal]"
    )
    vf = ";".join(vf_filters)

    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1", "-i", str(raw_video),
        "-i", str(voice_wav),
        "-filter_complex", vf,
        "-map", "[vfinal]",
        "-map", "1:a",
        "-t", f"{duration:.3f}",
        "-r", "25",
        "-c:v", "libx264", "-preset", "medium", "-crf", "22",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-pix_fmt", "yuv420p",
        str(output_shot)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"  ✅ 分镜完成: {output_shot.name} ({os.path.getsize(output_shot)/1024/1024:.2f} MB)")
    return output_shot

def merge_and_mix():
    print("🎬 正在拼接全部 4 组分镜...")
    concat_list = BUILD_DIR / "shots_concat.txt"
    with open(concat_list, "w") as f:
        for shot in SHOTS:
            shot_file = CONFORMED_DIR / f"{shot['id']}_final.mp4"
            f.write(f"file '{shot_file}'\n")

    video_only = BUILD_DIR / "merged_video_temp.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_list),
        "-c", "copy",
        str(video_only)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("🎵 正在混音 Hans Zimmer 史诗级管弦配乐 (85% 动态闪避)...")
    # Probe duration
    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(video_only)
    ]).decode().strip())

    filter_complex = (
        "[0:a]volume=1.0[vocal];"
        "[1:a]volume=0.15[bgm];"
        "[vocal][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_only),
        "-stream_loop", "-1", "-i", str(BGM_FILE),
        "-filter_complex", filter_complex,
        "-map", "0:v",
        "-map", "[aout]",
        "-t", f"{dur:.3f}",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
        "-movflags", "+faststart",
        str(FINAL_MASTER)
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"🎉 蓝果短剧第一集母带渲染完成: {FINAL_MASTER}")
    print(f"   文件大小: {os.path.getsize(FINAL_MASTER)/1024/1024:.2f} MB | 时长: {dur:.2f}秒")

def main():
    conformed = []
    for idx, shot in enumerate(SHOTS):
        out = conform_shot(shot, idx, len(SHOTS))
        conformed.append(out)
    merge_and_mix()

if __name__ == "__main__":
    main()
