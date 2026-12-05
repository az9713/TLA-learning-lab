---------------- MODULE LostAck ----------------
EXTENDS Naturals
CONSTANTS Broken
ASSUME Broken \in BOOLEAN
VARIABLES sent, wire, ack, seen, delivered
vars == <<sent, wire, ack, seen, delivered>>
Init ==
  /\ sent = 0 /\ wire = FALSE /\ ack = FALSE
  /\ seen = FALSE /\ delivered = 0
Send ==
  /\ sent < 2 /\ ~wire /\ ~ack
  /\ sent' = sent + 1 /\ wire' = TRUE
  /\ UNCHANGED <<ack, seen, delivered>>
Receive ==
  /\ wire
  /\ wire' = FALSE /\ ack' = TRUE /\ seen' = TRUE
  /\ delivered' = IF Broken \/ ~seen THEN delivered + 1 ELSE delivered
  /\ UNCHANGED sent
LoseAck ==
  /\ ack /\ ack' = FALSE
  /\ UNCHANGED <<sent, wire, seen, delivered>>
Finished == /\ sent = 2 /\ ~wire /\ UNCHANGED vars
Next == Send \/ Receive \/ LoseAck \/ Finished
Spec == Init /\ [][Next]_vars
TypeOK ==
  /\ sent \in 0..2 /\ delivered \in 0..2
  /\ wire \in BOOLEAN /\ ack \in BOOLEAN /\ seen \in BOOLEAN
Safety == delivered <= 1
Progress == <>(delivered = 1)
FairSpec == Spec /\ WF_vars(Send) /\ WF_vars(Receive)
============================================================
