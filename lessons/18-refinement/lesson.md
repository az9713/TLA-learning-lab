# Lesson 18 · Refinement from staged writes to an abstract counter

**Prerequisites:** Lesson 01 and Lessons 11–17. **Time:** 4–5 hours. **Objective:** prove that a more detailed transition system implements an abstract behavior contract, including hidden steps and explicit progress assumptions.

## 1. Step zero: hide a preparation step

Return to the bounded counter with Limit = 2. Its visible cycle is 0 → 1 → 2 → 0. A concrete writer first prepares a value in a buffer, then publishes it.

Write this concrete execution:

~~~
(committed, buffer, phase)
(0,0,idle) →Prepare (0,1,prepared) →Publish (1,1,idle)
~~~

Now erase buffer and phase. The visible execution is 0 → 0 → 1: Prepare is a stuttering step under that observation. It should not be rejected merely because the implementation performs an extra internal operation.

For the deliberate defect, Prepare stores Limit when committed = 0. With Limit = 2 the visible sequence becomes 0 → 0 → 2. All values are within capacity, but the implementation skipped an abstract increment.

## 2. Specifications are sets of behaviors

Let ΣA be abstract states and ΣC concrete states. A refinement map f : ΣC → ΣA explains how concrete state is observed. Here f(c) = c.committed.

Define abstract transitions for positive M:

~~~
InitA(n) ≜ n = 0
NextA(n,m) ≜ (n < M ∧ m = n+1) ∨ (n = M ∧ m = 0)
SpecA ≜ InitA ∧ □[NextA]_n
~~~

Safety refinement requires f applied pointwise to every concrete behavior admitted by SpecC to yield a behavior admitted by SpecA:

~~~
f(Beh(SpecC)) ⊆ Beh(SpecA)
~~~

The brackets permit unchanged visible state. Refinement is not equality of source code, state spaces, execution speed or internal action names.

## 3. Concrete variables and the observation boundary

committed is the externally visible counter. buffer is a prepared value. phase is idle or prepared. previous is a ghost monitor storing the committed value immediately before the most recent Publish; it is not required as real implementation storage.

Prepare changes buffer and phase while preserving committed and previous. Publish atomically transfers buffer to committed, records the old committed value in previous, and returns to idle. The correct Successor operator increments below Limit and resets at Limit.

There are no concurrent writers, aborts, crashes or partial writes. An actual deployment must justify the atomic Publish and initialization assumptions. Lessons 12 and 14 provide the ingredients needed to extend the model to durability and concurrency.

## 4. Prove forward simulation

For every concrete initial state, committed = 0, so InitA(f(c)) holds. The action obligation is:

~~~
J(c) ∧ NextC(c,d) ⇒ [NextA](f(c),f(d))
~~~

Use J containing TypeOK, the monitor Safety predicate, and:

~~~
phase = prepared ⇒ buffer = Successor(committed)
~~~

Prepare preserves the visible value, so it maps to abstract stuttering and establishes the buffer relation. Publish starts in prepared phase; J makes the buffered value exactly Successor(committed), so it maps to a genuine abstract increment or reset. Concrete stuttering maps to abstract stuttering. Both actions preserve the type bounds and the monitor relation.

Together the initial and action obligations prove safety refinement for the corrected model under the stated assumptions. They are universal hand-worked obligations, not a TLAPS-checked proof.

The monitor Safety is AbstractPair(previous,committed), allowing equality, an increment or a reset. It records the last visible publication pair. TLC checks this finite monitor invariant. That check is useful evidence for the simulation argument; it is not being presented as an independently machine-checked, parameterized refinement theorem.

## 5. Why a capacity invariant is insufficient

The broken Prepare stores M directly when committed = 0. For M ≥ 2, Publish can make 0 → M. TypeOK still holds because M belongs to 0..M. Capacity also holds. But AbstractPair(0,M) is false, so the monitor reveals behavior disallowed by the abstract contract.

This is a stronger requirement than “the counter never overflows.” Refinement transfers every abstract safety property only after the behavioral inclusion is established; checking one convenient abstract invariant alone cannot establish that inclusion.

A ghost variable helps monitor history, but it must be updated faithfully. A broken monitor that changes previous to the new value would make every publication appear to stutter and could hide the defect. The simulation proof must refer to actual concrete action relations, not merely trust the monitor.

## 6. Liveness is an additional obligation

Progress is □◇(committed = Limit): capacity is reached infinitely often, not merely once. Correct FairSpec adds weak fairness of Prepare and Publish.

In idle phase, Prepare remains enabled until it occurs. In prepared phase, Publish remains enabled until it occurs. Thus every publication eventually follows preparation. The visible sequence repeatedly advances through the finite counter cycle, reaching Limit in every cycle. Applying that argument after every behavior position establishes recurrence.

To refine an abstract contract with weakly fair increments, show that a continuously enabled abstract increment eventually corresponds to a concrete Publish, despite the hidden Prepare step. Safety simulation alone does not prove this. Concrete fairness and environmental assumptions must support the abstract progress requirement.

unfair.cfg allows the initial state to stutter forever; capacity is then never reached. No overflowing state is needed for this temporal failure.

## 7. Laboratory

Check Limit = 2 and 3. In the broken run, verify that both old and new committed values remain natural and within capacity. Identify the skipped transition using previous. In repaired liveness, inspect that the checked property is recurrence, not just eventual first arrival.

Prepare is a real concrete state change but an abstract stutter. Distinguish these two observations when interpreting TLC's Next steps and fairness assumptions.

## 8. Exercises with worked answers

### Exercise 1 · Choose a bad observation map

Why does f(c) = buffer not implement the intended committed-value interface?

<details><summary>Worked answer</summary>

It exposes tentative values before publication and gives an observer information the intended interface does not provide. A map is part of the implementation contract, not an arbitrary function chosen solely to make a theorem easy. Identify which reads or outputs the real client can observe.

</details>

### Exercise 2 · Add Abort

Allow prepared → idle without publication. Does weak fairness of Publish still imply progress?

<details><summary>Worked answer</summary>

Not necessarily. Prepare and Abort can alternate forever. Publish is enabled repeatedly but never continuously, so weak fairness need not force it. Strong fairness of Publish could exclude that behavior if justified, or bound the abort budget and supply a rank. The supplied proof relies on preparation remaining pending until publication.

</details>

### Exercise 3 · Remove the ghost monitor

Can the simulation proof still be stated without previous?

<details><summary>Worked answer</summary>

Yes. Its action obligation compares f(c) and f(d) directly. previous exists to turn the last publication pair into a state predicate convenient for finite TLC checking. Removing the monitor does not remove the mathematical relation between consecutive concrete states, but it changes how the checker is asked to find a violation.

</details>

### Exercise 4 · Refine a durable publication protocol

Outline the map from a real coordinator to Lesson 11's state and list the proof obligations.

<details><summary>Worked answer</summary>

Map authoritative lease rows to epoch/worker authority, immutable artifact digests to revisions, attestations to revision-policy evidence, durable intent/outbox rows to sealed publication, and receiver records to deduplicated effects. Establish initial correspondence and show each concrete transaction maps to an abstract step or stutter. Expand any abstract action spanning non-atomic storage systems. Add compatible failure and fairness assumptions for progress; tests alone do not establish this universal refinement.

</details>

## 9. Capstone and finish line

Implement a small isolated coordinator with a fake receiver and fault injection. Produce traces for stale workers, superseded evidence, lost acknowledgements, crashes and conditional-update races. Define the map before interpreting those traces as refinement evidence.

Finish when you can discharge InitA and every concrete action case, distinguish concrete from abstract stuttering, reproduce the type-correct 0 → Limit defect, and explain the extra liveness obligation. The completed course now connects elementary transition systems to durable, concurrent and adaptable orchestration, while keeping finite checking, hand proofs and implementation validation distinct.
