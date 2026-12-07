# Lesson 13 · Dependency graphs and stale downstream work

**Prerequisites:** Lessons 11–12. **Time:** 3–4 hours. **Objective:** preserve provenance through a dependency chain when the source changes during a build.

## 1. Step zero: label every artifact by its input revision

Draw A → B → C. A is a source revision, B an intermediate artifact, and C a package. Write revision 1 at A, build B with label 1, then change A to revision 2.

Correct invalidation erases B and C. The deliberate defect erases C but leaves B. Build C from that surviving B, and publish C. The hand witness is:

~~~
(revision, builtB, builtC, published)
(1,0,0,0) →BuildB (1,1,0,0) →Revise (2,1,0,0)
          →BuildC (2,1,1,0) →Publish (2,1,1,1)
~~~

Publication of revision 1 while revision 2 is authoritative violates the requirement. Zero denotes “not built,” not an actual source revision.

## 2. Boundary and state design

The model contains a fixed three-node acyclic graph. revision ranges from 1 to Limit; builtB, builtC and published range from 0 to Limit. A nonzero artifact label records its upstream source identity. This abstraction assumes deterministic provenance tagging; it does not claim that equal labels imply semantically correct output.

Revise changes the upstream revision. BuildB snapshots revision. BuildC snapshots builtB. Publish accepts builtC. Each transition is atomic. No further source changes occur after publication; published is the terminal boundary for this job.

Real systems may keep old artifacts instead of deleting them. In that design, zero corresponds to removing the artifact from the set eligible for this job, not erasing its bytes. A content-addressed old artifact can remain available for audit without remaining authorized for publication.

## 3. Dependency closure as mathematics

For a general directed graph G = (V,E), an edge u → v means v depends on u. Define descendants of a changed node u by positive reachability:

~~~
Desc(u) = {v : ∃k ≥ 1 and a directed path of k edges from u to v}
~~~

A change at u must invalidate every eligible derived artifact in Desc(u), unless a separately justified reuse rule proves compatibility. In this chain Desc(A) = {B,C}. Invalidating only the immediate final package misses the stale intermediate.

The supplied TLA+ module specializes that principle to a chain so that state and provenance remain easy to inspect. It is not a checker for arbitrary dynamically changing graphs.

## 4. Safety and an inductive provenance invariant

Safety is published = 0 ∨ published = revision. For corrected mode strengthen it to:

~~~
J ≜ TypeOK
  ∧ (builtB = 0 ∨ builtB = revision)
  ∧ (builtC = 0 ∨ builtC = revision)
  ∧ (published = 0 ∨ published = revision)
~~~

Init establishes J because all artifact slots are empty. Revise is allowed only before publication and clears both dependent slots while advancing revision. BuildB stores the current revision. BuildC requires a nonempty B and stores its label, which equals revision by J. Publish requires C and stores its label, also equal to revision. Terminal stuttering preserves every conjunct.

Therefore Init ⇒ J, J ∧ [Next]_vars ⇒ J′, and J ⇒ Safety. In the broken branch, Revise fails preservation of the B conjunct. The eventual publication failure has an earlier logical cause: stale provenance is admitted at the invalidation step.

Safety alone does not constrain B or C. A preservation argument using only the final publication property would leave exactly the facts needed to justify BuildC and Publish unavailable.

## 5. Progress despite revisions

Progress is eventual published > 0. FairSpec uses weak fairness of Next. For reachable repaired states before publication, consider the lexicographic rank:

~~~
R = (Limit − revision,
     3 − 1[builtB > 0] − 1[builtC > 0] − 1[published > 0])
~~~

Revise decreases the first component and can reset the second. Each build or publication decreases the second while keeping revision fixed. Some non-stuttering action is enabled until publication. The rank is well-founded, and weak fairness prevents waiting forever.

This is a finite-revision job. A source edited forever need not produce a published package. For a continuously running service, formulate a conditional property such as “after the source eventually stabilizes, a corresponding package is eventually published,” and justify the scheduling assumptions separately.

## 6. Laboratory

Use Limit = 2 and 3. The former is enough for one invalidating edit; the latter permits an additional edit and more interleavings. Run repaired safety, deliberate defect, fair progress and unfair progress. The unfair counterexample can remain at the initial state forever even though every safety predicate is true.

Compare the first broken B label with the first failing published label. They need not occur at the same step. A counterexample identifies the violated requirement; diagnosis follows the provenance backward to the transition that admitted the bad evidence.

## 7. Exercises with worked answers

### Exercise 1 · Add one more dependent node

Extend A → B → C to A → B → C → D. Which invariant and action change?

<details><summary>Hint and worked answer</summary>

Add a D slot with zero meaning absent, a BuildD action that snapshots C, and a J conjunct saying D is absent or matches revision. Revise must clear B, C and D. Publish now reads D. Add D to every frame condition, including terminal stuttering. Increase the second rank component from three to four.

</details>

### Exercise 2 · Reuse without invalidation

Can B be retained if only an irrelevant comment in A changes?

<details><summary>Worked answer</summary>

Possibly, but revision equality no longer expresses the reuse contract. Define a semantic-input digest or equivalence relation and prove the build depends only on that equivalence class. A human assertion that the edit is irrelevant is not a preservation argument. Cache keys must include every relevant input, including toolchain and policy where appropriate.

</details>

### Exercise 3 · Publish while source changes

Remove the guard prohibiting Revise after publication. Why does the current Safety fail even if the original publication was legitimate?

<details><summary>Worked answer</summary>

published denotes an immutable historical result, while revision becomes a newer current input. Comparing all historical results to the newest input is the wrong requirement. Store the revision authorized at each publication and require correctness at the publication event, or model a mutable current-result pointer that is explicitly invalidated. Requirements must distinguish history from present eligibility.

</details>

### Exercise 4 · Generalize the graph

Propose the data structure and invariant for a finite DAG.

<details><summary>Worked answer</summary>

Use a finite Nodes set, a dependency relation, and an artifact function recording status plus input revision/digest witnesses for each node. Require every eligible artifact's recorded dependency witnesses to match the currently eligible dependencies. Invalidate the transitive dependent closure atomically or prevent publication while invalidation is incomplete. Prove acyclicity or use a ranking/topological argument for construction; neither arbitrary cycles nor dynamic graph edits are covered by this lesson's proof.

</details>

## 8. Implementation mapping and finish line

Use immutable artifacts, explicit dependency digests, and a transaction that ties “read dependencies” to “accept artifact.” Worktree paths and task names are insufficient identities. A build finishing after its dependency changed should retain its bytes for audit but fail the conditional acceptance update.

Finish with a labeled paper trace, four reproducible experiments at both bounds, an inductive proof for every action, and a proposed finite-DAG extension with a clear invalidation boundary. Lesson 14 asks what happens when two otherwise valid results race to update one shared target.
