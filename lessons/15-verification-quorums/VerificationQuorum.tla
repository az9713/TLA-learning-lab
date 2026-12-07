---- MODULE VerificationQuorum ----
EXTENDS Naturals, FiniteSets
CONSTANTS Broken, Limit
ASSUME Broken \in BOOLEAN /\ Limit \in Nat /\ Limit >= 3 /\ Limit % 2 = 1
Voters == 1..Limit
Colors == {"red", "blue"}
Quorum == (Limit \div 2) + 1
VARIABLES vote, certified
vars == <<vote, certified>>
Init == /\ vote = [v \in Voters |-> "none"] /\ certified = {}
Cast(v,c) == /\ vote[v] = "none" /\ vote' = [vote EXCEPT ![v] = c]
             /\ UNCHANGED certified
Support(c) == {v \in Voters : vote[v] = c}
Certify(c) == /\ c \notin certified
              /\ Cardinality(Support(c)) >= (IF Broken THEN 1 ELSE Quorum)
              /\ certified' = certified \cup {c} /\ UNCHANGED vote
Done == /\ \A v \in Voters : vote[v] # "none"
        /\ certified # {}
Next == (\E v \in Voters, c \in Colors : Cast(v,c))
        \/ (\E c \in Colors : Certify(c)) \/ (Done /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars
FairSpec == Spec /\ WF_vars(Next)
TypeOK == /\ vote \in [Voters -> (Colors \cup {"none"})] /\ certified \subseteq Colors
Safety == Cardinality(certified) <= 1
Progress == <>Done
====
