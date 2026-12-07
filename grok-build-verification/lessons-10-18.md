---
cursor:
  subagentId: "bc-643db6ac-48ea-5ecb-b83b-287224f42995"
---

# Lessons 10–18 correctness

Checked only these lessons. Specs were parsed with SANY and model-checked with TLC 2.19 from the official TLA+ tools 1.7.4 JAR (`936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`). Lesson 10 used its three configurations. Lesson 11 used all eight configurations at both documented bounds (3 attempts / 2 sends, and 4 / 3). Lessons 12–18 used safe, broken, liveness, and unfair at both documented `Limit` values. Every run matched the lesson’s expected pass or named failure. Recorded distinct-state counts in the published verification JSON match these runs. No lesson module failed to parse. No checked safety or liveness claim failed.

## Lesson 10 · A message and a lost acknowledgement

**Wrong.** Narrative strengthening contradicts the formal invariant and does not prove `Safety`.

- Files: `/agent/repos/TLA-learning-lab/curriculum.json` (lesson `10-message`, `proof`); rendered in `/agent/repos/TLA-learning-lab/project-proposal.html` (section “Explain why the repair works”). The correct formula is in `/agent/repos/TLA-learning-lab/theory.json` (`10-message`, deduplication relationship) and is shown in the same HTML section immediately below the narrative.
- What is wrong: the narrative says a useful strengthening is `seen` iff `delivered = 1`. The formal box defines `J` as `TypeOK ∧ delivered = (IF seen THEN 1 ELSE 0)` and says that equation is inductive and implies `delivered ≤ 1`.
- Why: those are not the same formula. `seen ⇔ (delivered = 1)` does not imply `Safety` (`delivered ≤ 1`). The typed state `seen = FALSE`, `delivered = 2` satisfies the biconditional and `TypeOK` (`delivered ∈ 0..2`) and falsifies `Safety`. From that state, correct `Receive` sets `seen' = TRUE` and `delivered' = 3`, so `TypeOK` conjoined with the biconditional is not inductive. The `IF/ELSE` equation excludes that state, is what the preservation argument actually uses, and does imply `Safety`. Lesson 12 states this exact distinction for the same pattern and is right; lesson 10’s narrative names the weaker formula.

`/agent/repos/TLA-learning-lab/models/10-message/LostAck.tla` and its three configs are consistent with the rest of the lesson. SANY succeeded. Repaired safety and fair progress completed with 7 distinct states. The broken configuration violates `Safety` (6 distinct states on the error trace). The hand witness (send, receive, lose ack, send, broken receive to `delivered = 2`), the dedup explanation, and the fair behavior that delivers once but never keeps `ack` permanently all match the spec.

## Lesson 11 · Verified coding-agent orchestration

Clean. SANY succeeded. All eight configurations behaved as claimed at both bounds, including `NoStale`, `RevisionGate`, `AtMostOne`, unfair `Progress`, and `Success` versus the over-claim. The safety outline, the `4A + 3S + 3` event bound, and the worked traces that were checked against the module match `/agent/repos/TLA-learning-lab/lesson-11-agent-orchestration/models/AgentOrchestration.tla`.

## Lesson 12 · Crash recovery and durable deduplication

Clean. The inductive equation, the lexicographic crash rank, the volatile-cache witness, and all four configurations at `Limit` 1 and 2 match `/agent/repos/TLA-learning-lab/lessons/12-crash-recovery/CrashRecovery.tla`.

## Lesson 13 · Dependency graphs and stale downstream work

Clean. Provenance invariant, rank, stale-`builtB` witness, and all four configurations at `Limit` 2 and 3 match `/agent/repos/TLA-learning-lab/lessons/13-dependency-graphs/DependencyGraph.tla`.

## Lesson 14 · Merge races and compare-and-swap

Clean. Prefix-and-uniqueness strengthening, compare-and-swap witness, rank, and all four configurations at `Limit` 2 and 3 match `/agent/repos/TLA-learning-lab/lessons/14-merge-races/MergeRace.tla`.

## Lesson 15 · Verification quorums and intersecting evidence

Clean. Quorum `floor(n/2)+1`, intersection bound `2q − n`, non-equivocation argument, odd-`n` completion claim, and all four configurations at `Limit` 3 and 5 match `/agent/repos/TLA-learning-lab/lessons/15-verification-quorums/VerificationQuorum.tla`.

## Lesson 16 · Resource scheduling, capacity and starvation

Clean. Capacity guard, rank `2|W| + |R|`, one-shot versus recurring-fairness discussion, and all four configurations at `Limit` 2 and 3 match `/agent/repos/TLA-learning-lab/lessons/16-resource-scheduling/ResourceScheduler.tla`.

## Lesson 17 · Adaptive orchestration and policy epochs

Clean. The two quantifier gates, the seal witness missing `(2, unit)`, the bounded-update argument, and all four configurations at `Limit` 2 and 3 match `/agent/repos/TLA-learning-lab/lessons/17-adaptive-policies/AdaptivePolicy.tla`.

## Lesson 18 · Refinement from staged writes to an abstract counter

Clean. Successor versus the broken `0 → Limit` jump, the simulation obligation under the stated `J`, recurrence `□◇(committed = Limit)`, and all four configurations at `Limit` 2 and 3 match `/agent/repos/TLA-learning-lab/lessons/18-refinement/StagedCounter.tla`. TLC checks the monitor invariant, as the lesson says, not a parameterized TLAPS refinement theorem.

## Counts

| Severity | Count |
|---|---|
| wrong | 1 |
| misleading | 0 |
| minor | 0 |
