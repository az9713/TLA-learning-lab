# Lesson 12 · Crash recovery and durable deduplication

**Prerequisites:** Lesson 11. **Time:** 3–4 hours. **Objective:** decide which state must survive a receiver crash, and prove that retrying one logical request cannot repeat its effect.

## 1. Step zero: replay a crash on paper

No installation is needed. Draw two boxes, **durable storage** and **process memory**. Put seen and effects in the first; put cache and up in the second. The publication intent is fixed throughout this model.

1. Start with seen = FALSE, cache = FALSE, effects = 0, phase = send.
2. Apply the request: seen = TRUE, cache = TRUE, effects = 1, phase = receipt.
3. Crash before the sender finishes: retain seen and effects, erase cache, mark the process down and the request sendable again.
4. Recover and deliver the same request again.
5. Compute effects using the durable seen flag, then repeat using only cache. Explain why these two computations differ.

The hand-constructed bug witness is Apply → Crash → Recover → Apply. It ends at effects = 2 with the volatile-cache rule. It is an explanatory witness; TLC can choose an equivalent trace.

## 2. Scope, state and atomicity

There is one logical intent, one receiver and a coordinator represented by phase. up is a Boolean. crashes counts crashes already consumed, from 0 to Limit. phase is send, receipt or done. seen is the receiver's durable deduplication record; cache is a volatile hint. effects is a ghost count of externally meaningful applications, bounded by two to expose the first duplicate.

A Crash loses volatile state but preserves durable state. Recover restores availability. Apply atomically commits the effect and its deduplication record. Finish represents the coordinator observing completion. Crash is disabled once done. The final self-loop makes completion explicit without disabling TLC deadlock checks.

The atomic Apply is a substantive storage assumption. Two separately durable writes do not automatically form one transaction. Power loss between “do effect” and “record seen” is excluded here and studied in Exercise 3. The model also excludes disk corruption, Byzantine receivers, multiple intent IDs and expiry of deduplication records.

## 3. Translate the protocol into actions

Apply requires an available process and a sendable request. In corrected mode it consults seen; a duplicate preserves effects. The broken branch consults cache, which Crash clears. Both branches set seen and cache to TRUE and produce a receipt.

Crash consumes one crash allowance and returns the unresolved request to send. Recover changes only up. Finish changes only phase. Every action constrains every next-state variable; UNCHANGED is a frame condition, not an optimization.

The finite bounds Limit = 1 and 2 constrain crash opportunities, not retry identity. Increasing the bound permits more crash locations and recovery histories. The same intent is retried throughout.

## 4. State the theorem and strengthen the induction hypothesis

We want Spec ⇒ □(effects ≤ 1). A useful inductive predicate for corrected mode is:

~~~
J ≜ TypeOK ∧ (effects = IF seen THEN 1 ELSE 0)
~~~

Initialization has seen = FALSE and effects = 0, so J holds. For preservation:

* Apply with seen = FALSE starts at effects = 0 by J and produces effects = 1 and seen = TRUE.
* Apply with seen = TRUE starts at effects = 1 and retains that count.
* Crash preserves both durable fields even though it clears cache.
* Recover and Finish preserve both fields.
* Stuttering changes nothing.

Thus Init ⇒ J and J ∧ [Next]_vars ⇒ J′. Because seen is Boolean, the equation in J forces effects ∈ {0,1}, hence Safety. The weaker equivalence seen ⇔ effects = 1 would also admit seen = FALSE with effects = 2 and would not imply Safety. This is a hand-worked proof argument for every positive finite Limit under the atomic-storage assumptions, not a proof-assistant result.

Safety alone is too weak as an induction hypothesis: it admits an unreachable state with seen = FALSE and effects = 1. Apply from that state would create a second effect. The strengthening excludes precisely that misleading combination.

## 5. Prove progress under an explicit crash assumption

Progress means eventual phase = done. Safety alone admits the behavior that stays at the initial state forever. unfair.cfg checks this missing-fairness case and should report a temporal counterexample.

Corrected FairSpec adds weak fairness of Next. Let d be 3 when down, 2 when up and sending, 1 when up with a receipt, and 0 at done. Before completion use the lexicographic rank:

~~~
R = (Limit − crashes, d) ∈ ℕ × ℕ
~~~

Crash strictly decreases the first component, even if d rises. Recover, Apply and Finish decrease d while keeping the first component fixed. Before done, some non-stuttering next action is enabled. A well-founded rank rules out infinitely many such steps, and weak fairness rules out permanent stuttering in a nonterminal state. Therefore completion is eventual.

The theorem depends on finitely many crashes and eventual scheduling. It gives no recovery deadline. An unbounded crash action could prevent completion forever.

## 6. Experiments and interpretation

Run the four configurations in the laboratory below. Predict each outcome before reading the recorded evidence. In the broken run, identify the first state violating Safety and verify that TypeOK still holds. In the unfair run, distinguish an infinite stuttering suffix from a duplicate-effect state.

The repaired finite runs explore crash positions at two bounds. They do not establish durability of a real storage engine or atomicity of an external API call.

## 7. Exercises with worked answers

### Exercise 1 · Why is a stable intent ID necessary?

Suppose recovery allocates a new intent ID and deduplication is keyed by ID. Does durable seen still imply one effect for the original user request?

<details><summary>Hint and worked answer</summary>

The invariant is per key. Two distinct IDs have distinct deduplication records, so each may legitimately create one effect. Keep the original logical ID across recovery, or strengthen the model to relate retries to one durable request identity. Payload identity must also be checked against that ID.

</details>

### Exercise 2 · Prove the strengthening is needed

Give a state satisfying TypeOK and Safety from which the correct Apply can break Safety.

<details><summary>Worked answer</summary>

Take up = TRUE, phase = send, crashes = 0, effects = 1 and seen = FALSE. Cache can be either Boolean. Apply increments to two. The state is unreachable in the repaired model because it violates effects = IF seen THEN 1 ELSE 0. Reachability and inductiveness are different obligations.

</details>

### Exercise 3 · Split the transaction

Replace Apply by DoEffect followed by RecordSeen, with a crash between them. Describe both write orders.

<details><summary>Worked answer</summary>

Effect first allows a crash to leave effects = 1 and seen = FALSE, so replay duplicates the effect. Seen first allows a crash to leave seen = TRUE and effects = 0, so replay suppresses a needed effect. Use a single transaction when both live in one store, or require a downstream idempotency contract and explicit reconciliation. An outbox alone does not make an arbitrary external effect atomic with a local record.

</details>

### Exercise 4 · Remove the crash bound

Which proof obligation fails if Crash may recur forever?

<details><summary>Worked answer</summary>

The first rank component has no finite natural bound. A run can alternate crash and recovery while postponing Finish. Fairness of Next is satisfied by those useful-looking transitions. Add a justified eventual-stability assumption, not an unexplained fairness clause, and recheck the exact desired progress formula.

</details>

## 8. Implementation mapping and finish line

Map seen to a durable unique-key record, cache to process memory, Apply to one transactional/idempotent receiver operation, and Finish to receipt reconciliation. Log the stable intent and payload digest. Test a crash immediately after the durable commit but before acknowledgement.

Finish when you can reproduce the four expected outcomes at both bounds, locate the volatile-state defect, prove all five preservation cases including stuttering, and explain exactly which transaction boundary the theorem assumes. The bridge to Lesson 13 is that recovery can preserve an artifact which has nevertheless become stale.
