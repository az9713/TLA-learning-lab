---------------- MODULE SharedTool ----------------
EXTENDS Naturals, FiniteSets
CONSTANTS Broken
ASSUME Broken \in BOOLEAN
Workers == {"A", "B"}
Locations == {"idle", "ready", "using"}
VARIABLES busy, pc
vars == <<busy, pc>>
Init == /\ busy = FALSE /\ pc = [w \in Workers |-> "idle"]
Check(w) ==
  /\ pc[w] = "idle" /\ ~busy
  /\ pc' = [pc EXCEPT ![w] = "ready"]
  /\ UNCHANGED busy
Enter(w) ==
  /\ pc[w] = "ready"
  /\ IF Broken THEN TRUE ELSE ~busy
  /\ pc' = [pc EXCEPT ![w] = "using"]
  /\ busy' = TRUE
Leave(w) ==
  /\ pc[w] = "using"
  /\ pc' = [pc EXCEPT ![w] = "idle"]
  /\ busy' = FALSE
Next == \E w \in Workers : Check(w) \/ Enter(w) \/ Leave(w)
Spec == Init /\ [][Next]_vars
TypeOK == /\ busy \in BOOLEAN /\ pc \in [Workers -> Locations]
Safety == Cardinality({w \in Workers : pc[w] = "using"}) <= 1
Progress == \A w \in Workers : []<>(pc[w] = "using")
FairSpec ==
  /\ Spec
  /\ \A w \in Workers :
       SF_vars(Check(w)) /\ SF_vars(Enter(w)) /\ WF_vars(Leave(w))
============================================================
