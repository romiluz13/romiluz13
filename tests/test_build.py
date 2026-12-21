import json
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG = "{http://www.w3.org/2000/svg}"


def snapshot(days, stars=7):
    names = ["cc10x", "mifal", "Memongo", "jevmory", "Hybrid-Search-RAG", "hyperadar"]
    return {"total": sum(days), "days": days, "stars": {n: stars for n in names}}


def build(data, out):
    source = Path(out) / "data.json"
    source.write_text(json.dumps(data))
    return subprocess.run(
        [sys.executable, str(ROOT / "studio/build.py"), "--data", str(source), "--out", str(out)],
        capture_output=True, text=True)


class Build(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        result = build(snapshot([0, 1, 4, 30, 144, 0, 9] * 53), cls.out)
        assert result.returncode == 0, result.stderr
        cls.svgs = sorted((cls.out / "art").glob("*.svg"))
        cls.readme = (cls.out / "README.md").read_text()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_image_the_readme_uses_exists(self):
        used = set(re.findall(r'(?:src|srcset)="([^"]+)"', self.readme))
        self.assertEqual(used, {f"art/{p.name}" for p in self.svgs})

    def test_svgs_survive_github_image_sandbox(self):
        for path in self.svgs:
            text = path.read_text()
            root = ET.fromstring(text)
            self.assertFalse(list(root.iter(f"{SVG}script")), path.name)
            self.assertFalse(list(root.iter(f"{SVG}text")), path.name)
            self.assertNotRegex(text, r'(?:href="|url\()(?!#)', path.name)
            self.assertIn("prefers-reduced-motion", text, path.name)

    def test_readme_shows_star_counts_from_the_data(self):
        self.assertEqual(self.readme.count("7 stars"), 6)

    def test_same_data_gives_identical_files(self):
        with tempfile.TemporaryDirectory() as other:
            build(snapshot([0, 1, 4, 30, 144, 0, 9] * 53), other)
            for path in self.svgs:
                self.assertEqual(path.read_text(), (Path(other) / "art" / path.name).read_text())

    def test_empty_activity_is_refused_and_keeps_existing_files(self):
        with tempfile.TemporaryDirectory() as other:
            (Path(other) / "README.md").write_text("keep me")
            result = build(snapshot([]), other)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((Path(other) / "README.md").read_text(), "keep me")

    def test_a_missing_project_is_refused_and_keeps_existing_files(self):
        data = snapshot([3] * 371)
        data["stars"]["renamed"] = data["stars"].pop("cc10x")
        with tempfile.TemporaryDirectory() as other:
            (Path(other) / "README.md").write_text("keep me")
            self.assertNotEqual(build(data, other).returncode, 0)
            self.assertEqual((Path(other) / "README.md").read_text(), "keep me")

    def test_a_longer_calendar_drops_whole_weeks(self):
        days = [0, 1, 4, 30, 144, 0, 9] * 53 + [2]
        heroes = []
        for part in (days, days[7:]):
            data = snapshot(part) | {"total": 500}
            with tempfile.TemporaryDirectory() as other:
                build(data, other)
                heroes.append((Path(other) / "art/hero-dark.svg").read_text())
        self.assertEqual(heroes[0], heroes[1])

    def test_a_quiet_year_still_builds(self):
        with tempfile.TemporaryDirectory() as other:
            self.assertEqual(build(snapshot([0] * 370 + [1]), other).returncode, 0)


if __name__ == "__main__":
    unittest.main()
