---------------- MODULE LastSeat ----------------
EXTENDS Naturals, FiniteSets
CONSTANTS Broken
ASSUME Broken \in BOOLEAN
Customers == {"A", "B"}
VARIABLE reserved
vars == <<reserved>>
Init == reserved = {}
Reserve(c) ==
  /\ IF Broken THEN c \notin reserved ELSE reserved = {}
  /\ reserved' = reserved \cup {c}
Cancel(c) ==
  /\ c \in reserved /\ reserved' = reserved \ {c}
Next == \E c \in Customers : Reserve(c) \/ Cancel(c)
Spec == Init /\ [][Next]_vars
TypeOK == reserved \in SUBSET Customers
Safety == Cardinality(reserved) <= 1
Progress == \A c \in Customers : []<>(c \in reserved)
FairSpec ==
  /\ Spec
  /\ \A c \in Customers : SF_vars(Reserve(c)) /\ WF_vars(Cancel(c))
============================================================
