---------------- MODULE TrafficLight ----------------
EXTENDS Naturals
CONSTANTS Broken
ASSUME Broken \in BOOLEAN
Colors == {"red", "green", "amber"}
VARIABLES color, previous
vars == <<color, previous>>
Init == /\ color = "red" /\ previous = "red"
Next ==
  /\ previous' = color
  /\ color' = CASE color = "red" -> "green"
                [] color = "green" -> "amber"
                [] OTHER -> IF Broken THEN "green" ELSE "red"
Spec == Init /\ [][Next]_vars
TypeOK == /\ color \in Colors /\ previous \in Colors
Safety == (color = "green") => (previous = "red")
Progress == []<>(color = "red")
FairSpec == Spec /\ WF_vars(Next)
============================================================
