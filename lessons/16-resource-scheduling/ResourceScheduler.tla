---- MODULE ResourceScheduler ----
EXTENDS Naturals, FiniteSets
CONSTANTS Broken, Limit
ASSUME Broken \in BOOLEAN /\ Limit \in Nat /\ Limit >= 2
Tasks == 1..Limit
VARIABLE phase
vars == <<phase>>
Init == phase = [t \in Tasks |-> "wait"]
Running == {t \in Tasks : phase[t] = "run"}
Start(t) == /\ phase[t] = "wait"
            /\ (IF Broken THEN Cardinality(Running) <= 1 ELSE Cardinality(Running) < 1)
            /\ phase' = [phase EXCEPT ![t] = "run"]
Finish(t) == /\ phase[t] = "run" /\ phase' = [phase EXCEPT ![t] = "done"]
Done == \A t \in Tasks : phase[t] = "done"
Next == (\E t \in Tasks : Start(t) \/ Finish(t)) \/ (Done /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars
FairSpec == Spec /\ WF_vars(Next)
TypeOK == phase \in [Tasks -> {"wait", "run", "done"}]
Safety == Cardinality(Running) <= 1
Progress == <>Done
====
