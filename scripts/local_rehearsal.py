"""Same remote choreography against a disposable file:// bare repository."""
import gzip
import os
from pathlib import Path
import tempfile
from scripts.remote_rehearsal import run
from scripts.samrad_archive_custody import git
from scripts.samrad_archive_writer import REPOSITORY, REF, RULE_ID, RULE_NAME

def main():
    os.environ.update(GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_NOSYSTEM="1",
                      GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0")
    rule = {"id": RULE_ID, "name": RULE_NAME, "target": "branch", "source_type": "Repository",
            "source": REPOSITORY, "enforcement": "active",
            "conditions": {"ref_name": {"include": [REF], "exclude": []}}, "bypass_actors": [],
            "current_user_can_bypass": "never", "rules": [{"type": "deletion"}, {"type": "non_fast_forward"}]}
    with tempfile.TemporaryDirectory() as name:
        root = Path(name)
        bare, source = root / "test.git", root / "source"
        git(root, "init", "--bare", "-q", str(bare))
        git(bare, "config", "receive.denyNonFastForwards", "true")
        git(bare, "config", "receive.denyDeletes", "true")
        git(root, "init", "-q", str(source))
        git(source, "config", "user.name", "Synthetic")
        git(source, "config", "user.email", "synthetic@example.invalid")
        path = source / "data/samrad_snapshots/samrad_20000101T000000Z.json.gz"
        path.parent.mkdir(parents=True)
        path.write_bytes(gzip.compress(b'{"synthetic":true}', mtime=0))
        git(source, "add", ".")
        git(source, "commit", "-qm", "seed")
        seed = git(source, "rev-parse", "HEAD").decode().strip()
        git(source, "push", bare.as_uri(), seed + ":" + REF)
        run(root, bare.as_uri(), seed, rule)

if __name__ == "__main__":
    main()
