import csv
import tempfile
import unittest
from pathlib import Path

from pitch_mark import add_pitch_column, pitch_pattern, split_morae, to_html, to_text


class PitchMarkTests(unittest.TestCase):
    def test_small_kana_join_the_previous_mora(self):
        self.assertEqual(split_morae("べんきょう"), ["べ", "ん", "きょ", "う"])

    def test_non_kana_is_rejected(self):
        with self.assertRaises(ValueError):
            split_morae("雨")

    def test_patterns(self):
        self.assertEqual(pitch_pattern(3, 0), ([False, True, True], True))
        self.assertEqual(pitch_pattern(3, 1), ([True, False, False], False))
        self.assertEqual(pitch_pattern(4, 2), ([False, True, False, False], False))
        self.assertEqual(pitch_pattern(3, 3), ([False, True, True], False))

    def test_accent_out_of_range(self):
        with self.assertRaises(ValueError):
            pitch_pattern(2, 3)

    def test_text_output(self):
        self.assertEqual(to_text("あめ", 1), "あめ  HL(L)  頭高")

    def test_html_marks_the_drop(self):
        self.assertIn("border-right", to_html("あめ", 1))
        self.assertNotIn("border-right", to_html("あめ", 0))

    def test_csv_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder, "in.csv")
            target = Path(folder, "out.csv")
            source.write_text("word,reading,accent\n天気,てんき,1\n", encoding="utf-8")
            self.assertEqual(add_pitch_column(str(source), str(target), "reading", "accent"), 1)
            with open(target, newline="", encoding="utf-8") as handle:
                row = next(csv.DictReader(handle))
            self.assertEqual(row["pitch"], to_html("てんき", 1))

    def test_csv_error_names_the_row(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder, "in.csv")
            source.write_text("reading,accent\nてんき,x\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "row 2"):
                add_pitch_column(str(source), str(Path(folder, "out.csv")), "reading", "accent")


if __name__ == "__main__":
    unittest.main()
