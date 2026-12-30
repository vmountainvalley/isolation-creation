import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock

-- Mutant 1: remove ONLY (C1.Valid R w Q seen) from OpenReleaseEvidence inside CanReleaseFromHold;
-- CompletionVerdict, ExactHeldReconciliation, CommitVotesBacked, QuorumSane, and SingleInstanceLog remain intact.
def CanReleaseNoValid (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (scope : ScopeVerifier) (domain obsId instanceId : Nat)
    (seen : C1.Observation) (e : HeldEvidence) : Prop :=
  ((∃ b, CompletionVerdict R w Q seen b) ∧ ExactHeldReconciliation e ∧ CommitVotesBacked R w Q seen) ∧
  QuorumSane R w Q F ∧ SingleInstanceLog R w Q F scope domain obsId instanceId seen e

example : CanReleaseNoValid roster unitWeight quorum faultBound (fixtureScope voteClauseObs) 9 10 9 voteClauseObs goodHeldEvidence := by
  exact ⟨⟨⟨true, vote_clause_verdict⟩, full_conflict_open_evidence.2.1, vote_clause_backed⟩,
    standard_quorum, fixture_scope voteClauseObs⟩
