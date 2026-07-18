import importlib.util
import json
import unittest
from pathlib import Path
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (
    REPO_ROOT
    / "scroll-my-world/skills/scroll-my-world/scripts/install_agent_skill.py"
)


def load_module():
    spec = importlib.util.spec_from_file_location("install_agent_skill", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class AgentSupportTests(unittest.TestCase):
    def test_catalog_covers_requested_native_skill_hosts(self):
        module = load_module()
        catalog = module.build_catalog()

        self.assertTrue(
            {
                "codex",
                "claude-code",
                "opencode",
                "kimi-code-cli",
                "qwen-code",
                "gemini-cli",
                "github-copilot",
                "cursor",
                "trae",
                "trae-cn",
            }.issubset(catalog["nativeAgents"])
        )

    def test_native_agents_receive_direct_skills_cli_targets(self):
        module = load_module()
        plan = module.build_install_plan(["codex", "kimi-code-cli", "qwen-code"])

        self.assertTrue(plan["command"].startswith("npx skills@1.5.19 add "))
        self.assertEqual(
            plan["installTargets"], ["codex", "kimi-code-cli", "qwen-code"]
        )
        self.assertIn("-a codex", plan["command"])
        self.assertIn("-a kimi-code-cli", plan["command"])
        self.assertIn("-a qwen-code", plan["command"])
        self.assertNotIn("opencode", plan["notes"])

    def test_all_delegates_to_the_upstream_agent_registry(self):
        module = load_module()
        plan = module.build_install_plan(["all"])

        self.assertEqual(plan["installTargets"], ["*"])
        self.assertIn("-a '*'", plan["command"])

    def test_model_backends_bridge_through_opencode(self):
        module = load_module()
        plan = module.build_install_plan(["ollama", "grok"])

        self.assertEqual(plan["installTargets"], ["opencode"])
        self.assertEqual(set(plan["modelBackends"]), {"ollama", "grok"})
        self.assertIn("Ollama", plan["notes"])
        self.assertIn("xAI", plan["notes"])

    def test_report_never_contains_credentials(self):
        module = load_module()
        secret = "sentinel-secret-that-must-not-leak"
        with patch.dict(
            "os.environ",
            {"XAI_API_KEY": secret, "OPENAI_API_KEY": secret},
        ):
            plan = module.build_install_plan(["grok"])

        serialized = json.dumps(plan)
        self.assertNotIn(secret, serialized)
        self.assertNotIn("XAI_API_KEY", serialized)
        self.assertNotIn("OPENAI_API_KEY", serialized)

    def test_unknown_agent_is_rejected(self):
        module = load_module()

        with self.assertRaisesRegex(ValueError, "Unsupported agent or model"):
            module.build_install_plan(["chat-only-product"])

    def test_execute_reports_a_missing_npx_command(self):
        module = load_module()
        plan = module.build_install_plan(["codex"])
        messages = []

        def missing_runner(*args, **kwargs):
            del args, kwargs
            raise FileNotFoundError("npx")

        status = module.execute_plan(plan, runner=missing_runner, emit=messages.append)

        self.assertEqual(status, 127)
        self.assertIn("npx", messages[0])


if __name__ == "__main__":
    unittest.main()
