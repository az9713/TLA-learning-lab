---- MODULE CrashRecovery ----
EXTENDS Naturals
CONSTANTS Broken, Limit
ASSUME Broken \in BOOLEAN /\ Limit \in Nat /\ Limit > 0
VARIABLES up, crashes, phase, seen, cache, effects
vars == <<up, crashes, phase, seen, cache, effects>>
Init == /\ up = TRUE /\ crashes = 0 /\ phase = "send"
        /\ seen = FALSE /\ cache = FALSE /\ effects = 0
Apply == /\ up /\ phase = "send" /\ effects < 2
         /\ phase' = "receipt" /\ seen' = TRUE /\ cache' = TRUE
         /\ effects' = IF (IF Broken THEN cache ELSE seen) THEN effects ELSE effects + 1
         /\ UNCHANGED <<up, crashes>>
Crash == /\ up /\ crashes < Limit /\ phase # "done"
         /\ up' = FALSE /\ crashes' = crashes + 1
         /\ cache' = FALSE /\ phase' = "send" /\ UNCHANGED <<seen, effects>>
Recover == /\ ~up /\ up' = TRUE /\ UNCHANGED <<crashes, phase, seen, cache, effects>>
Finish == /\ up /\ phase = "receipt" /\ phase' = "done"
          /\ UNCHANGED <<up, crashes, seen, cache, effects>>
Done == phase = "done"
Next == Apply \/ Crash \/ Recover \/ Finish \/ (Done /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars
FairSpec == Spec /\ WF_vars(Next)
TypeOK == /\ up \in BOOLEAN /\ crashes \in 0..Limit
          /\ phase \in {"send", "receipt", "done"} /\ seen \in BOOLEAN
          /\ cache \in BOOLEAN /\ effects \in 0..2
Safety == effects <= 1
Progress == <>Done
====
