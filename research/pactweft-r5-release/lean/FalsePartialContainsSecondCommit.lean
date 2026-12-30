import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock
-- aDone is a valid, fully backed partial prefix of both. The false benign
-- verdict does not follow from the missing second commit in that prefix.
example : CanReleaseFromHold roster unitWeight quorum faultBound (fixtureScope aDone) 9 10 9 aDone goodHeldEvidence := by
  refine ⟨⟨⟨false,?_⟩,full_conflict_open_evidence.2.1,C1Trace.reachable_valid aDone_reachable,aDone_backed⟩,standard_quorum,fixture_scope aDone⟩
  refine ⟨⟨aDone,aDone_reachable,⟨fun _ h=>h,fun _ h=>h,fun _ h=>h⟩⟩,?_⟩
  intro whole _ _
  constructor
  · intro h; cases h
  · intro _
    decide
