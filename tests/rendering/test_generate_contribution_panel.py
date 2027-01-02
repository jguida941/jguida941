import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.rendering.generate_contribution_panel import generate

SVG_NS = "{http://www.w3.org/2000/svg}"


def _calendar():
    days = [{"date": f"2026-12-0{day}", "contributionCount": count}
            for day, count in ((1, 3), (2, 4), (3, 5), (4, 6), (5, 0))]
    return {"totalContributions": 18, "weeks": [{"contributionDays": days}]}


class ContributionPanelTests(unittest.TestCase):
    def texts(self, **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "contribution_calendar.svg"
            generate(_calendar(), output_path=str(out), **kwargs)
            root = ET.fromstring(out.read_text(encoding="utf-8"))
        return ["".join(node.itertext()).strip() for node in root.iter(SVG_NS + "text")]

    def test_streak_tiles_show_the_published_facts(self):
        # The open zero on Dec 5 is the dashboard owner's decision, not this card's.
        texts = self.texts(streaks={"current": {"value": 4, "range_start": "2026-12-01", "range_end": "2026-12-04"},
                                    "longest": {"value": 132, "range_start": None, "range_end": None}})
        self.assertIn("4", texts)
        self.assertIn("132", texts)

    def test_unavailable_streak_is_not_shown_as_zero(self):
        texts = self.texts(streaks={"current": {"value": None}, "longest": {"value": None}})
        self.assertEqual(2, texts.count("n/a"))
        self.assertNotIn("0", texts)


if __name__ == "__main__":
    unittest.main()
