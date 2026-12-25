"""New synthetic remote attempt using pinned owner and separate runtime evidence."""
import base64
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
import urllib.request

from scripts.samrad_archive_receipt import canonical, require, sha
from scripts.samrad_archive_writer import REPOSITORY, qualify_ruleset
from scripts.remote_rehearsal import URL, RULE_URL, SEED, NoRedirect, run, emit
from scripts.ruleset_split_evidence import verify_pair

EVIDENCE_SHA256 = "948d015ce57ebe5735fb315320db541ee2c359056ae21a8c5caa46727ac29c74"


def main():
    require(all(os.environ.get(k) == v for k, v in {
        "GITHUB_REPOSITORY": REPOSITORY, "GITHUB_REF": "refs/heads/main",
        "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_ACTOR": "dahlinrobert-lgtm", "GITHUB_TRIGGERING_ACTOR": "dahlinrobert-lgtm",
    }.items()), "unexpected dispatch scope")
    raw = (Path(__file__).resolve().parents[1] / "evidence/owner-rule.json").read_bytes()
    require(len(raw) <= 64 * 1024 and sha(raw) == EVIDENCE_SHA256, "owner evidence pin mismatch")
    evidence = json.loads(raw)
    require(canonical(evidence) == raw, "noncanonical evidence")
    token = os.environ.pop("SYNTHETIC_GITHUB_TOKEN", "")
    require(bool(token), "missing isolated job token")

    def fresh_owner_from_pair():
        req = urllib.request.Request(RULE_URL, headers={
            "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
            "User-Agent": "Skogssikt-synthetic-qualification",
        })
        with urllib.request.build_opener(NoRedirect).open(req, timeout=15) as result:
            require(result.status == 200 and result.geturl() == RULE_URL, "unexpected ruleset response")
            body = result.read(64 * 1024 + 1)
        require(len(body) <= 64 * 1024, "ruleset response bound")
        runtime = json.loads(body)
        result = verify_pair(evidence, EVIDENCE_SHA256, runtime, datetime.now(timezone.utc))
        emit("paired_shape", status=result["status"],
             runtime_bypass_visibility=result["runtime_bypass_visibility"],
             publication_authorized=False, owner_evidence_sha256=EVIDENCE_SHA256)
        # Keep the original strict guard on separately pinned owner evidence.
        # Never construct a fake runtime rule with bypass_actors filled in.
        qualify_ruleset(result["owner_rule"])
        return result["owner_rule"]

    rule = fresh_owner_from_pair()  # No archive network before paired gate.
    os.environ.update(GIT_ALLOW_PROTOCOL="https", GIT_CONFIG_NOSYSTEM="1",
                      GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0",
                      GIT_CONFIG_COUNT="3",
                      GIT_CONFIG_KEY_0="credential.helper", GIT_CONFIG_VALUE_0="",
                      GIT_CONFIG_KEY_1="http.followRedirects", GIT_CONFIG_VALUE_1="false",
                      GIT_CONFIG_KEY_2="http.https://github.com/" + REPOSITORY + ".git.extraheader",
                      GIT_CONFIG_VALUE_2="AUTHORIZATION: basic " +
                          base64.b64encode(("x-access-token:" + token).encode()).decode())
    try:
        with tempfile.TemporaryDirectory(prefix="samrad-paired-remote-") as directory:
            run(Path(directory), URL, SEED, rule, fresh_owner_from_pair)
    finally:
        os.environ.pop("GIT_CONFIG_VALUE_2", None)


if __name__ == "__main__":
    main()
