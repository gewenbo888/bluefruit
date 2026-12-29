#!/usr/bin/env python3
"""Video Forensics & Safe-Window Trimmer for BlueFruit (TVC / Short Drama).

Combines two validated workflows from X Monetization Radar (2026-12-09):
1. @LiEvancool: ffprobe specs, ASCII-safe first frame, 10% coordinate grid overlay,
   and 16k mono WAV extraction for BPM/beat inspection.
2. @369Serena: 12-frame evenly-spaced defect-check contact sheet + safe-window
   clipper to rescue the cleanest 2-second window without re-spending video credits.
"""

import argparse
import json
import subprocess
from pathlib import Path


def run(cmd: list[str]) -> str:
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return res.stdout


def probe_video(src: Path) -> dict:
    raw = run([
        "ffprobe", "-v", "error",
        "-show_entries", "stream=codec_type,width,height,r_frame_rate,avg_frame_rate",
        "-show_entries", "format=duration,size,bit_rate",
        "-of", "json", str(src),
    ])
    data = json.loads(raw)
    vstream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    has_audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    duration = float(data.get("format", {}).get("duration", 0.0))
    return {
        "file": str(src),
        "width": vstream.get("width"),
        "height": vstream.get("height"),
        "r_frame_rate": vstream.get("r_frame_rate"),
        "duration_sec": round(duration, 3),
        "has_audio": has_audio,
    }


def extract_forensics(src: Path, out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    info = probe_video(src)
    (out_dir / "probe.json").write_text(json.dumps(info, indent=2), encoding="utf-8")

    # 1. Pure ASCII first frame (avoids upstream HTTP 400 on non-ASCII filenames)
    first_frame = out_dir / "first_frame_clean.png"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "0.0", "-i", str(src), "-frames:v", "1", str(first_frame)])

    # 2. 10% coordinate grid overlay on first frame (for framing/subject-height lock)
    w = int(info.get("width") or 1080)
    h = int(info.get("height") or 1920)
    step_x = max(1, w // 10)
    step_y = max(1, h // 10)
    grid_frame = out_dir / "grid_10pct.png"
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(first_frame),
        "-vf", f"drawgrid=width={step_x}:height={step_y}:thickness=2:color=cyan@0.55",
        str(grid_frame),
    ])

    # 3. 12-frame evenly-spaced defect check sheet (4x3)
    dur = max(0.5, float(info["duration_sec"]))
    fps_sample = round(12.0 / dur, 4)
    sheet_12 = out_dir / "contact_sheet_12.jpg"
    run([
        "ffmpeg", "-y", "-v", "error", "-i", str(src),
        "-vf", f"fps={fps_sample},scale=360:-1,tile=4x3",
        "-frames:v", "1", str(sheet_12),
    ])

    outputs = {
        "probe": str(out_dir / "probe.json"),
        "first_frame": str(first_frame),
        "grid_10pct": str(grid_frame),
        "contact_sheet_12": str(sheet_12),
    }

    # 4. 16k mono WAV audio extraction (if audio stream exists)
    if info["has_audio"]:
        wav_path = out_dir / "audio_16k.wav"
        run([
            "ffmpeg", "-y", "-v", "error", "-i", str(src),
            "-vn", "-ac", "1", "-ar", "16000", str(wav_path),
        ])
        outputs["audio_16k"] = str(wav_path)

    return {"info": info, "outputs": outputs}


def trim_safe_window(src: Path, start: float, end: float, dest: Path) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    duration = max(0.1, end - start)
    run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{start:.3f}", "-i", str(src),
        "-t", f"{duration:.3f}",
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", str(dest),
    ])
    return str(dest)


def main() -> int:
    parser = argparse.ArgumentParser(description="BlueFruit Video Forensics & Safe-Window Trimmer")
    parser.add_argument("input", type=Path, help="Input .mp4 video path")
    parser.add_argument("--out-dir", type=Path, default=Path("forensics_out"), help="Output directory")
    parser.add_argument("--trim-start", type=float, default=None, help="Optional safe window start (sec)")
    parser.add_argument("--trim-end", type=float, default=None, help="Optional safe window end (sec)")
    args = parser.parse_args()

    result = extract_forensics(args.input, args.out_dir)
    if args.trim_start is not None and args.trim_end is not None:
        trimmed = trim_safe_window(
            args.input, args.trim_start, args.trim_end, args.out_dir / "safe_window.mp4"
        )
        result["outputs"]["safe_window"] = trimmed

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
