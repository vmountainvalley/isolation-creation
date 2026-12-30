import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock
example : CanReleaseFromHold roster unitWeight quorum faultBound (fixtureScope both) 9 10 9 both ⟨1,1,0,1,false,true,9,10,9,9,10,9⟩ := by
  refine ⟨⟨⟨true,both_completion_verdict⟩,?_,full_conflict_open_evidence.2.2⟩,standard_quorum,?_⟩
  · unfold ExactHeldReconciliation; decide
  · exact fixture_scope both
