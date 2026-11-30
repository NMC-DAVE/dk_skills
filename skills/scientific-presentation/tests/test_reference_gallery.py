"""Check the offline routing from the skill to every visual reference."""
import re
import unittest
from pathlib import Path

from PIL import Image


class GalleryTest(unittest.TestCase):
    def test_numbered_references_and_indexes_resolve(self):
        skill = Path(__file__).resolve().parents[1]
        guide = skill / "references" / "sample-gallery.md"
        self.assertIn("references/sample-gallery.md", (skill / "SKILL.md").read_text(encoding="utf-8"))
        guide_text = guide.read_text(encoding="utf-8")
        galleries = re.findall(r"\((gallery/[^)]+\.webp)\)", guide_text)
        expected = {f"gallery/{n:02}.webp" for n in range(1, 34)}
        expected.update(f"gallery/index-{s}.webp" for s in ("01-12", "13-24", "25-33"))
        self.assertEqual(set(galleries), expected)
        self.assertEqual(len(galleries), len(expected))
        for path in galleries:
            with self.subTest(path=path), Image.open(guide.parent / path) as im:
                self.assertEqual(im.format, "WEBP")
                if "/index-" not in path:
                    self.assertGreaterEqual(im.width, 1024)
                    self.assertAlmostEqual(im.width / im.height, 16 / 9, places=2)
                im.verify()
