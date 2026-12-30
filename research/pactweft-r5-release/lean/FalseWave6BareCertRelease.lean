import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock
-- Prepared certificates, reconciliation, quorum/scope and commit backing hold.
-- Only the missing commit-vote support in Valid can reject the full gate.
example : CanReleaseFromHold roster unitWeight quorum faultBound (fixtureScope voteClauseObs) 9 10 9 voteClauseObs goodHeldEvidence := by
  refine ⟨⟨⟨true,vote_clause_verdict⟩,full_conflict_open_evidence.2.1,?_,vote_clause_backed⟩,standard_quorum,fixture_scope voteClauseObs⟩
  refine ⟨vote_clause_preps,?_,vote_clause_citation_closure⟩
  intro c hc
  simp [voteClauseObs] at hc
  rcases hc with hc|hc <;> subst c
  · refine ⟨b_roster,b_weight,?_,certB,by decide,vote_clause_preps certB (by decide),rfl,rfl⟩
    intro p hp; simp [certB] at hp
    rcases hp with hp|hp|hp <;> subst p <;> decide
  · refine ⟨a_roster,a_weight,?_,certA,by decide,vote_clause_preps certA (by decide),rfl,rfl⟩
    intro p hp; simp [certA] at hp
    rcases hp with hp|hp|hp <;> subst p <;> decide
