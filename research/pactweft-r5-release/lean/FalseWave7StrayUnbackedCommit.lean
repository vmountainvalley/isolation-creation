import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock
example : CanReleaseFromHold roster unitWeight quorum faultBound (fixtureScope bothWithStray) 9 10 9 bothWithStray goodHeldEvidence := by
  refine ⟨⟨⟨true,stray_completion_verdict⟩,full_conflict_open_evidence.2.1,C1Trace.reachable_valid stray_reachable,?_⟩,standard_quorum,fixture_scope bothWithStray⟩
  intro p v r hm
  rcases List.mem_cons.mp hm with he | ht
  · injection he with hp hv hr
    subst p; subst v; subst r
    refine ⟨certA,by decide,?_,by decide,by decide⟩
    exact (C1Trace.reachable_valid stray_reachable).1 certA (by decide)
  · exact C1Trace.matching_lift (C1Trace.included_vote both (.commit 0 1 1)) (both_backed p v r ht)
