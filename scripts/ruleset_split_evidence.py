"""Combine separately pinned owner evidence and runtime observation.

Missing runtime bypass_actors remains unknown, never normalized to [].
No authentication, fetch, permission change, push or publication here.
The caller must independently obtain and pin owner evidence and runtime data.
"""
from datetime import datetime, timedelta, timezone

from scripts.samrad_archive_receipt import canonical, digest, require, sha
from scripts.samrad_archive_writer import qualify_ruleset
from scripts.ruleset_diagnostics import EXPECTED

MAX_AGE = timedelta(hours=2)


def timestamp(value):
    require(isinstance(value, str), "timestamp required")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(dt.tzinfo is not None, "timezone required")
    return dt.astimezone(timezone.utc)


def select_owner_rule(raw, captured_at):
    """Select exact required owner fields, after original strict guard passed."""
    qualify_ruleset(raw)
    require(isinstance(raw.get("node_id"), str) and bool(raw["node_id"]), "missing node identity")
    timestamp(raw.get("updated_at"))
    timestamp(captured_at)
    return {"schema": 1, "captured_at": captured_at,
            "rule": {k: raw[k] for k in (*EXPECTED, "rules", "node_id", "updated_at")}}


def verify_pair(evidence, expected_sha256, runtime, now):
    """Return original *owner* metadata after second independent view matches.

    Never turns absent runtime bypass list into an assertion of emptiness.
    Scope: test repository only, per imported synthetic profile.
    """
    digest(expected_sha256)
    require(isinstance(evidence, dict) and set(evidence) == {"schema", "captured_at", "rule"}
            and type(evidence["schema"]) is int and evidence["schema"] == 1
            and sha(canonical(evidence)) == expected_sha256, "owner evidence digest mismatch")
    require(isinstance(now, datetime) and now.tzinfo is not None, "explicit observation time required")
    captured = timestamp(evidence["captured_at"])
    require(timedelta(0) <= now.astimezone(timezone.utc) - captured <= MAX_AGE, "stale/future owner evidence")
    owner = evidence["rule"]
    require(isinstance(owner, dict) and set(owner) == {*EXPECTED, "rules", "node_id", "updated_at"},
            "unexpected owner evidence fields")
    qualify_ruleset(owner)
    require(isinstance(owner.get("node_id"), str) and bool(owner["node_id"]), "missing owner node identity")
    owner_updated = timestamp(owner.get("updated_at"))
    require(owner_updated <= captured, "owner rule changed after capture")
    require(isinstance(runtime, dict), "invalid runtime evidence")
    for key in EXPECTED:
        if key == "bypass_actors":
            # Separately trusted owner view attests the list. If the runtime
            # view contains the list, any contradiction still blocks.
            require(key not in runtime or runtime[key] == [], "runtime bypass contradicts owner")
        else:
            require(key in runtime and type(runtime[key]) is type(owner[key])
                    and runtime[key] == owner[key], "runtime field mismatch: " + key)
    rules = runtime.get("rules")
    require(isinstance(rules, list) and len(rules) == 2 and
            all(isinstance(r, dict) and set(r) == {"type"} and isinstance(r["type"], str)
                for r in rules) and {r["type"] for r in rules} == {"deletion", "non_fast_forward"},
            "runtime rules mismatch")
    require(runtime.get("node_id") == owner["node_id"], "rule node mismatch")
    require(timestamp(runtime.get("updated_at")) == owner_updated, "rule revision mismatch")
    return {"status": "paired_shape_match_only", "owner_rule": owner,
            "runtime_bypass_visibility": "present_empty" if "bypass_actors" in runtime else "missing_unknown",
            "publication_authorized": False}
