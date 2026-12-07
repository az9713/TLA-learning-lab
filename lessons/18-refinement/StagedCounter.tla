---- MODULE StagedCounter ----
EXTENDS Naturals
CONSTANTS Broken, Limit
ASSUME Broken \in BOOLEAN /\ Limit \in Nat /\ Limit >= 2
VARIABLES committed, buffer, phase, previous
vars == <<committed, buffer, phase, previous>>
Successor(n) == IF n < Limit THEN n + 1 ELSE 0
Init == /\ committed = 0 /\ buffer = 0 /\ previous = 0 /\ phase = "idle"
Prepare == /\ phase = "idle" /\ phase' = "prepared"
           /\ buffer' = IF Broken THEN (IF committed = 0 THEN Limit ELSE 0)
                        ELSE Successor(committed)
           /\ UNCHANGED <<committed, previous>>
Publish == /\ phase = "prepared" /\ committed' = buffer /\ previous' = committed
           /\ phase' = "idle" /\ UNCHANGED buffer
Next == Prepare \/ Publish
Spec == Init /\ [][Next]_vars
FairSpec == Spec /\ WF_vars(Prepare) /\ WF_vars(Publish)
TypeOK == /\ committed \in 0..Limit /\ buffer \in 0..Limit
          /\ previous \in 0..Limit /\ phase \in {"idle", "prepared"}
AbstractPair(a,b) == (b = a) \/ (a < Limit /\ b = a+1) \/ (a = Limit /\ b = 0)
Safety == AbstractPair(previous, committed)
Progress == []<>(committed = Limit)
====
