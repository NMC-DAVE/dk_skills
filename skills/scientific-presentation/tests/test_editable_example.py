"""Run from the skill directory with: python -m unittest discover -s tests"""
import tempfile
import unittest
from pathlib import Path
import sys

from pptx import Presentation

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from make_example import sample_deck
from inspect_deck import inspect_deck


class EditableExampleTest(unittest.TestCase):
    def test_serialized_science_objects_and_values(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "example.pptx"
            sample_deck("Microsoft YaHei").save(path)
            result = inspect_deck(path)
            self.assertEqual((result["slides"], result["total_seconds"]), (3, 135))
            self.assertTrue(all(p["has_notes"] for p in result["pages"]))
            self.assertEqual(result["pages"][0]["charts_with_workbook"], 1)
            self.assertEqual(result["pages"][1]["charts_with_workbook"], 1)
            self.assertEqual(result["pages"][1]["tables"], 1)
            self.assertEqual(result["pages"][2]["charts_with_workbook"], 2)
            self.assertEqual(result["pages"][2]["tables"], 1)
            saved = Presentation(path)
            chart = next(s.chart for s in saved.slides[1].shapes if s.has_chart)
            for series, intercept in zip(chart.series, (.10, .22)):
                x_points = series._element.xpath("c:xVal/c:numRef/c:numCache/c:pt/c:v")
                lengths = tuple(float(point.text) for point in x_points)
                self.assertEqual(lengths, (.5, 1., 2., 3.5))
                self.assertEqual(len(series.values), len(lengths))
                for length, value in zip(lengths, series.values):
                    self.assertAlmostEqual(value, length / 4.0 + intercept)
            data_table = next(s.table for s in saved.slides[1].shapes if s.has_table)
            for row, length in enumerate(lengths, start=1):
                self.assertEqual(float(data_table.cell(row, 0).text), length)
                for column, intercept in [(2, .10), (3, .22)]:
                    self.assertAlmostEqual(float(data_table.cell(row, column).text),
                                           length / 4.0 + intercept)

    def test_missing_notes_or_duration_are_reported(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "incomplete.pptx"
            deck = Presentation()
            deck.slides.add_slide(deck.slide_layouts[6])
            s = deck.slides.add_slide(deck.slide_layouts[6])
            s.notes_slide.notes_text_frame.text = "建议用时 45 秒"
            deck.save(path)
            report = inspect_deck(path)
            self.assertIsNone(report["total_seconds"])
            self.assertEqual([s["has_notes"] for s in report["pages"]], [False, False])
