---------------------- MODULE AgentOrchestration ----------------------
EXTENDS Naturals, FiniteSets
CONSTANTS Workers, MaxAttempts, MaxSends, Mode
ASSUME /\ Workers # {} /\ MaxAttempts \in Nat \ {0}
       /\ MaxSends \in Nat \ {0}
       /\ Mode \in {"ok", "stale", "gate", "dup", "nofault"}
VARIABLE s
vars == <<s>>
Epochs == 1..MaxAttempts
Tickets == Workers \X Epochs
NoFault == Mode = "nofault"
Terminal == s.phase \in {"done", "failed", "uncertain"}
Active == s.phase \in {"queued", "running", "review"}
Init == s = [phase |-> "queued", epoch |-> 0, tickets |-> {},
             current |-> 0, pending |-> {}, passed |-> {}, rejected |-> {},
             stale |-> FALSE, sealed |-> 0, sent |-> 0, wire |-> FALSE,
             ack |-> FALSE, seen |-> FALSE, effects |-> 0, effectRev |-> 0]
Claim(w) ==
  /\ s.phase = "queued" /\ s.epoch < MaxAttempts
  /\ s' = [s EXCEPT !.phase = "running", !.epoch = @ + 1,
                   !.tickets = @ \cup {<<w, s.epoch + 1>>}]
Expire ==
  /\ ~NoFault /\ s.phase = "running"
  /\ s' = [s EXCEPT !.phase = "queued"]
Authority(t) == s.phase = "running" /\ t \in s.tickets /\ t[2] = s.epoch
Submit(t) ==
  /\ s.phase = "running" /\ t \in s.tickets
  /\ (Mode = "stale" \/ Authority(t))
  /\ s' = [s EXCEPT !.phase = "review", !.current = t[2],
                   !.tickets = @ \ {t}, !.pending = @ \cup {t[2]},
                   !.stale = @ \/ ~Authority(t)]
Check(r, ok) ==
  /\ Active /\ r \in s.pending /\ (ok \/ ~NoFault)
  /\ s' = [s EXCEPT !.pending = @ \ {r},
                   !.passed = IF ok THEN @ \cup {r} ELSE @,
                   !.rejected = IF ok THEN @ ELSE @ \cup {r}]
Rework ==
  /\ ~NoFault /\ s.phase = "review"
  /\ s' = [s EXCEPT !.phase = "queued", !.current = 0]
Seal ==
  /\ s.phase = "review"
  /\ IF Mode = "gate" THEN s.passed # {} ELSE s.current \in s.passed
  /\ s' = [s EXCEPT !.phase = "publishing", !.sealed = s.current]
GiveUp ==
  /\ s.phase = "queued" /\ s.epoch = MaxAttempts
  /\ s' = [s EXCEPT !.phase = "failed"]
Send ==
  /\ s.phase = "publishing" /\ ~s.wire /\ ~s.ack /\ s.sent < MaxSends
  /\ s' = [s EXCEPT !.sent = @ + 1, !.wire = TRUE]
Apply ==
  /\ s.phase = "publishing" /\ s.wire
  /\ s' = [s EXCEPT !.wire = FALSE, !.ack = TRUE, !.seen = TRUE,
                   !.effects = IF Mode = "dup" \/ ~s.seen THEN @ + 1 ELSE @,
                   !.effectRev = s.sealed]
Drop ==
  /\ ~NoFault /\ s.phase = "publishing" /\ s.wire
  /\ s' = [s EXCEPT !.wire = FALSE]
LoseAck ==
  /\ ~NoFault /\ s.phase = "publishing" /\ s.ack
  /\ s' = [s EXCEPT !.ack = FALSE]
ObserveAck ==
  /\ s.phase = "publishing" /\ s.ack
  /\ s' = [s EXCEPT !.phase = "done"]
Exhaust ==
  /\ s.phase = "publishing" /\ ~s.wire /\ ~s.ack /\ s.sent = MaxSends
  /\ s' = [s EXCEPT !.phase = "uncertain"]
ClaimAny == \E w \in Workers : Claim(w)
RunResolve == Expire \/ (\E t \in Tickets : Submit(t))
CheckAny == \E r \in Epochs, ok \in BOOLEAN : Check(r, ok)
ReviewResolve == Rework \/ Seal
SendOrFinish == Send \/ Exhaust
DeliverOrDrop == Apply \/ Drop
AckOrLose == ObserveAck \/ LoseAck
Finish == Terminal /\ UNCHANGED vars
Next == ClaimAny \/ RunResolve \/ CheckAny \/ ReviewResolve \/ GiveUp
        \/ SendOrFinish \/ DeliverOrDrop \/ AckOrLose \/ Finish
Spec == Init /\ [][Next]_vars
FairSpec == Spec /\ WF_vars(ClaimAny) /\ WF_vars(RunResolve)
                 /\ WF_vars(CheckAny) /\ WF_vars(ReviewResolve)
                 /\ WF_vars(GiveUp) /\ WF_vars(SendOrFinish)
                 /\ WF_vars(DeliverOrDrop) /\ WF_vars(AckOrLose)
TypeOK ==
  /\ s.phase \in {"queued", "running", "review", "publishing", "done", "failed", "uncertain"}
  /\ s.epoch \in 0..MaxAttempts /\ s.tickets \subseteq Tickets
  /\ s.current \in 0..MaxAttempts /\ s.sealed \in 0..MaxAttempts
  /\ s.pending \subseteq Epochs /\ s.passed \subseteq Epochs /\ s.rejected \subseteq Epochs
  /\ s.stale \in BOOLEAN /\ s.sent \in 0..MaxSends
  /\ s.wire \in BOOLEAN /\ s.ack \in BOOLEAN /\ s.seen \in BOOLEAN
  /\ s.effects \in 0..MaxSends /\ s.effectRev \in 0..MaxAttempts
NoStale == ~s.stale
RevisionGate == s.sealed # 0 => s.sealed \in s.passed /\ s.sealed = s.current
AtMostOne == s.effects <= 1
EffectAuthorized == s.effects > 0 => s.effectRev = s.sealed /\ s.sealed # 0 /\ s.sealed \in s.passed
AckSound == (s.ack \/ s.phase = "done") => s.seen /\ s.effects = 1
SeenSound == s.seen <=> s.effects > 0
Structural ==
  /\ \A t \in s.tickets : t[2] <= s.epoch
  /\ \A r \in s.pending \cup s.passed \cup s.rejected : r <= s.epoch
  /\ s.pending \cap s.passed = {} /\ s.pending \cap s.rejected = {}
  /\ s.passed \cap s.rejected = {}
  /\ (s.phase \in {"review", "publishing", "done", "uncertain"} => s.current \in Epochs)
  /\ (s.phase \in {"queued", "running", "failed"} => s.current = 0)
  /\ (s.phase \in {"publishing", "done", "uncertain"} <=> s.sealed # 0)
  /\ ~(s.wire /\ s.ack)
  /\ (s.wire => s.phase = "publishing")
  /\ s.effects <= s.sent
Safety == NoStale /\ RevisionGate /\ AtMostOne /\ EffectAuthorized /\ AckSound /\ SeenSound /\ Structural
Progress == <>Terminal
Success == <>(s.phase = "done")
=======================================================================
