---- MODULE DependencyGraph ----
EXTENDS Naturals
CONSTANTS Broken, Limit
ASSUME Broken \in BOOLEAN /\ Limit \in Nat /\ Limit >= 2
VARIABLES revision, builtB, builtC, published
vars == <<revision, builtB, builtC, published>>
Init == /\ revision = 1 /\ builtB = 0 /\ builtC = 0 /\ published = 0
Revise == /\ published = 0 /\ revision < Limit
          /\ revision' = revision + 1
          /\ builtB' = IF Broken THEN builtB ELSE 0
          /\ builtC' = 0 /\ UNCHANGED published
BuildB == /\ published = 0 /\ builtB = 0 /\ builtB' = revision
          /\ UNCHANGED <<revision, builtC, published>>
BuildC == /\ published = 0 /\ builtB > 0 /\ builtC = 0 /\ builtC' = builtB
          /\ UNCHANGED <<revision, builtB, published>>
Publish == /\ published = 0 /\ builtC > 0 /\ published' = builtC
           /\ UNCHANGED <<revision, builtB, builtC>>
Done == published > 0
Next == Revise \/ BuildB \/ BuildC \/ Publish \/ (Done /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars
FairSpec == Spec /\ WF_vars(Next)
TypeOK == /\ revision \in 1..Limit /\ builtB \in 0..Limit
          /\ builtC \in 0..Limit /\ published \in 0..Limit
Safety == published = 0 \/ published = revision
Progress == <>Done
====
