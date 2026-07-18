import importlib.util
import json
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scroll-my-world/skills/scroll-my-world/scripts/check_environment.py"
ENV_EXAMPLE = REPO_ROOT / ".env.example"


def load_module():
    spec = importlib.util.spec_from_file_location("check_environment", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class EnvironmentCheckTests(unittest.TestCase):
    def test_report_never_contains_secret_values(self):
        module = load_module()
        secret = "key-id:super-secret-value"
        report = module.build_report(
            env={"HF_CREDENTIALS": secret},
            which=lambda command: f"/mock/{command}",
            pillow_available=True,
            require_higgsfield=True,
        )

        serialized = json.dumps(report)
        self.assertNotIn(secret, serialized)
        self.assertTrue(report["credentials"]["higgsfield_sdk"]["configured"])
        self.assertEqual(report["credentials"]["higgsfield_sdk"]["source"], "HF_CREDENTIALS")
        self.assertTrue(report["ready"])

    def test_missing_required_higgsfield_marks_report_not_ready(self):
        module = load_module()
        report = module.build_report(
            env={},
            which=lambda command: None if command == "higgsfield" else f"/mock/{command}",
            pillow_available=True,
            require_higgsfield=True,
        )

        self.assertFalse(report["ready"])
        self.assertFalse(report["commands"]["higgsfield"])

    def test_existing_media_mode_does_not_require_provider_helpers(self):
        module = load_module()
        available = {"ffmpeg", "ffprobe"}
        report = module.build_report(
            env={},
            which=lambda command: f"/mock/{command}" if command in available else None,
            pillow_available=True,
            require_higgsfield=False,
        )

        self.assertTrue(report["ready"])

    def test_env_example_contains_only_empty_credential_placeholders(self):
        assignments = {}
        for raw_line in ENV_EXAMPLE.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            key, value = line.split("=", 1)
            assignments[key] = value

        self.assertEqual(
            assignments,
            {
                "HF_CREDENTIALS": "",
                "HF_API_KEY": "",
                "HF_API_SECRET": "",
            },
        )


if __name__ == "__main__":
    unittest.main()
