# Lesson 16 · Resource scheduling, capacity and starvation

**Prerequisites:** Lessons 08, 14–15. **Time:** 3–4 hours. **Objective:** prove bounded resource usage and distinguish finite-batch completion from starvation freedom in a recurring service.

## 1. Step zero: fill one slot twice

Draw one execution slot and two waiting tasks. Start task 1. The running set now has cardinality one. Evaluate the guards “running < 1” and “running ≤ 1” before starting task 2.

The hand witness Start(1) → Start(2) under the broken guard leaves two tasks running in a capacity-one system. Both task statuses remain well-typed. The error is an admission boundary, not corrupted data.

For the repaired scheduler, list an allowed complete run for two tasks. Then write the infinite behavior that never leaves the initial all-waiting state. The latter is safe but does not finish.

## 2. Model a finite batch explicitly

Tasks = 1..Limit, with Limit = 2 or 3. phase maps each task to wait, run or done. Running is derived from phase rather than stored as a second count that could drift out of sync.

Start(t) requires a waiting task and a free slot. Finish(t) requires a running task. Done means every task is done. The terminal self-loop retains explicit completed behavior. No task arrives, restarts or cancels. Every running task can finish in one abstract action.

Start's check and update are atomic. A real scheduler must use a lock, transaction, semaphore or equivalent authority boundary. Two workers reading the same free capacity and later updating independently would implement a different transition system.

The model does not include heterogeneous demands, memory fragmentation, deadlines, preemption, worker crashes or tasks that hang forever. Those are meaningful extensions, not hidden guarantees.

## 3. Capacity as a state predicate

For general capacity C, the requirement is |Running| ≤ C. Here C = 1. The corrected guard requires |Running| < 1. Since Start changes one previously waiting task to run, the next running count is the old count plus one.

TypeOK restricts phase's function domain and codomain. It does not constrain the number of entries equal to run. Thus the deliberate overflow remains within TypeOK.

A useful state description is J ≜ TypeOK ∧ Safety. Unlike some earlier lessons, this predicate is itself sufficient for the simple capacity induction.

## 4. Discharge every preservation obligation

Init has an empty Running set, so J holds. In Start(t), the guard and cardinality's integrality imply the old Running set is empty. The new set is exactly {t}, satisfying capacity. Finish(t) removes precisely t from Running and cannot increase its size. The completed self-loop and specification stuttering leave phase unchanged.

Therefore Init ⇒ J and J ∧ [Next]_vars ⇒ J′. The broken guard admits the old count one; Start then creates count two. This isolates the failed preservation implication.

For multiple resources, capacity becomes a vector inequality. If demand(t,r) is task t's demand for resource r, require Σ over running t of demand(t,r) ≤ Capacity(r) for every r. Atomic admission must check the whole vector; independent per-resource reservations can introduce additional deadlock states.

## 5. What fairness proves in this particular model

Define W and R as the waiting and running task sets. The natural rank is:

~~~
rank = 2|W| + |R|
~~~

Start reduces |W| by one and increases |R| by one, so rank decreases by one. Finish reduces |R| by one, also decreasing rank by one. The rank is nonnegative, and every non-stuttering step before Done decreases it.

Whenever unfinished tasks remain, either a running task can finish, or a waiting task can start. Under weak fairness of Next, an enabled non-stuttering system step cannot be postponed forever. A finite descending rank then implies eventual Done.

This proves termination of a finite one-shot batch. It is not a per-client starvation theorem for a recurring scheduler. With repeated arrivals, rank can rise. With one task continually re-entering the queue, other actions can happen forever while another task is denied the slot.

An unfair liveness counterexample need not show excessive resource use. Permanent initial stuttering is enough to violate eventual completion while preserving Safety forever.

## 6. Laboratory

Run four experiments at both task counts. Predict the maximum repaired state-space size from the three statuses per task, then compare that crude upper bound with TLC's reachable states. Safety excludes many of the 3^Limit possible assignments.

For each liveness run, identify which formula was checked and which fairness condition the specification contains. A successful capacity check by itself says nothing about eventual task completion.

## 7. Exercises with worked answers

### Exercise 1 · Capacity two

Generalize the guard and invariant to capacity C = 2. What is the smallest task population that exposes the same off-by-one bug?

<details><summary>Worked answer</summary>

Use |Running| < C in Start and |Running| ≤ C in Safety. The broken guard ≤ C admits the third running task, so at least three tasks are required. A two-task instance cannot expose that overflow; choose test bounds from the failure mechanism.

</details>

### Exercise 2 · Recurring clients and fairness

Add a transition returning done tasks to wait. Is WF(Next) enough to prevent starvation?

<details><summary>Worked answer</summary>

No. One client can finish and rejoin repeatedly while another waits. Next keeps making non-stuttering progress. Weak fairness of an individual Start may also be insufficient if its free-slot opportunities are repeatedly interrupted. Strong fairness can exclude neglect of an infinitely often enabled Start, but that is a stronger scheduler contract that needs justification.

</details>

### Exercise 3 · Hold-and-wait deadlock

Two tasks need resources X and Y and reserve one at a time. Construct a stuck state.

<details><summary>Worked answer</summary>

Task A holds X and waits for Y while B holds Y and waits for X. Neither can finish acquisition or execute. Atomic reservation of the full demand vector, a global resource order, or a release-and-retry protocol can remove that cycle, each with its own fairness obligations. The one-resource model cannot exhibit this deadlock.

</details>

### Exercise 4 · A hung task

Make Finish unavailable for one running task. Which theorem fails?

<details><summary>Worked answer</summary>

Capacity can remain safe while progress fails because the slot stays occupied. Fairness cannot force a disabled Finish. Model cancellation, bounded execution or recovery explicitly and state the environmental assumption that makes one of those actions possible.

</details>

## 8. Implementation mapping and finish line

Derive occupancy from authoritative reservations where possible. A monitoring dashboard's eventually consistent count is not an admission lock. Treat lease expiry, cancellation and cleanup as state transitions, and prove they neither release a resource twice nor retain it forever under the stated assumptions.

Finish with the rank calculation, the two-task overflow witness, all four expected results at both bounds, and a precise sentence explaining why one-shot termination is weaker than recurring starvation freedom. Lesson 17 studies policy changes during the same execution.
