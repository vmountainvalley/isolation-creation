import C1J6PartialLock
open C1J6PartialLock
-- Correct old record but not highest applicable view.
example : DerivedPriorLock stalePrior multiCommitHistory := by
  intro b hb hp
  simp [multiCommitHistory] at hb
  rcases hb with hb | hb | hb
  · subst b
    refine ⟨oldCommit,⟨EarlierIn.here (by decide),by decide,rfl⟩,rfl,rfl,?_⟩
    intro c hc
    have hm : c ∈ [secondCommit,oldCommit] := earlier_tail_of_unique_head hc.1 (by decide)
    simp at hm
    rcases hm with h | h <;> subst c <;> decide
  · subst b; cases hp
  · subst b; cases hp
