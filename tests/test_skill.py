import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills/character-model-sheet"


class SkillContract(unittest.TestCase):
    def test_routes(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf8")
        for route in ("create", "expand", "revise", "review"):
            self.assertIn("- " + route + ":", text)
        self.assertIn("Zero image generation", text)
        self.assertIn("Stop after round one", text)
        self.assertIn("Wait for the user to select", text)
        self.assertIn("before writing generation prompts", text)
        for name in ("production", "structure", "operations"):
            self.assertTrue((ROOT / "references" / (name + ".md")).exists())
