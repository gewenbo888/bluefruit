#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BlueFruit OneTake Preflight Gate & 4-File Episode Memory Compiler.
(X Monetization Radar 2027-01-02 Graft:
 - @cashinmyhouse 2138581789413441596 Cash-OneTake / HyperFrames / Blender / ReelCue
 - @7998l201 2138856067421384788 4-File Bounded Episode Memory Architecture)

Zero-dependency deterministic checks before spending GPU or render minutes:
1. HyperFrames HTML/CSS export gate:
   - Every <video> tag has a unique non-empty id (prevents frame-1 offline export freeze).
   - Zero CSS keyframes/animations mutating `left` or `top` (reflow failure -> use `transform`).
   - Blur/gradient stack layers stay < 40 (prevents black-screen threshold).
   - Pixel-distortion / svg-filter containers specify fixed numeric `px` width & height.
2. Blender headless script gate:
   - Enforces explicit GPU compute lock (`OPTIX` or `CUDA`) so `blender -b` never falls back to CPU.
3. ReelCue audio mix QC gate:
   - Target loudness [-16.0, -13.0] LUFS (ideal -14.6), vocal clarity >= +6.0 dB above BGM, peak <= -1.0 dBTP.
4. 4-File Episode Memory Compiler:
   - Compiles bounded per-episode context (`character_state`, `beat_outline`, `rolling_summary`, `last_tail`)
     from `catalog.json` so multi-episode scripts never drift or forget props/injuries.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

VIDEO_TAG_RE = re.compile(r"<video\b([^>]*)>", re.IGNORECASE | re.DOTALL)
ID_ATTR_RE = re.compile(r"""\bid\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
CSS_REFLOW_ANIM_RE = re.compile(
    r"(?:@keyframes[^{]*\{[^}]*|\banimation\b[^;]*|\banimate\s*\([^)]*)\b(left|top)\s*:",
    re.IGNORECASE | re.DOTALL,
)
BLUR_GRADIENT_RE = re.compile(r"(backdrop-filter\s*:\s*blur|filter\s*:\s*blur|radial-gradient|linear-gradient)", re.I)
DISTORT_CLASS_RE = re.compile(
    r"""<div\b[^>]*class\s*=\s*["'][^"']*(?:distort|displacement|turbulence|pixel-warp)[^"']*["'][^>]*>""",
    re.IGNORECASE,
)
FIXED_PX_SIZE_RE = re.compile(r"width\s*:\s*\d+px\b.*height\s*:\s*\d+px\b|height\s*:\s*\d+px\b.*width\s*:\s*\d+px\b", re.I | re.S)
BLENDER_GPU_RE = re.compile(r"compute_device_type\s*=\s*['\"](?:OPTIX|CUDA)['\"]", re.I)
BLENDER_DEVICE_GPU_RE = re.compile(r"cycles\.device\s*=\s*['\"]GPU['\"]", re.I)


def audit_hyperframes_html(html: str, *, max_blur_layers: int = 39) -> dict[str, Any]:
    """Audit HyperFrames HTML composition against offline export & reflow pitfalls."""
    blockers: list[str] = []
    warnings: list[str] = []

    video_tags = VIDEO_TAG_RE.findall(html or "")
    seen_ids: set[str] = set()
    missing_id_count = 0
    duplicate_ids: list[str] = []
    for attrs in video_tags:
        m = ID_ATTR_RE.search(attrs)
        if not m or not m.group(1).strip():
            missing_id_count += 1
            continue
        vid_id = m.group(1).strip()
        if vid_id in seen_ids:
            duplicate_ids.append(vid_id)
        seen_ids.add(vid_id)

    if missing_id_count:
        blockers.append(
            f"{missing_id_count} <video> tag(s) missing unique id: offline export freezes at frame 1 (@cashinmyhouse)."
        )
    if duplicate_ids:
        blockers.append(f"Duplicate <video> id(s) {duplicate_ids}: each clip/PIP needs a unique id.")

    reflow_hits = CSS_REFLOW_ANIM_RE.findall(html or "")
    if reflow_hits:
        blockers.append(
            f"CSS animation mutates {sorted(set(reflow_hits))}: triggers reflow error; animate with transform/translate instead."
        )

    blur_count = len(BLUR_GRADIENT_RE.findall(html or ""))
    if blur_count > max_blur_layers:
        blockers.append(
            f"Detected {blur_count} blur/gradient layers (>{max_blur_layers}): pre-bake static glow layers into 1 PNG to prevent black-screen export."
        )

    for tag in DISTORT_CLASS_RE.findall(html or ""):
        if not FIXED_PX_SIZE_RE.search(tag):
            blockers.append(
                "Pixel-distortion container missing explicit fixed px width & height (responsive sizing silently collapses to blank)."
            )
            break

    if "1080" not in (html or "") and "1920" not in (html or ""):
        warnings.append("Canvas dimensions 1080x1920 (9:16) or 1920x1080 (16:9) not explicitly found.")

    score = max(0, 100 - len(blockers) * 30 - len(warnings) * 10)
    return {
        "gate": "hyperframes",
        "passed": len(blockers) == 0,
        "score": score,
        "video_count": len(video_tags),
        "blur_gradient_count": blur_count,
        "blockers": blockers,
        "warnings": warnings,
    }


def audit_blender_script(py_src: str) -> dict[str, Any]:
    """Ensure headless Blender scripts force OPTIX/CUDA GPU rendering instead of silent CPU fallback."""
    text = py_src or ""
    blockers: list[str] = []
    warnings: list[str] = []

    has_gpu_backend = bool(BLENDER_GPU_RE.search(text))
    has_gpu_device = bool(BLENDER_DEVICE_GPU_RE.search(text))
    if not has_gpu_backend or not has_gpu_device:
        blockers.append(
            "Headless Blender script must force cycles.device = 'GPU' and compute_device_type = 'OPTIX'|'CUDA' "
            "to prevent silent 10x CPU fallback."
        )
    if "version" not in text.lower():
        warnings.append("Add bpy.app.version check for Blender 5.x compositor/animation API compatibility.")

    score = max(0, 100 - len(blockers) * 40 - len(warnings) * 10)
    return {
        "gate": "blender",
        "passed": len(blockers) == 0,
        "score": score,
        "blockers": blockers,
        "warnings": warnings,
    }


def audit_audio_mix(lufs: float, voice_bgm_delta_db: float, true_peak_db: float = -1.2) -> dict[str, Any]:
    """Verify ReelCue-grade audio mix (-14.6 LUFS target, >= +6 dB vocal separation, <= -1.0 dBTP)."""
    blockers: list[str] = []
    if not (-16.0 <= lufs <= -13.0):
        blockers.append(f"Integrated loudness {lufs:.1f} LUFS outside [-16.0, -13.0] target (-14.6 LUFS ideal).")
    if voice_bgm_delta_db < 6.0:
        blockers.append(
            f"Vocal-to-BGM separation {voice_bgm_delta_db:.1f} dB < +6.0 dB minimum in sensitive vocal band."
        )
    if true_peak_db > -1.0:
        blockers.append(f"True peak {true_peak_db:.1f} dBTP > -1.0 dBTP clipping ceiling.")

    score = max(0, 100 - len(blockers) * 35)
    return {
        "gate": "audio",
        "passed": len(blockers) == 0,
        "score": score,
        "lufs": lufs,
        "voice_bgm_delta_db": voice_bgm_delta_db,
        "true_peak_db": true_peak_db,
        "blockers": blockers,
    }


def build_batch_rows(
    hooks: list[dict[str, str]],
    *,
    aspect: str = "9:16",
) -> dict[str, Any]:
    """Build HyperFrames `rows.json` payload for A/B hook & CTA batch rendering."""
    width, height = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    rows = []
    for idx, item in enumerate(hooks, start=1):
        rows.append({
            "variant_id": f"v{idx:02d}",
            "width": width,
            "height": height,
            "title": str(item.get("title") or "").strip(),
            "badge": str(item.get("badge") or "").strip(),
            "cta": str(item.get("cta") or "").strip(),
        })
    return {"aspect": aspect, "width": width, "height": height, "rows": rows}


def compile_episode_memory(
    stories: list[dict[str, Any]],
    *,
    max_summary_chars: int = 500,
) -> dict[str, Any]:
    """Compile BlueFruit stories/episodes into bounded 4-file memory state (@7998l201)."""
    character_cards: list[dict[str, Any]] = []
    beat_outlines: list[dict[str, Any]] = []
    foreshadow_ledger: list[dict[str, str]] = []
    rolling_chunks: list[str] = []

    for idx, story in enumerate(stories, start=1):
        sid = str(story.get("id") or f"story-{idx}")
        title = str(story.get("t") or story.get("title") or sid)
        hook = str(story.get("h") or story.get("hook") or "")
        syn = str(story.get("syn") or story.get("synopsis") or "")
        shots = story.get("shots") or []
        beats = [
            {
                "beat": b_idx,
                "title": str(s.get("title") or f"Beat {b_idx}"),
                "action": str(s.get("description") or ""),
                "narration": str(s.get("narration") or ""),
            }
            for b_idx, s in enumerate(shots, start=1)
        ]
        character_cards.append({
            "id": sid,
            "title": title,
            "genre": story.get("g") or "xh",
            "active_status": story.get("stage") or "概念开发",
            "hook_anchor": hook,
        })
        beat_outlines.append({"id": sid, "title": title, "beat_count": len(beats), "beats": beats})
        if hook:
            foreshadow_ledger.append({"id": sid, "title": title, "open_loop": hook})
        if syn:
            rolling_chunks.append(f"[{title}] {syn}")

    joined = " ".join(rolling_chunks)
    if len(joined) > max_summary_chars:
        joined = joined[: max_summary_chars - 3].rstrip() + "..."

    return {
        "files": {
            "01_character_state": character_cards,
            "02_beat_outlines": beat_outlines,
            "03_rolling_summary": {
                "summary": joined,
                "char_count": len(joined),
                "open_loops": foreshadow_ledger,
            },
            "04_context_budget": {
                "story_count": len(stories),
                "bounded_max_summary_chars": max_summary_chars,
            },
        }
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="BlueFruit OneTake Preflight Gate & 4-File Memory Compiler")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_hf = sub.add_parser("hyperframes", help="Audit HyperFrames HTML composition file")
    p_hf.add_argument("--file", type=Path, required=True)

    p_bl = sub.add_parser("blender", help="Audit Blender headless Python render script")
    p_bl.add_argument("--file", type=Path, required=True)

    p_au = sub.add_parser("audio", help="Audit audio mix LUFS / voice separation")
    p_au.add_argument("--lufs", type=float, required=True)
    p_au.add_argument("--delta-db", type=float, required=True)
    p_au.add_argument("--peak-db", type=float, default=-1.2)

    p_mem = sub.add_parser("memory", help="Compile catalog.json into bounded 4-file episode memory")
    p_mem.add_argument("--catalog", type=Path, required=True)
    p_mem.add_argument("--out", type=Path, default=None)

    args = parser.parse_args()
    if args.cmd == "hyperframes":
        res = audit_hyperframes_html(args.file.read_text(encoding="utf-8"))
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["passed"] else 1
    if args.cmd == "blender":
        res = audit_blender_script(args.file.read_text(encoding="utf-8"))
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["passed"] else 1
    if args.cmd == "audio":
        res = audit_audio_mix(args.lufs, args.delta_db, args.peak_db)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["passed"] else 1
    if args.cmd == "memory":
        raw = json.loads(args.catalog.read_text(encoding="utf-8"))
        stories = raw.get("stories") or []
        res = compile_episode_memory(stories)
        if args.out:
            args.out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(res["files"]["04_context_budget"], ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
