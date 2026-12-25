"""Non-authorizing diagnostic of the exact synthetic ruleset guard.

Offline comparison only. No raw metadata, token, network, Git operation or
permission decision. Mismatch classifications do not relax qualify_ruleset.
"""
from scripts.samrad_archive_writer import REPOSITORY, RULE_ID, RULE_NAME, REF, qualify_ruleset

EXPECTED = {
    "id": RULE_ID, "name": RULE_NAME, "target": "branch",
    "source_type": "Repository", "source": REPOSITORY, "enforcement": "active",
    "conditions": {"ref_name": {"include": [REF], "exclude": []}},
    "bypass_actors": [], "current_user_can_bypass": "never",
}


def classify(metadata):
    if not isinstance(metadata, dict):
        return {"object": "invalid_type", "guard": "HOLD", "publication_authorized": False}
    fields = {}
    for key, expected in EXPECTED.items():
        if key not in metadata:
            fields[key] = "missing"
        elif type(metadata[key]) is not type(expected):
            fields[key] = "different_type"
        elif metadata[key] != expected:
            fields[key] = "different_value"
        else:
            fields[key] = "match"
    if "rules" not in metadata:
        fields["rules"] = "missing"
    else:
        rules = metadata["rules"]
        fields["rules"] = ("match" if isinstance(rules, list) and len(rules) == 2
                           and all(isinstance(r, dict) and set(r) == {"type"} and
                                   isinstance(r["type"], str) for r in rules)
                           and {r["type"] for r in rules} == {"deletion", "non_fast_forward"}
                           else "different_shape_or_value")
    try:
        qualify_ruleset(metadata)
    except (ValueError, TypeError):
        guard = "HOLD"
    else:
        guard = "shape_match_only"
    return {"fields": fields, "guard": guard, "publication_authorized": False}
