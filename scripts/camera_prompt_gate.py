#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI Video Camera, Muse/Flow Continuity & Nano Banana 3 Prompt Quality Gate for BlueFruit.
(X Monetization Radar 2026-12-10 & 2026-12-13 Graft:
 @Lonely__MH + @GeekCatX/@VaneAILab + @LiEvancool + @Elleelledu)

Validates prompts & asset names before spending GPU/API credits:
1. Video / Muse / Flow modes (`--mode video|muse|flow`):
   - Single-camera-move-per-clip rule: flags mixing 2+ camera moves in one shot.
   - Anti-abstract-adjective rule: flags empty adjectives ('extreme tension', 'epic scale',
     '史诗级', '大片感') that cause unwanted slow-mo/halo artifacts.
   - Half-orbit safety: flags 360-degree character orbits (face-warp risk -> use <=180 deg).
   - Post-production text deferral: flags asking video models to render prices/logos/subtitles/danmaku.
   - Handheld small prop blocker: flags handheld mics/fans/bags that teleport/flicker across frames.
   - Asymmetric multi-person motion blocker: flags one-shot prompts asking one group to dance/act
     while another stands motionless (video models synchronize everyone in-frame).
   - Reference filename ASCII guard (`--ref-file`): blocks Chinese/whitespace filenames that HTTP 400.
   - Muse limits (`--mode muse`): flags >10s / 4K / 60fps hype claims and Mandarin speech bloat.
   - Flow limits (`--mode flow`, `--has-end-frame`): warns/blocks dual start+end frames unless locked push.
2. NB3 modes (`nb3-transparent`, `nb3-upscale`, `nb3-decompose`):
   - `nb3-transparent`: blocks 'checkerboard'/'white background'/'floor'/'pedestal' pitfalls.
   - `nb3-upscale`: blocks non-empty text prompt (NB3 upscale API returns HTTP 400 with text).
   - `nb3-decompose`: enforces 'Preserve positions' lock against 0.53-1.08 scale drift.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

CAMERA_MOVE_GROUPS: dict[str, re.Pattern[str]] = {
    "push_in": re.compile(r"(推近|前推|急推|镜头推进|dolly\s*in|push\s*in|zoom\s*in)", re.I),
    "pull_out": re.compile(r"(拉远|后拉|急拉|拉成全景|pull\s*back|pull\s*out|zoom\s*out)", re.I),
    "orbit": re.compile(r"(环绕|绕着|camera\s*orbit|orbiting|360\s*度)", re.I),
    "pan_tilt": re.compile(r"(摇镜|横摇|俯仰|pan\s*left|pan\s*right|tilt\s*up|tilt\s*down)", re.I),
    "track_follow": re.compile(r"(横移|跟拍|侧跟|tracking\s*shot|dolly\s*track|camera\s*shake)", re.I),
    "crane_dive": re.compile(r"(升降|俯冲|航拍落|crane\s*up|crane\s*down|aerial\s*dive)", re.I),
}

ABSTRACT_ADJECTIVES = re.compile(
    r"(史诗级|大片感|很紧张|极其震撼|绝美氛围|extreme\s+tension|epic\s+scale|breathtaking|cinematic(?:\s+tension|\s+depth)?|masterpiece)",
    re.I,
)

FULL_ORBIT_RE = re.compile(r"(360\s*[°度]?|整圈环绕|full\s*360|360-degree\s*orbit)", re.I)

IN_FRAME_TEXT_RE = re.compile(
    r"(渲染字幕|画面中显示价格|加\s*logo|带价格标签|直播间弹幕|PK\s*血条|render\s+(?:text|price|logo|subtitles?|danmaku|ui\s+overlays?))",
    re.I,
)

HANDHELD_PROP_RE = re.compile(
    r"(手持麦克风|拿着麦克风|手持话筒|手持扇子|小挎包|handheld\s+microphones?|holding\s+(?:a\s+)?(?:mic|microphone|fan|handbag|purse))",
    re.I,
)

ASYMMETRIC_TURN_RE = re.compile(
    r"(原地观战|静止观战|原地拍手观战|原地抱臂观战|watch(?:es|ing)?\s+motionless|stand(?:s|ing)?\s+still\s+while\s+[^.。\n]{0,40}(?:danc|perform))",
    re.I,
)

MUSE_OVERCLAIM_RE = re.compile(
    r"(15\s*[s秒]|20\s*[s秒]|30\s*[s秒]|45\s*[s秒]|4k\b|60\s*fps|普通话长句|喊麦)",
    re.I,
)
FACE_SUBJECT_RE = re.compile(
    r"(人物|人脸|特写|肖像|少女|少年|女孩|男孩|主播|模特|面孔|脸部|portrait|face|close[- ]?up|person|actor|talking)",
    re.I,
)
LOW_RES_360P_RE = re.compile(r"\b360p\b", re.I)
TALKING_PHOTO_RE = re.compile(r"(开口说话|对口型|说话照片|lip[- ]?sync|talking[- ]?photo|speak(?:ing)?\s+to\s+camera)", re.I)
CLOSED_MOUTH_RE = re.compile(r"(闭嘴|闭着嘴|双唇微闭|closed\s+mouth|mouth\s+closed)", re.I)
HANDS_DOWN_RE = re.compile(r"(手放下|双手自然垂下|hands?\s+down|arms?\s+at\s+sides)", re.I)
STATIC_SCENERY_RE = re.compile(r"(静态|海报|纯文字|PPT|幻灯片|静物|architecture\s+still|static\s+landscape)", re.I)

NEGATION_PREFIX_RE = re.compile(r"(?:no|zero|without|never|forbid|avoid|禁止|严禁|不要|不留|绝不|无)\s*[:：]?\s*$", re.I)
ASCII_REF_FILE_RE = re.compile(r"^[a-zA-Z0-9._/\-]+$")

NB3_TRANSPARENT_FORBIDDEN = re.compile(
    r"(checkerboard|棋盘格|white\s+background|solid\s+background|纯白底|白底|地板|台座|pedestal|tabletop\s+floor)",
    re.I,
)

NB3_TRANSPARENT_REQUIRED = re.compile(r"isolated\s+on\s+a\s+transparent\s+background", re.I)
NB3_DECOMPOSE_LOCK = re.compile(r"(preserve\s+positions|保持位置|原位对齐)", re.I)


def _positive_matches(pattern: re.Pattern[str], text: str) -> list[str]:
    """Return matches not immediately preceded by an explicit negation clause."""
    hits: list[str] = []
    for m in pattern.finditer(text):
        prefix = text[max(0, m.start() - 28):m.start()]
        if NEGATION_PREFIX_RE.search(prefix):
            continue
        hits.append(m.group(0))
    return hits


def check_ref_filename(ref_file: str) -> str | None:
    """Return error message if a reference filename has Chinese chars or whitespace (causes HTTP 400)."""
    clean = (ref_file or "").strip()
    if not clean:
        return None
    if not ASCII_REF_FILE_RE.match(clean):
        return (
            f"Reference filename {clean!r} contains non-ASCII or whitespace characters; "
            "rename to lowercase ASCII (e.g. pk_blue_01.png) to avoid upstream HTTP 400."
        )
    return None


def lint_prompt(
    prompt: str,
    mode: str = "video",
    ref_file: str = "",
    has_end_frame: bool = False,
    resolution: str = "",
    talking_photo: bool = False,
) -> dict[str, Any]:
    """Audit a single prompt string and return structured score, warnings, and blockers."""
    text = (prompt or "").strip()
    blockers: list[str] = []
    warnings: list[str] = []

    ref_err = check_ref_filename(ref_file)
    if ref_err:
        blockers.append(ref_err)

    if mode == "nb3-upscale":
        if text:
            blockers.append(
                "NB3 task='upscale' must pass pure image ONLY; non-empty prompt text triggers HTTP 400."
            )
        return {
            "mode": mode,
            "passed": len(blockers) == 0,
            "score": 100 if not blockers else 0,
            "blockers": blockers,
            "warnings": warnings,
        }

    if not text:
        return {
            "mode": mode,
            "passed": False,
            "score": 0,
            "blockers": ["Empty prompt text"],
            "warnings": [],
        }

    if mode in ("video", "muse", "flow"):
        matched_moves = [name for name, pat in CAMERA_MOVE_GROUPS.items() if pat.search(text)]
        if len(matched_moves) >= 2:
            blockers.append(
                f"Mixed {len(matched_moves)} camera moves in one clip ({', '.join(matched_moves)}): "
                "split into ~5s single-move segments to avoid spatial collapse (@Lonely__MH rule 4)."
            )

        if FULL_ORBIT_RE.search(text):
            blockers.append(
                "360-degree full orbit risks rear-face collapse: cap at <=180-degree half-orbit with 3-view refs."
            )

        prop_hits = _positive_matches(HANDHELD_PROP_RE, text)
        if prop_hits:
            blockers.append(
                f"Handheld prop(s) {prop_hits} flicker/teleport across AI video frames: keep hands empty or use head-worn gear (@LiEvancool)."
            )

        asym_hits = _positive_matches(ASYMMETRIC_TURN_RE, text)
        if asym_hits:
            blockers.append(
                f"Asymmetric in-frame instruction {asym_hits} fails: models sync all actors; split into separate clips + FFmpeg composite."
            )

        abstract_hits = ABSTRACT_ADJECTIVES.findall(text)
        if abstract_hits:
            warnings.append(
                f"Abstract adjective(s) {abstract_hits}: replace/pair with concrete camera-visible physical action "
                "(e.g. trembling fingers, lens skimming ground) to prevent generic slow-mo/halo."
            )

        text_hits = _positive_matches(IN_FRAME_TEXT_RE, text)
        if text_hits:
            warnings.append(
                f"Avoid asking video model to render {text_hits}; overlay crisp PNG/ASS text in FFmpeg/Remotion post."
            )

        if mode == "muse":
            muse_hits = _positive_matches(MUSE_OVERCLAIM_RE, text)
            if muse_hits:
                blockers.append(
                    f"Muse spec violation {muse_hits}: Muse is capped at 10s / 24fps / 720p and garbles Mandarin speech (@LiEvancool)."
                )

        if mode == "flow" and has_end_frame:
            warnings.append(
                "Google Flow Veo 3.1-Lite warps if start+end frame angles shift; prefer single start-frame unless locked tripod push (@Elleelledu)."
            )

        # @leaf_sanren 2026-12-28 Flow/Colab production rules (2137167342228693276)
        is_360p = resolution.strip().lower() == "360p" or bool(LOW_RES_360P_RE.search(text))
        if is_360p and FACE_SUBJECT_RE.search(text):
            blockers.append(
                "360p breaks human faces (<15px unrecoverable in upscale); start face shots at >=720p (@leaf_sanren)."
            )
        if talking_photo or TALKING_PHOTO_RE.search(text):
            if not CLOSED_MOUTH_RE.search(text) or not HANDS_DOWN_RE.search(text):
                blockers.append(
                    "Talking-photo/lip-sync ref portrait must enforce 'closed mouth' and 'hands down' (闭着嘴、手放下) to avoid frame-1 desync (@leaf_sanren)."
                )
        if mode == "flow" and STATIC_SCENERY_RE.search(text):
            warnings.append(
                "Static scenery/still shots waste 10 Flow video pts; generate 0-pt still image and animate zoom in Remotion/FFmpeg (@leaf_sanren)."
            )

        score = max(0, 100 - len(blockers) * 35 - len(warnings) * 10)
        return {
            "mode": mode,
            "passed": len(blockers) == 0,
            "score": score,
            "camera_moves": matched_moves,
            "abstract_hits": abstract_hits,
            "blockers": blockers,
            "warnings": warnings,
        }

    if mode == "nb3-transparent":
        forbidden = NB3_TRANSPARENT_FORBIDDEN.findall(text)
        if forbidden:
            blockers.append(
                f"Forbidden transparent-mode phrase(s) {forbidden}: triggers baked checkerboard/edge fringe."
            )
        if not NB3_TRANSPARENT_REQUIRED.search(text):
            warnings.append(
                "Missing explicit 'isolated on a transparent background. No cast shadow.' clause."
            )
        score = max(0, 100 - len(blockers) * 45 - len(warnings) * 15)
        return {
            "mode": mode,
            "passed": len(blockers) == 0,
            "score": score,
            "blockers": blockers,
            "warnings": warnings,
        }

    if mode == "nb3-decompose":
        if not NB3_DECOMPOSE_LOCK.search(text):
            warnings.append(
                "Add 'Preserve positions' + thinking_level='high' and run alignment script (parts drift 0.53-1.08x)."
            )
        score = max(0, 100 - len(warnings) * 20)
        return {
            "mode": mode,
            "passed": True,
            "score": score,
            "blockers": blockers,
            "warnings": warnings,
        }

    raise ValueError(f"Unsupported mode: {mode}")


def audit_prompts_json(json_path: Path) -> dict[str, Any]:
    """Audit all *Prompt fields inside a BlueFruit prompts.json catalog."""
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    results: list[dict[str, Any]] = []
    blocker_total = 0
    warning_total = 0

    for genre_key, entry in raw.items():
        if not isinstance(entry, dict):
            continue
        for field, val in entry.items():
            if field.endswith("Prompt") and field != "audioPrompt" and isinstance(val, str):
                res = lint_prompt(val, mode="video")
                blocker_total += len(res["blockers"])
                warning_total += len(res["warnings"])
                results.append({"id": f"{genre_key}.{field}", **res})

    return {
        "file": str(json_path),
        "total_prompts": len(results),
        "blocker_total": blocker_total,
        "warning_total": warning_total,
        "passed": blocker_total == 0,
        "items": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="BlueFruit AI Camera & NB3 Prompt Gate")
    parser.add_argument(
        "--mode",
        default="video",
        choices=["video", "muse", "flow", "nb3-transparent", "nb3-upscale", "nb3-decompose"],
    )
    parser.add_argument("--text", default="", help="Inline prompt text to audit")
    parser.add_argument("--ref-file", default="", help="Optional reference image filename to validate ASCII safety")
    parser.add_argument("--has-end-frame", action="store_true", help="Set if passing an end frame alongside start frame")
    parser.add_argument("--resolution", default="", help="Optional target generation resolution (e.g. 360p, 720p, 1080p)")
    parser.add_argument("--talking-photo", action="store_true", help="Validate talking-photo closed-mouth & hands-down requirements")
    parser.add_argument("--json-file", type=Path, default=None, help="BlueFruit prompts.json path to batch audit")
    args = parser.parse_args()

    if args.json_file:
        out = audit_prompts_json(args.json_file)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0 if out["passed"] else 1

    text = args.text if args.text or args.mode == "nb3-upscale" else sys.stdin.read()
    out = lint_prompt(
        text,
        mode=args.mode,
        ref_file=args.ref_file,
        has_end_frame=args.has_end_frame,
        resolution=args.resolution,
        talking_photo=args.talking_photo,
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
