import C1J6Wave2

namespace C1J6PartialLock
open C1J6Wave2

-- R4 §2 current-lock higher-view premise, as quoted in Pactbraid-J6-Human-Review:
-- for a different-value higher-view prepare relative to its actual prior lock,
-- cite a value-bound prepared certificate, causally earlier and strictly between.
-- ReadyFrom checks reachable included support with strictly earlier certificate views.
structure PriorLock where
  value : Nat
  view : Nat
  deriving DecidableEq

def CurrentLockGuard (ready : Nat → Nat → Prop) (l : PriorLock)
    (x : ConditionalNoFraming.Vote) : Prop :=
  x.phase = .prepare → l.value ≠ x.value → l.view < x.view →
    ∃ j, x.just = some (j, x.value) ∧ ready j x.value ∧ l.view < j ∧ j < x.view

-- The actual prior lock must conflict with the target and be no earlier than
-- the earlier conflicting commit; it need not carry that commit's value.
theorem current_lock_to_commit_relative
    {ready : Nat → Nat → Prop} {l : PriorLock}
    {old x : ConditionalNoFraming.Vote}
    (hguard : CurrentLockGuard ready l x)
    (hprep : x.phase = .prepare) (hlockConflict : l.value ≠ x.value)
    (hfloor : old.view ≤ l.view)
    (hhigher : l.view < x.view) :
    ConditionalNoFraming.Justifies old x := by
  obtain ⟨j, hj, _, hlow, hhigh⟩ := hguard hprep hlockConflict hhigher
  have hstrict : old.view < j := Nat.lt_of_le_of_lt hfloor hlow
  simp [ConditionalNoFraming.Justifies, hj, hstrict, hhigh]

-- Do not silently strengthen the published R4 rule: both extra cases below
-- are counterexamples to implication of the literal current-lock guard alone.
def oldCommit : ConditionalNoFraming.Vote := ⟨.commit, 0, 1, none⟩
def newPrepare : ConditionalNoFraming.Vote := ⟨.prepare, 1, 3, none⟩
def sameNewLock : PriorLock := ⟨1, 2⟩
def futureLock : PriorLock := ⟨0, 4⟩

theorem changed_lock_counterexample :
    CurrentLockGuard (fun _ _ => True) sameNewLock newPrepare ∧
      ¬ ConditionalNoFraming.Justifies oldCommit newPrepare := by
  constructor
  · intro _ h _
    exact False.elim (h rfl)
  · simp [ConditionalNoFraming.Justifies, newPrepare]

theorem above_target_lock_counterexample :
    CurrentLockGuard (fun _ _ => True) futureLock newPrepare ∧
      ¬ ConditionalNoFraming.Justifies oldCommit newPrepare := by
  constructor
  · intro _ _ h
    exact False.elim ((by decide : ¬ (4 : Nat) < 3) h)
  · simp [ConditionalNoFraming.Justifies, newPrepare]

-- An explicit refinement contract, not R4 equivalence. Same-view agreement
-- covers both phases and stands as an independent premise. Older-commit
-- retention and higher-target conditions are required for every relevant pair.
-- Optional prior lock derived from chronologically earlier records, with
-- a maximum-view requirement among those applicable to the target.
inductive EarlierIn (a b : ConditionalNoFraming.Vote) : List ConditionalNoFraming.Vote → Prop where
  | here {xs} : a ∈ xs → EarlierIn a b (b :: xs)
  | later {x xs} : EarlierIn a b xs → EarlierIn a b (x :: xs)
theorem earlier_member {a b H} (h : EarlierIn a b H) : a ∈ H := by
  induction h with
  | here ha => exact List.mem_cons_of_mem _ ha
  | later _ ih => exact List.mem_cons_of_mem _ ih
theorem later_member {a b H} (h : EarlierIn a b H) : b ∈ H := by
  induction h with
  | here _ => simp
  | later _ ih => exact List.mem_cons_of_mem _ ih
theorem earlier_tail_of_unique_head {a b xs} (h : EarlierIn a b (b :: xs))
    (hn : b ∉ xs) : a ∈ xs := by
  cases h with
  | here hm => exact hm
  | later h => exact False.elim (hn (later_member h))

-- earlier commit votes only
def ApplicableEarlier (a b : ConditionalNoFraming.Vote) (H : List ConditionalNoFraming.Vote) : Prop :=
  EarlierIn a b H ∧ a.view ≤ b.view ∧ a.phase = .commit

def DerivedPriorLock (prior : ConditionalNoFraming.Vote → Option PriorLock)
    (H : List ConditionalNoFraming.Vote) : Prop :=
  ∀ b ∈ H, b.phase = .prepare →
    match prior b with
    | none => ∀ a, ¬ ApplicableEarlier a b H
    | some l => ∃ a, ApplicableEarlier a b H ∧ a.value = l.value ∧ a.view = l.view ∧
        ∀ c, ApplicableEarlier c b H → c.view ≤ l.view

-- Use actual prepared-certificate support from an explicit scoped observation.
-- reachable lower-view subset of scoped observation `E`
-- This checks certificate views and reachable inclusion, NOT whether each support
-- vote preceded the citing vote in a real ordered execution log.
def ReadyFrom (R : List Nat) (w : Nat → Nat) (Q : Nat) (E : C1.Observation) (j v targetView : Nat) : Prop :=
  ∃ sub, C1Trace.Reachable R w Q sub ∧ C1.Included sub E ∧
    (∀ c ∈ sub.preps, c.view < targetView) ∧ (∀ c ∈ sub.commits, c.view < targetView) ∧
    C1Trace.MatchingPrep R w Q sub v j

def BackedJustifies (R : List Nat) (w : Nat → Nat) (Q : Nat) (E : C1.Observation)
    (a b : ConditionalNoFraming.Vote) : Prop :=
  ∃ j, b.just = some (j,b.value) ∧ ReadyFrom R w Q E j b.value b.view ∧ a.view < j ∧ j < b.view

structure LockRefinement (R : List Nat) (w : Nat → Nat) (Q : Nat) (E : C1.Observation)
    (prior : ConditionalNoFraming.Vote → Option PriorLock)
    (H : List ConditionalNoFraming.Vote) : Prop where
  sameViewAgreement : ∀ a ∈ H, ∀ b ∈ H, a.view = b.view → a.value = b.value
  guard : ∀ b ∈ H, ∀ l, prior b = some l → CurrentLockGuard (fun j v => ReadyFrom R w Q E j v b.view) l b
  retainsCommit : ∀ a ∈ H, ∀ b ∈ H,
    a.phase = .commit → b.phase = .prepare → a.value ≠ b.value → a.view < b.view →
      BackedJustifies R w Q E a b ∨
        ∃ l, prior b = some l ∧ l.value ≠ b.value ∧ a.view ≤ l.view ∧ l.view < b.view
  derivedPrior : DerivedPriorLock prior H

theorem refined_directed_no_bad {R w Q E prior H a b}
    (h : LockRefinement R w Q E prior H) (ha : a ∈ H) (hb : b ∈ H) :
    ¬ ConditionalNoFraming.DirectedBad a b := by
  rintro ⟨hc, hp, hd, hv, hj⟩
  rcases h.retainsCommit a ha b hb hc hp hd hv with ⟨j,hj',_,lo,hi⟩ | ⟨l,hl,hn,hfloor,hhigher⟩
  · apply hj
    simp [ConditionalNoFraming.Justifies,hj',lo,hi]
  · exact hj (current_lock_to_commit_relative (h.guard b hb l hl) hp hn hfloor hhigher)
theorem refined_no_bad {R w Q E prior H a b}
    (h : LockRefinement R w Q E prior H) (ha : a ∈ H) (hb : b ∈ H) :
    ¬ ConditionalNoFraming.BadPair a b := by
  intro bad
  rcases bad with ⟨hv,hd⟩ | hd | hd
  · exact hd (h.sameViewAgreement a ha b hb hv)
  · exact refined_directed_no_bad h ha hb hd
  · exact refined_directed_no_bad h hb ha hd

theorem reachable_refined_lock_joint_failure
    {R : List Nat} {w : Nat → Nat} {Q F : Nat}
    {O : C1.Observation} {a b : C1.Cert}
    (reach : C1Trace.Reachable R w Q O) (hR : R.Nodup) (hw : C1.total w R + F < 2 * Q)
    (ha : a ∈ O.commits) (hb : b ∈ O.commits) (hd : a.value ≠ b.value)
    (H : Nat → List ConditionalNoFraming.Vote)
    (E : Nat → C1.Observation)
    (prior : Nat → ConditionalNoFraming.Vote → Option PriorLock) :
    ∃ S, C1.RosterSubset R S ∧ F < C1.weight w R S ∧
      (∀ p ∈ S, C1.Slashable O p) ∧
      ∀ p ∈ S, ¬ (LockRefinement R w Q (E p) (prior p) (H p) ∧
        ConditionalNoFraming.AuthenticFor (C1NoFramingBridge.project O) p (H p)) := by
  obtain ⟨S,sub,excess,pairs⟩ := C1Trace.reachable_accountability reach hR hw ha hb hd
  refine ⟨S,sub,excess,pairs,?_⟩
  intro p hp h
  obtain ⟨x,y,hx,hy,bad⟩ := C1NoFramingBridge.pair_bridge (pairs p hp)
  exact refined_no_bad h.1 (h.2 x hx) (h.2 y hy) bad

-- Partial evidence: positive retained pairs persist monotonically;
-- absence of a conflicting certificate in a surviving subset proves nothing.
theorem surviving_pair_persists {O O' : C1.Observation} {p : Nat}
    (hi : C1.Included O O') (h : C1.Slashable O p) :
    ∃ a b : ConditionalNoFraming.Vote,
      (p, a) ∈ C1NoFramingBridge.project O' ∧
      (p, b) ∈ C1NoFramingBridge.project O' ∧
      ConditionalNoFraming.BadPair a b :=
  C1NoFramingBridge.pair_bridge (C1.open_world_monotonicity hi h)

def ConflictCommit (O : C1.Observation) : Prop :=
  ∃ a b, a ∈ O.commits ∧ b ∈ O.commits ∧ a.value ≠ b.value

def partialObs : C1.Observation := ⟨[.commit 0 0 1], [], []⟩

theorem aDone_reachable : C1Trace.Reachable roster unitWeight quorum aDone := by
  have h0 : C1Trace.Reachable roster unitWeight quorum C1Trace.empty := .initial
  have h1 : C1Trace.Reachable roster unitWeight quorum aVotes :=
    add_prepare_none_reachable
      (add_prepare_none_reachable (add_prepare_none_reachable h0 0 0 1) 1 0 1) 2 0 1
  have h2 : C1Trace.Reachable roster unitWeight quorum aPrepared :=
    .next h1 (.prep aVotes certA (prep_a_of_support (by decide) (by decide) (by decide)))
  have h3 : C1Trace.Reachable roster unitWeight quorum aCommitVotes :=
    add_commit_vote_reachable
      (add_commit_vote_reachable (add_commit_vote_reachable h2 0 0 1) 1 0 1) 2 0 1
  exact .next h3 (.commit aCommitVotes certA commit_a_of_support)

theorem partial_in_aDone : C1.Included partialObs aDone := by
  refine ⟨?_, ?_, ?_⟩
  · intro x hx
    simp [partialObs] at hx
    subst x
    decide
  · intro x hx
    simp [partialObs] at hx
  · intro x hx
    simp [partialObs] at hx

theorem partial_in_both : C1.Included partialObs both := by
  refine ⟨?_, ?_, ?_⟩
  · intro x hx
    simp [partialObs] at hx
    subst x
    decide
  · intro x hx
    simp [partialObs] at hx
  · intro x hx
    simp [partialObs] at hx

theorem no_conflict_aDone : ¬ ConflictCommit aDone := by
  rintro ⟨a, b, ha, hb, hd⟩
  simp [aDone, aCommitVotes, aPrepared, aVotes, C1Trace.addCommit,
    C1Trace.addPrep, C1Trace.addVote, C1Trace.empty] at ha hb
  subst a; subst b
  exact hd rfl

theorem conflict_both : ConflictCommit both :=
  ⟨certA, certB, conflicting_certs.1, conflicting_certs.2.1, conflicting_certs.2.2.1⟩

-- The same literal partial observation has two reachable completions with
-- opposite conflict truth. A binary factual verdict cannot be sound for both.
def CompletionVerdict (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (seen : C1.Observation) (b : Bool) : Prop :=
  (∃ full : C1.Observation, C1Trace.Reachable R w Q full ∧ C1.Included seen full) ∧
  ∀ full : C1.Observation, C1Trace.Reachable R w Q full →
    C1.Included seen full → (b = true ↔ ConflictCommit full)

theorem partial_no_binary_verdict : ¬ ∃ b, CompletionVerdict roster unitWeight quorum partialObs b := by
  rintro ⟨b, h⟩
  have ht := (h.2 both fully_formed_conflicting_trace partial_in_both).2 conflict_both
  exact no_conflict_aDone ((h.2 aDone aDone_reachable partial_in_aDone).1 ht)

-- Symbolic held-occurrence boundary: complete evidence is only one required
-- condition. Exact identity, independent actor, effects and custody
-- reconciliation remain independent premises, not consequences of math.
structure HeldEvidence where
  occurrence : Nat
  receiptOccurrence : Nat
  writer : Nat
  verifier : Nat
  effectsSettled : Bool
  custodySettled : Bool
  domain : Nat
  obsId : Nat
  instanceId : Nat
  receiptDomain : Nat
  receiptObsId : Nat
  receiptInstanceId : Nat
  deriving DecidableEq

def ExactHeldReconciliation (e : HeldEvidence) : Prop :=
  e.occurrence = e.receiptOccurrence ∧ e.writer ≠ e.verifier ∧
  e.effectsSettled = true ∧ e.custodySettled = true

-- Individual commit votes, not just certificate labels, need actual prepared support.
def CommitVotesBacked (R : List Nat) (w : Nat → Nat) (Q : Nat) (O : C1.Observation) : Prop :=
  ∀ p v r, C1.Vote.commit p v r ∈ O.votes → C1Trace.MatchingPrep R w Q O v r

def OpenReleaseEvidence (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (seen : C1.Observation) (e : HeldEvidence) : Prop :=
  (∃ b, CompletionVerdict R w Q seen b) ∧ ExactHeldReconciliation e ∧ C1.Valid R w Q seen ∧ CommitVotesBacked R w Q seen

theorem partial_must_remain_held (e : HeldEvidence) :
    ¬ OpenReleaseEvidence roster unitWeight quorum partialObs e := by
  intro h
  exact partial_no_binary_verdict h.1

theorem wrong_occurrence_holds {R : List Nat} {w : Nat → Nat} {Q : Nat} {seen : C1.Observation} {e : HeldEvidence}
    (h : e.occurrence ≠ e.receiptOccurrence) : ¬ OpenReleaseEvidence R w Q seen e := by
  intro he
  exact h he.2.1.1

theorem unknown_effects_hold {R : List Nat} {w : Nat → Nat} {Q : Nat} {seen : C1.Observation} {e : HeldEvidence}
    (h : e.effectsSettled = false) : ¬ OpenReleaseEvidence R w Q seen e := by
  intro he
  have e' := he.2.1.2.2.1
  rw [h] at e'
  exact (by decide : false ≠ true) e'


-- Concrete legal two-commit history, with a later distinct-value prepare.
-- The supporting observation is reachable, included, and earlier; no crypto claim.
def secondCommit : ConditionalNoFraming.Vote := ⟨.commit, 1, 2, none⟩
def citedPrepare : ConditionalNoFraming.Vote := ⟨.prepare, 2, 4, some (3,2)⟩
def multiCommitHistory : List ConditionalNoFraming.Vote := [citedPrepare, secondCommit, oldCommit]
def multiPrior (_ : ConditionalNoFraming.Vote) : Option PriorLock := some ⟨1,2⟩
def multiReadyCert : C1.Cert := ⟨2,3,[0,1,3]⟩
def multiReadyObs : C1.Observation :=
  ⟨[.prepare 0 2 3 none,.prepare 1 2 3 none,.prepare 3 2 3 none],[multiReadyCert],[]⟩
theorem multiReady : ReadyFrom roster unitWeight quorum multiReadyObs 3 2 4 := by
  have prepOK : C1.PrepValid roster unitWeight quorum
      (C1Trace.addVote (C1Trace.addVote (C1Trace.addVote C1Trace.empty (.prepare 3 2 3 none)) (.prepare 1 2 3 none)) (.prepare 0 2 3 none)) multiReadyCert := by
    refine ⟨b_roster,b_weight,?_⟩
    intro p hp
    simp [multiReadyCert] at hp
    rcases hp with hp | hp | hp <;> subst p <;> exact ⟨none,by decide⟩
  have reach : C1Trace.Reachable roster unitWeight quorum multiReadyObs :=
    .next (add_prepare_none_reachable (add_prepare_none_reachable (add_prepare_none_reachable .initial 3 2 3) 1 2 3) 0 2 3) (.prep _ multiReadyCert prepOK)
  refine ⟨multiReadyObs,reach,⟨fun _ h=>h,fun _ h=>h,fun _ h=>h⟩,?_,?_,multiReadyCert,by decide,?_,rfl,rfl⟩
  · intro c hc; simp [multiReadyObs] at hc; subst c; decide
  · intro c hc; simp [multiReadyObs] at hc
  · exact (C1Trace.reachable_valid reach).1 multiReadyCert (by decide)

theorem reprepareReady : ReadyFrom roster unitWeight quorum both 3 1 4 := by
  have h := C1Trace.reachable_valid fully_formed_conflicting_trace
  refine ⟨both,fully_formed_conflicting_trace,⟨fun _ h=>h,fun _ h=>h,fun _ h=>h⟩,?_,?_,certB,by decide,h.1 certB (by decide),rfl,rfl⟩
  · intro c hc
    simp [both,bCommitVotes,bPrepared,bVotes,aDone,aCommitVotes,aPrepared,aVotes,C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote,C1Trace.empty] at hc
    rcases hc with hc | hc <;> subst c <;> decide
  · intro c hc
    simp [both,bCommitVotes,bPrepared,bVotes,aDone,aCommitVotes,aPrepared,aVotes,C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote,C1Trace.empty] at hc
    rcases hc with hc | hc <;> subst c <;> decide

theorem multi_commit_legal : ConditionalNoFraming.Legal multiCommitHistory := by
  have h1 : ConditionalNoFraming.Legal [oldCommit] := by
    apply ConditionalNoFraming.Legal.cons ConditionalNoFraming.Legal.nil
    · trivial
    · simp [ConditionalNoFraming.PrepareGuard, oldCommit]
  have h2 : ConditionalNoFraming.Legal [secondCommit, oldCommit] := by
    apply ConditionalNoFraming.Legal.cons h1
    · simp [ConditionalNoFraming.NextOrder, secondCommit, oldCommit]
    · simp [ConditionalNoFraming.PrepareGuard, secondCommit]
  apply ConditionalNoFraming.Legal.cons h2
  · simp [ConditionalNoFraming.NextOrder, citedPrepare, secondCommit]
  · intro _
    right
    exact ⟨3, by decide, by decide, by decide⟩


theorem multi_derived : DerivedPriorLock multiPrior multiCommitHistory := by
  intro b hb hp
  simp [multiCommitHistory] at hb
  rcases hb with hb | hb | hb
  · subst b
    refine ⟨secondCommit,⟨EarlierIn.here (by decide),by decide,rfl⟩,rfl,rfl,?_⟩
    intro c hc
    have hm : c ∈ [secondCommit,oldCommit] := earlier_tail_of_unique_head hc.1 (by decide)
    simp at hm
    rcases hm with h | h <;> subst c <;> decide
  · subst b; cases hp
  · subst b; cases hp

theorem multi_commit_refinement : LockRefinement roster unitWeight quorum multiReadyObs multiPrior multiCommitHistory := by
  constructor
  · intro a ha b hb
    simp [multiCommitHistory] at ha hb
    rcases ha with ha | ha | ha <;> rcases hb with hb | hb | hb <;> subst a <;> subst b <;> decide
  · intro b hb l hl
    have he : some (⟨1,2⟩ : PriorLock) = some l := hl
    have he' := Option.some.inj he
    subst l
    simp [multiCommitHistory] at hb
    rcases hb with hb | hb | hb
    · subst b; intro _ _ _; exact ⟨3,by decide,multiReady,by decide,by decide⟩
    · subst b; intro h _ _; cases h
    · subst b; intro h _ _; cases h
  · intro a ha b hb hc hp hd hv
    simp [multiCommitHistory] at ha hb
    rcases ha with ha | ha | ha <;> rcases hb with hb | hb | hb <;>
      subst a <;> subst b <;> simp [oldCommit,secondCommit,citedPrepare] at hc hp hd hv <;>
      right <;> exact ⟨⟨1,2⟩,rfl,by decide,by decide,by decide⟩
  · exact multi_derived

theorem multi_commit_positive_witness :
    ConditionalNoFraming.Legal multiCommitHistory ∧
    LockRefinement roster unitWeight quorum multiReadyObs multiPrior multiCommitHistory ∧
    multiPrior citedPrepare ≠ some ⟨oldCommit.value,oldCommit.view⟩ :=
  ⟨multi_commit_legal,multi_commit_refinement,by decide⟩

-- Nonempty completion requirement prevents vacuous universal verdicts.
def malformedCert : C1.Cert := ⟨0,1,[]⟩
def malformedObs : C1.Observation := ⟨[],[],[malformedCert]⟩

theorem malformed_no_reachable_completion :
    ¬ ∃ full : C1.Observation, C1Trace.Reachable roster unitWeight quorum full ∧ C1.Included malformedObs full := by
  rintro ⟨full, reach, incl⟩
  have hc : malformedCert ∈ full.commits := incl.2.2 malformedCert (by decide)
  have hv := (C1Trace.reachable_valid reach).2.1 malformedCert hc
  exact (by decide : ¬ quorum ≤ C1.weight unitWeight roster malformedCert.voters) hv.2.1

theorem malformed_unreachable_must_stay_held (e : HeldEvidence) :
    ¬ OpenReleaseEvidence roster unitWeight quorum malformedObs e := by
  rintro ⟨⟨b, hv⟩,_⟩
  exact malformed_no_reachable_completion hv.1

theorem both_completion_verdict : CompletionVerdict roster unitWeight quorum both true := by
  refine ⟨⟨both, fully_formed_conflicting_trace, ?_⟩, ?_⟩
  · exact ⟨fun _ h => h, fun _ h => h, fun _ h => h⟩
  · intro full _ inc
    constructor
    · intro _
      obtain ⟨a,b,ha,hb,hd⟩ := conflict_both
      exact ⟨a,b,inc.2.2 a ha,inc.2.2 b hb,hd⟩
    · intro _
      rfl

def goodHeldEvidence : HeldEvidence := ⟨1,1,0,1,true,true,9,10,9,9,10,9⟩
theorem aDone_backed : CommitVotesBacked roster unitWeight quorum aDone := by
  intro p v r hm
  have hvr : v = 0 ∧ r = 1 := by
    simp [aDone,aCommitVotes,aPrepared,aVotes,C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote,C1Trace.empty] at hm
    omega
  obtain ⟨rfl,rfl⟩ := hvr
  exact ((C1Trace.reachable_valid aDone_reachable).2.1 certA (by decide)).2.2.2

theorem both_backed : CommitVotesBacked roster unitWeight quorum both := by
  intro p v r hm
  have hvr : (v = 0 ∧ r = 1) ∨ (v = 1 ∧ r = 3) := by
    simp [both,bCommitVotes,bPrepared,bVotes,aDone,aCommitVotes,aPrepared,aVotes,
      C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote,C1Trace.empty] at hm
    omega
  rcases hvr with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩
  · exact ((C1Trace.reachable_valid fully_formed_conflicting_trace).2.1 certA (by decide)).2.2.2
  · exact ((C1Trace.reachable_valid fully_formed_conflicting_trace).2.1 certB (by decide)).2.2.2

theorem full_conflict_open_evidence : OpenReleaseEvidence roster unitWeight quorum both goodHeldEvidence := by
  refine ⟨⟨true,both_completion_verdict⟩,?_,C1Trace.reachable_valid fully_formed_conflicting_trace,both_backed⟩
  unfold ExactHeldReconciliation
  decide

theorem aDone_in_both : C1.Included aDone both := by
  refine ⟨?_,?_,?_⟩
  · intro x hx
    simp [both,bCommitVotes,bPrepared,bVotes,C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote]
    exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr (Or.inr hx)))))
  · intro x hx
    simp [both,bCommitVotes,bPrepared,bVotes,C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote]
    exact Or.inr hx
  · intro x hx
    simp [both,bCommitVotes,bPrepared,bVotes,C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote]
    exact Or.inr hx

theorem aDone_open_held (e : HeldEvidence) : ¬ OpenReleaseEvidence roster unitWeight quorum aDone e := by
  rintro ⟨⟨b,h⟩,_⟩
  have ht := (h.2 both fully_formed_conflicting_trace aDone_in_both).2 conflict_both
  exact no_conflict_aDone ((h.2 aDone aDone_reachable ⟨fun _ m => m,fun _ m => m,fun _ m => m⟩).1 ht)

theorem same_writer_verifier_holds {R w Q seen e}
    (he : e.writer = e.verifier) : ¬ OpenReleaseEvidence R w Q seen e :=
  fun h => h.2.1.2.1 he
theorem unsettled_custody_holds {R w Q seen e}
    (he : e.custodySettled = false) : ¬ OpenReleaseEvidence R w Q seen e := by
  intro h
  have ht := h.2.1.2.2.2
  rw [he] at ht
  exact (by decide : false ≠ true) ht

-- Policy boundary: benign release additionally requires verified closed-log
-- completeness in the real controller; this open-world abstraction supplies
-- no such custody/closure proof. Ambiguous or unreachable observations HOLD.

-- Direct justification branch with certificate support, current lock agrees with target.
def rePrepare : ConditionalNoFraming.Vote := ⟨.prepare, 1, 4, some (3,1)⟩
def rePrepareHistory : List ConditionalNoFraming.Vote := [rePrepare, secondCommit, oldCommit]
theorem reprepare_legal : ConditionalNoFraming.Legal rePrepareHistory := by
  have h1 : ConditionalNoFraming.Legal [oldCommit] := by
    apply ConditionalNoFraming.Legal.cons ConditionalNoFraming.Legal.nil
    · trivial
    · simp [ConditionalNoFraming.PrepareGuard, oldCommit]
  have h2 : ConditionalNoFraming.Legal [secondCommit, oldCommit] := by
    apply ConditionalNoFraming.Legal.cons h1
    · simp [ConditionalNoFraming.NextOrder, secondCommit, oldCommit]
    · simp [ConditionalNoFraming.PrepareGuard, secondCommit]
  apply ConditionalNoFraming.Legal.cons h2
  · simp [ConditionalNoFraming.NextOrder, rePrepare, secondCommit]
  · intro _
    right
    exact ⟨3, by decide, by decide, by decide⟩


theorem reprepare_derived : DerivedPriorLock multiPrior rePrepareHistory := by
  intro b hb hp
  simp [rePrepareHistory] at hb
  rcases hb with hb | hb | hb
  · subst b
    refine ⟨secondCommit,⟨EarlierIn.here (by decide),by decide,rfl⟩,rfl,rfl,?_⟩
    intro c hc
    have hm : c ∈ [secondCommit,oldCommit] := earlier_tail_of_unique_head hc.1 (by decide)
    simp at hm
    rcases hm with h | h <;> subst c <;> decide
  · subst b; cases hp
  · subst b; cases hp
theorem reprepare_refinement : LockRefinement roster unitWeight quorum both multiPrior rePrepareHistory := by
  constructor
  · intro a ha b hb
    simp [rePrepareHistory] at ha hb
    rcases ha with ha | ha | ha <;> rcases hb with hb | hb | hb <;> subst a <;> subst b <;> decide
  · intro b hb l hl
    have he : some (⟨1,2⟩ : PriorLock) = some l := hl
    have he' := Option.some.inj he
    subst l
    simp [rePrepareHistory] at hb
    rcases hb with hb | hb | hb
    · subst b; intro _ hn _; exact False.elim (hn rfl)
    · subst b; intro h _ _; cases h
    · subst b; intro h _ _; cases h
  · intro a ha b hb hc hp hd hv
    simp [rePrepareHistory] at ha hb
    rcases ha with ha | ha | ha <;> rcases hb with hb | hb | hb <;>
      subst a <;> subst b <;> simp [oldCommit,secondCommit,rePrepare] at hc hp hd hv <;>
      left <;> exact ⟨3,by decide,reprepareReady,by decide,by decide⟩
  · exact reprepare_derived
theorem honest_reprepare_positive :
    ConditionalNoFraming.Legal rePrepareHistory ∧
    LockRefinement roster unitWeight quorum both multiPrior rePrepareHistory ∧
    BackedJustifies roster unitWeight quorum both oldCommit rePrepare :=
  ⟨reprepare_legal,reprepare_refinement,⟨3,by decide,reprepareReady,by decide,by decide⟩⟩

def inventedPrior (_ : ConditionalNoFraming.Vote) : Option PriorLock := some ⟨99,2⟩
def stalePrior (_ : ConditionalNoFraming.Vote) : Option PriorLock := some ⟨0,1⟩
theorem invented_prior_rejected : ¬ DerivedPriorLock inventedPrior multiCommitHistory := by
  intro h
  obtain ⟨a,earlier,hv,_,_⟩ := h citedPrepare (by decide) rfl
  have hm := earlier_member earlier.1
  simp [multiCommitHistory] at hm
  rcases hm with hm | hm | hm <;> subst a <;>
    simp [oldCommit,secondCommit,citedPrepare] at hv
theorem stale_prior_rejected : ¬ DerivedPriorLock stalePrior multiCommitHistory := by
  intro h
  obtain ⟨_,_,_,_,maximum⟩ := h citedPrepare (by decide) rfl
  exact (by decide : ¬ (2 : Nat) ≤ 1) (maximum secondCommit ⟨EarlierIn.here (by decide),by decide,rfl⟩)

def firstPrepare : ConditionalNoFraming.Vote := ⟨.prepare,0,1,none⟩
def actorZeroHistory : List ConditionalNoFraming.Vote := [oldCommit,firstPrepare]
def nonePrior (_ : ConditionalNoFraming.Vote) : Option PriorLock := none
theorem noEarlierFirst {a} (h : EarlierIn a firstPrepare actorZeroHistory) : False := by
  cases h with
  | later h =>
    cases h with
    | here hm => simp at hm
    | later h => cases h
theorem first_prepare_derived : DerivedPriorLock nonePrior actorZeroHistory := by
  intro b hb hp
  simp [actorZeroHistory] at hb
  rcases hb with hb | hb
  · subst b; cases hp
  · subst b; intro a ha; exact noEarlierFirst ha.1
theorem actor_zero_legal : ConditionalNoFraming.Legal actorZeroHistory := by
  have h : ConditionalNoFraming.Legal [firstPrepare] := by
    apply ConditionalNoFraming.Legal.cons ConditionalNoFraming.Legal.nil
    · trivial
    · intro _; exact Or.inl rfl
  apply ConditionalNoFraming.Legal.cons h
  · simp [ConditionalNoFraming.NextOrder, firstPrepare,oldCommit]
  · simp [ConditionalNoFraming.PrepareGuard,oldCommit]
theorem actor_zero_refinement : LockRefinement roster unitWeight quorum aDone nonePrior actorZeroHistory := by
  constructor
  · intro a ha b hb
    simp [actorZeroHistory] at ha hb
    rcases ha with ha | ha <;> rcases hb with hb | hb <;> subst a <;> subst b <;> decide
  · intro b _ l h
    cases h
  · intro a ha b hb hc hp hd hv
    simp [actorZeroHistory] at ha hb
    rcases ha with ha | ha <;> rcases hb with hb | hb <;> subst a <;> subst b <;>
      simp [oldCommit,firstPrepare] at hc hp hd hv
  · exact first_prepare_derived
theorem actor_zero_authentic : ConditionalNoFraming.AuthenticFor
    (C1NoFramingBridge.project aDone) 0 actorZeroHistory := by
  intro v hm
  simpa [aDone,aCommitVotes,aPrepared,aVotes,C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote,C1Trace.empty,
    C1NoFramingBridge.project,C1NoFramingBridge.projectVote,C1NoFramingBridge.asCommit,
    C1NoFramingBridge.asPrep,actorZeroHistory,oldCommit,firstPrepare] using hm
theorem honest_first_prepare_positive :
    ConditionalNoFraming.Legal actorZeroHistory ∧
    LockRefinement roster unitWeight quorum aDone nonePrior actorZeroHistory ∧
    ConditionalNoFraming.AuthenticFor (C1NoFramingBridge.project aDone) 0 actorZeroHistory :=
  ⟨actor_zero_legal,actor_zero_refinement,actor_zero_authentic⟩

theorem partial_valid : C1.Valid roster unitWeight quorum partialObs := by
  exact C1Trace.reachable_valid
    (add_commit_vote_reachable .initial 0 0 1)

def bareGateObs : C1.Observation := ⟨[],[],[certA,certB]⟩
theorem bare_gate_certs_cannot_release (e : HeldEvidence) :
    ¬ OpenReleaseEvidence roster unitWeight quorum bareGateObs e := by
  intro h
  have hc := h.2.2.1.2.1 certA (by decide)
  have hm := hc.2.2.1 0 (by decide)
  exact (by decide : C1.Vote.commit 0 0 1 ∉ bareGateObs.votes) hm

theorem bare_in_both : C1.Included bareGateObs both := by
  refine ⟨?_, ?_, ?_⟩
  · intro x hx; simp [bareGateObs] at hx
  · intro x hx; simp [bareGateObs] at hx
  · intro x hx
    simp [bareGateObs] at hx
    rcases hx with hx | hx
    · subst x; decide
    · subst x; decide

theorem bare_completion_verdict : CompletionVerdict roster unitWeight quorum bareGateObs true := by
  refine ⟨⟨both, fully_formed_conflicting_trace, bare_in_both⟩, ?_⟩
  intro full _ incl
  constructor
  · intro _
    exact ⟨certA,certB,incl.2.2 certA (by decide),incl.2.2 certB (by decide),by decide⟩
  · intro _
    rfl

-- This structural closure evidence is not an authenticated release gate.
-- For open evidence all reachable consistent completions are covered.
-- For closed evidence the supplied occurrence-bound boundary must cover
-- every consistent boundary completion, and attest uniqueness of the log.
structure ClosureBound (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (seen : C1.Observation) (occurrence : Nat) (admissible : C1.Observation → Prop)
    (boundary : Nat → C1.Observation → Prop) (closed : Bool) : Prop where
  seenAdmitted : admissible seen
  consistent : ∀ full, admissible full → C1Trace.Reachable R w Q full ∧ C1.Included seen full
  coverage : ∀ full, C1Trace.Reachable R w Q full → C1.Included seen full →
    (closed = false ∨ boundary occurrence full) → admissible full
  withinClosed : closed = true → ∀ full, admissible full → boundary occurrence full
  boundaryUnique : closed = true → ∀ full, boundary occurrence full → full = seen

structure ClosedReleaseEvidence (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (admissible : C1.Observation → Prop) (boundary : Nat → C1.Observation → Prop)
    (closed : Bool) (seen : C1.Observation) (b : Bool) (e : HeldEvidence) : Prop where
  validSeen : C1.Valid R w Q seen
  backed : CommitVotesBacked R w Q seen
  reconciled : ExactHeldReconciliation e
  bound : ClosureBound R w Q seen e.occurrence admissible boundary closed
  benignClosed : b = false → closed = true
  sound : ∀ full, admissible full → (b = true ↔ ConflictCommit full)

theorem closed_log_verdict_sound {R w Q admissible boundary closed seen b e}
    (h : ClosedReleaseEvidence R w Q admissible boundary closed seen b e)
    {full : C1.Observation} (hf : admissible full) :
    b = true ↔ ConflictCommit full := h.sound full hf

def singletonBoundary (seen : C1.Observation) (occurrence : Nat) (o : Nat) (whole : C1.Observation) : Prop :=
  o = occurrence ∧ whole = seen

theorem closed_singleton_bound {R w Q seen occurrence}
    (reach : C1Trace.Reachable R w Q seen) :
    ClosureBound R w Q seen occurrence (fun full => full = seen)
      (singletonBoundary seen occurrence) true := by
  constructor
  · rfl
  · intro full h; subst full
    exact ⟨reach,fun _ m => m,fun _ m => m,fun _ m => m⟩
  · intro full _ _ h
    rcases h with h | h
    · cases h
    · exact h.2
  · intro _ full h; exact ⟨rfl,h⟩
  · intro _ full h; exact h.2

theorem closed_log_benign_positive :
    ClosedReleaseEvidence roster unitWeight quorum (fun full => full = aDone)
      (singletonBoundary aDone goodHeldEvidence.occurrence) true aDone false goodHeldEvidence := by
  refine ⟨C1Trace.reachable_valid aDone_reachable,aDone_backed,full_conflict_open_evidence.2.1,
    closed_singleton_bound aDone_reachable,fun _ => rfl,?_⟩
  intro full h; subst full
  constructor
  · intro h; cases h
  · intro c; exact False.elim (no_conflict_aDone c)

theorem closed_conflict_positive :
    ClosedReleaseEvidence roster unitWeight quorum (fun full => full = both)
      (singletonBoundary both goodHeldEvidence.occurrence) true both true goodHeldEvidence := by
  refine ⟨C1Trace.reachable_valid fully_formed_conflicting_trace,both_backed,full_conflict_open_evidence.2.1,
    closed_singleton_bound fully_formed_conflicting_trace,?_ ,?_⟩
  · intro h; cases h
  · intro full h; subst full
    exact ⟨fun _ => conflict_both,fun _ => rfl⟩

theorem partial_closed_stays_held_when_both_admitted {admissible boundary closed b e}
    (ha : admissible aDone) (hb : admissible both) :
    ¬ ClosedReleaseEvidence roster unitWeight quorum admissible boundary closed partialObs b e := by
  intro h
  exact no_conflict_aDone ((h.sound aDone ha).1 ((h.sound both hb).2 conflict_both))

theorem no_closed_log_release_without_completeness {R w Q admissible boundary closed seen b e}
    (hn : ¬ ClosureBound R w Q seen e.occurrence admissible boundary closed) :
    ¬ ClosedReleaseEvidence R w Q admissible boundary closed seen b e := fun h => hn h.bound

-- The main gate is now commit-backed by construction. The name deliberately
-- makes no claim that individual votes encode slots/epochs.
def CommitBackedEvidence (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (O : C1.Observation) (e : HeldEvidence) : Prop :=
  OpenReleaseEvidence R w Q O e

def bothWithStray : C1.Observation := C1Trace.addVote both (.commit 0 1 1)
theorem stray_commit_open_evidence_impossible (e : HeldEvidence) :
    ¬ OpenReleaseEvidence roster unitWeight quorum bothWithStray e := by
  intro h
  obtain ⟨c,hc,_,hv,hr⟩ := h.2.2.2 0 1 1 (by decide)
  simp [bothWithStray,both,bCommitVotes,bPrepared,bVotes,aDone,aCommitVotes,aPrepared,aVotes,
    C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote,C1Trace.empty] at hc
  rcases hc with hc | hc <;> subst c <;> simp [certA,certB] at hv hr

def unpreparedConflictingVotes : C1.Observation :=
  ⟨[.commit 0 0 1,.commit 0 1 1],[],[]⟩
theorem unprepared_conflicting_cannot_release (e : HeldEvidence) :
    ¬ CommitBackedEvidence roster unitWeight quorum unpreparedConflictingVotes e := by
  intro h
  obtain ⟨c,hc,_,_,_⟩ := h.2.2.2 0 0 1 (by decide)
  simp [unpreparedConflictingVotes] at hc

#print axioms stale_prior_rejected
#print axioms honest_first_prepare_positive
#print axioms closed_conflict_positive
#print axioms partial_closed_stays_held_when_both_admitted
#print axioms same_writer_verifier_holds
#print axioms unsettled_custody_holds

theorem stray_reachable : C1Trace.Reachable roster unitWeight quorum bothWithStray :=
  add_commit_vote_reachable fully_formed_conflicting_trace 0 1 1
theorem stray_completion_verdict : CompletionVerdict roster unitWeight quorum bothWithStray true := by
  refine ⟨⟨bothWithStray,stray_reachable,?_⟩,?_⟩
  · exact ⟨fun _ h => h,fun _ h => h,fun _ h => h⟩
  · intro full _ inc
    constructor
    · intro _
      exact ⟨certA,certB,inc.2.2 certA (by decide),inc.2.2 certB (by decide),by decide⟩
    · intro _; rfl

#print axioms stray_commit_open_evidence_impossible
#print axioms earlier_member
#print axioms multi_derived
#print axioms honest_reprepare_positive
#print axioms invented_prior_rejected
#print axioms bare_gate_certs_cannot_release
#print axioms closed_log_verdict_sound
#print axioms closed_log_benign_positive
#print axioms no_closed_log_release_without_completeness
#print axioms unprepared_conflicting_cannot_release

#print axioms multi_commit_positive_witness
#print axioms malformed_no_reachable_completion
#print axioms malformed_unreachable_must_stay_held
#print axioms full_conflict_open_evidence

#print axioms current_lock_to_commit_relative
#print axioms changed_lock_counterexample
#print axioms above_target_lock_counterexample
#print axioms refined_no_bad
#print axioms reachable_refined_lock_joint_failure
#print axioms surviving_pair_persists
#print axioms partial_no_binary_verdict
#print axioms partial_must_remain_held
#print axioms wrong_occurrence_holds
#print axioms unknown_effects_hold

-- Actual release gates require quorum sanity and a separately verified
-- instance manifest. The unchanged core vote format has no slot field.
def QuorumSane (R : List Nat) (w : Nat → Nat) (Q F : Nat) : Prop :=
  R.Nodup ∧ 0 < Q ∧ Q ≤ C1.total w R ∧ C1.total w R + F < 2 * Q
-- Scope uniqueness and the authenticity of the instance map are external
-- premises; no inference from the core vote fields can establish them.
abbrev ScopeVerifier := List Nat → List Nat → Nat → Nat → Nat → Nat → Nat → C1.Observation → Prop
def SingleInstanceLog (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (scope : ScopeVerifier) (domain obsId instanceId : Nat)
    (seen : C1.Observation) (e : HeldEvidence) : Prop :=
  e.domain = domain ∧ e.obsId = obsId ∧ e.instanceId = instanceId ∧
  e.receiptDomain = domain ∧ e.receiptObsId = obsId ∧ e.receiptInstanceId = instanceId ∧
    scope R (R.map w) Q F domain obsId instanceId seen
def policyScope (R : List Nat) (w : Nat → Nat) (Q F : Nat) (expected : C1.Observation) : ScopeVerifier :=
  fun r weights q f d o i seen =>
    r = R ∧ weights = R.map w ∧ q = Q ∧ f = F ∧ d = 9 ∧ o = 10 ∧ i = 9 ∧ seen = expected
def fixtureScope (expected : C1.Observation) : ScopeVerifier :=
  policyScope roster unitWeight quorum faultBound expected
theorem policy_scope (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : C1.Observation) :
    SingleInstanceLog R w Q F (policyScope R w Q F seen) 9 10 9 seen goodHeldEvidence :=
  ⟨rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl⟩
theorem fixture_scope (seen : C1.Observation) :
    SingleInstanceLog roster unitWeight quorum faultBound (fixtureScope seen) 9 10 9 seen goodHeldEvidence :=
  policy_scope roster unitWeight quorum faultBound seen
theorem standard_quorum : QuorumSane roster unitWeight quorum faultBound := by
  unfold QuorumSane
  decide
def CanReleaseFromHold (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (scope : ScopeVerifier) (domain obsId instanceId : Nat)
    (seen : C1.Observation) (e : HeldEvidence) : Prop :=
  OpenReleaseEvidence R w Q seen e ∧ QuorumSane R w Q F ∧
    SingleInstanceLog R w Q F scope domain obsId instanceId seen e
theorem full_conflict_release_positive :
    CanReleaseFromHold roster unitWeight quorum faultBound (fixtureScope both) 9 10 9 both goodHeldEvidence :=
  ⟨full_conflict_open_evidence,standard_quorum,fixture_scope both⟩

-- An unbacked individual commit is a fail-safe HOLD diagnostic. It is
-- not a misconduct finding and cannot be ignored even if other certs conflict.
def UnbackedCommitVotes (R : List Nat) (w : Nat → Nat) (Q : Nat) (seen : C1.Observation) : Prop :=
  ∃ p v r, C1.Vote.commit p v r ∈ seen.votes ∧ ¬ C1Trace.MatchingPrep R w Q seen v r
theorem unbacked_commit_holds {R w Q F scope domain obsId instanceId seen e}
    (h : UnbackedCommitVotes R w Q seen) :
    ¬ CanReleaseFromHold R w Q F scope domain obsId instanceId seen e := by
  rintro hr
  obtain ⟨p,v,r,hm,hn⟩ := h
  exact hn (hr.1.2.2.2 p v r hm)
theorem stray_commit_cannot_release {scope domain obsId instanceId F} (e : HeldEvidence) :
    ¬ CanReleaseFromHold roster unitWeight quorum F scope domain obsId instanceId bothWithStray e :=
  fun h => stray_commit_open_evidence_impossible e h.1
theorem bad_quorum_holds {R w Q F scope domain obsId instanceId seen e}
    (h : ¬ QuorumSane R w Q F) : ¬ CanReleaseFromHold R w Q F scope domain obsId instanceId seen e :=
  fun hr => h hr.2.1

def secondUncitedPrepare : ConditionalNoFraming.Vote := ⟨.prepare,1,2,none⟩
def twoPrepareHistory : List ConditionalNoFraming.Vote := [secondUncitedPrepare,firstPrepare]
theorem two_prepare_legal : ConditionalNoFraming.Legal twoPrepareHistory := by
  have h : ConditionalNoFraming.Legal [firstPrepare] := by
    apply ConditionalNoFraming.Legal.cons ConditionalNoFraming.Legal.nil
    · trivial
    · intro _; exact Or.inl rfl
  apply ConditionalNoFraming.Legal.cons h
  · simp [ConditionalNoFraming.NextOrder,firstPrepare,secondUncitedPrepare]
  · intro _; exact Or.inl rfl
theorem two_prepare_refinement :
    LockRefinement roster unitWeight quorum C1Trace.empty nonePrior twoPrepareHistory := by
  constructor
  · intro a ha b hb
    simp [twoPrepareHistory] at ha hb
    rcases ha with ha | ha <;> rcases hb with hb | hb <;> subst a <;> subst b <;> decide
  · intro b _ l h; cases h
  · intro a ha b _ hc
    simp [twoPrepareHistory] at ha
    rcases ha with ha | ha <;> subst a <;> cases hc
  · intro b _ _ a ha
    have hm := earlier_member ha.1
    simp [twoPrepareHistory] at hm
    rcases hm with hm | hm <;> subst a <;> cases ha.2.2
theorem honest_uncited_second_prepare :
    ConditionalNoFraming.Legal twoPrepareHistory ∧
    LockRefinement roster unitWeight quorum C1Trace.empty nonePrior twoPrepareHistory :=
  ⟨two_prepare_legal,two_prepare_refinement⟩

#print axioms full_conflict_release_positive
#print axioms unbacked_commit_holds
#print axioms stray_commit_cannot_release
#print axioms bad_quorum_holds
#print axioms honest_uncited_second_prepare


def voteClauseObs : C1.Observation :=
  ⟨[.prepare 3 1 3 none,.prepare 1 1 3 none,.prepare 0 1 3 none,
     .prepare 2 0 1 none,.prepare 1 0 1 none,.prepare 0 0 1 none],
    [certB,certA],[certB,certA]⟩
theorem vote_clause_included : C1.Included voteClauseObs both := by
  refine ⟨?_,?_,?_⟩
  · intro x h
    simp [voteClauseObs] at h
    rcases h with h|h|h|h|h|h <;> subst x <;> decide
  · intro c h
    simp [voteClauseObs] at h
    rcases h with h|h <;> subst c <;> decide
  · intro c h
    simp [voteClauseObs] at h
    rcases h with h|h <;> subst c <;> decide
theorem vote_clause_verdict : CompletionVerdict roster unitWeight quorum voteClauseObs true := by
  refine ⟨⟨both,fully_formed_conflicting_trace,vote_clause_included⟩,?_⟩
  intro whole _ inc
  exact ⟨fun _ => ⟨certA,certB,inc.2.2 certA (by decide),inc.2.2 certB (by decide),by decide⟩,fun _=>rfl⟩
theorem vote_clause_backed : CommitVotesBacked roster unitWeight quorum voteClauseObs := by
  intro p v r hm
  simp [voteClauseObs] at hm
theorem vote_clause_preps : ∀ c ∈ voteClauseObs.preps, C1.PrepValid roster unitWeight quorum voteClauseObs c := by
  intro c hm
  simp [voteClauseObs] at hm
  rcases hm with hm|hm <;> subst c
  · exact prep_b_of_support (by decide) (by decide) (by decide)
  · exact prep_a_of_support (by decide) (by decide) (by decide)
theorem vote_clause_citation_closure :
    ∀ p v r j val, C1.Vote.prepare p v r (some (j,val)) ∈ voteClauseObs.votes →
      C1Trace.MatchingPrep roster unitWeight quorum voteClauseObs val j := by
  intro p v r j val hm
  simp [voteClauseObs] at hm
theorem vote_clause_commit_support_missing : ¬ C1.Valid roster unitWeight quorum voteClauseObs := by
  intro h
  exact (by decide : C1.Vote.commit 0 0 1 ∉ voteClauseObs.votes)
    ((h.2.1 certA (by decide)).2.2.1 0 (by decide))
#print axioms vote_clause_verdict
#print axioms vote_clause_commit_support_missing


-- Three actors, weights 2/2/1, Q=4, F=1. Both certificates use
-- the two heavy actors. The light actor is not substituted or dropped.
def unequalRoster : List Nat := [0,1,2]
def unequalWeight (p : Nat) : Nat := if p = 0 ∨ p = 1 then 2 else 1
def unequalCert (v r : Nat) : C1.Cert := ⟨v,r,[0,1]⟩
def unequalPrepVotes (O : C1.Observation) (v r : Nat) :=
  C1Trace.addVote (C1Trace.addVote O (.prepare 0 v r none)) (.prepare 1 v r none)
def unequalPrepared (O : C1.Observation) (v r : Nat) :=
  C1Trace.addPrep (unequalPrepVotes O v r) (unequalCert v r)
def unequalCommitVotes (O : C1.Observation) (v r : Nat) :=
  C1Trace.addVote (C1Trace.addVote (unequalPrepared O v r) (.commit 0 v r)) (.commit 1 v r)
def unequalAppend (O : C1.Observation) (v r : Nat) :=
  C1Trace.addCommit (unequalCommitVotes O v r) (unequalCert v r)
theorem unequal_subset (v r : Nat) : C1.RosterSubset unequalRoster (unequalCert v r).voters := by
  constructor
  · change [0,1].Nodup; decide
  · intro p hp
    simp [unequalCert] at hp
    rcases hp with hp|hp <;> subst p <;> decide
theorem unequal_prep_valid (O : C1.Observation) (v r : Nat) :
    C1.PrepValid unequalRoster unequalWeight 4 (unequalPrepVotes O v r) (unequalCert v r) := by
  refine ⟨unequal_subset v r,by change 4 ≤ C1.weight unequalWeight unequalRoster [0,1]; decide,?_⟩
  intro p hp
  simp [unequalCert] at hp
  rcases hp with hp|hp <;> subst p <;> exact ⟨none,by simp [unequalPrepVotes,C1Trace.addVote,unequalCert]⟩
theorem unequal_append_reachable {O : C1.Observation}
    (h : C1Trace.Reachable unequalRoster unequalWeight 4 O) (v r : Nat) :
    C1Trace.Reachable unequalRoster unequalWeight 4 (unequalAppend O v r) := by
  have hp0 := C1Trace.Reachable.next h (.vote O (.prepare 0 v r none) True.intro)
  have hp1 : C1Trace.Reachable unequalRoster unequalWeight 4 (unequalPrepVotes O v r) :=
    .next hp0 (.vote _ (.prepare 1 v r none) True.intro)
  have hp2 : C1Trace.Reachable unequalRoster unequalWeight 4 (unequalPrepared O v r) :=
    .next hp1 (.prep _ _ (unequal_prep_valid O v r))
  have hc0 := C1Trace.Reachable.next hp2 (.vote _ (.commit 0 v r) True.intro)
  have hc1 : C1Trace.Reachable unequalRoster unequalWeight 4 (unequalCommitVotes O v r) :=
    .next hc0 (.vote _ (.commit 1 v r) True.intro)
  apply C1Trace.Reachable.next hc1
  apply C1Trace.Step.commit
  refine ⟨unequal_subset v r,by change 4 ≤ C1.weight unequalWeight unequalRoster [0,1]; decide,?_,?_⟩
  · intro p hp
    simp [unequalCert] at hp
    rcases hp with hp|hp <;> subst p <;> simp [unequalCommitVotes,C1Trace.addVote,unequalCert]
  · exact ⟨unequalCert v r,by simp [unequalCommitVotes,unequalPrepared,C1Trace.addVote,C1Trace.addPrep],
      (C1Trace.reachable_valid hc1).1 _ (by simp [unequalCommitVotes,unequalPrepared,C1Trace.addVote,C1Trace.addPrep]),rfl,rfl⟩
def unequalBoth : C1.Observation := unequalAppend (unequalAppend C1Trace.empty 0 1) 1 2
theorem unequal_both_reachable : C1Trace.Reachable unequalRoster unequalWeight 4 unequalBoth :=
  unequal_append_reachable (unequal_append_reachable .initial 0 1) 1 2
theorem unequal_quorum : QuorumSane unequalRoster unequalWeight 4 1 := by
  unfold QuorumSane; decide
theorem unequal_conflict : ConflictCommit unequalBoth :=
  ⟨unequalCert 0 1,unequalCert 1 2,by decide,by decide,by decide⟩
theorem unequal_verdict : CompletionVerdict unequalRoster unequalWeight 4 unequalBoth true := by
  refine ⟨⟨unequalBoth,unequal_both_reachable,⟨fun _ h=>h,fun _ h=>h,fun _ h=>h⟩⟩,?_⟩
  intro whole _ inc
  exact ⟨fun _ => ⟨unequalCert 0 1,unequalCert 1 2,inc.2.2 _ (by decide),inc.2.2 _ (by decide),by decide⟩,fun _=>rfl⟩
theorem unequal_backed : CommitVotesBacked unequalRoster unequalWeight 4 unequalBoth := by
  intro p v r hm
  have hvr : (v = 0 ∧ r = 1) ∨ (v = 1 ∧ r = 2) := by
    simp [unequalBoth,unequalAppend,unequalCommitVotes,unequalPrepared,unequalPrepVotes,
      C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote,C1Trace.empty] at hm
    omega
  rcases hvr with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩
  · exact ((C1Trace.reachable_valid unequal_both_reachable).2.1 (unequalCert 0 1) (by decide)).2.2.2
  · exact ((C1Trace.reachable_valid unequal_both_reachable).2.1 (unequalCert 1 2) (by decide)).2.2.2
theorem unequal_committee_release :
    CanReleaseFromHold unequalRoster unequalWeight 4 1 (policyScope unequalRoster unequalWeight 4 1 unequalBoth) 9 10 9 unequalBoth goodHeldEvidence :=
  ⟨⟨⟨true,unequal_verdict⟩,full_conflict_open_evidence.2.1,C1Trace.reachable_valid unequal_both_reachable,unequal_backed⟩,
    unequal_quorum,policy_scope unequalRoster unequalWeight 4 1 unequalBoth⟩
theorem unequal_committee_bad_quorum_held :
    ¬ CanReleaseFromHold unequalRoster unequalWeight 3 1 (policyScope unequalRoster unequalWeight 3 1 unequalBoth) 9 10 9 unequalBoth goodHeldEvidence :=
  bad_quorum_holds (by unfold QuorumSane; decide)
#print axioms unequal_committee_release
#print axioms unequal_committee_bad_quorum_held

def HasValidCommit (R : List Nat) (w : Nat → Nat) (Q : Nat) (seen : C1.Observation) : Prop :=
  ∃ c ∈ seen.commits, C1.CommitValid R w Q seen c
-- Unauthenticated structural base gate; no signature or closure authority.
def ClosedLogRelease (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (scope : ScopeVerifier) (domain obsId instanceId : Nat)
    (admissible : C1.Observation → Prop) (boundary : Nat → C1.Observation → Prop)
    (seen : C1.Observation) (b : Bool) (e : HeldEvidence) : Prop :=
  ClosedReleaseEvidence R w Q admissible boundary true seen b e ∧ QuorumSane R w Q F ∧
    SingleInstanceLog R w Q F scope domain obsId instanceId seen e ∧ (b = false → HasValidCommit R w Q seen)
theorem stray_unbacked_diagnostic : UnbackedCommitVotes roster unitWeight quorum bothWithStray := by
  refine ⟨0,1,1,by decide,?_⟩
  rintro ⟨c,hc,_,hv,hr⟩
  simp [bothWithStray,both,bCommitVotes,bPrepared,bVotes,aDone,aCommitVotes,aPrepared,aVotes,
    C1Trace.addCommit,C1Trace.addPrep,C1Trace.addVote,C1Trace.empty] at hc
  rcases hc with hc | hc <;> subst c <;> simp [certA,certB] at hv hr
#print axioms stray_unbacked_diagnostic

theorem base_closed_benign_positive :
    ClosedLogRelease roster unitWeight quorum faultBound (fixtureScope aDone) 9 10 9
      (fun full => full = aDone) (singletonBoundary aDone goodHeldEvidence.occurrence) aDone false goodHeldEvidence :=
  ⟨closed_log_benign_positive,standard_quorum,fixture_scope aDone,fun _ =>
    ⟨certA,by decide,(C1Trace.reachable_valid aDone_reachable).2.1 certA (by decide)⟩⟩
theorem base_closed_empty_held {R w Q F scope d o i admissible boundary e} :
    ¬ ClosedLogRelease R w Q F scope d o i admissible boundary C1Trace.empty false e := by
  intro h
  obtain ⟨c,hm,_⟩ := h.2.2.2 rfl
  simp [C1Trace.empty] at hm
theorem unequal_closed_evidence :
    ClosedReleaseEvidence unequalRoster unequalWeight 4 (fun whole => whole = unequalBoth)
      (singletonBoundary unequalBoth goodHeldEvidence.occurrence) true unequalBoth true goodHeldEvidence := by
  refine ⟨C1Trace.reachable_valid unequal_both_reachable,unequal_backed,full_conflict_open_evidence.2.1,
    closed_singleton_bound unequal_both_reachable,?_ ,?_⟩
  · intro h; cases h
  · intro whole h; subst whole
    exact ⟨fun _ => unequal_conflict,fun _ => rfl⟩

def unbackedCitationCert : C1.Cert := ⟨1,3,[0,1,2]⟩
def unbackedCitationObs : C1.Observation :=
  C1Trace.addVote (C1Trace.addVote (C1Trace.addVote C1Trace.empty (.prepare 0 1 3 none))
    (.prepare 1 1 3 none)) (.prepare 2 1 3 none)
theorem unbacked_citation_reachable : C1Trace.Reachable roster unitWeight quorum unbackedCitationObs :=
  add_prepare_none_reachable (add_prepare_none_reachable (add_prepare_none_reachable .initial 0 1 3) 1 1 3) 2 1 3
theorem unbacked_citation_prep_valid : C1.PrepValid roster unitWeight quorum unbackedCitationObs unbackedCitationCert := by
  refine ⟨a_roster,a_weight,?_⟩
  intro p hp
  simp [unbackedCitationCert] at hp
  rcases hp with hp|hp|hp <;> subst p <;> exact ⟨none,by decide⟩
#print axioms base_closed_benign_positive
#print axioms base_closed_empty_held
#print axioms unequal_closed_evidence
#print axioms unbacked_citation_reachable
#print axioms unbacked_citation_prep_valid

-- Lowering a quorum threshold does not introduce missing records.
theorem lower_prep {R w Q q O c} (le : q ≤ Q) (h : C1.PrepValid R w Q O c) : C1.PrepValid R w q O c :=
  ⟨h.1,Nat.le_trans le h.2.1,h.2.2⟩
theorem lower_matching {R w Q q O v r} (le : q ≤ Q) (h : C1Trace.MatchingPrep R w Q O v r) :
    C1Trace.MatchingPrep R w q O v r := by
  obtain ⟨c,hc,hp,hv,hr⟩ := h
  exact ⟨c,hc,lower_prep le hp,hv,hr⟩
theorem lower_commit {R w Q q O c} (le : q ≤ Q) (h : C1.CommitValid R w Q O c) : C1.CommitValid R w q O c :=
  ⟨h.1,Nat.le_trans le h.2.1,h.2.2.1,lower_matching le h.2.2.2⟩
theorem lower_citation {R w Q q O x} (le : q ≤ Q) (h : C1Trace.CitationReady R w Q O x) :
    C1Trace.CitationReady R w q O x := by
  cases x with
  | commit p v r => exact True.intro
  | prepare p v r j =>
    cases j with
    | none => exact True.intro
    | some j => rcases j with ⟨j,citedValue⟩; exact lower_matching le h
theorem lower_reachable {R w Q q O} (le : q ≤ Q) (h : C1Trace.Reachable R w Q O) :
    C1Trace.Reachable R w q O := by
  induction h with
  | initial => exact .initial
  | next _ hs ih =>
    cases hs with
    | vote x hx => exact .next ih (.vote _ x (lower_citation le hx))
    | prep c hc => exact .next ih (.prep _ c (lower_prep le hc))
    | commit c hc => exact .next ih (.commit _ c (lower_commit le hc))
theorem unequal_lowq_closed_evidence :
    ClosedReleaseEvidence unequalRoster unequalWeight 3 (fun whole => whole = unequalBoth)
      (singletonBoundary unequalBoth goodHeldEvidence.occurrence) true unequalBoth true goodHeldEvidence := by
  have reach := lower_reachable (by decide : (3 : Nat) ≤ 4) unequal_both_reachable
  refine ⟨C1Trace.reachable_valid reach,?_,full_conflict_open_evidence.2.1,
    closed_singleton_bound reach,?_ ,?_⟩
  · intro p v r hm
    exact lower_matching (by decide : (3 : Nat) ≤ 4) (unequal_backed p v r hm)
  · intro h; cases h
  · intro whole h; subst whole
    exact ⟨fun _ => unequal_conflict,fun _ => rfl⟩
#print axioms unequal_lowq_closed_evidence

-- External instance identity assumption, fixed policy/domain/observation ID
-- and exact observed bytes. Real instance encoding must justify this premise.
def ScopeUnique (scope : ScopeVerifier) : Prop :=
  ∀ R weights Q F d o i j seen,
    scope R weights Q F d o i seen → scope R weights Q F d o j seen → i = j
theorem single_instance_unique {R w Q F scope d o i j seen e e'}
    (unique : ScopeUnique scope)
    (hi : SingleInstanceLog R w Q F scope d o i seen e)
    (hj : SingleInstanceLog R w Q F scope d o j seen e') : i = j :=
  unique R (R.map w) Q F d o i j seen hi.2.2.2.2.2.2 hj.2.2.2.2.2.2
theorem fixture_scope_unique (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : C1.Observation) :
    ScopeUnique (policyScope R w Q F seen) := by
  intro _ _ _ _ _ _ i j _ hi hj
  exact hi.2.2.2.2.2.2.1.trans hj.2.2.2.2.2.2.1.symm
theorem open_release_single_instance {R w Q F scope d o i j seen e e'}
    (unique : ScopeUnique scope)
    (hi : CanReleaseFromHold R w Q F scope d o i seen e)
    (hj : CanReleaseFromHold R w Q F scope d o j seen e') : i = j :=
  single_instance_unique unique hi.2.2 hj.2.2
#print axioms single_instance_unique
#print axioms fixture_scope_unique
#print axioms open_release_single_instance
end C1J6PartialLock
