# Lesson 17 · Adaptive orchestration and policy epochs

**Prerequisites:** Lessons 11, 13 and 15. **Time:** 4 hours. **Objective:** permit a changing verification policy while preserving the relationship between evidence and the policy that authorizes publication.

## 1. Step zero: change the meaning of “passed”

Policy 1 requires a unit check. Policy 2 requires unit and review checks. Record a passing unit attestation for policy 1, then switch to policy 2 and obtain only its review attestation.

Is publication justified? The repaired rule says no: the unit check must also be attested under policy 2. The broken rule accepts any historical epoch for each required kind.

The hand witness is Check(unit) at epoch 1 → Update to 2 → Check(review) at 2 → Seal. Its evidence is {(1,unit),(2,review)}. It lacks (2,unit), so a policy-2 seal is unjustified.

## 2. State, evidence and trust boundary

policy ranges over epochs 1..Limit. evidence is a relation contained in Epochs × Kinds, where Kinds = {unit,review}. sealed is zero before publication and the policy epoch captured at Seal afterward.

Required(1) = {unit}; later epochs require both kinds. Check(k) creates one passing attestation for the current epoch and a currently required kind. Update advances the policy while preserving historical evidence. Seal captures the current epoch and ends this job.

The artifact is fixed throughout this model. In a real lab the evidence key also includes the immutable artifact identity, verifier identity and verification-policy digest. An epoch is a convenient finite stand-in for an immutable policy identity, not a mutable label whose contents can be changed in place.

Checks here are trusted abstract events. The model does not prove that unit tests or reviews establish arbitrary program correctness. It proves that the named evidence gate cannot silently mix incompatible policy contexts.

## 3. Quantifiers expose the defect

Correct qualification requires:

~~~
∀k ∈ Required(policy) : (policy,k) ∈ evidence
~~~

The broken rule weakens it to:

~~~
∀k ∈ Required(policy) : ∃p ∈ 1..policy : (p,k) ∈ evidence
~~~

These statements are not equivalent. The existential epoch may differ by check kind, and may be older than the authorizing epoch. A set of individually true historical claims need not justify one coherent current decision.

Keeping historical evidence is safe. Treating it as current authorization without a reuse theorem is the defect. Deleting all evidence is not the only repair; correct indexing and qualification are sufficient.

## 4. Authorization invariant and preservation

Safety states that a nonzero seal has all required evidence for its captured policy:

~~~
sealed = 0 ∨ ∀k ∈ Required(sealed) : (sealed,k) ∈ evidence
~~~

Strengthen with TypeOK and sealed = 0 ∨ sealed = policy. Init has no seal. Update and Check are enabled only while sealed = 0, so the authorization obligation remains vacuous. Correct Seal checks exactly the evidence required for the value it writes into sealed. No update is possible after sealing, and evidence is never removed. Terminal stuttering preserves both predicates.

Thus the hand proof establishes the invariant for every finite Limit ≥ 2. It relies on policy selection and publication being atomic at Seal. A separate “gate passed” flag followed by a later seal would need a compare-and-swap against the policy identity.

This proof does not establish that adopting policy 2 is a good decision or that a malicious policy cannot remove important requirements. Policy adequacy is a separate governance or semantic requirement.

## 5. Progress with bounded adaptation

There are at most Limit−1 Updates. Evidence can gain at most 2Limit distinct pairs, and Seal occurs once. Hence there are at most 3Limit non-stuttering steps before completion; this is a loose upper bound.

Before sealing, either a required attestation is missing and its Check is enabled, or Seal is enabled. Weak fairness of Next excludes permanent stuttering. Because the finite event budget excludes an infinite non-stuttering execution, eventual Seal follows.

With unbounded policy changes, checks can chase a moving target forever. A realistic service might promise completion only after policy stabilizes, or restrict adoption while a publication transaction is pending. Fairness alone does not manufacture stability.

unfair.cfg removes the scheduling assumption and checks the same eventual-seal property. The initial infinite stutter is an admitted temporal counterexample.

## 6. Laboratory

Check epochs bounded by two and three. Predict which policies require which check kinds. Run repaired safety, broken qualification, fair progress and unfair progress. In the safety counterexample, write the exact missing (epoch,kind) pair; a statement that “a unit check passed” is not precise enough.

The recorded checks concern finite policy identities and trusted attestations. They do not model arbitrary executable orchestration policies modifying their own permissions.

## 7. Exercises with worked answers

### Exercise 1 · Reuse unchanged checks

Suppose the unit-check definition is identical in policies 1 and 2. Can its old result be reused?

<details><summary>Worked answer</summary>

Only with an explicit reuse relation that binds artifact, check implementation, relevant environment and acceptance semantics. A possible design names immutable check definitions separately from policy bundles, then proves that the attestation satisfies the new policy's requirement. Reusing a check kind's human-readable name is insufficient.

</details>

### Exercise 2 · Policy mutation after a successful gate

Split Seal into Gate and Publish, allowing Update between them. Give a failure.

<details><summary>Worked answer</summary>

Gate succeeds for epoch 1, Update selects epoch 2, and Publish reuses the old Boolean while labeling the result epoch 2. Store the checked epoch and condition publication on that epoch still being authoritative, or seal the epoch and artifact in one atomic intent transaction.

</details>

### Exercise 3 · Adaptation after publication

Can policy advance after Seal without invalidating the already-authorized history?

<details><summary>Worked answer</summary>

Yes, with the right requirement. Keep the captured sealed epoch immutable and justify history against that epoch. Remove the strengthening sealed = policy, which is specific to this model's terminal boundary. Do not redefine historical correctness as agreement with every future policy; use a separate current-eligibility or revocation relation.

</details>

### Exercise 4 · An unsafe adaptive policy

Allow a policy that requires no checks. Will the present Safety reject it?

<details><summary>Worked answer</summary>

No. Universal quantification over an empty required set is true. Add an independent policy-admissibility invariant or a protected minimum set of obligations if that is the intended governance rule. A perfectly enforced bad contract is still a bad contract.

</details>

## 8. Implementation mapping and finish line

Use immutable policy digests, artifact-bound attestations and an atomic seal recording both identities. Separate “the agent recommends a policy” from “the authority adopts it.” Audit the adoption decision and preserve old evidence without silently widening its validity.

Finish by identifying the quantifier change, reconstructing the missing-evidence witness, proving the four action cases and stuttering, and proposing a justified reuse relation. Lesson 18 connects such abstract contracts to concrete implementation steps.
