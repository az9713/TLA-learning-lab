---------------- MODULE Counter ----------------
EXTENDS Naturals
CONSTANTS Broken, Max
ASSUME /\ Broken \in BOOLEAN /\ Max \in Nat /\ Max > 0
VARIABLE n
vars == <<n>>
Init == n = 0
Increment ==
  /\ IF Broken THEN n <= Max ELSE n < Max
  /\ n' = n + 1
Reset == /\ n = Max /\ n' = 0
Next == Increment \/ Reset
Spec == Init /\ [][Next]_vars
TypeOK == n \in Nat
Safety == n <= Max
Progress == <>(n = Max)
FairSpec == Spec /\ WF_vars(Increment)
============================================================
