"""Tests for input parsing and validation."""

import unittest

from core.constants import MAX_FRAMES, MAX_PAGE_NUMBER, MAX_REFERENCES
from core.validators import (
    InputValidationError, parse_frame_count, parse_reference_string, validate_input,
)


class ReferenceString(unittest.TestCase):
    def test_accepts_commas_spaces_and_mixes(self):
        expected = (7, 0, 1, 2)
        for raw in ("7,0,1,2", "7 0 1 2", "7, 0, 1, 2", "  7 ,0  1,   2 ", "7,,0,1,2"):
            self.assertEqual(parse_reference_string(raw), expected, raw)

    def test_accepts_boundaries(self):
        self.assertEqual(parse_reference_string("0"), (0,))
        self.assertEqual(parse_reference_string(str(MAX_PAGE_NUMBER)), (MAX_PAGE_NUMBER,))
        self.assertEqual(len(parse_reference_string(" ".join(["1"] * MAX_REFERENCES))), MAX_REFERENCES)

    def test_rejects_bad_input(self):
        bad = ["", "   ", ",,,", "abc", "1 2 x", "1.5", "-1", "1 -2", "1-2", "100",
               "1 2 3 four", "!"]
        bad.append(" ".join(["1"] * (MAX_REFERENCES + 1)))
        for raw in bad:
            with self.assertRaises(InputValidationError, msg=repr(raw)):
                parse_reference_string(raw)

    def test_error_messages_are_readable(self):
        with self.assertRaises(InputValidationError) as context:
            parse_reference_string("1 2 abc")
        self.assertIn("abc", str(context.exception))
        with self.assertRaises(InputValidationError) as context:
            parse_reference_string("-4")
        self.assertIn("negative", str(context.exception))


class FrameCount(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_frame_count("3"), 3)
        self.assertEqual(parse_frame_count(" 1 "), 1)
        self.assertEqual(parse_frame_count(str(MAX_FRAMES)), MAX_FRAMES)

    def test_invalid(self):
        for raw in ("", "  ", "0", "-3", "abc", "2.5", str(MAX_FRAMES + 1), "3 4"):
            with self.assertRaises(InputValidationError, msg=repr(raw)):
                parse_frame_count(raw)


class Combined(unittest.TestCase):
    def test_valid_pair(self):
        self.assertEqual(validate_input("1 2 3", "2"), ((1, 2, 3), 2))

    def test_reference_error_comes_first(self):
        with self.assertRaises(InputValidationError) as context:
            validate_input("abc", "0")
        self.assertIn("abc", str(context.exception))


if __name__ == "__main__":
    unittest.main()
