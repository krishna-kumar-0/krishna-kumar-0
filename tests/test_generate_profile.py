"""Offline regression tests for the profile SVG generator."""
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch, MagicMock
import xml.etree.ElementTree as ET
import json

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import generate_profile as g

NS = {"s": "http://www.w3.org/2000/svg"}
FIXTURE = {
    "totalContributions": 10,
    "weeks": [
        {"contributionDays": [
            {"date": "2026-12-20", "weekday": 0, "contributionCount": 0},
            {"date": "2026-12-21", "weekday": 1, "contributionCount": 2},
            {"date": "2026-12-22", "weekday": 2, "contributionCount": 8},
        ]}
    ],
}


class VisualTests(unittest.TestCase):
    def test_api_request_and_parse(self):
        response = MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = json.dumps({"data":{"user":{"contributionsCollection":{"contributionCalendar":FIXTURE}}}}).encode()
        with patch.object(g,"urlopen",return_value=response) as request:
            result = g.get_calendar("krishna-kumar-0", "test-token")
            self.assertEqual(result,FIXTURE)
            sent = request.call_args.args[0]
            self.assertEqual(json.loads(sent.data)["variables"]["login"],"krishna-kumar-0")
        days,total=g.parse_calendar(result)
        self.assertEqual(total,10)
        self.assertEqual([d.count for d in days],[0,2,8])

    def test_reject_bad_weekday(self):
        with self.assertRaises(ValueError):
            g.parse_calendar({"totalContributions":0, "weeks":[{"contributionDays":[{"date":"2026-12-21","weekday":2,"contributionCount":0}]}]})

    def test_live_svg_output(self):
        days,total=g.parse_calendar(FIXTURE)
        with tempfile.TemporaryDirectory() as folder:
            g.write_visuals(days,total,Path(folder))
            city=(Path(folder)/"city.svg").read_text()
            fish=(Path(folder)/"fish-tank.svg").read_text()
            for svg in (city,fish):
                node=ET.fromstring(svg)
                self.assertEqual(node.tag,"{http://www.w3.org/2000/svg}svg")
                self.assertIn("10 CONTRIBUTIONS",svg)
                self.assertIn("2 ACTIVE DAYS",svg)
                self.assertIn("2026-12-22: 8 contributions",svg)
                self.assertNotIn("DESIGN PREVIEW",svg)
            self.assertGreater(len(ET.fromstring(city).findall(".//s:polygon",NS)),8)
            self.assertEqual(len(ET.fromstring(fish).findall(".//s:animateMotion",NS)),3)

    def test_placeholder_is_labeled_and_animated(self):
        days=g.placeholder_days()
        self.assertEqual(len(days),365)
        for svg in (g.city(days,None),g.aquarium(days,None)):
            ET.fromstring(svg)
            self.assertIn("NOT LIVE DATA",svg)
            self.assertIn("Illustrative data only",svg)

    def test_zero_contributions(self):
        days=[g.Day(date(2026,12,24),0,4,0)]
        for svg in (g.city(days,0),g.aquarium(days,0)):
            ET.fromstring(svg)
            self.assertIn("0 CONTRIBUTIONS",svg)


if __name__ == "__main__":
    unittest.main()
