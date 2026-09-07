"""Root-level smoke contract so a plain ``python3 -m unittest discover`` is useful."""
import json
import unittest
from pathlib import Path


class RepositoryDiscoveryTest(unittest.TestCase):
    def test_tracked_minimal_fixture_is_available(self):
        root = Path(__file__).parent
        fixture = root / "education-webtoon-creator" / "tests" / "fixtures" / "selection-manifest.json"
        data = json.loads(fixture.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], "1.0")
        self.assertEqual(data["selectedFormat"], "page-comic")


if __name__ == "__main__":
    unittest.main()
