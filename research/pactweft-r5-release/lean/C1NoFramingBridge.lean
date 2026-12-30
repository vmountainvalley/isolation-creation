import C1
import ConditionalNoFraming

namespace C1NoFramingBridge

def asPrep (v r : Nat) (j : Option (Nat × Nat)) : ConditionalNoFraming.Vote :=
  ⟨.prepare, v, r, j⟩

def asCommit (v r : Nat) : ConditionalNoFraming.Vote :=
  ⟨.commit, v, r, none⟩

def projectVote : C1.Vote → Nat × ConditionalNoFraming.Vote
  | .prepare p v r j => (p, asPrep v r j)
  | .commit p v r => (p, asCommit v r)

def project (O : C1.Observation) : List (Nat × ConditionalNoFraming.Vote) :=
  O.votes.map projectVote

theorem prep_mem {O : C1.Observation} {p v r : Nat}
    {j : Option (Nat × Nat)} (h : C1.Vote.prepare p v r j ∈ O.votes) :
    (p, asPrep v r j) ∈ project O := by
  unfold project
  exact List.mem_map.mpr ⟨C1.Vote.prepare p v r j, h, rfl⟩

theorem commit_mem {O : C1.Observation} {p v r : Nat}
    (h : C1.Vote.commit p v r ∈ O.votes) : (p, asCommit v r) ∈ project O := by
  unfold project
  exact List.mem_map.mpr ⟨C1.Vote.commit p v r, h, rfl⟩

theorem interval_of_justifies (v v' r s : Nat) (j : Option (Nat × Nat))
    (h : ConditionalNoFraming.Justifies (asCommit v r) (asPrep v' s j)) :
    C1.InInterval r s v' j := by
  cases j with
  | none =>
    change False at h
    exact False.elim h
  | some pair =>
    rcases pair with ⟨k, x⟩
    change x = v' ∧ r < k ∧ k < s at h
    obtain ⟨he, hlo, hhi⟩ := h
    subst x
    exact ⟨k, rfl, hlo, hhi⟩

theorem pair_bridge {O : C1.Observation} {p : Nat}
    (hs : C1.Slashable O p) :
    ∃ a b : ConditionalNoFraming.Vote,
      (p, a) ∈ project O ∧ (p, b) ∈ project O ∧
      ConditionalNoFraming.BadPair a b := by
  cases hs with
  | s1pp v v' r j j' hn ha hb =>
    exact ⟨asPrep v r j, asPrep v' r j', prep_mem ha, prep_mem hb,
      Or.inl ⟨rfl, hn⟩⟩
  | s1cc v v' r hn ha hb =>
    exact ⟨asCommit v r, asCommit v' r, commit_mem ha, commit_mem hb,
      Or.inl ⟨rfl, hn⟩⟩
  | s1cp v v' r j hn ha hb =>
    exact ⟨asCommit v r, asPrep v' r j, commit_mem ha, prep_mem hb,
      Or.inl ⟨rfl, hn⟩⟩
  | s2 v v' r s j hn hr hj ha hb =>
    refine ⟨asCommit v r, asPrep v' s j, commit_mem ha, prep_mem hb,
      Or.inr (Or.inl ⟨rfl, rfl, hn, hr, ?_⟩)⟩
    intro h
    exact hj (interval_of_justifies v v' r s j h)

theorem weighted_joint_failure {R : List Nat} {w : Nat → Nat}
    {Q F : Nat} {O : C1.Observation} {a b : C1.Cert}
    (hR : R.Nodup) (hw : C1.total w R + F < 2 * Q)
    (hO : C1.Valid R w Q O) (ha : a ∈ O.commits) (hb : b ∈ O.commits)
    (hd : a.value ≠ b.value) (H : Nat → List ConditionalNoFraming.Vote) :
    ∃ S, C1.RosterSubset R S ∧ F < C1.weight w R S ∧
      ∀ p ∈ S, ¬ (ConditionalNoFraming.Legal (H p) ∧
        ConditionalNoFraming.AuthenticFor (project O) p (H p)) := by
  obtain ⟨S, hS, hweight, hpair⟩ :=
    C1.weighted_two_record_accountability hR hw hO ha hb hd
  refine ⟨S, hS, hweight, ?_⟩
  intro p hp hboth
  exact ConditionalNoFraming.honest_no_framing (project O) p (H p)
    hboth.1 hboth.2 (pair_bridge (hpair p hp))

-- A direct finite, typed projection witness; no cert or actual trace asserted.
def twoRecords : C1.Observation :=
  ⟨[.commit 0 0 1, .commit 0 1 1], [], []⟩

theorem pair_example : ∃ a b : ConditionalNoFraming.Vote,
    (0, a) ∈ project twoRecords ∧ (0, b) ∈ project twoRecords ∧
    ConditionalNoFraming.BadPair a b := by
  apply pair_bridge
  exact C1.Slashable.s1cc 0 1 1 (by decide) (by decide) (by decide)

theorem distinct_actor_example : (1, asCommit 1 1) ∉ project twoRecords := by decide

#print axioms prep_mem
#print axioms commit_mem
#print axioms interval_of_justifies
#print axioms pair_bridge
#print axioms weighted_joint_failure
#print axioms pair_example
#print axioms distinct_actor_example
end C1NoFramingBridge
