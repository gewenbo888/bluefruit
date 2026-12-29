#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camera_prompt_gate as cpg  # noqa: E402


class TestCameraPromptGate(unittest.TestCase):
    def test_video_mixed_moves_and_360_blocked(self):
        prompt = "镜头先推近特写，再急速拉远并360度环绕人物，extreme tension."
        res = cpg.lint_prompt(prompt, mode="video")
        self.assertFalse(res["passed"])
        self.assertGreaterEqual(len(res["blockers"]), 2)
        self.assertGreaterEqual(len(res["warnings"]), 1)

    def test_video_clean_single_move_passes(self):
        prompt = "镜头贴着青石地面缓慢前推，少年手指停在剑柄上微微发抖，火把火星飞溅。"
        res = cpg.lint_prompt(prompt, mode="video")
        self.assertTrue(res["passed"])
        self.assertEqual(res["score"], 100)

    def test_nb3_transparent_blocks_checkerboard(self):
        bad = cpg.lint_prompt("cute cat icon on checkerboard white background", mode="nb3-transparent")
        self.assertFalse(bad["passed"])
        good = cpg.lint_prompt(
            "cute cat badge, isolated on a transparent background. No cast shadow.",
            mode="nb3-transparent",
        )
        self.assertTrue(good["passed"])
        self.assertEqual(good["score"], 100)

    def test_nb3_upscale_rejects_text_prompt(self):
        bad = cpg.lint_prompt("upscale to 8k crisp detail", mode="nb3-upscale")
        self.assertFalse(bad["passed"])
        good = cpg.lint_prompt("", mode="nb3-upscale")
        self.assertTrue(good["passed"])

    def test_muse_blocks_handheld_props_asymmetric_motion_and_overclaim(self):
        bad = cpg.lint_prompt(
            "15秒 4K 画面，C位手持麦克风唱跳，右侧粉队原地观战，右下角显示直播间弹幕。",
            mode="muse",
            ref_file="女团 首帧.png",
        )
        self.assertFalse(bad["passed"])
        self.assertGreaterEqual(len(bad["blockers"]), 4)
        self.assertGreaterEqual(len(bad["warnings"]), 1)

        clean = cpg.lint_prompt(
            "10秒竖屏，固定机位拍摄空手舞者，NO handheld microphones, ZERO text.",
            mode="muse",
            ref_file="pk_blue_01.png",
        )
        self.assertTrue(clean["passed"])
        self.assertEqual(clean["score"], 100)

    def test_flow_warns_on_dual_start_end_frame(self):
        res = cpg.lint_prompt(
            "Rain stops on a bamboo branch as dew falls onto moss.",
            mode="flow",
            has_end_frame=True,
        )
        self.assertTrue(res["passed"])
        self.assertTrue(any("start+end frame" in w for w in res["warnings"]))

    def test_face_shot_blocks_360p_and_talking_photo_requires_closed_mouth_hands_down(self):
        bad_face = cpg.lint_prompt(
            "少女面孔特写缓慢前推，在海浪边微笑",
            mode="flow",
            resolution="360p",
        )
        self.assertFalse(bad_face["passed"])
        self.assertTrue(any("360p" in b for b in bad_face["blockers"]))

        bad_talk = cpg.lint_prompt(
            "主播开口说话，固定机位中景",
            mode="flow",
            resolution="720p",
            talking_photo=True,
        )
        self.assertFalse(bad_talk["passed"])
        self.assertTrue(any("closed mouth" in b for b in bad_talk["blockers"]))

        good_talk = cpg.lint_prompt(
            "固定机位肖像，人物闭着嘴、手放下自然站立，720p",
            mode="flow",
            resolution="720p",
            talking_photo=True,
        )
        self.assertTrue(good_talk["passed"], good_talk)
        self.assertEqual(good_talk["score"], 100)


if __name__ == "__main__":
    unittest.main()
