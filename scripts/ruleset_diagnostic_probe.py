"""One fixed ruleset GET under the isolated workflow identity; no writes."""
import json
import os
import urllib.error
import urllib.request

from scripts.ruleset_diagnostics import classify
from scripts.samrad_archive_writer import REPOSITORY, RULE_ID

URL = "https://api.github.com/repos/" + REPOSITORY + "/rulesets/" + str(RULE_ID)
LIMIT = 64 * 1024


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def main():
    if any(os.environ.get(k) != v for k, v in {
        "GITHUB_REPOSITORY": REPOSITORY, "GITHUB_REF": "refs/heads/main",
        "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_ACTOR": "dahlinrobert-lgtm", "GITHUB_TRIGGERING_ACTOR": "dahlinrobert-lgtm",
    }.items()):
        raise SystemExit("HOLD: unexpected dispatch scope")
    token = os.environ.pop("SYNTHETIC_GITHUB_TOKEN", "")
    if not token:
        raise SystemExit("HOLD: missing isolated job token")
    req = urllib.request.Request(URL, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "User-Agent": "Skogssikt-synthetic-qualification",
    })
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=15) as result:
            if result.status != 200 or result.geturl() != URL:
                raise SystemExit("HOLD: unexpected ruleset response")
            raw = result.read(LIMIT + 1)
    except urllib.error.HTTPError as error:
        print(json.dumps({"diagnostic": "http_error", "status_code": error.code,
                          "publication_authorized": False}))
        raise SystemExit(1) from None
    except (urllib.error.URLError, TimeoutError):
        raise SystemExit("HOLD: ruleset GET failed") from None
    if len(raw) > LIMIT:
        raise SystemExit("HOLD: ruleset response exceeds bound")
    try:
        metadata = json.loads(raw)
    except (ValueError, UnicodeError):
        raise SystemExit("HOLD: invalid ruleset JSON") from None
    print(json.dumps({"diagnostic": "complete", **classify(metadata)}, sort_keys=True))


if __name__ == "__main__":
    main()
