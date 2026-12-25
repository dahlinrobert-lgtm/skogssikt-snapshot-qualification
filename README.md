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


## Attempt 1 — HOLD before remote mutation (2026-12-25)

[Run 51853666069](https://github.com/dahlinrobert-lgtm/skogssikt-snapshot-qualification/actions/runs/51853666069), attempt 1, main 5e60e6824c54c8ee5b2671611886b2dedab410bc, job 160312156803 failure. Dispatch guard, pinned checkout and local rehearsal success (structured local PASS, 3 snapshots/2 receipts/1 stale rejection/1 replan). Remote step stopped in initial fetch_rule -> qualify_ruleset at writer line 29 with ValueError: unqualified history ruleset. HTTP response reached the JSON guard; exact differing field was not logged and must not be inferred. No remote genesis/intent/receipt emitted; archive ref remains seed 0223ed43f5b184755cceb2a769a9f284117ecccd, archive-only tree d87f2bce373d0fa705309ea3fdc40ee089ed278f exactly unchanged. Main and Skog production history c317e0c953b3cc877ea6b668e19b912c1d47a4bb unchanged by the run; owner-side read-only rule metadata still active exact rule/no bypass. One run observed, no retry. Local PASS must not be counted as remote qualification.

Retire the failed manual workflow, retain code/run/seed/rules. Add offline redacted shape classifier: 8/8 local tests and compile PASS; field classifications only (missing/type/value/shape/match), no raw metadata or auth decision. The original strict ruleset guard is unchanged. Next proposed separately owner-approved new manual diagnostic: same isolated job identity permission profile (contents:write solely to reproduce original API identity), only one bounded GET of this fixed ruleset endpoint, no Git push/fetch/clone, no data change, no installs, sanitized classifications only. No diagnostic workflow is active in this PR. If identity cannot establish expected metadata, HOLD; do not broaden permissions or bypass. New remote write experiment requires separate approval after review, never rerun the failed run. No production permission or source access, additional cost, force/deletion probe or authentication assumption.


## Owner-approved diagnostic only (2026-12-25)

PR #2 merged 217560cae04c31af589d62ec27529eb49d0fb2d8, write workflow absent, seed unchanged, failed attempt 51853666069 remains sole run. Owner authorized one bounded diagnostic, manual only, max three minutes, confirmation SAMRAD-RULESET-DIAGNOSTIC-ONCE; same test repo job contents:write identity profile to reproduce original metadata response, but code executes only one fixed ruleset GET (15s request/30s step bounds), no push, source fetch, archive write, rules/config mutation, install, extra resource or retry. Pinned sparse read-only checkout with credentials not persisted; five code object pins; 8/8 local classifier tests and compile PASS. No raw fields or tokens in diagnostic output, only field classification and guard HOLD/shape_match_only, publication_authorized=false. API response body bound 64 KiB, redirects rejected, no retry. Exact failed guard remains unchanged. One-shot attempt guard not global new-dispatch lock; owner must verify fresh seed/rule/run census and start once after merge. Retire diagnostic after result. Actual remote transport remains separately gated.


## Diagnostic PASS, strict rule HOLD; split evidence candidate (2026-12-25)

[Run 51855371254](https://github.com/dahlinrobert-lgtm/skogssikt-snapshot-qualification/actions/runs/51855371254), attempt 1, main 0b307eb30de153ae11c56435acb9a178a93007b0, job 160317663881 success. Run interval 12 s, all six steps success; contents: write, 8/8 tests, one diagnostic GET complete. Action-runtime `bypass_actors` missing; other nine classified fields match, including current_user_can_bypass=never, id/name/source/target/conditions/rules/enforcement/source_type; strict guard HOLD/publication_authorized=false. Owner connector read still returns explicit empty bypass list, exact active rule 30521639, current user never. Official [GitHub REST rules docs](https://docs.github.com/en/rest/repos/rules#get-a-repository-ruleset) document omission of bypass_actors when requester lacks ruleset write access. Do not equate omission with empty list or elevate token. Exactly two runs total, no mutation: synthetic seed 0223ed43f5b184755cceb2a769a9f284117ecccd, production seed c317e0c953b3cc877ea6b668e19b912c1d47a4bb unchanged. Retire only diagnostic workflow.

New offline synthetic-profile split evidence adapter: strict existing guard applied to independently retrieved owner view, restricted to exact fields plus node_id and updated_at; canonical digest pin, capture age <=2h explicit time, no future evidence, exact rule revision/node ID, runtime current-user never and all original required fields except bypass list match independently, exact two rules. Missing runtime list remains missing_unknown, not an empty assertion; any present contradictory list rejects. Owner metadata passed to original guard only as owner metadata, no mutation/forgery of runtime response. Requires independently authenticated fresh owner view and trusted pinned digest; no authentication acquisition, no production permission. Runtime updated_at/node_id visibility was not tested in diagnostic and remains unknown; missing or drift fails closed. 14 new + 8 earlier tests=22/22 PASS, compile PASS. Original strict guard unchanged. No writes, new workflow, new permission or retry. Next separately approve a *new* one-shot synthetic remote test using fresh independently pinned owner evidence, runtime view and matching revision every write; five minutes, two normal appends and one ordinary stale push, no force/deletion/installation/production data. Stop if evidence is stale/missing, rule drifts, seed or scope changed; no retry. Independent durable external anchor and production identity still unresolved.


## Paired-evidence remote candidate (2026-12-25)

PR #4 merged 7a73437b56c70e72518f06acbce364a596b5b72d, diagnostic dispatch retired; exact seed unchanged, two prior runs only. New candidate uses reviewed canonical owner evidence in evidence/owner-rule.json, captured via owner-side connected read at 2026-12-25T22:16:56.559Z; SHA-256 948d015ce57ebe5735fb315320db541ee2c359056ae21a8c5caa46727ac29c74. Max capture age 2 hours and exact ruleset node/revision/time/pins; fresh owner-side preflight before dispatch must also match. Evidence is not a signed independent durable attestation; a missing runtime bypass remains unknown, never inserted into runtime. Runtime current-user never and exact all other required metadata; missing revision/node/changed rule/stale proof stops before remote Git. Original strict guard unchanged, receives original owner view only after runtime paired check; refresh checks before each normal write and after final. No added permissions, same isolated test repo only. Local 22/22 classifier/split tests, local two-writer two-receipt rehearsal PASS, compile + workflow shape/all 12 blob pins PASS. Manual-only new workflow, max five minutes, owner/main/attempt/confirmation guard, token scoped to test repo, no persisted credential, no installation. Explicit separate owner execution approval required, one new dispatch only after merge/fresh evidence/census, no retry of old run. Two normal synthetic appends and one ordinary stale push; no force/delete, production or real source. Rule revision/node availability in actual runtime not yet observed; no server denial or durable external anchor or production identity claim. If expired, refresh evidence via separately reviewed update before dispatch; no blind retry or bypass.


## Paired-evidence remote PASS — retire dispatch (2026-12-25)

[Run 51856755756](https://github.com/dahlinrobert-lgtm/skogssikt-snapshot-qualification/actions/runs/51856755756), attempt 1, reviewed main af5a481802e57aa7ac66f980f3acfbc81bea30ad, job 160322108939: success, six steps successful, run interval 20 seconds (not a billing measurement). Remote structured PASS: 2 transitions, 2 receipts, 3 snapshots, 1 stale ordinary push rejection and 1 bounded replan. Four runtime paired-shape observations matched the pinned owner rule revision; runtime bypass list remains missing_unknown. Owner rule 30521639 remains active and explicit empty bypass. Exactly three runs observed total, no retry.

Independent post-run connector readback of Git objects, not solely the job's claims: seed 0223ed43f5b184755cceb2a769a9f284117ecccd -> 96a5bd14f48b88a7b88843070d81a1d2678c7f71 -> d0947a848748fb04024e58c2f0dea471b39e11d1 (single parent at each transition); final tree be74e781de921086578a5bf58b3bcca539c6a95c. Exact path/blob prefix retained at both transitions; 3/3 gzip readbacks independently verified Git blob SHA-1 and decompression; seed blob d078f59324a2966305cb422bc773c420faa62c43 104 bytes retained unchanged, two new 356-byte blobs 981c1cffb14f24885330d18605891e8068398463 and cba705c48b522bc5e6bbf299923014853116a0d2 match both receipt SHA-256 and length. Recomputed canonical receipt digests and linkage 2/2; genesis and event hash chain 4/4 independently recomputed from job receipts. Final anchor 9e02eae4f5c607e9a539381596c2791de2cbeabcc595be82c38030b6ca3b2757. No independent authenticated durable anchor store or signed receipt established; commit signatures absent. Stale rejection does not establish server-side rule denial. Production seed c317e0c953b3cc877ea6b668e19b912c1d47a4bb observed unchanged; production identity, permissions and real-source reconciliation not qualified. This is a bounded synthetic transport success only.

Remove only the manual paired qualification workflow; preserve evidence file, guard and all original tests, Git archive and run history, ruleset unchanged. No dispatch, retry, mutation of archive, production access, additional permission or new external resource. Next: document evidence in Skog after retirement; prioritize read-only/offline delta storage size/reconstruction comparison on already retained qualified history. Before any production writer activation, separately review production effective identity, independently durable authenticated anchor custody, real collector/source reconciliation, bounded canary and rollback. No production authorization follows from this PASS.
