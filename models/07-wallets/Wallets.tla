---------------- MODULE Wallets ----------------
EXTENDS Naturals
CONSTANTS Broken
ASSUME Broken \in BOOLEAN
Total == 4
VARIABLES a, b
vars == <<a, b>>
Init == /\ a = 2 /\ b = 2
TransferAB ==
  /\ a > 0
  /\ a' = IF Broken THEN a ELSE a - 1
  /\ b' = b + 1
TransferBA ==
  /\ b > 0 /\ b' = b - 1 /\ a' = a + 1
Next == TransferAB \/ TransferBA
Spec == Init /\ [][Next]_vars
TypeOK == /\ a \in Nat /\ b \in Nat
Safety == a + b = Total
Progress == <>(b = Total)
DrainNext == TransferAB \/ (a = 0 /\ UNCHANGED vars)
FairSpec == Init /\ [][DrainNext]_vars /\ WF_vars(TransferAB)
============================================================
