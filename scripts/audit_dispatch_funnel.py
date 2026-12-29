#!/usr/bin/env python3
"""Audit BlueFruit 5-genre manifests, Business/Tech Matrix isolation, and Episode 6 funnel."""

from __future__ import annotations

import json
import sys
from pathlib import Path

MANIFEST_PATHS = [
    "output/bf_ep01_dispatch.json",
    "output/bf_ep02_dispatch.json",
    "output/bf_ep03_dispatch.json",
    "output/bf_ep04_dispatch.json",
    "output/bf_ep05_dispatch.json",
    "projects/deep_space_wall/scifi_ep01_matrix.json",
    "projects/scifi_dyson_drama/scifi_ep01_matrix_manifest.json",
    "projects/mofa_forbidden_codex/mofa_ep01_matrix_manifest.json",
    "projects/qihuan_clockwork_dragon/qihuan_ep01_matrix_manifest.json",
    "projects/mitochondria_drama/kepu_ep01_matrix_manifest.json",
]

REQUIRED_GENRES = ("玄幻", "科幻", "魔幻", "奇幻", "科普")
FORBIDDEN_BABY_MARKERS = ("戈苏御", "chatgwb", "gesuyu8", "ego lite", "ego_lite", "ucbcc1zehv_fgqdty7cbsj4g")


def audit_manifest_data(data: dict, rel_path: str, check_video: bool = True) -> list[str]:
    """Validate one dispatch manifest for matrix isolation, video presence, and attribution."""
    errors: list[str] = []
    if data.get("matrix_isolation") != "BUSINESS_TECH_ONLY":
        errors.append(f"{rel_path}: matrix_isolation must be BUSINESS_TECH_ONLY")
    if data.get("forbidden_matrix") != "BABY_SON_MATRIX":
        errors.append(f"{rel_path}: forbidden_matrix must be BABY_SON_MATRIX")
    if data.get("chrome_port") != 9223:
        errors.append(f"{rel_path}: chrome_port must be 9223")

    blob = json.dumps(data, ensure_ascii=False).lower()
    for marker in FORBIDDEN_BABY_MARKERS:
        if marker in blob:
            errors.append(f"{rel_path}: forbidden baby matrix marker detected: {marker}")

    desc = data.get("descText", "")
    pinned = data.get("pinnedComment", "")
    for field_name, text in (("descText", desc), ("pinnedComment", pinned)):
        if "psyverse.fun/payment?src=bluefruit" not in text:
            errors.append(f"{rel_path}: {field_name} missing attributed payment URL")
        if "psyverse.fun/pay?src=bluefruit&sku=bluefruit#arsenal" not in text:
            errors.append(f"{rel_path}: {field_name} missing attributed vending URL")

    links = data.get("conversion_links", {})
    if "pay=qr" not in links.get("pay_qr", "") or "sku=bluefruit" not in links.get("pay_qr", ""):
        errors.append(f"{rel_path}: conversion_links.pay_qr missing pay=qr or sku=bluefruit")
    if "pay=usdc" not in links.get("pay_usdc", "") or "sku=bluefruit" not in links.get("pay_usdc", ""):
        errors.append(f"{rel_path}: conversion_links.pay_usdc missing pay=usdc or sku=bluefruit")

    if check_video:
        vpath = Path(data.get("videoPath", ""))
        if not vpath.is_file() or vpath.stat().st_size <= 0:
            errors.append(f"{rel_path}: missing or empty videoPath ({vpath})")

    return errors


def audit_public_funnel(root: Path) -> list[str]:
    """Validate built public Episode 6 and home pages carry Episode 6 QR/USDC conversion links."""
    errors: list[str] = []
    ep6_targets = [
        root / "public/episodes/6.html",
        root / "public/en/episodes/6.html",
    ]
    for path in ep6_targets:
        if not path.is_file():
            errors.append(f"missing built page: {path}")
            continue
        html = path.read_text(encoding="utf-8")
        for token in (
            "episode-unlock-panel",
            "src=bluefruit&amp;sku=bluefruit&amp;pay=qr#arsenal",
            "src=bluefruit&amp;sku=bluefruit&amp;pay=usdc#arsenal",
            "https://psyverse.fun/payment?src=bluefruit",
        ):
            if token not in html:
                errors.append(f"{path}: missing {token}")
    return errors


def run_audit(root: Path) -> dict:
    """Run full audit across all 10 manifests, 5 genres, and built Episode 6 funnel."""
    errors: list[str] = []
    genres_seen: set[str] = set()
    for rel in MANIFEST_PATHS:
        path = root / rel
        if not path.is_file():
            errors.append(f"missing manifest: {rel}")
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        genre = data.get("genre", "")
        for g in REQUIRED_GENRES:
            if g in genre:
                genres_seen.add(g)
        errors.extend(audit_manifest_data(data, rel, check_video=True))

    missing_genres = [g for g in REQUIRED_GENRES if g not in genres_seen]
    if missing_genres:
        errors.append(f"missing genres in manifests: {missing_genres}")

    errors.extend(audit_public_funnel(root))
    return {
        "manifests_checked": len(MANIFEST_PATHS),
        "genres_covered": sorted(genres_seen),
        "error_count": len(errors),
        "errors": errors,
        "passed": len(errors) == 0,
    }


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    report = run_audit(root)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
