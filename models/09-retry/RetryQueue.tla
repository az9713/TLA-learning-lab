---------------- MODULE RetryQueue ----------------
EXTENDS Naturals, FiniteSets
CONSTANTS Broken
ASSUME Broken \in BOOLEAN
Workers == {"A", "B"}
NoOwner == "none"
VARIABLES phase, owner, epoch, ticket, commits, stale
vars == <<phase, owner, epoch, ticket, commits, stale>>
Init ==
  /\ phase = "queued" /\ owner = NoOwner /\ epoch = 0
  /\ ticket = [w \in Workers |-> 0] /\ commits = {} /\ stale = FALSE
Claim(w) ==
  /\ phase = "queued" /\ epoch < 2 /\ ticket[w] = 0
  /\ phase' = "running" /\ owner' = w /\ epoch' = epoch + 1
  /\ ticket' = [ticket EXCEPT ![w] = epoch + 1]
  /\ UNCHANGED <<commits, stale>>
Expire ==
  /\ phase = "running" /\ phase' = "queued" /\ owner' = NoOwner
  /\ UNCHANGED <<epoch, ticket, commits, stale>>
Authority(w) ==
  /\ phase = "running" /\ owner = w /\ ticket[w] = epoch
Commit(w) ==
  /\ ticket[w] > 0
  /\ IF Broken THEN TRUE ELSE (Authority(w) /\ commits = {})
  /\ commits' = commits \cup {<<w, ticket[w]>>}
  /\ stale' = (stale \/ ~Authority(w))
  /\ phase' = "done" /\ owner' = NoOwner
  /\ ticket' = [ticket EXCEPT ![w] = 0]
  /\ UNCHANGED epoch
GiveUp ==
  /\ phase = "queued" /\ epoch = 2
  /\ phase' = "failed" /\ UNCHANGED <<owner, epoch, ticket, commits, stale>>
Finish == /\ phase \in {"done", "failed"} /\ UNCHANGED vars
ClaimAny == \E w \in Workers : Claim(w)
CommitAny == \E w \in Workers : Commit(w)
Resolve == Expire \/ CommitAny
Next == ClaimAny \/ Resolve \/ GiveUp \/ Finish
Spec == Init /\ [][Next]_vars
TypeOK ==
  /\ phase \in {"queued", "running", "done", "failed"}
  /\ owner \in (Workers \cup {NoOwner}) /\ epoch \in 0..2
  /\ ticket \in [Workers -> 0..2]
  /\ commits \subseteq (Workers \X (1..2)) /\ stale \in BOOLEAN
AtMostOne == Cardinality(commits) <= 1
NoStale == ~stale
Safety == AtMostOne /\ NoStale
Progress == <>(phase \in {"done", "failed"})
FairSpec ==
  /\ Spec /\ WF_vars(ClaimAny) /\ WF_vars(Resolve) /\ WF_vars(GiveUp)
============================================================
