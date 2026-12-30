import C1Trace
import C1NoFramingBridge

namespace C1J6Wave2

-- O2's reachable trace gives C1.Valid. O3 maps each extracted same-actor pair
-- to two attributed records and rules out joint legal + faithful histories.
-- This is conditional accountability, not historical authentication.
theorem reachable_joint_evidence
    {R : List Nat} {w : Nat → Nat} {Q F : Nat}
    {O : C1.Observation} {a b : C1.Cert}
    (hReach : C1Trace.Reachable R w Q O)
    (hR : R.Nodup) (hw : C1.total w R + F < 2 * Q)
    (ha : a ∈ O.commits) (hb : b ∈ O.commits)
    (hd : a.value ≠ b.value)
    (H : Nat → List ConditionalNoFraming.Vote) :
    ∃ S, C1.RosterSubset R S ∧ F < C1.weight w R S ∧
      ∀ p ∈ S,
        (∃ x y : ConditionalNoFraming.Vote,
          (p, x) ∈ C1NoFramingBridge.project O ∧
          (p, y) ∈ C1NoFramingBridge.project O ∧
          ConditionalNoFraming.BadPair x y) ∧
        ¬ (ConditionalNoFraming.Legal (H p) ∧
          ConditionalNoFraming.AuthenticFor (C1NoFramingBridge.project O) p (H p)) := by
  obtain ⟨S, hS, hweight, hpair⟩ :=
    C1Trace.reachable_accountability hReach hR hw ha hb hd
  refine ⟨S, hS, hweight, ?_⟩
  intro p hp
  have bad := C1NoFramingBridge.pair_bridge (hpair p hp)
  refine ⟨bad, ?_⟩
  intro hboth
  exact ConditionalNoFraming.honest_no_framing
    (C1NoFramingBridge.project O) p (H p) hboth.1 hboth.2 bad

-- Cross-view conflicting certificates with 4 actors and unit weights, Q=3,
-- F=1. All additions are chronological. No honest-signing assumption is
-- made by C1Trace.Reachable, so actors 0 and 1 can produce contradicting
-- records. Every certificate is formed after its actual supporting votes.
def roster : List Nat := [0, 1, 2, 3]
def unitWeight (_ : Nat) : Nat := 1
def quorum : Nat := 3
def faultBound : Nat := 1
def certA : C1.Cert := ⟨0, 1, [0, 1, 2]⟩
def certB : C1.Cert := ⟨1, 3, [0, 1, 3]⟩

open C1Trace

def aVotes : C1.Observation :=
  addVote (addVote (addVote empty (.prepare 0 0 1 none))
    (.prepare 1 0 1 none)) (.prepare 2 0 1 none)
def aPrepared : C1.Observation := addPrep aVotes certA
def aCommitVotes : C1.Observation :=
  addVote (addVote (addVote aPrepared (.commit 0 0 1))
    (.commit 1 0 1)) (.commit 2 0 1)
def aDone : C1.Observation := addCommit aCommitVotes certA
def bVotes : C1.Observation :=
  addVote (addVote (addVote aDone (.prepare 0 1 3 none))
    (.prepare 1 1 3 none)) (.prepare 3 1 3 none)
def bPrepared : C1.Observation := addPrep bVotes certB
def bCommitVotes : C1.Observation :=
  addVote (addVote (addVote bPrepared (.commit 0 1 3))
    (.commit 1 1 3)) (.commit 3 1 3)
def both : C1.Observation := addCommit bCommitVotes certB

theorem a_roster : C1.RosterSubset roster certA.voters := by
  constructor
  · decide
  · intro p hp
    simp [certA] at hp
    rcases hp with h | h | h
    · subst p; decide
    · subst p; decide
    · subst p; decide

theorem b_roster : C1.RosterSubset roster certB.voters := by
  constructor
  · decide
  · intro p hp
    simp [certB] at hp
    rcases hp with h | h | h
    · subst p; decide
    · subst p; decide
    · subst p; decide

theorem a_weight : quorum ≤ C1.weight unitWeight roster certA.voters := by decide
theorem b_weight : quorum ≤ C1.weight unitWeight roster certB.voters := by decide

theorem prep_a_of_support {O : C1.Observation}
    (h0 : C1.Vote.prepare 0 0 1 none ∈ O.votes)
    (h1 : C1.Vote.prepare 1 0 1 none ∈ O.votes)
    (h2 : C1.Vote.prepare 2 0 1 none ∈ O.votes) :
    C1.PrepValid roster unitWeight quorum O certA := by
  refine ⟨a_roster, a_weight, ?_⟩
  intro p hp
  simp [certA] at hp
  rcases hp with h | h | h
  · subst p; exact ⟨none, h0⟩
  · subst p; exact ⟨none, h1⟩
  · subst p; exact ⟨none, h2⟩

theorem prep_b_of_support {O : C1.Observation}
    (h0 : C1.Vote.prepare 0 1 3 none ∈ O.votes)
    (h1 : C1.Vote.prepare 1 1 3 none ∈ O.votes)
    (h3 : C1.Vote.prepare 3 1 3 none ∈ O.votes) :
    C1.PrepValid roster unitWeight quorum O certB := by
  refine ⟨b_roster, b_weight, ?_⟩
  intro p hp
  simp [certB] at hp
  rcases hp with h | h | h
  · subst p; exact ⟨none, h0⟩
  · subst p; exact ⟨none, h1⟩
  · subst p; exact ⟨none, h3⟩

theorem commit_a_of_support :
    C1.CommitValid roster unitWeight quorum aCommitVotes certA := by
  refine ⟨a_roster, a_weight, ?_, ?_⟩
  · intro p hp
    simp [certA] at hp
    rcases hp with h | h | h
    · subst p; decide
    · subst p; decide
    · subst p; decide
  · exact ⟨certA, by decide,
      prep_a_of_support (by decide) (by decide) (by decide), rfl, rfl⟩

theorem commit_b_of_support :
    C1.CommitValid roster unitWeight quorum bCommitVotes certB := by
  refine ⟨b_roster, b_weight, ?_, ?_⟩
  · intro p hp
    simp [certB] at hp
    rcases hp with h | h | h
    · subst p; decide
    · subst p; decide
    · subst p; decide
  · exact ⟨certB, by decide,
      prep_b_of_support (by decide) (by decide) (by decide), rfl, rfl⟩

theorem add_prepare_none_reachable {O : C1.Observation}
    (h : Reachable roster unitWeight quorum O) (p v r : Nat) :
    Reachable roster unitWeight quorum (addVote O (.prepare p v r none)) :=
  .next h (.vote O _ True.intro)

theorem add_commit_vote_reachable {O : C1.Observation}
    (h : Reachable roster unitWeight quorum O) (p v r : Nat) :
    Reachable roster unitWeight quorum (addVote O (.commit p v r)) :=
  .next h (.vote O _ True.intro)

theorem fully_formed_conflicting_trace :
    Reachable roster unitWeight quorum both := by
  have h0 : Reachable roster unitWeight quorum empty := .initial
  have h1 : Reachable roster unitWeight quorum aVotes :=
    add_prepare_none_reachable
      (add_prepare_none_reachable (add_prepare_none_reachable h0 0 0 1) 1 0 1) 2 0 1
  have h2 : Reachable roster unitWeight quorum aPrepared :=
    .next h1 (.prep aVotes certA
      (prep_a_of_support (by decide) (by decide) (by decide)))
  have h3 : Reachable roster unitWeight quorum aCommitVotes :=
    add_commit_vote_reachable
      (add_commit_vote_reachable (add_commit_vote_reachable h2 0 0 1) 1 0 1) 2 0 1
  have h4 : Reachable roster unitWeight quorum aDone :=
    .next h3 (.commit aCommitVotes certA commit_a_of_support)
  have h5 : Reachable roster unitWeight quorum bVotes :=
    add_prepare_none_reachable
      (add_prepare_none_reachable (add_prepare_none_reachable h4 0 1 3) 1 1 3) 3 1 3
  have h6 : Reachable roster unitWeight quorum bPrepared :=
    .next h5 (.prep bVotes certB
      (prep_b_of_support (by decide) (by decide) (by decide)))
  have h7 : Reachable roster unitWeight quorum bCommitVotes :=
    add_commit_vote_reachable
      (add_commit_vote_reachable (add_commit_vote_reachable h6 0 1 3) 1 1 3) 3 1 3
  exact .next h7 (.commit bCommitVotes certB commit_b_of_support)

theorem conflicting_certs :
    certA ∈ both.commits ∧ certB ∈ both.commits ∧
    certA.value ≠ certB.value ∧ certA.view < certB.view := by decide

theorem roster_nodup : roster.Nodup := by decide
theorem weighted_threshold :
    C1.total unitWeight roster + faultBound < 2 * quorum := by decide

theorem overlap_exact :
    C1.overlap roster certA.voters certB.voters = [0, 1] := by decide
theorem overlap_exceeds_bound :
    faultBound < C1.weight unitWeight roster (C1.overlap roster certA.voters certB.voters) := by decide

-- Concrete same-actor cross-view pairs, both in the completed trace.
theorem concrete_actor_zero : C1.Slashable both 0 := by
  apply C1.Slashable.s2 0 1 1 3 none
  · decide
  · decide
  · simp [C1.InInterval]
  · decide
  · decide

theorem concrete_actor_one : C1.Slashable both 1 := by
  apply C1.Slashable.s2 0 1 1 3 none
  · decide
  · decide
  · simp [C1.InInterval]
  · decide
  · decide

-- Concrete support and the weighted two-actor set are derived from the actual trace.
theorem both_commit_valid :
    C1.CommitValid roster unitWeight quorum both certA ∧
    C1.CommitValid roster unitWeight quorum both certB := by
  have h := reachable_valid fully_formed_conflicting_trace
  exact ⟨h.2.1 certA conflicting_certs.1,
    h.2.1 certB conflicting_certs.2.1⟩

theorem concrete_culprits :
    C1.CulpritSet roster unitWeight faultBound both [0, 1] := by
  refine ⟨?_, ?_, ?_⟩
  · constructor
    · decide
    · intro p hp
      simp at hp
      rcases hp with h | h
      · subst p; decide
      · subst p; decide
  · decide
  · intro p hp
    simp at hp
    rcases hp with h | h
    · subst p; exact concrete_actor_zero
    · subst p; exact concrete_actor_one

-- Instantiate the general composed result on the full reachable witness.
-- Histories remain arbitrary; no claimed real misbehavior or framing verdict.
theorem witness_joint_evidence (H : Nat → List ConditionalNoFraming.Vote) :
    ∃ S, C1.RosterSubset roster S ∧ faultBound < C1.weight unitWeight roster S ∧
      ∀ p ∈ S,
        (∃ x y : ConditionalNoFraming.Vote,
          (p, x) ∈ C1NoFramingBridge.project both ∧
          (p, y) ∈ C1NoFramingBridge.project both ∧
          ConditionalNoFraming.BadPair x y) ∧
        ¬ (ConditionalNoFraming.Legal (H p) ∧
          ConditionalNoFraming.AuthenticFor (C1NoFramingBridge.project both) p (H p)) :=
  reachable_joint_evidence fully_formed_conflicting_trace roster_nodup weighted_threshold
    conflicting_certs.1 conflicting_certs.2.1 conflicting_certs.2.2.1 H

#print axioms reachable_joint_evidence
#print axioms fully_formed_conflicting_trace
#print axioms conflicting_certs
#print axioms weighted_threshold
#print axioms overlap_exact
#print axioms overlap_exceeds_bound
#print axioms concrete_actor_zero
#print axioms concrete_actor_one
#print axioms both_commit_valid
#print axioms concrete_culprits
#print axioms witness_joint_evidence


def citedTrace : C1.Observation :=
  C1Trace.addVote both (.prepare 0 1 4 (some (3,1)))
theorem cited_trace_reachable : C1Trace.Reachable roster unitWeight quorum citedTrace :=
  .next fully_formed_conflicting_trace (.vote both _ (by
    exact ⟨certB,by decide,(C1Trace.reachable_valid fully_formed_conflicting_trace).1 certB (by decide),rfl,rfl⟩))
theorem cited_trace_has_vote : C1.Vote.prepare 0 1 4 (some (3,1)) ∈ citedTrace.votes := by decide
#print axioms cited_trace_reachable
#print axioms cited_trace_has_vote
end C1J6Wave2
