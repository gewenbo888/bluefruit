import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_dispatch_funnel as audit


class TestAuditDispatchFunnel(unittest.TestCase):
    def _sample_manifest(self) -> dict:
        return {
            "matrix_isolation": "BUSINESS_TECH_ONLY",
            "forbidden_matrix": "BABY_SON_MATRIX",
            "chrome_port": 9223,
            "videoPath": "/tmp/sample.mp4",
            "genre": "玄幻 (Eastern Fantasy)",
            "descText": "https://psyverse.fun/payment?src=bluefruit https://psyverse.fun/pay?src=bluefruit&sku=bluefruit#arsenal",
            "pinnedComment": "https://psyverse.fun/payment?src=bluefruit https://psyverse.fun/pay?src=bluefruit&sku=bluefruit#arsenal",
            "conversion_links": {
                "pay_qr": "https://psyverse.fun/pay?src=bluefruit&sku=bluefruit&pay=qr#arsenal",
                "pay_usdc": "https://psyverse.fun/pay?src=bluefruit&sku=bluefruit&pay=usdc#arsenal",
            },
        }

    def test_valid_manifest_passes(self):
        errs = audit.audit_manifest_data(self._sample_manifest(), "sample.json", check_video=False)
        self.assertEqual(errs, [])

    def test_baby_matrix_leak_blocked(self):
        bad = self._sample_manifest()
        bad["descText"] += " @Gesuyu8"
        errs = audit.audit_manifest_data(bad, "bad.json", check_video=False)
        self.assertTrue(any("forbidden baby matrix marker" in e for e in errs))

    def test_unattributed_link_blocked(self):
        bad = self._sample_manifest()
        bad["pinnedComment"] = "https://psyverse.fun/pay#arsenal"
        errs = audit.audit_manifest_data(bad, "bad.json", check_video=False)
        self.assertGreaterEqual(len(errs), 2)

    def test_repo_audit_passes(self):
        root = Path(__file__).resolve().parents[1]
        report = audit.run_audit(root)
        self.assertTrue(report["passed"], report["errors"])
        self.assertEqual(report["manifests_checked"], 10)
        self.assertEqual(len(report["genres_covered"]), 5)


if __name__ == "__main__":
    unittest.main()
