---------------- MODULE TinyFIFO ----------------
EXTENDS Naturals, Sequences
CONSTANTS Broken
ASSUME Broken \in BOOLEAN
Input == <<"A", "B">>
Jobs == {"A", "B"}
BoundedSeq == UNION {[1..k -> Jobs] : k \in 0..2}
VARIABLES q, next, output
vars == <<q, next, output>>
Init == /\ q = <<>> /\ next = 1 /\ output = <<>>
Enqueue ==
  /\ next <= 2 /\ Len(q) < 2
  /\ q' = Append(q, Input[next])
  /\ next' = next + 1
  /\ UNCHANGED output
Dequeue ==
  /\ Len(q) > 0
  /\ output' = Append(output, IF Broken THEN q[Len(q)] ELSE Head(q))
  /\ q' = IF Broken THEN SubSeq(q, 1, Len(q) - 1) ELSE Tail(q)
  /\ UNCHANGED next
Done == /\ output = Input /\ UNCHANGED vars
Next == Enqueue \/ Dequeue \/ Done
Spec == Init /\ [][Next]_vars
TypeOK == /\ q \in BoundedSeq /\ output \in BoundedSeq /\ next \in 1..3
Safety == output = SubSeq(Input, 1, Len(output))
Progress == <>(output = Input)
FairSpec == Spec /\ WF_vars(Enqueue) /\ WF_vars(Dequeue)
============================================================
