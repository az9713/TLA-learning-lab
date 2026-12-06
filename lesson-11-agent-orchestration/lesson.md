# Lesson 11 · Verified coding-agent orchestration

**Advanced TLA+ lab | 3–5 hours | Prerequisites: projects 09 and 10**

A coding agent is an unreliable distributed worker, not the authority that decides what ships. A successful run, a passing test, and a successful publication are three different events. This lesson makes those distinctions executable.

**Verification status:** SANY parsing and semantic analysis completed. All eight TLC configurations produced their expected outcomes at both documented bounds (16 experiments). The independent Python checker also has matching outcomes. Mathematical proofs remain hand-worked; no proof-assistant verification is claimed.

## 1. Starting point: your existing curriculum

Read-only source: [curriculum.json on main](https://github.com/az9713/tla-plus-learning-lab/blob/main/curriculum.json), Git blob `d3ea11cc1c8915d9a67099d72aa720a3172cd867`. The following mapping comes from the retrieved entries, not from assumptions about the project names.

| Project | Original protocol | Extension in this lesson |
|---|---|---|
| 09 · RetryQueue | Two workers, two claims, old tickets survive expiry; correct commit requires current authority. Broken mode admits stale tickets. Fair progress includes explicit failure. | Three attempts by default; every claim allocates a globally unique epoch within this job; a ticket survives expiration and even reuse of the same worker identity. Submission and publication are different operations. |
| 10 · LostAck | One message, two sends, lost acknowledgement; receiver checks durable `seen` and re-acknowledges duplicate messages. Data messages are not dropped. | Stable publication ID; sealed immutable revision; wire may also be dropped; receiver deduplicates publication effect; coordinator can finish `uncertain` if acknowledgements never arrive. |
| New · revision-specific verification | Neither original model establishes that evidence belongs to the artifact being published. | Asynchronous checker results indexed by revision. A superseded revision can still return a passing result. Seal requires a pass for the *current* revision, atomically freezing it. |

The original lessons' core insight survives: at-most-once **acceptance** is not at-most-once **execution**. A coding agent can run commands twice, create two artifacts and consume twice the compute even if the orchestrator accepts only one final outcome. Separate deduplication at each irreversible effect boundary is required.

### Objectives

By the end you should be able to (1) design an authority protocol with fencing, (2) distinguish revision identity from attempt identity and logical operation identity, (3) formulate inductive invariants for acceptance and publication, (4) derive conditional liveness from fairness and finite budgets, (5) interpret negative TLC traces, and (6) map each atomic action to a concrete implementation boundary in a coding-agent harness.

## 2. System and threat model

One logical coding task, two interchangeable workers A and B, one trusted coordinator, asynchronous verification service, one trusted publication receiver. Workers can stall, continue after expiry, retry, and return out of order. Verification can pass or fail and can complete after rework. Publication messages and acknowledgements can be lost. Workers cannot directly mutate the coordinator state, verification attestations, or publication receiver; a malicious worker bypassing the harness is outside the model.

**Model choices:** attempts and revisions are both represented by positive, non-repeating integers. Every submitted revision comes from exactly one ticket, consumed on submission. An attempt produces at most one candidate. The revision is an abstraction of an immutable artifact, not the mutable contents of a worktree. A job has only one publication intent. Real systems need distinct attempt epoch, commit/tree digest, verification-policy digest and publication ID. The toy model treats policy, base revision and target as constant and has no clock, crash recovery, Byzantine verifiers, concurrent jobs, artifact corruption, real Git remote, or cross-system transaction implementation.

### State and lifecycle

| Field | Meaning |
|---|---|
| `phase` | queued, running, review, publishing, done, failed, uncertain |
| `epoch` | Number of claims so far; strictly increasing on Claim |
| `tickets` | Outstanding worker/epoch pairs, including expired authority |
| `current` | Candidate revision, or 0 when absent |
| `pending`, `passed`, `rejected` | Sets of exact revision IDs; old evidence remains after Rework |
| `stale` | Monotone ghost variable recording whether any stale submit was accepted |
| `sealed` | Frozen publication revision, 0 until Seal |
| `sent`, `wire`, `ack` | Publication transmissions and single-slot channel state |
| `seen`, `effects`, `effectRev` | Durable receiver deduplication record, ghost effect count, revision of effect |

The phase diagram below is a coordinator state machine, not a timeline; checks may complete independently while in any active phase. After sealing, pending irrelevant checks are abandoned in the abstraction.

<div class="diagram"><svg viewBox="0 0 820 250" role="img" aria-label="Queued to running to review to publishing to done with retry and terminal failure branches">
<defs><marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#a9bedb"/></marker></defs>
<g fill="#162b45" stroke="#52799e" stroke-width="1.4"><rect x="18" y="60" width="115" height="44" rx="8"/><rect x="180" y="60" width="115" height="44" rx="8"/><rect x="342" y="60" width="115" height="44" rx="8"/><rect x="504" y="60" width="135" height="44" rx="8"/><rect x="690" y="60" width="110" height="44" rx="8"/><rect x="18" y="182" width="115" height="42" rx="8"/><rect x="514" y="182" width="115" height="42" rx="8"/></g>
<g font-size="14" text-anchor="middle" fill="#edf5ff"><text x="75" y="87">queued</text><text x="237" y="87">running</text><text x="399" y="87">review</text><text x="571" y="87">publishing</text><text x="745" y="87">done</text><text x="75" y="208">failed</text><text x="571" y="208">uncertain</text></g>
<g fill="none" stroke="#a9bedb" stroke-width="1.5" marker-end="url(#arr)"><path d="M133 82H180"/><path d="M295 82H342"/><path d="M457 82H504"/><path d="M639 82H690"/><path d="M75 104V182"/><path d="M237 60V24H75V60"/><path d="M399 104V144H100V104"/><path d="M571 104V182"/></g>
<g font-size="11" fill="#a9bedb" text-anchor="middle"><text x="155" y="72">Claim</text><text x="318" y="72">Submit</text><text x="481" y="72">Seal</text><text x="664" y="72">Ack</text><text x="147" y="17">Expire</text><text x="250" y="158">Rework</text><text x="113" y="139">GiveUp</text><text x="610" y="144">Exhaust</text></g></svg></div>

`done` = coordinator observed an acknowledgement for the one sealed intent. `failed` = generation budget exhausted before sealing, so no publication occurred. `uncertain` = publication budget exhausted; the receiver may have applied the effect zero or one time. It is emphatically not permission to create a new intent and try again blindly.

### Three different identities

| Identity | Example | Lifetime and purpose |
|---|---|---|
| Lease token | `(job-42, epoch=7, worker=A)` | Changes on every claim; proves current authority. Use monotonically increasing fencing tokens, not worker name alone. |
| Artifact identity | `(commit SHA, tree digest, base SHA, policy digest)` | Immutable; the verifier attests to precisely this object under a specific policy. |
| Publication ID | `job-42/release-intent-1` | Stable across retransmissions and recovery; receiver deduplicates on this ID and rejects conflicting payloads. |

Never key publication deduplication by attempt epoch or delivery sequence. Never key verification by job ID alone. The toy model can reuse epoch as revision because of the explicit one-artifact-per-attempt assumption; a production system generally cannot.

## 3. From protocol to TLA+

The module uses a single record variable `s` and `vars == <<s>>`. A record update `[s EXCEPT !.epoch = @ + 1]` preserves every field not listed; `@` denotes the old field value. A single TLA+ action is one abstract atomic transition. In implementation, it may require a transaction, compare-and-swap, or linearizable service operation.

`Spec == Init /\ [][Next]_vars` admits all legal transitions plus arbitrary stuttering. A finite sequence of actions is not a proof of eventual completion. `FairSpec` adds weak fairness (WF) on eight groups of actions, not on every action separately. Terminal `Finish` is an explicit self-loop so TLC's deadlock check can stay enabled. It is not counted as progress under WF.

### Critical transitions

**Claim/Expire/Submit:** Claim increments epoch, allocates one ticket. Expire invalidates authority by leaving `running`; the ticket remains in the set. `Authority(t)` requires running phase, ticket membership and matching epoch. There is implicitly exactly one owner per epoch because each Claim inserts exactly one worker/epoch pair. Submit atomically checks authority, consumes the ticket, sets current revision, and requests verification. An expired worker can still run; its result cannot become authoritative in the corrected model.

**Check/Rework/Seal:** Check records a result by revision, not job. Rework invalidates the candidate pointer but does not erase check history; a late result for the abandoned revision can arrive even during the next claim. Seal atomically requires current revision in passed and freezes that same revision. No action changes current/sealed after Seal. Rework is nondeterministically allowed even after a pass, representing changed requirements or a supervisor requesting another candidate.

**Send/Apply/Drop/LoseAck/ObserveAck/Exhaust:** Each Send consumes one budget unit. Apply consumes wire and generates an acknowledgement whether or not it is a duplicate. In the correct mode, `seen` prevents a second external effect. The effect and durable receiver record are one atomic transition. Drop consumes wire without effect; LoseAck removes knowledge without undoing the effect. ObserveAck terminates successfully; Exhaust terminates with uncertainty. This deliberately models only one immutable publication ID, so `seen` can be Boolean.

### Safety specification

| Invariant | Meaning | Failure detected |
|---|---|---|
| `NoStale` | No accepted submission ever lacked current authority | Late old ticket accepted after a new claim |
| `RevisionGate` | Nonzero sealed revision is current and in passed | Publishing a newer unverified revision using older evidence |
| `AtMostOne` | effects ≤ 1 | Repeated effect after lost acknowledgement |
| `EffectAuthorized` | Any effect matches a nonzero sealed and verified revision | Unauthorized external publication |
| `AckSound` | ACK or done implies exactly one recorded effect | False success or duplicated effect |
| `SeenSound` | Durable seen iff an effect exists | Divergence of dedup record and effect |
| `Structural` | Type-adjacent consistency of lifecycle, sets, channel and counters | Corrupt state transitions |

`TypeOK` additionally restricts all field domains. The three broken safety configurations each isolate one primary invariant, instead of letting another invariant mask the intended counterexample. `Safety` is the conjunction of all seven invariants.

## 4. Safety argument: inductive strengthening

For corrected modes `ok` and `nofault`, prove an inductive strengthening J of `TypeOK /\ Safety` plus the following reachable-state facts. This is a paper proof outline for the abstract transition system, not a machine-checked TLAPS theorem.

- H1: Every epoch is claimed at most once; all tickets and requested revisions belong to claimed epochs. At most one ticket was created per epoch; if it has been submitted then it is absent forever. Every running state has its current epoch's ticket. Pending, passed and rejected are pairwise disjoint; every accepted revision is in exactly one of those sets (until no further checks are modeled, at which point pending remains recorded).
- H2: `current` is zero outside review and publication-related phases; if nonzero it was accepted with valid authority and is the current epoch. A sealed revision exists iff the phase is publishing, done or uncertain. From the first seal onward current and sealed are equal and immutable; passed contains the sealed revision forever.
- H3: Before Seal all publication fields remain at initialization values. After Seal, `wire` and `ack` cannot both hold; each Send creates at most one wire copy; each Apply/Drop consumes a copy. `effects ≤ sent`, `seen ⇔ effects = 1`, `effectRev = sealed` if seen and `effectRev = 0` otherwise. `ack ⇒ seen`, and done implies ack. Failure before Seal has no effect.

**Base:** Init establishes all fields in their declared types. No tickets, revisions, effects or acknowledgement exist, so all implication premises about authority, seal and delivery are false. H1–H3 and all invariants hold.

**Inductive step:** Assume J in the pre-state. For each action:

| Action | Preservation argument |
|---|---|
| Claim | Only from queued, epoch increases by one below the bound; new ticket is unique and current is still zero. No publication state changes. |
| Expire | Leaves running, retains tickets, does not create an accepted revision. No old ticket can match a later epoch. |
| Submit | Current ticket is unique by H1 and must match current epoch. Consume it and insert its revision into pending, which is fresh by H1. The stale flag remains false. Sets remain disjoint. |
| Check | Removes a pending revision and inserts it into exactly one result set. The result is never transferred to another revision. Active-phase restriction prevents post-seal changes. |
| Rework | Clears current without changing history or epoch. Only a new Claim can return to running. |
| Seal | Requires review and current ∈ passed. Sets sealed=current atomically, leaves active phases permanently, and preserves exact evidence. |
| GiveUp | Only queued at exhausted generation budget, hence no publication started. |
| Send | Only publishing with no outstanding wire/ack; sent increases within bound, wire becomes true. |
| Apply | Consumes one wire. If unseen, changes effects from 0 to 1 and sets seen; otherwise preserves 1. Records sealed revision and sets ack; H2 implies verified revision. |
| Drop / LoseAck | Removes only the transport copy or acknowledgement. No durable receiver state or authorization is revoked. |
| ObserveAck | Guard and H3 imply exactly one effect; terminal state is done. |
| Exhaust / Finish / stutter | Exhaust only at budget with no wire/ack; preserves receiver truth. Finish and stuttering preserve all fields. |

Thus `Init ⇒ J` and `J /\ Next ⇒ J'` (also `J /\ UNCHANGED vars ⇒ J'`); temporal induction gives `Spec ⇒ []J ⇒ []Safety`. This proof depends on abstract atomicity, the trusted service boundary and no token wrap. A finite TLC run is a separate validation step, not a substitute for induction over arbitrary positive bounds.

## 5. Liveness: termination is not successful completion

Define `Terminal ≜ phase ∈ {done, failed, uncertain}`. Two temporal claims are intentionally distinct:

- `Progress ≜ <>Terminal` (every behavior eventually reaches a terminal outcome).
- `Success ≜ <>(phase = "done")` (coordinator eventually knows publication succeeded).

Weak fairness of an action A means that if a non-stuttering A remains continuously enabled, it cannot be postponed forever. Fairness of `RunResolve = Expire ∨ SubmitAny` does **not** require any particular worker to submit successfully. Similarly, fairness of delivery-or-drop does not guarantee delivery, and fairness of acknowledgement-or-loss does not guarantee acknowledgement.

### Bounded termination theorem

Let A=MaxAttempts and S=MaxSends, positive finite integers. Each nonstuttering behavior has at most A claims, A running resolutions, A checks, A reworks, one Seal, one GiveUp, S sends, S wire resolutions, S acknowledgement resolutions, one Exhaust. Consequently at most `4A + 3S + 3` nonstuttering transitions occur (a deliberately loose upper bound). This argument applies to the corrected model; it does not require a particular scheduling order. The bound is on abstract transitions, not wall-clock time.

Suppose an infinite fair behavior never reaches Terminal. The finite event bound implies it must eventually stutter forever at a nonterminal state. But in every such reachable state a fair nonstuttering action group is enabled:

| Phase | Continuously enabled group if the state stays fixed |
|---|---|
| queued | ClaimAny if epoch < A, otherwise GiveUp |
| running | RunResolve (Expire, or the current ticket's Submit) |
| review | ReviewResolve (Rework always possible in `ok`); in `nofault`, CheckAny until current passes, then Seal |
| publishing, no wire and no ack | SendOrFinish (Send if budget remains; Exhaust otherwise) |
| publishing, wire | DeliverOrDrop |
| publishing, ack | AckOrLose |

This contradicts its WF clause. Therefore `FairSpec ⇒ Progress` in the corrected modes. Terminal states are absorbing modulo stutter. The proof shows exactly why disabling retries or omitting GiveUp can break progress; and why adding fairness to a disjunction cannot force one favored branch.

### Stronger theorem under explicit assumptions

In `nofault`, Expire, Rework, Drop, LoseAck and failed Check are disabled. By H1, the first claim has a valid submit enabled. Fairness forces Claim → Submit → passing Check → Seal → Send → Apply → ObserveAck. Since A,S≥1, GiveUp and Exhaust cannot be reached along this path. Thus `FairSpec ∧ Mode=nofault ⇒ Success`. This is a deliberately idealized availability assumption, not a claim that a real coding agent always produces correct code. In `ok`, all A attempts can expire, or all S messages/acks can be lost, even under weak fairness. A terminal failure/uncertainty is fair and falsifies Success.

The practical interpretation: a deadline, timeout, bounded retry budget and reconciliation process can guarantee an outcome classification if their scheduling assumptions hold; they do not guarantee that an impossible coding task succeeds.

## 6. Model checking laboratory

To reproduce the checks, use an existing Java 11+ runtime and obtain `tla2tools.jar` from [official TLA+ releases](https://github.com/tlaplus/tlaplus/releases/). The [official CLI instructions](https://github.com/tlaplus/tlaplus/blob/master/USE.md) describe running TLC and SANY. Clone or download the complete learning-lab repository. Open this lesson directory in a terminal:

```sh
python check_model.py
python check_model.py --attempts 4 --sends 3 --output results/mirror-expanded.json
python run_tlc.py PATH_TO/tla2tools.jar --expanded
```

For individual runs, change to `models/`:

```sh
java -cp ../tla2tools.jar tla2sany.SANY AgentOrchestration.tla
java -cp ../tla2tools.jar tlc2.TLC -workers 1 -config safe.cfg AgentOrchestration.tla
java -cp ../tla2tools.jar tlc2.TLC -workers 1 -config live.cfg AgentOrchestration.tla
java -cp ../tla2tools.jar tlc2.TLC -workers 1 -config broken-gate.cfg AgentOrchestration.tla
```

The negative cases deliberately return violations. `run_tlc.py` captures actual exit codes and full logs, distinguishing expected named violations from syntax errors, tool errors and unexpected results. Default timeout is 180 seconds per case, configurable with `--timeout`. Do not disable deadlock checking. No symmetry reduction or state constraints are used. TLC's exact generated-state counts can differ from the mirror; this is not a claim of TLC equivalence.

### Actual vs expected results

All eight configurations use A,B workers, 3 attempts and 2 sends by default. The expanded experiment sets 4 attempts and 3 sends. Both the independent mirror and TLC were run at both bounds. A counterexample is the expected successful outcome for the five negative configurations; it is not a parser or tool failure.

<!-- RESULTS -->

<!-- TLC_PROVENANCE -->

The independent Python program enumerates all reachable states using BFS and records shortest witnesses for each violated invariant. It checks for explicit deadlocks and uses Kahn's topological algorithm to establish the non-stuttering graph is a DAG for each explored mode and bound. Any infinite behavior then eventually stutters; a stuttering suffix is fair iff none of the WF groups has a nonstuttering transition enabled. The temporal checker applies this criterion only when the graph is acyclic. The targets are absorbing. This constitutes a complete check of those temporal claims for the **mirror's finite graph**, not an interpretation of TLA+ syntax. Full JSON contains state-by-state traces, counts and phase distributions. No dependencies outside Python standard library.

### Shortest mirror witnesses at default bounds

<!-- TRACES -->

A useful diagnostic distinction: the first broken gate witness fails at Seal, before any irreversible effect. The mirror also found EffectAuthorized violations in that mode. Broken dedup violates both AtMostOne and AckSound. Broken stale isolates NoStale even if a valid check later passes on the wrong candidate. These are different requirements; none implies all the others.

## 7. Worked exercises (try first, then reveal)

<details><summary>1 · Same worker, old lease: construct a counterexample to owner-only fencing.</summary>

Claim A at epoch 1, expire, claim A at epoch 2, receive the original ticket (A,1). Owner-only fencing sees A in both cases. The repair checks the monotonic epoch *and* worker identity/current phase atomically. The actual shortest broken-stale trace uses this same-worker reuse. To expand the model to an explicit owner field, maintain `running ⇒ ∃! t ∈ tickets : t = (owner,epoch)` and clear owner on leaving running. Compare epoch-only with worker/epoch under a model in which a worker can forge another ticket: the trust assumption must be strengthened or a signed capability introduced.
</details>

<details><summary>2 · Late verification: does clearing passed on Rework fix a job-level boolean gate?</summary>

No. Claim 1, Submit 1, Rework before Check 1, Claim 2, Submit 2, delayed Check(1,TRUE), then Seal. Clearing the job-level flag earlier does not prevent a delayed result setting it again. Check exact revision at the publication boundary. Experiment: in `broken-gate`, find a witness with Check(1,TRUE) occurring after Submit 2; the shortest witness in the logs happens earlier but this alternative is legal. In the corrected model, Seal remains disabled until Check(2,TRUE). A policy change also needs a new verification identity even if revision bytes do not change.
</details>

<details><summary>3 · Lost ACK: prove why `uncertain` cannot mean "publication did not happen".</summary>

After a successful Seal: Send, Apply, LoseAck, Send, Apply, LoseAck, Exhaust. In corrected mode effects=1, seen=TRUE, ack=FALSE. Another trace Send, Drop, Send, Drop, Exhaust gives effects=0 with the same sender-visible state. Neither absence of ACK nor exhausted budget reveals receiver truth. Query the durable receiver by the *original* intent ID. If retrying beyond the modeled budget, use that ID and the identical payload; do not manufacture a new intent.
</details>

<details><summary>4 · Crash consistency: split Apply into effect and write-seen.</summary>

Add a crash action between the two writes. If the receiver performs the effect first, crashes, and loses volatile `seen`, a later retransmission repeats the effect. If it writes seen first and crashes before effect, a duplicate may ACK an effect that never happened. The repair is a single transaction if effect and record live in one transactional store; otherwise require a downstream idempotency contract, an atomic conditional effect, or an explicit reconciliation protocol. A transactional outbox by itself ensures durable dispatch, not exactly-once external effects. Add invariant `seen ⇔ effects=1` and observe which split fails first. A true durable recovery model needs explicit persistent and volatile state.
</details>

<details><summary>5 · Fairness: why is WF(Next) not a suitable general replacement for per-stage fairness?</summary>

In this particular finite-event model, WF(Next) alone is sufficient for terminal progress because all nonterminal states enable some nonstuttering action and the graph has no nonstuttering cycles. In a future model with unbounded heartbeats or arbitrary renewals, unrelated Next actions could run forever while an important stage starves. Per-group fairness is a more explicit scheduling contract, but can also be insufficient when an action is only intermittently enabled. Strong fairness (SF) requires eventual execution if enabled infinitely often; it is a stronger environmental assumption, not something the model checker manufactures. Test the current model with `unfair.cfg` and then replace all fairness clauses by WF_vars(Next); reason before running TLC.
</details>

<details><summary>6 · Model extension: multiple revisions per attempt and multiple required checks.</summary>

Introduce `revCounter`, immutable revision IDs, and `Required ⊆ CheckKinds` as a finite constant. A verifier result should be keyed by `(revision, policy, kind)` and carry a status, e.g. a relation `pass ⊆ Revs × Policies × CheckKinds`. Gate: `∀ k ∈ Required : ⟨current, currentPolicy, k⟩ ∈ pass`. Rework allocates a new revision; an attempt can submit several versions only if the phase protocol explicitly permits it. A mutable policy must be snapshotted at Seal or changed under a compare-and-swap. Extend the ghost history to record which policy and evidence snapshot authorized each publication. Make the invariant fail by changing the policy after all checks pass but before Seal. Recheck the finite-event argument: a new revision limit is needed if agents can generate endlessly within an attempt.
</details>

<details><summary>7 · Stronger completion claims: show a fair failure and derive a realistic conditional theorem.</summary>

Run `overclaim.cfg`: every Claim can be followed by Expire, then GiveUp, an infinite terminal stutter. All WF conditions hold. An eventual-success theorem requires additional assumptions, e.g. at least one acceptable candidate arrives before generation budget exhaustion, policy permits sealing it instead of rework, and at least one delivery and observed acknowledgement occur before send budget exhaustion. Fairness alone implies none of those conditions. To express realistic conditional progress, model a fault budget or a stabilization point with sufficient retries remaining, then prove the new theorem. `success.cfg` checks the simplest no-fault special case.
</details>

## 8. Production mapping: from specification to a solo software factory

Treat the orchestration layer as a small deterministic trusted kernel around probabilistic coding agents. The worker may be Claude Code, Codex, or another agent; its output cannot be its own acceptance certificate. Use isolated worktrees or ephemeral environments, read-only artifact storage, a trusted verifier and a privileged publisher. Reserve write-to-main credentials for the publisher.

| Abstract action | Suggested harness implementation | Atomicity / failure obligation |
|---|---|---|
| Claim | DB row transaction or CAS increments epoch, assigns worker, lease deadline; returns ticket | No two authoritative grants for one epoch; use DB/server time for expiry. |
| Expire | Compare-and-swap on phase and epoch after deadline | Does not kill remote process. Cancel best-effort; fence all authoritative writes. |
| Submit | Upload content-addressed artifact; conditional update running/epoch/worker/deadline; enqueue verification via transactional outbox | Immutable artifact, check-and-write atomically; a stale upload may exist but never advances pointer. |
| Check | Isolated CI runner checks exact artifact digest, policy, base and environment; durable authenticated attestation | No mutable branch-name-only evidence; tests from trusted policy, not agent-edited checks alone. |
| Rework | Invalidate current candidate; preserve old attestations for audit | CAS phase/version; stale results indexed independently. |
| Seal | Transaction locks job, verifies all required attestations against current artifact and policy, writes immutable intent and outbox entry | Avoid check-to-use race; intent cannot be silently changed. |
| Send | Outbox worker sends same publication ID and payload | At-least-once retries permitted; attempt count separate from idempotency key. |
| Apply | Receiver performs conditional atomic publication and dedup | Must enforce actual target's contract. Re-ack duplicates; reject payload conflicts. |
| ObserveAck | Authenticate receipt and match publication ID, payload and receiver outcome; CAS to done | A transport HTTP 200 alone is insufficient proof of durable effect. |
| Exhaust | Mark uncertain; reconciliation probes original ID | Don't start fresh release automatically; record evidence and alert operator. |

### Implementation sketch (PostgreSQL-style pseudocode)

```sql
-- Submit: the lease check and authoritative pointer update are one operation.
UPDATE jobs SET phase='review', current_digest=:digest
WHERE job_id=:job AND phase='running' AND epoch=:epoch
  AND owner=:worker AND lease_expires_at > clock_timestamp();
-- Require rowcount=1; insert verify outbox in the SAME transaction.
-- Expiry is evaluated at the DB decision point; define lease semantics precisely.

-- Seal: under a transaction with the job/policy row locked:
-- assert phase == review and current_digest == candidate_digest
-- assert all RequiredChecks have a trusted pass for
-- (candidate_digest, base_sha, policy_digest, environment_digest)
-- insert immutable publication_intent(job_id, intent_id, payload_digest, ...)
-- enforce UNIQUE(job_id) for the one-intent-per-job abstraction
-- update phase='publishing'; insert dispatch outbox; commit.
```

A real Git target may not offer a general idempotency-key API. One option is conditional ref update against the expected old commit (compare-and-swap), combined with a durable intent ledger and reconciliation against the exact desired commit. For a real protected main branch, verify the *actual merge candidate* with required checks, enforce expected base/head and permissions, and let the trusted merge mechanism make the atomic ref decision. A ref update and a separate ledger transaction do not become atomic by naming them one TLA+ action. If an external operation is not intrinsically idempotent or queryable, keep its uncertainty visible and expand the model before claiming exactly-once semantics. For example, notification emails or cloud deployments need their own deduplication boundaries.

### Event schema and fault injection

Log append-only events with `job_id`, `event_id`, monotonic job version, epoch, worker, candidate digest, verification policy digest, intent ID, attempt number, observed outcome and timestamp. Never infer authorization from event order alone when events originate on different hosts. Replay a causally ordered stream against the modeled transition rules; use durable state as the source of truth and traces to audit it.

| Fault test | Expected assertion |
|---|---|
| Pause worker A, expire its lease, reassign A/B, resume first process | Old submission rejected by epoch CAS. |
| Delay CI pass for revision 1 until revision 2 is current | Seal rejects stale evidence. |
| Mutate candidate between checks and Seal | CAS or digest check prevents mismatched publication. |
| Drop response after receiver commits, resend same intent | Exactly one effect; duplicate returns original receipt. |
| Drop all sends or all acknowledgements | Coordinator becomes uncertain, no blind new intent. |
| Crash between outbox insert and dispatch, restart | Durable dispatch resumes with same ID. |
| Race target base change against publish | Conditional target operation rejects; no silent change of candidate. |

Run these fault injections in an isolated sandbox, not against production. Compare harness traces with the model. Model checking of the abstract protocol alone cannot establish that the implementation refines it; build a refinement map from durable database rows, authoritative artifact digests and receiver records to `s`, then prove or test each concrete transaction is a modeled step or stutter.

## 9. Unknown unknowns: where to extend next

The model makes one job and one publication intent finite. The next high-value research challenge is compositional verification of a coding-agent factory: many tasks, a DAG of dependencies, cancellation, multiple shared targets, and resource constraints. Model the parent/child handoff so downstream verification is invalidated when upstream artifacts change. Separate proof of authorization from proof of artifact correctness; passing tests establishes evidence under a policy, not semantic correctness of arbitrary code. Introduce untrusted worker behavior and make publishing credentials inaccessible to workers; otherwise an agent can bypass every modeled gate. Add policy versioning, verifier identity, and crash/recovery, then prove a refinement to this simpler model where possible.

A practical capstone: implement a minimal coordinator with SQLite or PostgreSQL, isolated worktrees, a fake receiver with durable idempotency records and fault injection. First reproduce all three negative traces in the real harness. Then repair them and replay the same tests. Finally write a second model with durable vs volatile state, multiple jobs and a target CAS. This is a stronger foundation for an agent orchestration framework than a more elaborate prompting framework alone.

## 10. Source appendix and reproducibility

The following module, configurations, checkers and result records are embedded so this HTML remains usable offline. Download links point to the authoritative source files in this repository. The escaped source blocks are inserted after Markdown rendering so their whitespace and indentation remain intact. Raw TLC logs are retained by the runner and uploaded as CI artifacts; the published JSON records contain source hashes and outcomes without local machine paths.

<!-- SOURCES -->
