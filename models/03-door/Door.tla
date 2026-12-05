---------------- MODULE Door ----------------
EXTENDS Naturals
CONSTANTS Broken
ASSUME Broken \in BOOLEAN
VARIABLES open, locked
vars == <<open, locked>>
Init == /\ open = FALSE /\ locked = TRUE
Unlock ==
  /\ locked /\ locked' = FALSE /\ UNCHANGED open
Open ==
  /\ ~open /\ ~locked /\ open' = TRUE /\ UNCHANGED locked
Close ==
  /\ open /\ open' = FALSE /\ UNCHANGED locked
Lock ==
  /\ ~locked
  /\ IF Broken THEN TRUE ELSE ~open
  /\ locked' = TRUE /\ UNCHANGED open
Next == Unlock \/ Open \/ Close \/ Lock
Spec == Init /\ [][Next]_vars
TypeOK == /\ open \in BOOLEAN /\ locked \in BOOLEAN
Safety == ~(open /\ locked)
Progress == <>open
FairSpec == Spec /\ WF_vars(Unlock) /\ SF_vars(Open)
============================================================
