import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock
-- Real prepare votes satisfy PrepValid; only certificate membership fails.
example : BackedJustifies roster unitWeight quorum unbackedCitationObs oldCommit rePrepare := by
  refine ⟨3,by decide,?_,by decide,by decide⟩
  refine ⟨unbackedCitationObs,unbacked_citation_reachable,⟨fun _ h=>h,fun _ h=>h,fun _ h=>h⟩,?_,?_,unbackedCitationCert,by decide,unbacked_citation_prep_valid,rfl,rfl⟩
  · intro c h; simp [unbackedCitationObs,C1Trace.addVote,C1Trace.empty] at h
  · intro c h; simp [unbackedCitationObs,C1Trace.addVote,C1Trace.empty] at h
