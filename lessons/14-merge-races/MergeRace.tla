---- MODULE MergeRace ----
EXTENDS Naturals, Sequences, FiniteSets
CONSTANTS Broken, Limit
ASSUME Broken \in BOOLEAN /\ Limit \in Nat /\ Limit >= 2
Writers == 1..Limit
Histories == UNION {[1..k -> Writers] : k \in 0..Limit}
VARIABLES head, snapshot, ready, accepted
vars == <<head, snapshot, ready, accepted>>
Init == /\ head = <<>> /\ snapshot = [w \in Writers |-> <<>>]
        /\ ready = {} /\ accepted = {}
Read(w) == /\ w \notin ready /\ ready' = ready \cup {w}
           /\ snapshot' = [snapshot EXCEPT ![w] = head]
           /\ UNCHANGED <<head, accepted>>
Refresh(w) == /\ w \in ready \ accepted /\ snapshot[w] # head
              /\ snapshot' = [snapshot EXCEPT ![w] = head]
              /\ UNCHANGED <<head, ready, accepted>>
Commit(w) == /\ w \in ready \ accepted
             /\ (Broken \/ snapshot[w] = head)
             /\ head' = Append(snapshot[w], w) /\ accepted' = accepted \cup {w}
             /\ UNCHANGED <<snapshot, ready>>
Done == accepted = Writers
Next == (\E w \in Writers : Read(w) \/ Refresh(w) \/ Commit(w))
        \/ (Done /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars
FairSpec == Spec /\ WF_vars(Next)
TypeOK == /\ head \in Histories /\ snapshot \in [Writers -> Histories]
          /\ ready \subseteq Writers /\ accepted \subseteq ready
Members(h) == {h[i] : i \in DOMAIN h}
Safety == Members(head) = accepted
Progress == <>Done
====
