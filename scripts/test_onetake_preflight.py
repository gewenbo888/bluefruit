#!/usr/bin/env python3
"""Unit tests for onetake_preflight.py (HyperFrames / Blender / ReelCue / 4-File Memory)."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import onetake_preflight as op  # noqa: E402


class TestOneTakePreflight(unittest.TestCase):
    def test_hyperframes_passes_valid_3layer_scene(self):
        html = """
        <div style="width:1080px;height:1920px">
          <video id="bg-plate" src="plate.mp4"></video>
          <div style="transform: translateX(120px);">Title</div>
          <video id="fg-avatar" src="avatar.webm"></video>
          <div class="distort-box" style="width: 420px; height: 240px;"></div>
        </div>
        """
        res = op.audit_hyperframes_html(html)
        self.assertTrue(res["passed"], res)
        self.assertEqual(res["score"], 100)
        self.assertEqual(res["video_count"], 2)

    def test_hyperframes_blocks_missing_id_reflow_and_layer_overflow(self):
        blurs = "\n".join(f".b{i} {{ backdrop-filter: blur(8px); }}" for i in range(42))
        html = f"""
        <style>@keyframes slide {{ from {{ left: 0px; }} to {{ left: 100px; }} }} {blurs}</style>
        <video src="pip.mp4"></video>
        <div class="pixel-warp" style="width: 100%;"></div>
        """
        res = op.audit_hyperframes_html(html)
        self.assertFalse(res["passed"])
        self.assertGreaterEqual(len(res["blockers"]), 4)

    def test_blender_gate_requires_optix_or_cuda(self):
        bad_py = "import bpy\nbpy.ops.render.render(animation=True)"
        self.assertFalse(op.audit_blender_script(bad_py)["passed"])

        good_py = (
            "import bpy\n# bpy.app.version check\n"
            "bpy.context.scene.cycles.device = 'GPU'\n"
            "bpy.context.preferences.addons['cycles'].preferences.compute_device_type = 'OPTIX'\n"
        )
        res = op.audit_blender_script(good_py)
        self.assertTrue(res["passed"], res)
        self.assertEqual(res["score"], 100)

    def test_audio_qc_gate_enforces_lufs_and_vocal_delta(self):
        self.assertTrue(op.audit_audio_mix(-14.6, 6.5, -1.2)["passed"])
        self.assertFalse(op.audit_audio_mix(-9.0, 3.0, -0.2)["passed"])

    def test_compile_episode_memory_from_real_catalog(self):
        catalog_path = Path(__file__).resolve().parents[1] / "catalog.json"
        stories = json.loads(catalog_path.read_text(encoding="utf-8")).get("stories") or []
        compiled = op.compile_episode_memory(stories, max_summary_chars=500)
        files = compiled["files"]
        self.assertEqual(files["04_context_budget"]["story_count"], len(stories))
        self.assertLessEqual(files["03_rolling_summary"]["char_count"], 500)
        self.assertGreater(len(files["01_character_state"]), 0)

    def test_build_batch_rows_defaults_to_vertical(self):
        batch = op.build_batch_rows([{"title": "Hook A", "badge": "实测", "cta": "免费测"}])
        self.assertEqual(batch["width"], 1080)
        self.assertEqual(batch["height"], 1920)
        self.assertEqual(batch["rows"][0]["variant_id"], "v01")


if __name__ == "__main__":
    unittest.main()
