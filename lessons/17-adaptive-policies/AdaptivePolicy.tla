---- MODULE AdaptivePolicy ----
EXTENDS Naturals
CONSTANTS Broken, Limit
ASSUME Broken \in BOOLEAN /\ Limit \in Nat /\ Limit >= 2
Kinds == {"unit", "review"}
Required(p) == IF p = 1 THEN {"unit"} ELSE Kinds
VARIABLES policy, evidence, sealed
vars == <<policy, evidence, sealed>>
Init == /\ policy = 1 /\ evidence = {} /\ sealed = 0
Update == /\ sealed = 0 /\ policy < Limit /\ policy' = policy + 1
          /\ UNCHANGED <<evidence, sealed>>
Check(k) == /\ sealed = 0 /\ k \in Required(policy)
            /\ <<policy,k>> \notin evidence
            /\ evidence' = evidence \cup {<<policy,k>>} /\ UNCHANGED <<policy, sealed>>
Qualified == IF Broken
             THEN \A k \in Required(policy) : \E p \in 1..policy : <<p,k>> \in evidence
             ELSE \A k \in Required(policy) : <<policy,k>> \in evidence
Seal == /\ sealed = 0 /\ Qualified /\ sealed' = policy /\ UNCHANGED <<policy, evidence>>
Done == sealed > 0
Next == Update \/ (\E k \in Kinds : Check(k)) \/ Seal \/ (Done /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars
FairSpec == Spec /\ WF_vars(Next)
TypeOK == /\ policy \in 1..Limit /\ evidence \subseteq ((1..Limit) \X Kinds)
          /\ sealed \in 0..Limit
Safety == sealed = 0 \/ (\A k \in Required(sealed) : <<sealed,k>> \in evidence)
Progress == <>Done
====
