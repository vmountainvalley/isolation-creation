import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock

-- Mutant 2: remove ONLY (CommitVotesBacked R w Q seen) from OpenReleaseEvidence inside CanReleaseFromHold;
-- CompletionVerdict, ExactHeldReconciliation, C1.Valid, QuorumSane, and SingleInstanceLog remain intact.
def CanReleaseNoCommitBacked (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (scope : ScopeVerifier) (domain obsId instanceId : Nat)
    (seen : C1.Observation) (e : HeldEvidence) : Prop :=
  ((∃ b, CompletionVerdict R w Q seen b) ∧ ExactHeldReconciliation e ∧ C1.Valid R w Q seen) ∧
  QuorumSane R w Q F ∧ SingleInstanceLog R w Q F scope domain obsId instanceId seen e

example : CanReleaseNoCommitBacked roster unitWeight quorum faultBound (fixtureScope bothWithStray) 9 10 9 bothWithStray goodHeldEvidence := by
  exact ⟨⟨⟨true, stray_completion_verdict⟩, full_conflict_open_evidence.2.1, C1Trace.reachable_valid stray_reachable⟩,
    standard_quorum, fixture_scope bothWithStray⟩
