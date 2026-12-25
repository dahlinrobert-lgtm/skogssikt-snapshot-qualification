import copy
import unittest
from scripts.ruleset_diagnostics import EXPECTED, classify


class RulesetDiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.fixture = {**copy.deepcopy(EXPECTED),
                        "rules": [{"type": "deletion"}, {"type": "non_fast_forward"}]}

    def test_exact(self):
        r = classify(self.fixture)
        self.assertEqual(r["guard"], "shape_match_only")
        self.assertFalse(r["publication_authorized"])
        self.assertTrue(all(v == "match" for v in r["fields"].values()))

    def test_missing_field(self):
        self.fixture.pop("current_user_can_bypass")
        r = classify(self.fixture)
        self.assertEqual(r["fields"]["current_user_can_bypass"], "missing")
        self.assertEqual(r["guard"], "HOLD")

    def test_wrong_bypass(self):
        self.fixture["current_user_can_bypass"] = "always"
        self.assertEqual(classify(self.fixture)["fields"]["current_user_can_bypass"], "different_value")
        self.assertEqual(classify(self.fixture)["guard"], "HOLD")

    def test_unknown_bypass_type(self):
        self.fixture["bypass_actors"] = None
        self.assertEqual(classify(self.fixture)["fields"]["bypass_actors"], "different_type")
        self.assertEqual(classify(self.fixture)["guard"], "HOLD")

    def test_wrong_target(self):
        self.fixture["conditions"] = {"ref_name": {"include": ["~ALL"], "exclude": []}}
        self.assertEqual(classify(self.fixture)["fields"]["conditions"], "different_value")
        self.assertEqual(classify(self.fixture)["guard"], "HOLD")

    def test_unexpected_rules(self):
        self.fixture["rules"] = [{"type": "deletion"}, {"type": "non_fast_forward", "parameters": {}}]
        self.assertEqual(classify(self.fixture)["fields"]["rules"], "different_shape_or_value")
        self.assertEqual(classify(self.fixture)["guard"], "HOLD")

    def test_invalid_type(self):
        self.assertEqual(classify([])["guard"], "HOLD")

    def test_no_raw_values(self):
        self.fixture["source"] = "untrusted-string"
        self.assertNotIn("untrusted-string", str(classify(self.fixture)))


if __name__ == "__main__":
    unittest.main()
