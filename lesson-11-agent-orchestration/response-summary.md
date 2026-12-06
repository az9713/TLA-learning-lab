# Lesson 11 — Formally verified coding-agent orchestration

This standalone extension builds on projects 09 (RetryQueue) and 10 (LostAck). Start with [the complete HTML lesson](lesson.html), then [the run instructions](README.md). The 20 original source-bundle files are stored individually in this directory, with their original Git blob hashes preserved. The original ZIP is redundant and is not tracked separately. References in the original materials to no repository writes describe the initial lesson creation, before this explicitly requested publication.

## Architecture

Three independent correctness boundaries:

1. Lease epoch — fenced authority to submit an artifact.
2. Immutable revision identity — verification must apply to the exact artifact sealed for publication.
3. Stable publication intent ID — receiver-side durable deduplication across retries and lost acknowledgements.

The safety invariants are NoStale, RevisionGate, AtMostOne, EffectAuthorized, AckSound, SeenSound and Structural. The proof follows Init => J, J and Next => J', and Spec => always J => always Safety. Under fair scheduling and finite attempt and send budgets the model reaches Done, Failed or Uncertain. Success is guaranteed only in the fault-free configuration. The derived bound on non-stuttering transitions is 4A + 3S + 3, not a wall-clock bound.

## Actual verification

| Configuration | Expected | Independent checker (both bounds) |
|---|---|---|
| safe | Pass | Pass |
| live | Pass | Pass |
| broken-stale | Counterexample | Found |
| broken-gate | Counterexample | Found |
| broken-dup | Counterexample | Found |
| unfair | Liveness violation | Found |
| success | Pass | Pass |
| overclaim | Liveness violation | Found |

All 16 expected outcomes matched across 3 attempts/2 sends and 4 attempts/3 sends. No unexpected deadlocks. Distinct reachable states for the two bounds respectively: correct 870/5306; stale 1484/11806; gate 1150/8146; duplicate 994/7178; fault-free 9/9.

**TLC/SANY not run.** These results are from an independent exhaustive Python mirror, not TLC. Java was available but the TLC JAR could not be obtained in the original environment. See [default results](results/mirror.json), [expanded results](results/mirror-expanded.json), and [TLC status](results/tlc-status.txt).

## Example counterexample: stale verification

Claim A epoch 1; submit revision 1; verify revision 1; rework; claim A epoch 2; submit revision 2; seal revision 2 using revision 1's evidence. The broken gate tests whether *any* revision passed. The corrected gate tests whether the current immutable revision passed and atomically seals it.

## Harness mapping

Claim and Expire: transactional leases and compare-and-swap. Submit: fenced immutable Git artifact acceptance. Check: revision-specific CI. Rework: candidate invalidation. Seal: atomic acceptance and publication intent. Send: durable outbox. Apply: idempotent receiver or conditional target update. ObserveAck: receipt reconciliation. Exhaust: explicit uncertainty and escalation.

## Reproduce

    python check_model.py
    python check_model.py --attempts 4 --sends 3 --output results/mirror-expanded.json
    python run_tlc.py tla2tools.jar

Obtain the JAR from https://github.com/tlaplus/tlaplus/releases/. The HTML builder uses Mistune. The original HTML's embedded Python listing has a Markdown-rendering indentation defect; use the authoritative [standalone checker](check_model.py), which was preserved byte-for-byte. The original HTML is retained unchanged.

## Next lessons

CrashRecovery, AgentDAG, MergeRace, VerificationQuorum, ResourceScheduler, AdaptiveHarness, and Refinement. The long-term direction is a formally specified software factory whose evolving orchestration policies preserve the authority and publication invariants, even while individual coding agents remain probabilistic.
