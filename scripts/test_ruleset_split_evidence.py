import copy
from datetime import datetime, timezone, timedelta
import unittest

from scripts.samrad_archive_receipt import canonical, sha
from scripts.samrad_archive_writer import qualify_ruleset
from scripts.ruleset_diagnostics import EXPECTED
from scripts.ruleset_split_evidence import select_owner_rule, verify_pair


class SplitEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2000, 1, 1, 1, tzinfo=timezone.utc)
        self.owner = {**copy.deepcopy(EXPECTED),
                      "rules": [{"type": "deletion"}, {"type": "non_fast_forward"}],
                      "node_id": "synthetic-node", "updated_at": "2000-01-01T00:00:00Z"}
        self.runtime = copy.deepcopy(self.owner)
        self.runtime.pop("bypass_actors")
        self.evidence = select_owner_rule(self.owner, self.now.isoformat())

    def check(self, runtime=None, evidence=None, now=None, pin=None):
        e = self.evidence if evidence is None else evidence
        return verify_pair(e, sha(canonical(e)) if pin is None else pin,
                           self.runtime if runtime is None else runtime, self.now if now is None else now)

    def test_missing_runtime_bypass_retained_unknown(self):
        r = self.check()
        self.assertEqual(r["runtime_bypass_visibility"], "missing_unknown")
        self.assertFalse(r["publication_authorized"])
        self.assertNotIn("bypass_actors", self.runtime)
        qualify_ruleset(r["owner_rule"])
        with self.assertRaises(ValueError):
            qualify_ruleset(self.runtime)

    def test_present_empty_runtime_bypass(self):
        self.assertEqual(self.check(self.owner)["runtime_bypass_visibility"], "present_empty")

    def test_owner_missing_bypass_rejected(self):
        with self.assertRaises(ValueError):
            select_owner_rule(self.runtime, self.now.isoformat())

    def test_owner_bypass_nonempty_rejected(self):
        with self.assertRaises(ValueError):
            select_owner_rule({**self.owner, "bypass_actors": [{"actor_id": 1}]}, self.now.isoformat())

    def test_runtime_bypass_contradiction_rejected(self):
        with self.assertRaises(ValueError):
            self.check({**self.runtime, "bypass_actors": [{"actor_id": 1}]})

    def test_runtime_identity_privilege_mismatch(self):
        for value in ("always", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.check({**self.runtime, "current_user_can_bypass": value})

    def test_missing_other_field_rejected(self):
        self.runtime.pop("conditions")
        with self.assertRaises(ValueError):
            self.check()

    def test_runtime_rule_revision_mismatch(self):
        with self.assertRaises(ValueError):
            self.check({**self.runtime, "updated_at": "2000-01-01T00:00:01Z"})

    def test_equivalent_timezone_and_rule_order(self):
        self.assertEqual(self.check({**self.runtime, "updated_at": "2000-01-01T01:00:00+01:00",
                                     "rules": list(reversed(self.runtime["rules"]))})["status"],
                         "paired_shape_match_only")

    def test_node_mismatch(self):
        with self.assertRaises(ValueError):
            self.check({**self.runtime, "node_id": "other"})

    def test_stale_and_future_evidence(self):
        for now in (self.now + timedelta(hours=2, seconds=1), self.now - timedelta(seconds=1)):
            with self.subTest(now=now), self.assertRaises(ValueError):
                self.check(now=now)

    def test_tampered_digest(self):
        with self.assertRaises(ValueError):
            self.check(pin="0"*64)

    def test_unexpected_rules(self):
        with self.assertRaises(ValueError):
            self.check({**self.runtime, "rules": [{"type": "deletion"}]})

    def test_owner_updated_after_capture(self):
        e = copy.deepcopy(self.evidence)
        e["rule"]["updated_at"] = "2000-01-01T01:00:01Z"
        with self.assertRaises(ValueError):
            self.check(evidence=e)


if __name__ == "__main__":
    unittest.main()
