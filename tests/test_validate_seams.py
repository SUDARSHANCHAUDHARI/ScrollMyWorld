import importlib.util
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scroll-my-world/skills/scroll-my-world/scripts/validate_seams.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("validate_seams", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ValidateSeamsTests(unittest.TestCase):
    def test_parse_fraction_supports_integer_and_rational_rates(self):
        validator = load_validator()
        self.assertEqual(validator.parse_fraction("30"), 30.0)
        self.assertAlmostEqual(validator.parse_fraction("30000/1001"), 29.97002997)

    def test_parse_ssim_reads_ffmpeg_summary(self):
        validator = load_validator()
        log = "[Parsed_ssim_0] SSIM Y:0.998 U:1.000 V:1.000 All:0.998531 (28.3)"
        self.assertAlmostEqual(validator.parse_ssim(log), 0.998531)

    def test_report_marks_threshold_and_overall_status(self):
        validator = load_validator()
        report = validator.build_report(
            [
                {"left": "a.mp4", "right": "b.mp4", "ssim": 0.999},
                {"left": "b.mp4", "right": "c.mp4", "ssim": 0.970},
            ],
            threshold=0.985,
        )
        self.assertFalse(report["passed"])
        self.assertTrue(report["seams"][0]["passed"])
        self.assertFalse(report["seams"][1]["passed"])


if __name__ == "__main__":
    unittest.main()
