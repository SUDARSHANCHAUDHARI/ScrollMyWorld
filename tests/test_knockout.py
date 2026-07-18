import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scroll-my-world/skills/scroll-my-world/scripts/knockout.py"


class KnockoutTests(unittest.TestCase):
    def test_removes_only_border_connected_background(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "scene.png"
            output = Path(directory) / "scene.rgba.png"

            image = Image.new("RGB", (24, 24), (240, 235, 225))
            pixels = image.load()
            for y in range(5, 19):
                for x in range(5, 19):
                    pixels[x, y] = (160, 70, 45)
            pixels[12, 12] = (240, 235, 225)
            image.save(source)

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(source),
                    "--output",
                    str(output),
                    "--tolerance",
                    "10",
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            alpha = Image.open(output).convert("RGBA").getchannel("A")
            self.assertLess(alpha.getpixel((0, 0)), 20)
            self.assertGreater(alpha.getpixel((12, 12)), 235)


if __name__ == "__main__":
    unittest.main()
