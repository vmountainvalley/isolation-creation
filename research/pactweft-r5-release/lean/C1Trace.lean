import C1

namespace C1Trace
open C1

def empty : Observation := ⟨[], [], []⟩

def addVote (O : Observation) (x : Vote) : Observation :=
  ⟨x :: O.votes, O.preps, O.commits⟩

def addPrep (O : Observation) (c : Cert) : Observation :=
  ⟨O.votes, c :: O.preps, O.commits⟩

def addCommit (O : Observation) (c : Cert) : Observation :=
  ⟨O.votes, O.preps, c :: O.commits⟩

def MatchingPrep (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (O : Observation) (v r : Nat) : Prop :=
  ∃ c ∈ O.preps, PrepValid R w Q O c ∧
    c.value = v ∧ c.view = r

def CitationReady (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (O : Observation) : Vote → Prop
  | .commit _ _ _ => True
  | .prepare _ _ _ none => True
  | .prepare _ _ _ (some (j, v)) => MatchingPrep R w Q O v j

inductive Step (R : List Nat) (w : Nat → Nat) (Q : Nat) :
    Observation → Observation → Prop where
  | vote (O : Observation) (x : Vote) :
      CitationReady R w Q O x → Step R w Q O (addVote O x)
  | prep (O : Observation) (c : Cert) :
      PrepValid R w Q O c → Step R w Q O (addPrep O c)
  | commit (O : Observation) (c : Cert) :
      CommitValid R w Q O c → Step R w Q O (addCommit O c)

inductive Reachable (R : List Nat) (w : Nat → Nat) (Q : Nat) :
    Observation → Prop where
  | initial : Reachable R w Q empty
  | next {O O' : Observation} :
      Reachable R w Q O → Step R w Q O O' →
      Reachable R w Q O'

theorem prep_lift {R w Q O O' c}
    (hi : Included O O') (hp : PrepValid R w Q O c) :
    PrepValid R w Q O' c := by
  refine ⟨hp.1, hp.2.1, ?_⟩
  intro p hm
  obtain ⟨j, hj⟩ := hp.2.2 p hm
  exact ⟨j, hi.1 _ hj⟩

theorem matching_lift {R w Q O O' v r}
    (hi : Included O O') (hm : MatchingPrep R w Q O v r) :
    MatchingPrep R w Q O' v r := by
  obtain ⟨c, hc, hv, he, hr⟩ := hm
  exact ⟨c, hi.2.1 _ hc, prep_lift hi hv, he, hr⟩

theorem commit_lift {R w Q O O' c}
    (hi : Included O O') (hp : CommitValid R w Q O c) :
    CommitValid R w Q O' c := by
  refine ⟨hp.1, hp.2.1, ?_, ?_⟩
  · intro p hm
    exact hi.1 _ (hp.2.2.1 p hm)
  · obtain ⟨b, hb, hv, he, hr⟩ := hp.2.2.2
    exact ⟨b, hi.2.1 _ hb, prep_lift hi hv, he, hr⟩

theorem included_vote (O : Observation) (x : Vote) :
    Included O (addVote O x) := by
  refine ⟨?_, ?_, ?_⟩
  · intro a ha
    change a ∈ x :: O.votes
    exact List.mem_cons.mpr (Or.inr ha)
  · intro a ha
    exact ha
  · intro a ha
    exact ha

theorem included_prep (O : Observation) (c : Cert) :
    Included O (addPrep O c) := by
  refine ⟨?_, ?_, ?_⟩
  · intro a ha
    exact ha
  · intro a ha
    change a ∈ c :: O.preps
    exact List.mem_cons.mpr (Or.inr ha)
  · intro a ha
    exact ha

theorem included_commit (O : Observation) (c : Cert) :
    Included O (addCommit O c) := by
  refine ⟨?_, ?_, ?_⟩
  · intro a ha
    exact ha
  · intro a ha
    exact ha
  · intro a ha
    change a ∈ c :: O.commits
    exact List.mem_cons.mpr (Or.inr ha)

theorem valid_empty (R : List Nat) (w : Nat → Nat) (Q : Nat) :
    Valid R w Q empty := by
  simp [Valid, empty]

theorem valid_vote {R w Q O x}
    (h : Valid R w Q O)
    (hx : CitationReady R w Q O x) :
    Valid R w Q (addVote O x) := by
  have hi := included_vote O x
  refine ⟨?_, ?_, ?_⟩
  · intro c hc
    exact prep_lift hi (h.1 c hc)
  · intro c hc
    exact commit_lift hi (h.2.1 c hc)
  · intro p v r j val hm
    change Vote.prepare p v r (some (j, val)) ∈ x :: O.votes at hm
    rcases List.mem_cons.mp hm with he | hold
    · subst x
      exact matching_lift hi hx
    · exact matching_lift hi (h.2.2 p v r j val hold)

theorem valid_prep {R w Q O c}
    (h : Valid R w Q O)
    (hc : PrepValid R w Q O c) :
    Valid R w Q (addPrep O c) := by
  have hi := included_prep O c
  refine ⟨?_, ?_, ?_⟩
  · intro b hb
    change b ∈ c :: O.preps at hb
    rcases List.mem_cons.mp hb with he | hold
    · subst b
      exact prep_lift hi hc
    · exact prep_lift hi (h.1 b hold)
  · intro b hb
    exact commit_lift hi (h.2.1 b hb)
  · intro p v r j val hm
    exact matching_lift hi (h.2.2 p v r j val hm)

theorem valid_commit {R w Q O c}
    (h : Valid R w Q O)
    (hc : CommitValid R w Q O c) :
    Valid R w Q (addCommit O c) := by
  have hi := included_commit O c
  refine ⟨?_, ?_, ?_⟩
  · intro b hb
    exact prep_lift hi (h.1 b hb)
  · intro b hb
    change b ∈ c :: O.commits at hb
    rcases List.mem_cons.mp hb with he | hold
    · subst b
      exact commit_lift hi hc
    · exact commit_lift hi (h.2.1 b hold)
  · intro p v r j val hm
    exact matching_lift hi (h.2.2 p v r j val hm)

theorem reachable_valid {R w Q O}
    (h : Reachable R w Q O) :
    Valid R w Q O := by
  induction h with
  | initial => exact valid_empty R w Q
  | next _ hs ih =>
    cases hs with
    | vote x hx => exact valid_vote ih hx
    | prep c hc => exact valid_prep ih hc
    | commit c hc => exact valid_commit ih hc

theorem reachable_accountability {R w Q F O a b}
    (hReach : Reachable R w Q O)
    (hR : R.Nodup)
    (hw : total w R + F < 2 * Q)
    (ha : a ∈ O.commits) (hb : b ∈ O.commits)
    (hd : a.value ≠ b.value) :
    ∃ S, CulpritSet R w F O S :=
  weighted_two_record_accountability hR hw
    (reachable_valid hReach) ha hb hd

-- Positive nonempty trace, not a conflicting-commit example.
theorem one_vote_reachable :
    Reachable [0] (fun _ => 1) 1
      (addVote empty (.prepare 0 0 1 none)) := by
  exact .next .initial (.vote empty _ True.intro)

#print axioms reachable_valid
#print axioms reachable_accountability
#print axioms one_vote_reachable

end C1Trace
