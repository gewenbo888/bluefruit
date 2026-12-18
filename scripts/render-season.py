"""Render the public caption edition from the Chinese catalogue (macOS say + FFmpeg)."""
import json
import subprocess
import tempfile
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONT = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def run(*args):
    subprocess.run(args, check=True)


def ffmpeg(*args):
    run("ffmpeg", "-loglevel", "error", "-y", *args)


def label(text, y, size, color="white"):
    return (f"drawtext=fontfile='{FONT}':text='{text}':fontsize={size}:"
            f"fontcolor={color}:x=(w-text_w)/2:y={y}:line_spacing=32")


def render(ep, tmp):
    paragraphs = ep["transcript"].split("\n\n")
    lengths = []
    for i, paragraph in enumerate(paragraphs):
        voice = tmp / f"{i}.aiff"
        run("say", "-v", "Tingting", "-r", "190", "-o", voice, paragraph)
        lengths.append(float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "csv=p=0", voice])))
    # Match cuts to the voice, rounding at frame boundaries.
    frames = ep["duration"] * 25
    cuts = [round(frames * sum(lengths[:i]) / sum(lengths)) for i in range(len(lengths)+1)]
    clips = []
    for i, paragraph in enumerate(paragraphs):
        duration = (cuts[i+1]-cuts[i])/25
        title = ep["title"].split(" · ")[1].split(" (")[0]
        lines = textwrap.fill(paragraph, 17)
        filters = [
            "scale=-2:1920", f"crop=1080:1920:(iw-ow)*{[0.64,0.18,0.9,0.52][i]}:0",
            "drawbox=y=0:w=iw:h=ih:color=black@0.23:t=fill",
            "drawbox=y=930:w=iw:h=990:color=0x080e18@0.88:t=fill",
            label(f"万 劫 不 灭 道    /    第 {ep['n']:02} 集", 1030, 39, "0xffd396"),
            label(title, 1120, 70), label(lines, 1290, 51),
            label(f"0{i+1}    /    04", 1720, 32, "0xffd396"),
        ]
        frame = tmp / f"{i}.png"
        ffmpeg("-i", ROOT/"assets/story-xh.jpg", "-vf", ",".join(filters), "-frames:v", "1", frame)
        if i == 0:
            ffmpeg("-i", frame, "-vf", "scale=450:800", ROOT/f"assets/season-1-{ep['n']}.jpg")
        clip = tmp / f"{i}.mp4"
        ffmpeg("-loop", "1", "-i", frame,
               "-t", str(duration), "-pix_fmt", "yuv420p", "-c:v", "libx264",
               "-preset", "veryfast", "-tune", "stillimage", "-an", clip)
        clips.append(f"file '{clip}'\n")
        ffmpeg("-i", tmp/f"{i}.aiff", "-af", f"atempo={lengths[i]/(duration-0.45)},apad",
               "-t", str(duration), "-ar", "44100", tmp/f"{i}.wav")
    manifest = tmp/"clips.txt"
    manifest.write_text("".join(clips))
    inputs = [arg for i in range(len(lengths)) for arg in ("-i", tmp/f"{i}.wav")]
    ffmpeg("-f", "concat", "-safe", "0", "-i", manifest, *inputs,
           "-filter_complex", "[1:a][2:a][3:a][4:a]concat=n=4:v=0:a=1[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
           "-movflags", "+faststart", ROOT/ep["src"])
    print(ep["src"], flush=True)


if __name__ == "__main__":
    for episode in json.loads((ROOT/"catalog.json").read_text())["episodes"]:
        with tempfile.TemporaryDirectory() as directory:
            render(episode, Path(directory))
