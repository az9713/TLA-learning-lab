---------------- MODULE Vending ----------------
EXTENDS Naturals
CONSTANTS Broken
ASSUME Broken \in BOOLEAN
VARIABLES credit, stock, dispensed
vars == <<credit, stock, dispensed>>
Init == /\ credit = 0 /\ stock = 1 /\ dispensed = 0
Insert ==
  /\ stock = 1 /\ credit < 2
  /\ credit' = credit + 1
  /\ UNCHANGED <<stock, dispensed>>
Buy ==
  /\ credit = 2 /\ stock = 1 /\ dispensed < 2
  /\ credit' = 0
  /\ stock' = IF Broken THEN stock ELSE stock - 1
  /\ dispensed' = dispensed + 1
Done == /\ stock = 0 /\ UNCHANGED vars
Next == Insert \/ Buy \/ Done
Spec == Init /\ [][Next]_vars
TypeOK ==
  /\ credit \in 0..2 /\ stock \in 0..1 /\ dispensed \in 0..2
Safety == stock + dispensed = 1
Progress == <>(dispensed = 1)
FairSpec == Spec /\ WF_vars(Insert) /\ WF_vars(Buy)
============================================================
