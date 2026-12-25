# skogssikt-snapshot-qualification

Isolated **synthetic-only** Samråd archive transport qualification. No production
snapshot, private data, real provider fetch, production credentials or source
access. This is not a production archive or service.

- Repository: dahlinrobert-lgtm/skogssikt-snapshot-qualification
- Exact archive ref: refs/heads/samrad-synthetic-history
- Synthetic seed: 0223ed43f5b184755cceb2a769a9f284117ecccd
- Owner ruleset: 30521639 Protect-synthetic-history, active, exact ref,
  no bypass, deletion/non_fast_forward; read-only metadata verified.
- Workflow: manual only; owner confirmation SAMRAD-REMOTE-SYNTHETIC-ONCE.
  One run, no retry, ubuntu-24.04, five-minute bound, no installs.
  Job contents:write only in this test repo; no persisted checkout credentials.
  Token not passed to local rehearsal step. HTTPS auth only for exact test
  repository URL, redirects disabled, runtime ruleset reads with token and
  fail-closed exact shape; if endpoint/privileges unqualified, stop.
- Two synthetic forward appends, one ordinary stale push expected to reject,
  one bounded replan, no force/deletion, no main writes by job. Independent
  fresh reader clones and local SQLite intent/receipt chain; log synthetic
  receipt bytes and anchors before/after writes for later independent review.
- Local logs are not an independently durable authenticated anchor store.
  Stale push rejection may be client-side; no effective server denial proof.
  No production identity/permission or immutable receipt store qualification.
  If failure after any push, preserve branch/log/receipt evidence and HOLD;
  never retry, reset, delete or manually fill missing observations.

Copied public guard code at Skog main 55ec091b98d7b0175822a1285eb132ca63376ce7:
custody 326789cc18683754e7e77a4d0dce2f707db23d02 and ledger
c0d7bd9aa50eab4825c231275db474ae1b1abe46 unchanged. Writer adapted only
four constants (repository, rule ID/name and ref) from
dcd8093bcc6db9985e0a6bdac96d74e54ed2000c; receipt source ID changed to
synthetic.samrad from 0f0e21217b609cfa3ca622cc9837d884aef0b986.
No production credentials, data or other files copied. This deliberately
distinct synthetic profile does not validate production rights.

Local disposable file:// rehearsal passes same two-writer, two-receipt
protocol. Before dispatch require explicit owner execution approval, merged
reviewed workflow/pins, active exact rule, unchanged seed and zero run census.
Workflow attempt guard is not a global new-dispatch lock. Retire workflow after
one attempt; no automatic retry or cleanup of evidence.
