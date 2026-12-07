---
cursor:
  subagentId: "bc-c0e5e276-8d84-5287-9a94-c159907b6455"
---

# Lessons 1–9 correctness

Checked only foundational lessons 1–9 (modules under `models/01-counter` through `models/09-retry`, lesson text in `curriculum.json` / `project-proposal.html`, and the matching derivations in `theory.json`). Lessons 10–18 and the Tutorial tab were not reviewed.

SANY (TLC 1.7.4, `tla2tools.jar` SHA-256 `936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`) parsed all nine modules. For each module, `safe.cfg` and `liveness.cfg` completed with no error, and `broken.cfg` failed on the invariant that configuration names. Published distinct-state counts in each lesson’s results table match those runs. Hand witnesses for lessons 1–8 match the TLC counterexamples. Lesson 9’s witness is a valid AtMostOne trace; TLC’s first trace commits the stale worker before the current owner, which the lesson already allows (“TLC may choose a different equivalent trace”).

## Issues

### 1. Bounded counter — misleading

- **Lesson:** 1, Bounded counter
- **Files:** `/agent/repos/TLA-learning-lab/curriculum.json` (explain, proof, witness, exercise 1); rendered copy in `/agent/repos/TLA-learning-lab/project-proposal.html` (lesson `lesson-01-counter`); spec `/agent/repos/TLA-learning-lab/models/01-counter/Counter.tla`; checks in `/agent/repos/TLA-learning-lab/models/01-counter/broken.cfg` and `safe.cfg`
- **What is wrong:** The lesson names the capacity predicate `WithinLimit`. The module and the TLC configurations define and check `Safety == n <= Max`. There is no operator `WithinLimit`.
- **Why:** The same lesson page says “WithinLimit is the separate requirement n ≤ Max”, the witness says “WithinLimit is false”, the repair proof concludes `Init ⇒ WithinLimit` and `WithinLimit ∧ [Next]_vars ⇒ WithinLimit'`, and exercise 1’s answer says the defect “violates WithinLimit, not TypeOK”. The embedded source, the formal note “J⇒Safety because Safety is n≤M”, and the results row “Expected Safety violation” all use `Safety`. TLC reports `Invariant Safety is violated` at `n = 3`. The capacity claim itself is right (type `n ∈ Nat` still holds; `n <= Max` does not), but the prose, proof, witness, and answer name an operator the spec does not define, and they contradict the name used everywhere else in the lesson.
- **Severity:** misleading

## Clean lessons

- Lesson 2, One traffic light: clean. `Safety` is green-only-after-red; the amber→green bug violates it; `[]<>(color = "red")` holds under `WF_vars(Next)`.
- Lesson 3, A lockable door: clean. `~(open /\ locked)` holds for the repaired actions; `<>open` needs `WF(Unlock)` and `SF(Open)`, and the weak-fairness counterexample in the proof exercise is a real behavior.
- Lesson 4, A one-item vending machine: clean. Repaired `Buy` preserves `stock + dispensed = 1`; the broken purchase reaches `(credit, stock, dispensed) = (0, 1, 1)`; `<>(dispensed = 1)` holds under weak fairness of `Insert` and `Buy`.
- Lesson 5, The last seat: clean. Repaired `Reserve` keeps `Cardinality(reserved) <= 1`; the broken guard reaches `{A, B}`; per-customer strong fairness, not fairness of the disjunction, is what rules out starving B.
- Lesson 6, A tiny FIFO queue: clean. Prefix `Safety` holds for `Head`/`Tail` and fails for the LIFO dequeue `<<A, B>>` → output `<<B>>`. The stated strengthening is what makes the prefix property inductive; the unreachable `q = <<B>>` example is type-correct and prefix-safe, and a correct dequeue from it is not.
- Lesson 7, Two toy wallets: clean. Bidirectional transfers preserve `a + b = 4` (five reachable pairs). Broken `TransferAB` yields `(2, 3)`. `<>(b = Total)` is checked only on `FairSpec` / `DrainNext`, which drops `TransferBA`; the lesson states that restriction, and the alternating AB/BA cycle really does stay fair without reaching `b = 4`.
- Lesson 8, Two people, one shared tool: clean. Repaired `Enter` keeps at most one `using` worker (8 states). The broken trace Check(A), Check(B), Enter(A), Enter(B) reaches two users. `Safety` alone is not inductive, as the unreachable `busy = FALSE` / A-using example shows. Recurrence of `using` holds under the stated strong fairness of `Check` and `Enter` and weak fairness of `Leave`.
- Lesson 9, Two-worker render queue with one retry: clean. Repaired `Safety` (`AtMostOne` and `NoStale`) holds on 15 states, and `<>(phase ∈ {"done", "failed"})` holds under the stated weak fairness. `broken.cfg` checks `AtMostOne` only and reports that violation, matching the diagnosis. The strengthening `J` does not by itself force a free worker at queued epoch 1; the proof exercise’s typed state is a real witness, and the liveness write-up supplies the missing reachability lemma.

## Counts

| Severity | Count |
| --- | --- |
| wrong | 0 |
| misleading | 1 |
| minor | 0 |
