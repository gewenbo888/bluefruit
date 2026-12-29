#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ffmpeg_pipeline_builder as fpb  # noqa: E402


class TestFfmpegPipelineBuilder(unittest.TestCase):
    def test_split_pk_with_hud_and_bgm(self):
        res = fpb.build_split_pk_cmd(
            left_video="pk_blue_01.mp4",
            right_video="pk_pink_01.mp4",
            bgm_audio="bgm_128bpm.mp3",
            output_video="pk_final_1080x1920.mp4",
            hud_overlay_png="pk_hud_overlay.png",
        )
        self.assertEqual(res["pipeline"], "split-pk")
        self.assertTrue(res["has_hud_overlay"])
        fc = res["argv"][res["argv"].index("-filter_complex") + 1]
        self.assertIn("scale=540:1260", fc)
        self.assertIn("hstack=inputs=2", fc)
        self.assertIn("[stage][2:v]overlay=0:0[vout]", fc)
        self.assertIn("3:a", res["argv"])

    def test_narrated_cut_avoids_zoompan_and_ducks_bgm(self):
        res = fpb.build_narrated_cut_cmd(
            video_input="scene_01.mp4",
            voice_audio="voice.wav",
            bgm_audio="guqin.mp3",
            ambient_audio="birds.wav",
            output_video="final_1080p.mp4",
        )
        self.assertFalse(res["uses_zoompan"])
        self.assertTrue(res["uses_sidechain_ducking"])
        fc = res["argv"][res["argv"].index("-filter_complex") + 1]
        self.assertIn("flags=lanczos", fc)
        self.assertNotIn("zoompan", fc)
        self.assertIn("sidechaincompress=threshold=0.03:ratio=3.0:attack=80:release=500", fc)
        self.assertIn("alimiter=limit=0.95", fc)

    def test_rejects_non_ascii_or_whitespace_filenames(self):
        with self.assertRaises(ValueError):
            fpb.validate_media_path("女团首帧 01.png", "left_video")


if __name__ == "__main__":
    unittest.main()
