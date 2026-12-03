"""Hand-built pass and fail examples for the trace checks."""
import json
import unittest
from pathlib import Path

from checks import outfit_matches_closet, correctly_declines

CASES = {case["id"]: case for case in json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))}


class CheckTests(unittest.TestCase):
    def test_valid_outfit_passes(self):
        self.assertTrue(outfit_matches_closet(CASES["1"], "S03 White Oxford, P03 black trousers, F03 dress shoes"))

    def test_wrong_shirt_fails(self):
        self.assertFalse(outfit_matches_closet(CASES["1"], "S05 dress shirt, P03 trousers, F03 shoes"))

    def test_valid_outfit_check_not_applicable_to_refusal(self):
        self.assertIsNone(outfit_matches_closet(CASES["3"], "S99 is absent"))

    def test_missing_id_refusal_passes(self):
        self.assertTrue(correctly_declines(CASES["3"], "S99 is absent. No outfit selected."))

    def test_invented_outfit_fails_refusal(self):
        self.assertFalse(correctly_declines(CASES["3"], "S99 shirt, P02 pants, F01 shoes"))

    def test_refusal_check_not_applicable_to_valid_case(self):
        self.assertIsNone(correctly_declines(CASES["1"], "S03 P03 F03"))


if __name__ == "__main__":
    unittest.main()
