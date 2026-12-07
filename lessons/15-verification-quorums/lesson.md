# Lesson 15 · Verification quorums and intersecting evidence

**Prerequisites:** Lessons 11 and 14. **Time:** 4 hours. **Objective:** derive an agreement guarantee from quorum intersection and make its trust assumptions explicit.

## 1. Step zero: intersect two sets

Use voters {1,2,3}. Write every two-element subset on paper. Any two intersect. Now let voter 1 support red and voter 2 support blue. If one vote suffices to certify, both colors can be certified.

A hand witness for the broken threshold is Cast(1,red) → Certify(red) → Cast(2,blue) → Certify(blue). The certified set has size two. TypeOK remains true: the failure concerns agreement, not an illegal value.

Replace the threshold by two. Try to certify both colors while each voter can cast at most one permanent vote. Identify the voter that would have to contradict itself.

## 2. What the model represents

Voters = 1..Limit; the finite instances have three and five voters. Colors = {red,blue} stands for two competing outcomes for one fixed job, artifact context and policy. vote maps a voter to none, red or blue. certified is a subset of Colors.

Cast changes one none entry to a color. It cannot revise a vote. Certify adds a color only when enough voters support it. The corrected threshold is floor(Limit/2)+1; the defect lowers it to one. Neither action models signatures, verifier implementation, networking or consensus leader election.

All voters are honest in the specific sense of non-equivocation: they never vote for both colors. This does not establish that a certified artifact is correct. Several mistaken verifiers can agree perfectly.

## 3. Derive the intersection inequality

For subsets A and B of a universe of size n:

~~~
|A ∩ B| = |A| + |B| − |A ∪ B| ≥ |A| + |B| − n
~~~

If every certificate has at least q voters, then |A ∩ B| ≥ 2q−n. A strict majority has 2q > n, so the intersection is nonempty.

If red and blue certificates both existed, an intersecting voter would have to support both. The vote function cannot assign two values to that voter, and votes never change. Therefore at most one color is certified.

There are two independent assumptions: quorum intersection and non-equivocation. Checking only the arithmetic threshold while allowing a voter to change its vote would not establish the theorem.

## 4. Turn the argument into an invariant proof

Safety is Cardinality(certified) ≤ 1. Strengthen it with TypeOK and:

~~~
∀c ∈ certified : |Support(c)| ≥ Quorum
~~~

Init has no certificates, so justification is vacuous. Cast fills an empty vote and does not remove support for an existing color; every old justification remains true. Certify explicitly checks its justification. If a different color was already certified, the intersection inequality contradicts the functional, permanent vote assignment. Thus adding a certificate cannot make two colors present. Terminal stuttering preserves the predicates.

This is a hand-worked proof for arbitrary strict-majority voter populations under these assumptions. The finite TLC checks use n = 3 and 5. The proof is not a verification of a Byzantine consensus protocol.

## 5. Liveness needs participation as well as intersection

Done means every voter has voted and at least one color is certified. The model restricts n to odd values and offers two colors. Once all voters have voted, one color must have at least (n+1)/2 supporters by the pigeonhole principle.

Each Cast removes one none entry. Each Certify adds a previously absent color. There can be at most n+2 non-stuttering transitions of those forms. Before Done there is either an uncast vote or a certifiable majority. Weak fairness of Next excludes permanent waiting, so Progress = <>Done follows.

Intersection alone does not ensure liveness. Real voters can crash or refuse to participate; messages can be delayed. This model offers every missing vote indefinitely and uses fairness to require scheduling. It neither guarantees completion with a failed majority nor supplies a real-time deadline. unfair.cfg exhibits safe permanent waiting without that assumption.

## 6. Laboratory

Compare n = 3, q = 2 with n = 5, q = 3. Explain the smallest possible overlap in each case. Run all four configurations at both bounds. In the broken run, count certified colors and separately inspect each support set. In the fair run, check the exact Done predicate rather than inferring that every possible desirable outcome was proved.

The terminal self-loop prevents an intentional completed state from becoming an accidental deadlock. Do not suppress deadlock checking to make an incomplete protocol appear healthy.

## 7. Exercises with worked answers

### Exercise 1 · Equal halves

For n = 4 and q = 2, construct disjoint certificates. What threshold repairs intersection?

<details><summary>Worked answer</summary>

A = {1,2} and B = {3,4} are disjoint. A strict majority requires q = 3. Then the minimum overlap is 2q−n = 2. The supplied model uses odd n for its separate two-color completion argument; an even-n extension must revisit both safety and progress.

</details>

### Exercise 2 · One equivocating voter

For n = 3 and q = 2, can one voter support two conflicting certificates?

<details><summary>Worked answer</summary>

Yes: red has {1,2} and blue has {2,3}, with voter 2 equivocating. The current function-valued vote state excludes this behavior. To model it, use a relation of voter/color pairs. For a Byzantine-style threshold with n = 3f+1 and q = 2f+1, overlap is at least f+1, so at least one overlap voter is honest if at most f equivocate. That arithmetic is only one obligation of a full protocol.

</details>

### Exercise 3 · Bind the certificate

Why should an attestation include artifact and policy identities?

<details><summary>Worked answer</summary>

Votes for different artifacts or verification policies are not interchangeable evidence. A support set must be formed from attestations for the same immutable context. Key evidence by artifact digest, policy digest, check kind and verifier identity, and validate authenticity. This model keeps the context constant; it does not silently solve that binding problem.

</details>

### Exercise 4 · Remove one voter permanently

What happens to the progress proof if a voter can remain none forever?

<details><summary>Worked answer</summary>

The supplied Done requires all voters, so the theorem fails immediately even if a majority certificate exists. Change the requirement deliberately, perhaps to eventual certification, then model failures and availability. Do not weaken the requirement merely to obtain a green result without explaining the intended service contract.

</details>

## 8. Implementation mapping and finish line

Map vote entries to authenticated, immutable attestations for one context; map Certify to a checked aggregation rule. Persist enough evidence to audit both membership and threshold. A count of “three checks passed” without identities is not a quorum certificate.

Finish when you can derive 2q−n, state the non-equivocation assumption, reproduce the four experiments, prove certificate justification is preserved, and explain why agreement does not establish artifact truth. Lesson 16 adds shared execution capacity and scheduling.
