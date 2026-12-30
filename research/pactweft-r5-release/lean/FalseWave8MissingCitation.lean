import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock
example : CurrentLockGuard (fun j v => ReadyFrom roster unitWeight quorum multiReadyObs j v 4)
    ⟨1,2⟩ { citedPrepare with just := none } := by
  intro _ _ _
  exact ⟨3,by decide,multiReady,by decide,by decide⟩
