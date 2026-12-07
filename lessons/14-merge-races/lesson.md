# Lesson 14 · Merge races and compare-and-swap

**Prerequisites:** Lessons 11–13. **Time:** 4 hours. **Objective:** explain the linearization point at which a concurrent publication becomes accepted, and prevent lost updates.

## 1. Step zero: overwrite an accepted update

Two writers A and B read an empty target. A prepares [A]; B independently prepares [B]. Accept A, then accept B without comparing its base to the current target. The target becomes [B], although the accepted set is {A,B}.

In the supplied numeric model use writers 1 and 2:

~~~
Read(1), Read(2), Commit(1), Commit(2)
head:      []      []       [1]        [2]
accepted:  {}      {}       {1}        {1,2}
~~~

The repaired Commit(2) is disabled after Commit(1). Refresh(2) reads [1], after which Commit(2) can publish [1,2]. These are hand-constructed witnesses, not claims about TLC's exact trace ordering.

## 2. State and abstraction

Writers = 1..Limit. head is a finite sequence of writer IDs. snapshot maps each writer to a sequence it observed. ready is the set that has read a target; accepted is the set whose update has been accepted. Each writer commits at most once.

A sequence stands for the ordered inclusion of accepted updates, not literal Git contents or commit hashes. Histories enumerates sequences of length at most Limit, keeping the type predicate finite. This model has no merge conflicts, deletion, force push, rollback, crash or dishonest writer. It studies whether acceptance preserves previously accepted work.

Read captures head. Refresh updates a stale snapshot. Commit atomically compares and writes in repaired mode; the broken mode omits the comparison. The compare and write must be one atomic operation. Two separate API calls do not implement that action.

## 3. The compare-and-swap relation

A conditional update from expected base b to candidate c has the relation:

~~~
CAS(b,c)(h,h′) ≜ (h = b) ∧ (h′ = c)
candidate(w) = Append(snapshot[w], w)
~~~

The successful CAS is the linearization point. Several writers may prepare concurrently, but successful conditional updates have an order consistent with head's evolution. Failed CAS attempts confer no acceptance.

The safety requirement is Members(head) = accepted. It checks both directions: no accepted writer disappears, and the current target does not contain an unaccepted writer.

## 4. Prove preservation, including bounded sequence types

A useful strengthening J includes TypeOK, Members(head) = accepted, absence of repeated IDs in head, and the fact that every snapshot is a prefix of head.

Init has empty sequences and sets. Read and Refresh copy head into one snapshot, preserving the prefix relation and leaving acceptance unchanged. For corrected Commit(w), snapshot[w] = head and w is not accepted. By J, w is not already in head. Appending w therefore preserves uniqueness, extends every old snapshot prefix, and changes both Members(head) and accepted by exactly {w}.

The new length remains at most Limit because the old head contains distinct accepted IDs and w was one of the remaining writers. This step supplies the fact needed to preserve the finite Histories type; simply asserting that type is not a proof.

Terminal stuttering preserves J. The broken Commit admits a stale prefix as its base and can discard the accepted suffix. The named Safety invariant exposes the loss while TypeOK still holds.

## 5. Liveness and retry

Progress is eventual accepted = Writers. Let U be the number of unaccepted writers. Let P count unread writers plus stale snapshots among ready, unaccepted writers. Use rank (U,P) in lexicographic order.

Commit decreases U, although it may make other snapshots stale. Read decreases P by resolving one unread writer with a fresh snapshot. Refresh decreases P by repairing one stale snapshot. Before completion there is a Read, Refresh or Commit enabled. Every non-stuttering step decreases the rank, so weak fairness of Next suffices in this finite one-commit-per-writer model.

This argument does not establish starvation freedom under an unbounded stream of new writers. A real retry loop may need backoff, admission control or a stronger scheduling contract. Fairness of “some system action happens” is generally insufficient for recurring clients.

## 6. Laboratory

Check two and three writers. First predict why two snapshots of the same old head are required to expose the defect. In the broken trace, locate the first accepted set that is not equal to the target's members. In the repaired graph, inspect the disabled commit and the Refresh that makes it possible.

unfair.cfg intentionally permits permanent initial stuttering. That temporal failure is separate from a lost-update invariant failure.

## 7. Exercises with worked answers

### Exercise 1 · Compare, then write

Replace the atomic Commit with CheckBase followed later by Write. Give a violating interleaving.

<details><summary>Worked answer</summary>

Both writers can check the empty base successfully; A writes [A], then B writes [B] using its earlier approval. A separate checked Boolean does not preserve the condition until use. Put compare-and-write in one transaction or use the target's conditional update primitive at the write itself.

</details>

### Exercise 2 · ABA

If a target can change from x to y and back to x, does value equality detect that intervening change?

<details><summary>Hint and worked answer</summary>

No. A stale expected value x matches again. The supplied append-only history cannot exhibit ABA. Add a monotonically increasing generation and compare (value,generation), or justify why intervening history is irrelevant. A content digest identifies bytes, while a version can identify an authority epoch.

</details>

### Exercise 3 · Which artifact was verified?

Suppose a candidate passed tests against its old base. Can Refresh silently transplant that evidence onto the new candidate?

<details><summary>Worked answer</summary>

No. A new merge candidate may have different behavior. Bind verification to the exact candidate and policy, as in Lesson 11, and rerun or prove a valid reuse rule after recomputing against the new base. This model preserves accepted updates; it does not verify the semantic correctness of the merged code.

</details>

### Exercise 4 · Why refresh needs a guard

Why require snapshot[w] ≠ head before Refresh?

<details><summary>Worked answer</summary>

It makes Refresh a non-stuttering repair step and supports the decreasing rank. A refresh of an already-current snapshot changes nothing; treating it as useful scheduler progress would be misleading. TLA+'s fairness operators distinguish non-stuttering action steps. Even with the unguarded action, a correct analysis must account for the unchanged step rather than counting it as rank decrease.

</details>

## 8. Implementation mapping and finish line

Map head to an authoritative target revision, snapshot to a captured expected revision, and Commit to a conditional ref update or database compare-and-swap. accepted is a ghost audit set; a real receipt log must reflect the atomic update's result, not a preflight check.

Finish when you can explain the linearization point, reproduce the lost update and repair, prove the prefix and uniqueness strengthening, and identify the boundary between publication safety and candidate verification. Lesson 15 examines how multiple verifiers can justify one candidate.
