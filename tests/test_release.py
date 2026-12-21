"""Run from the repository root with python tests/test_release.py."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_release as release


class ReleaseTest(unittest.TestCase):
    def test_package(self):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "dist" / release.OUTPUT.name
            with patch.object(release, "OUTPUT", dest):
                files = release.read_sources()
                release.build(files)
                first = dest.read_bytes()
                release.build(files)
                self.assertEqual(first, dest.read_bytes())
            with zipfile.ZipFile(dest) as archive:
                self.assertEqual(len(archive.namelist()), 35)
                self.assertTrue(all(n.startswith("SkyLoop-RPG/") for n in archive.namelist()))
                self.assertNotIn("SkyLoop-RPG/shortcut.png", archive.namelist())
                for n in range(1, 8):
                    self.assertIn(f"SkyLoop-RPG/vol3_{n}.py", archive.namelist())
                for sound in ("hit", "select", "victory"):
                    self.assertIn(f"SkyLoop-RPG/art/{sound}.wav", archive.namelist())
                archive.extractall(temp)
            subprocess.run([sys.executable, "-B", "test_game.py"],
                           cwd=Path(temp) / "SkyLoop-RPG", check=True)

    def test_download(self):
        page = (ROOT / "docs/index.html").read_text(encoding="utf-8")
        self.assertIn("/releases/download/v1.1.0/" + release.OUTPUT.name, page)


if __name__ == "__main__":
    unittest.main()
