import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock

-- Mutant 3: remove ONLY (c ∈ sub.preps) from C1Trace.MatchingPrep inside ReadyFrom/BackedJustifies;
-- Reachable, Included, strict view bounds, real PrepValid, and citation equality all remain intact.
def ReadyFromNoCertMem (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (E : C1.Observation) (j v targetView : Nat) : Prop :=
  ∃ sub, C1Trace.Reachable R w Q sub ∧ C1.Included sub E ∧
    (∀ c ∈ sub.preps, c.view < targetView) ∧ (∀ c ∈ sub.commits, c.view < targetView) ∧
    ∃ c, C1.PrepValid R w Q sub c ∧ c.value = v ∧ c.view = j

def BackedJustifiesNoCertMem (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (E : C1.Observation) (a b : ConditionalNoFraming.Vote) : Prop :=
  ∃ j, b.just = some (j, b.value) ∧ ReadyFromNoCertMem R w Q E j b.value b.view ∧ a.view < j ∧ j < b.view

example : BackedJustifiesNoCertMem roster unitWeight quorum unbackedCitationObs oldCommit rePrepare := by
  refine ⟨3, by decide, ?_, by decide, by decide⟩
  refine ⟨unbackedCitationObs, unbacked_citation_reachable, ⟨fun _ h => h, fun _ h => h, fun _ h => h⟩, ?_, ?_, unbackedCitationCert, unbacked_citation_prep_valid, rfl, rfl⟩
  · intro c h; simp [unbackedCitationObs, C1Trace.addVote, C1Trace.empty] at h
  · intro c h; simp [unbackedCitationObs, C1Trace.addVote, C1Trace.empty] at h
