"""One bounded synthetic remote rehearsal, isolated test repository only.

The executable entry point never accepts arbitrary repository/ref/URL inputs.
The internal run function also supports a disposable file:// test fixture.
"""
import base64
import gzip
import json
import os
from pathlib import Path
import subprocess
import tempfile
import urllib.error
import urllib.request

from scripts.samrad_archive_custody import archive_entries, git
from scripts.samrad_archive_writer import (
    REPOSITORY, REF, RULE_ID, prepare_append, qualify_ruleset, verify_history,
)
from scripts.samrad_archive_receipt import (
    SOURCE, MANIFEST, LAYERS, COUNTS, canonical, sha, require,
)
from scripts.samrad_receipt_ledger import initialize, stage_intent, finish, recovery_status

SEED = "0223ed43f5b184755cceb2a769a9f284117ecccd"
URL = "https://github.com/" + REPOSITORY + ".git"
RULE_URL = "https://api.github.com/repos/" + REPOSITORY + "/rulesets/" + str(RULE_ID)
SCOPE = {"synthetic": True, "fixture": "remote-rehearsal-v1"}


def emit(label, **fields):
    print(json.dumps({"phase": label, **fields}, sort_keys=True), flush=True)


def head(repo, remote):
    line = git(repo, "ls-remote", "--refs", remote, REF).decode("ascii").strip()
    parts = line.split("\t")
    require(len(parts) == 2 and parts[1] == REF and len(parts[0]) == 40, "remote ref mismatch")
    return parts[0]


def clone(root, remote, name, expected):
    dest = root / name
    git(root, "clone", "-q", "--no-local", "--no-hardlinks", "--single-branch",
        "--branch", REF.rsplit("/", 1)[-1], remote, str(dest))
    require(git(dest, "rev-parse", "HEAD").decode("ascii").strip() == expected, "clone HEAD mismatch")
    git(dest, "config", "user.name", "Skogssikt synthetic qualification")
    git(dest, "config", "user.email", "synthetic@example.invalid")
    git(dest, "config", "commit.gpgsign", "false")
    return dest


def observation(repo, day):
    checked = f"2000-01-{day:02d}T00:00:00Z"
    path = f"data/samrad_snapshots/samrad_200001{day:02d}T000000Z.json.gz"
    common = {"schema_version": 1, "source_id": SOURCE, "status": "success",
              "checked_at": checked, "scope": SCOPE, "scope_hash": sha(canonical(SCOPE))}
    manifest = {**common, "completeness_status": "complete_for_configured_scope",
                "source_total_reconciled": False, "layers": {}}
    payload = {**common, "layers": {}, "counts": {}}
    for layer_name in LAYERS:
        counts = dict.fromkeys(COUNTS, 0)
        counts.update(pages=1, records_fetched_in_envelope=1, records_in_scope=1)
        native = dict(counts)
        native["records_fetched"] = native.pop("records_fetched_in_envelope")
        payload["counts"][layer_name] = counts
        payload["layers"][layer_name] = {**native, "status": "success",
            "features": [{"synthetic": True, "geometry": {"type": "Point", "coordinates": [0, day]}}]}
        manifest["layers"][layer_name] = {**counts, "status": "complete_for_configured_scope",
                                         "pagination_status": "exhausted"}
    gz = gzip.compress(canonical(payload), mtime=0)
    manifest["snapshot"] = {"path": path, "bytes": len(gz), "sha256": sha(gz)}
    raw = canonical(manifest)
    for name, body in ((path, gz), (MANIFEST, raw)):
        target = repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
        git(repo, "add", "--", name)
    git(repo, "commit", "-qm", "test: synthetic observation")
    commit = git(repo, "rev-parse", "HEAD").decode("ascii").strip()
    return {"source_commit": commit, "path": path, "checked_at": checked,
            "scope_hash": common["scope_hash"], "manifest_sha256": sha(raw),
            "snapshot_sha256": sha(gz), "blob": archive_entries(repo, commit)[path]}


def plan(repo, seed, parent, observation, rule):
    return prepare_append(repo, seed, parent, observation["source_commit"],
                          {observation["path"]: observation["blob"]}, rule)["commit"]


def record(root, remote, writer, seed, parent, candidate, obs, rule, ledger, anchor, previous, ordinal):
    scope = obs["scope_hash"]
    pins = {"seed": seed, "parent": parent, "commit": candidate, "readback_head": candidate,
            **{k: v for k, v in obs.items() if k != "blob"},
            "previous_receipt_sha256": sha(previous) if previous else None}
    # Re-observe exact old head and stage pending intent before any accepted push.
    require(head(root, remote) == parent, "pre-push remote head changed")
    qualify_ruleset(rule)
    anchor = stage_intent(ledger, seed, scope, anchor, pins)
    emit("intent", ordinal=ordinal, anchor=anchor, parent=parent, candidate=candidate)
    git(writer, "push", remote, candidate + ":" + REF)
    observed = head(root, remote)
    require(observed == candidate, "post-push remote head mismatch")
    require(recovery_status(ledger, seed, scope, anchor, observed)["status"]
            == "pending_readback_required_hold", "pending recovery mismatch")
    reader = clone(root, remote, f"reader-{ordinal}", observed)
    result = finish(ledger, seed, scope, anchor, pins, writer, reader)
    emit("receipt", ordinal=ordinal, anchor=result["tail"],
         receipt=json.loads(result["receipt"]), receipt_sha256=sha(result["receipt"]))
    require(recovery_status(ledger, seed, scope, result["tail"], observed)["status"]
            == "settled_local_only", "settled recovery mismatch")
    return result["tail"], result["receipt"], reader


def run(root, remote, seed, rule, refresh_rule=None):
    qualify_ruleset(rule)
    refresh = refresh_rule or (lambda: rule)
    def fresh_rule():
        current = refresh()
        qualify_ruleset(current)
        return current
    require(head(root, remote) == seed, "seed drift")
    one = clone(root, remote, "writer-one", seed)
    two = clone(root, remote, "writer-two", seed)
    first, second = observation(one, 2), observation(two, 3)
    candidate1 = plan(one, seed, seed, first, rule)
    stale = plan(two, seed, seed, second, rule)
    ledger = root / "synthetic-receipts.sqlite"
    anchor = initialize(ledger, seed, first["scope_hash"])
    emit("genesis", anchor=anchor, seed=seed)
    anchor, previous, _ = record(root, remote, one, seed, seed, candidate1, first, fresh_rule(),
                                 ledger, anchor, None, 1)
    # Ordinary stale push, no force/deletion. A client-side rejection does
    # not attest server-side ruleset denial; check exact retained head.
    fresh_rule()
    try:
        git(two, "push", remote, stale + ":" + REF)
    except subprocess.CalledProcessError:
        require(head(root, remote) == candidate1, "stale push altered head")
    else:
        raise RuntimeError("stale push unexpectedly succeeded")
    git(two, "fetch", "--no-tags", remote, REF)
    actual = git(two, "rev-parse", "FETCH_HEAD").decode("ascii").strip()
    require(actual == candidate1 == head(root, remote), "replan head mismatch")
    candidate2 = plan(two, seed, actual, second, rule)
    anchor, previous, reader = record(root, remote, two, seed, actual, candidate2, second, fresh_rule(),
                                     ledger, anchor, previous, 2)
    fresh_rule()
    require(head(root, remote) == candidate2, "final head drift")
    require(verify_history(reader, seed, candidate2) == {"transitions": 2, "entries": 3},
            "final archive mismatch")
    emit("PASS", synthetic_only=True, snapshot_count=3, transitions=2, stale_push_rejected=True,
         bounded_replans=1, receipts=2, final_head=candidate2, final_anchor=anchor,
         external_anchor_durability_qualified=False, server_denial_qualified=False,
         production_identity_qualified=False)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def main():
    require(os.environ.get("GITHUB_REPOSITORY") == REPOSITORY and
            os.environ.get("GITHUB_REF") == "refs/heads/main" and
            os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch" and
            os.environ.get("GITHUB_RUN_ATTEMPT") == "1" and
            os.environ.get("GITHUB_ACTOR") == "dahlinrobert-lgtm" and
            os.environ.get("GITHUB_TRIGGERING_ACTOR") == "dahlinrobert-lgtm", "unexpected dispatch scope")
    token = os.environ.pop("SYNTHETIC_GITHUB_TOKEN", "")
    require(bool(token), "missing isolated job token")
    def fetch_rule():
        req = urllib.request.Request(RULE_URL, headers={"Authorization": "Bearer " + token,
                        "Accept": "application/vnd.github+json", "User-Agent": "Skogssikt-synthetic-qualification"})
        with urllib.request.build_opener(NoRedirect).open(req, timeout=15) as response:
            require(response.status == 200 and response.geturl() == RULE_URL, "ruleset read failed")
            raw = response.read(64 * 1024 + 1)
        require(len(raw) <= 64 * 1024, "ruleset response bound")
        rule = json.loads(raw)
        qualify_ruleset(rule)
        return rule
    rule = fetch_rule()
    # Ephemeral repo-scoped token only; no credential helper or persisted
    # checkout credential. Never print token or its encoded form.
    # Git config is injected into subprocess environment, HTTPS only.
    os.environ.update(GIT_ALLOW_PROTOCOL="https", GIT_CONFIG_NOSYSTEM="1",
                      GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0",
                      GIT_CONFIG_COUNT="3",
                      GIT_CONFIG_KEY_0="credential.helper", GIT_CONFIG_VALUE_0="",
                      GIT_CONFIG_KEY_1="http.followRedirects", GIT_CONFIG_VALUE_1="false",
                      GIT_CONFIG_KEY_2="http.https://github.com/" + REPOSITORY + ".git.extraheader",
                      GIT_CONFIG_VALUE_2="AUTHORIZATION: basic " +
                          base64.b64encode(("x-access-token:" + token).encode()).decode())
    try:
        with tempfile.TemporaryDirectory(prefix="samrad-remote-qualification-") as directory:
            run(Path(directory), URL, SEED, rule, fetch_rule)
    finally:
        os.environ.pop("GIT_CONFIG_VALUE_2", None)


if __name__ == "__main__":
    main()
