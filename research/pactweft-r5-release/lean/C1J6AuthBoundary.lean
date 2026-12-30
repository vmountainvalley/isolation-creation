import C1J6PartialLock

namespace C1J6AuthBoundary
open ConditionalNoFraming
open C1NoFramingBridge

-- Symbolic identifiers and signatures. The verifier is an explicit external
-- interface, not a model of the Ed25519 algorithm or a trusted boolean flag.
-- The message must bind domain, actor, pinned public key and exact vote.
abbrev Verifier := Nat → Nat → Nat → Vote → Nat → Bool
structure VerificationTag where
  domain : Nat
  actor : Nat
  keyPin : Nat
  payload : Vote
  signature : Nat
  deriving DecidableEq

def ValidTag (verify : Verifier) (domain : Nat) (pins : Nat → Nat)
    (p : Nat) (v : Vote) (t : VerificationTag) : Prop :=
  t.domain = domain ∧ t.actor = p ∧ t.keyPin = pins p ∧
    t.payload = v ∧ verify domain p (pins p) v t.signature = true

@[reducible] instance instDecidableValidTag (verify : Verifier) (domain : Nat)
    (pins : Nat → Nat) (p : Nat) (v : Vote) (t : VerificationTag) :
    Decidable (ValidTag verify domain pins p v t) := by
  unfold ValidTag
  infer_instance

def Creditable (verify : Verifier) (domain : Nat) (pins : Nat → Nat)
    (custody : Nat → Bool) (p : Nat) (v : Vote) (t : VerificationTag) : Prop :=
  ValidTag verify domain pins p v t ∧ custody p = true

@[reducible] instance instDecidableCreditable (verify : Verifier) (domain : Nat)
    (pins : Nat → Nat) (custody : Nat → Bool) (p : Nat) (v : Vote)
    (t : VerificationTag) : Decidable (Creditable verify domain pins custody p v t) := by
  unfold Creditable
  infer_instance

def AuthenticatedObservation (verify : Verifier) (domain : Nat)
    (pins : Nat → Nat) (O : C1.Observation) (tags : List VerificationTag) : Prop :=
  ∀ p v, (p,v) ∈ project O → ∃ t ∈ tags, ValidTag verify domain pins p v t

-- External cryptographic premise: with custody intact, a successful exact
-- verification implies actual issuance of that exact vote in that actor's
-- history. This is not proved from a successful Boolean check. It must be
-- justified by signature unforgeability, canonical encoding/domain separation,
-- pin provenance, and key custody. No legal-history premise is smuggled in.
def VerificationSound (verify : Verifier) (domain : Nat) (pins : Nat → Nat)
    (custody : Nat → Bool) (H : Nat → List Vote) (tags : List VerificationTag) : Prop :=
  ∀ p v t, t ∈ tags → ValidTag verify domain pins p v t → custody p = true → v ∈ H p

theorem authenticated_attribution {verify domain pins custody H O tags p}
    (ha : AuthenticatedObservation verify domain pins O tags)
    (hs : VerificationSound verify domain pins custody H tags)
    (hc : custody p = true) : AuthenticFor (project O) p (H p) := by
  intro v hv
  obtain ⟨t, hm, ht⟩ := ha p v hv
  exact hs p v t hm ht hc

theorem authenticated_no_framing {verify domain pins custody H O tags p}
    (ha : AuthenticatedObservation verify domain pins O tags)
    (hs : VerificationSound verify domain pins custody H tags)
    (hc : custody p = true) (hl : Legal (H p)) :
    ¬ ∃ x y, (p,x) ∈ project O ∧ (p,y) ∈ project O ∧ BadPair x y :=
  honest_no_framing (project O) p (H p) hl (authenticated_attribution ha hs hc)

def DistinctPins (R : List Nat) (pins : Nat → Nat) : Prop :=
  ∀ p ∈ R, ∀ q ∈ R, pins p = pins q → p = q

def GenuineCulprit (H : Nat → List Vote) (p : Nat) : Prop :=
  ∃ x y, x ∈ H p ∧ y ∈ H p ∧ BadPair x y

-- Extract distinct actors of weight greater than F whose actual issuance
-- histories contain two incompatible votes, not merely attributed IDs.
theorem authenticated_weighted_accountability
    {R : List Nat} {w : Nat → Nat} {Q F : Nat}
    {O : C1.Observation} {a b : C1.Cert}
    {verify : Verifier} {domain : Nat} {pins : Nat → Nat}
    {custody : Nat → Bool} {H : Nat → List Vote} {tags : List VerificationTag}
    (reach : C1Trace.Reachable R w Q O)
    (hR : R.Nodup) (threshold : C1.total w R + F < 2 * Q)
    (ha : a ∈ O.commits) (hb : b ∈ O.commits) (hd : a.value ≠ b.value)
    (auth : AuthenticatedObservation verify domain pins O tags)
    (sound : VerificationSound verify domain pins custody H tags)
    (_distinctPins : DistinctPins R pins) :
    ∃ S, C1.RosterSubset R S ∧ F < C1.weight w R S ∧
      ∀ p ∈ S, custody p = true → GenuineCulprit H p ∧ ¬ Legal (H p) := by
  obtain ⟨S, sub, excess, pairs⟩ :=
    C1Trace.reachable_accountability reach hR threshold ha hb hd
  refine ⟨S, sub, excess, ?_⟩
  intro p hp intact
  have attribution : AuthenticFor (project O) p (H p) :=
    authenticated_attribution auth sound intact
  obtain ⟨x, y, hx, hy, bad⟩ := pair_bridge (pairs p hp)
  exact ⟨⟨x, y, attribution x hx, attribution y hy, bad⟩,
    fun legal => legal_no_bad_pair (H p) legal x y (attribution x hx) (attribution y hy) bad⟩

-- A concrete honest history and two attributed records. Only the first is
-- genuinely issued by actor 0. The abstract trace can still flag the pair.
def honestVote : Vote := asCommit 0 1
def forgedVote : Vote := asCommit 1 1
def honestHist : List Vote := [honestVote]
def framedObs : C1.Observation := twoRecords

theorem honest_hist_legal : Legal honestHist := by
  apply Legal.cons Legal.nil
  · trivial
  · simp [PrepareGuard, honestVote, asCommit]

theorem forged_not_issued : forgedVote ∉ honestHist := by decide
theorem honest_actor_framed_without_auth :
    Legal honestHist ∧
    (∃ x y, (0,x) ∈ project framedObs ∧ (0,y) ∈ project framedObs ∧ BadPair x y) ∧
    ¬ AuthenticFor (project framedObs) 0 honestHist := by
  refine ⟨honest_hist_legal, pair_example, ?_⟩
  intro h
  exact forged_not_issued (h forgedVote (by decide))

-- Finite symbolic verifier fixture. Token 7 stands for an externally checked
-- signature; token 0 stands for a failed check. This is deliberately not
-- encryption, cryptographic code, real keys, or a security qualification.
def fixtureVerifier : Verifier := fun domain actor pin vote sig =>
  decide (domain = 9 ∧ actor = 0 ∧ pin = 11 ∧
    ((vote = honestVote ∧ sig = 6) ∨ (vote = forgedVote ∧ sig = 7)))
def fixturePins : Nat → Nat := fun _ => 11
def custodyIntact : Nat → Bool := fun _ => true
def custodyCompromised : Nat → Bool := fun _ => false
def goodTag : VerificationTag := ⟨9,0,11,forgedVote,7⟩
def forgedTag : VerificationTag := ⟨9,0,11,forgedVote,0⟩
def otherVoteTag : VerificationTag := ⟨9,0,11,honestVote,7⟩
def wrongPinTag : VerificationTag := ⟨9,0,12,forgedVote,7⟩
def wrongDomainTag : VerificationTag := ⟨8,0,11,forgedVote,7⟩
def wrongActorTag : VerificationTag := ⟨9,1,11,forgedVote,7⟩
def honestTag : VerificationTag := ⟨9,0,11,honestVote,6⟩

theorem matched_fixture_accepted :
    Creditable fixtureVerifier 9 fixturePins custodyIntact 0 forgedVote goodTag := by decide

theorem forged_signature_rejected :
    ¬ ValidTag fixtureVerifier 9 fixturePins 0 forgedVote forgedTag := by decide

theorem mismatched_payload_rejected :
    ¬ ValidTag fixtureVerifier 9 fixturePins 0 forgedVote otherVoteTag := by decide

theorem mismatched_pin_rejected :
    ¬ ValidTag fixtureVerifier 9 fixturePins 0 forgedVote wrongPinTag := by decide

theorem compromised_key_not_creditable :
    ¬ Creditable fixtureVerifier 9 fixturePins custodyCompromised 0 forgedVote goodTag := by decide

-- Even a valid verification result is insufficient if custody is broken:
-- the same flagged actor can have a legal history missing the adversary's vote.
theorem compromised_key_counterexample :
    ValidTag fixtureVerifier 9 fixturePins 0 forgedVote goodTag ∧
      custodyCompromised 0 = false ∧ Legal honestHist ∧ forgedVote ∉ honestHist ∧
      (∃ x y, (0,x) ∈ project framedObs ∧ (0,y) ∈ project framedObs ∧ BadPair x y) :=
  ⟨by decide, rfl, honest_hist_legal, forged_not_issued, pair_example⟩

-- Preserve the partial-evidence boundary. Good signatures cannot restore
-- missing history, and complete history cannot replace exact reconciliation.
def BasicQuorumEvidence (R : List Nat) (w : Nat → Nat) (Q : Nat) : Prop :=
  R.Nodup ∧ 0 < Q ∧ Q ≤ C1.total w R

def OpenAuthenticatedEvidence (R : List Nat) (w : Nat → Nat) (Q : Nat) (verify : Verifier) (domain : Nat) (pins : Nat → Nat)
    (custody : Nat → Bool) (seen : C1.Observation) (tags : List VerificationTag)
    (e : C1J6PartialLock.HeldEvidence) : Prop :=
  C1J6PartialLock.OpenReleaseEvidence R w Q seen e ∧
    BasicQuorumEvidence R w Q ∧
    (∀ p ∈ R, custody p = true) ∧
    AuthenticatedObservation verify domain pins seen tags ∧
    ∀ p v, (p,v) ∈ project seen → custody p = true

theorem authenticated_partial_stays_held {verify domain pins custody tags}
    (e : C1J6PartialLock.HeldEvidence) :
    ¬ OpenAuthenticatedEvidence C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum verify domain pins custody
      C1J6PartialLock.partialObs tags e := by
  intro h
  exact C1J6PartialLock.partial_must_remain_held e h.1

theorem authenticated_wrong_occurrence_evidence {verify domain pins custody tags seen} {e : C1J6PartialLock.HeldEvidence}
    (hn : e.occurrence ≠ e.receiptOccurrence) :
    ¬ OpenAuthenticatedEvidence C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum verify domain pins custody seen tags e := by
  intro h
  exact C1J6PartialLock.wrong_occurrence_holds hn h.1

theorem authenticated_unknown_effects_evidence {verify domain pins custody tags seen} {e : C1J6PartialLock.HeldEvidence}
    (hn : e.effectsSettled = false) :
    ¬ OpenAuthenticatedEvidence C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum verify domain pins custody seen tags e := by
  intro h
  exact C1J6PartialLock.unknown_effects_hold hn h.1


-- All structural bindings match the requested domain/actor, but the
-- independent fixture verifier rejects the signature in the wrong context.
theorem wrong_domain_rejected :
    ¬ ValidTag fixtureVerifier 8 fixturePins 0 forgedVote wrongDomainTag := by decide
theorem wrong_actor_rejected :
    ¬ ValidTag fixtureVerifier 9 fixturePins 1 forgedVote wrongActorTag := by decide

def honestObs : C1.Observation :=
  C1Trace.addVote C1Trace.empty (.commit 0 0 1)
def honestTags : List VerificationTag := [honestTag]
def honestHistories (_ : Nat) : List Vote := honestHist

theorem honest_trace_reachable :
    C1Trace.Reachable C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum honestObs := by
  exact C1J6Wave2.add_commit_vote_reachable .initial 0 0 1

theorem honest_observation_authenticated :
    AuthenticatedObservation fixtureVerifier 9 fixturePins honestObs honestTags := by
  intro p v hm
  have he : (p,v) = (0,honestVote) := by
    simpa [honestObs, C1Trace.addVote, C1Trace.empty, project, projectVote, honestVote] using hm
  have hp : p = 0 := congrArg Prod.fst he
  have hv : v = honestVote := congrArg Prod.snd he
  subst p; subst v
  exact ⟨honestTag, by decide, by decide⟩

theorem honest_tags_verification_sound :
    VerificationSound fixtureVerifier 9 fixturePins custodyIntact honestHistories honestTags := by
  intro p v t hm ht _
  have he : t = honestTag := by simpa [honestTags] using hm
  subst t
  have hv : honestVote = v := ht.2.2.2.1
  rw [← hv]
  simp [honestHistories, honestHist]

-- Inhabit all imported interface premises simultaneously with a nonempty
-- reachable observation, legal signing histories, a real member of tags,
-- a successful five-field fixture check and intact symbolic custody.
theorem inhabited_authenticity_premises :
    C1Trace.Reachable C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum honestObs ∧
    (∀ p, Legal (honestHistories p)) ∧
    AuthenticatedObservation fixtureVerifier 9 fixturePins honestObs honestTags ∧
    VerificationSound fixtureVerifier 9 fixturePins custodyIntact honestHistories honestTags ∧
    (∀ p, custodyIntact p = true) :=
  ⟨honest_trace_reachable, fun _ => honest_hist_legal,
    honest_observation_authenticated, honest_tags_verification_sound, fun _ => rfl⟩

theorem authenticated_malformed_unreachable_must_stay_held {verify domain pins custody tags}
    (e : C1J6PartialLock.HeldEvidence) :
    ¬ OpenAuthenticatedEvidence C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum verify domain pins custody
      C1J6PartialLock.malformedObs tags e := by
  intro h
  exact C1J6PartialLock.malformed_unreachable_must_stay_held e h.1

#print axioms wrong_domain_rejected
#print axioms wrong_actor_rejected
#print axioms inhabited_authenticity_premises
#print axioms authenticated_malformed_unreachable_must_stay_held


-- Conflicting certificate labels alone, with no actual votes or tags,
-- cannot satisfy the surviving-observation validity requirement.
def bareConflictingObs : C1.Observation :=
  ⟨[], [], [C1J6Wave2.certA, C1J6Wave2.certB]⟩

theorem bare_conflicting_certs_cannot_release :
    ¬ OpenAuthenticatedEvidence C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum fixtureVerifier 9 fixturePins custodyCompromised
      bareConflictingObs [] C1J6PartialLock.goodHeldEvidence := by
  intro h
  have hv : C1.Valid C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum
      bareConflictingObs := h.1.2.2.1
  have hc := hv.2.1 C1J6Wave2.certA (by decide)
  have hm := hc.2.2.1 0 (by decide)
  exact (by decide : C1.Vote.commit 0 0 1 ∉ bareConflictingObs.votes) hm

-- Call context and verifier are valid. Only the tag's own field differs.
theorem tag_domain_mismatch_rejected :
    ¬ ValidTag fixtureVerifier 9 fixturePins 0 forgedVote wrongDomainTag := by decide
theorem tag_actor_mismatch_rejected :
    ¬ ValidTag fixtureVerifier 9 fixturePins 0 forgedVote wrongActorTag := by decide

#print axioms bare_conflicting_certs_cannot_release
#print axioms tag_domain_mismatch_rejected
#print axioms tag_actor_mismatch_rejected


-- Domain denotes a single slot/epoch; distinct real slots must have distinct
-- pinned domain encodings. This abstract check does not prove that mapping.
theorem tag_single_domain {verify : Verifier} {d d' : Nat} {pins : Nat → Nat}
    {p : Nat} {v : Vote} {t : VerificationTag}
    (h : ValidTag verify d pins p v t) (h' : ValidTag verify d' pins p v t) :
    d = d' := h.1.symm.trans h'.1

theorem cross_slot_tag_cannot_reuse {verify : Verifier} {d d' : Nat} {pins : Nat → Nat}
    {p : Nat} {v : Vote} {t : VerificationTag}
    (hne : d ≠ d') (h : ValidTag verify d pins p v t) :
    ¬ ValidTag verify d' pins p v t := fun h' => hne (tag_single_domain h h')

-- The primary authenticated gate already includes per-vote prepared support.
def CommitBackedAuthenticatedEvidence (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (verify : Verifier) (domain : Nat) (pins : Nat → Nat) (custody : Nat → Bool)
    (seen : C1.Observation) (tags : List VerificationTag) (e : C1J6PartialLock.HeldEvidence) : Prop :=
  OpenAuthenticatedEvidence R w Q verify domain pins custody seen tags e
theorem authenticated_unprepared_conflicting_cannot_release {verify domain pins custody tags}
    (e : C1J6PartialLock.HeldEvidence) :
    ¬ CommitBackedAuthenticatedEvidence C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum
      verify domain pins custody C1J6PartialLock.unpreparedConflictingVotes tags e := by
  intro h
  exact C1J6PartialLock.unprepared_conflicting_cannot_release e h.1

def ClosedAuthenticatedEvidence (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (verify : Verifier) (domain : Nat) (pins : Nat → Nat) (custody : Nat → Bool)
    (admissible : C1.Observation → Prop) (boundary : Nat → C1.Observation → Prop)
    (closed : Bool) (seen : C1.Observation) (b : Bool) (tags : List VerificationTag)
    (e : C1J6PartialLock.HeldEvidence) : Prop :=
  C1J6PartialLock.ClosedReleaseEvidence R w Q admissible boundary closed seen b e ∧
  BasicQuorumEvidence R w Q ∧ (∀ p ∈ R, custody p = true) ∧
  AuthenticatedObservation verify domain pins seen tags ∧
  ∀ p v, (p,v) ∈ project seen → custody p = true

-- Concrete synthetic full tagged conflicting observation, with distinct
-- symbolic key pins; the verifier checks exact membership, not real crypto.
def bothPins (p : Nat) : Nat := p + 11
def bothTag (pv : Nat × Vote) : VerificationTag := ⟨9,pv.1,bothPins pv.1,pv.2,7⟩
def bothTags : List VerificationTag := (project C1J6Wave2.both).map bothTag
def bothVerifier : Verifier := fun d p k v sig =>
  decide (d = 9 ∧ k = bothPins p ∧ sig = 7 ∧ (p,v) ∈ project C1J6Wave2.both)
theorem both_authenticated : AuthenticatedObservation bothVerifier 9 bothPins C1J6Wave2.both bothTags := by
  intro p v hm
  refine ⟨bothTag (p,v), List.mem_map.mpr ⟨(p,v),hm,rfl⟩,?_⟩
  simp [ValidTag,bothTag,bothVerifier,hm]

theorem both_quorum_sane : BasicQuorumEvidence C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum := by
  unfold BasicQuorumEvidence
  decide

theorem authenticated_closed_conflict_evidence :
    ClosedAuthenticatedEvidence C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum
      bothVerifier 9 bothPins custodyIntact (fun full => full = C1J6Wave2.both)
      (C1J6PartialLock.singletonBoundary C1J6Wave2.both C1J6PartialLock.goodHeldEvidence.occurrence)
      true C1J6Wave2.both true bothTags C1J6PartialLock.goodHeldEvidence :=
  ⟨C1J6PartialLock.closed_conflict_positive,both_quorum_sane,fun _ _ => rfl,
    both_authenticated,fun _ _ _ => rfl⟩

theorem authenticated_both_open_evidence :
    OpenAuthenticatedEvidence C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum
      bothVerifier 9 bothPins custodyIntact C1J6Wave2.both bothTags C1J6PartialLock.goodHeldEvidence :=
  ⟨C1J6PartialLock.full_conflict_open_evidence,both_quorum_sane,fun _ _ => rfl,
    both_authenticated,fun _ _ _ => rfl⟩
#print axioms authenticated_closed_conflict_evidence
#print axioms authenticated_both_open_evidence
#print axioms tag_single_domain
#print axioms cross_slot_tag_cannot_reuse
#print axioms authenticated_unprepared_conflicting_cannot_release

#print axioms authenticated_attribution
#print axioms authenticated_no_framing
#print axioms authenticated_weighted_accountability
#print axioms honest_actor_framed_without_auth
#print axioms compromised_key_counterexample
#print axioms matched_fixture_accepted
#print axioms forged_signature_rejected
#print axioms mismatched_payload_rejected
#print axioms mismatched_pin_rejected
#print axioms compromised_key_not_creditable
#print axioms authenticated_partial_stays_held
#print axioms authenticated_wrong_occurrence_evidence
#print axioms authenticated_unknown_effects_evidence

-- Benign release on a genuinely tagged finite observation, conditional on
-- the explicit occurrence-bound closed-log premise; no live crypto claim.
def aDoneTags : List VerificationTag := (project C1J6Wave2.aDone).map bothTag
def aDoneVerifier : Verifier := fun d p k v sig =>
  decide (d = 9 ∧ k = bothPins p ∧ sig = 7 ∧ (p,v) ∈ project C1J6Wave2.aDone)
theorem aDone_authenticated : AuthenticatedObservation aDoneVerifier 9 bothPins C1J6Wave2.aDone aDoneTags := by
  intro p v hm
  refine ⟨bothTag (p,v), List.mem_map.mpr ⟨(p,v),hm,rfl⟩,?_⟩
  simp [ValidTag,bothTag,aDoneVerifier,hm]

theorem authenticated_closed_benign_evidence :
    ClosedAuthenticatedEvidence C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum
      aDoneVerifier 9 bothPins custodyIntact (fun full => full = C1J6Wave2.aDone)
      (C1J6PartialLock.singletonBoundary C1J6Wave2.aDone C1J6PartialLock.goodHeldEvidence.occurrence)
      true C1J6Wave2.aDone false aDoneTags C1J6PartialLock.goodHeldEvidence :=
  ⟨C1J6PartialLock.closed_log_benign_positive,both_quorum_sane,fun _ _ => rfl,
    aDone_authenticated,fun _ _ _ => rfl⟩
#print axioms aDone_authenticated
#print axioms authenticated_closed_benign_evidence


open C1J6PartialLock
theorem pins_distinct (R : List Nat) : DistinctPins R bothPins := by
  intro p _ q _ h
  unfold bothPins at h
  omega

theorem both_pins_distinct : DistinctPins C1J6Wave2.roster bothPins := pins_distinct _

def CanReleaseAuthenticated (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (scope : ScopeVerifier) (domain obsId instanceId : Nat)
    (verify : Verifier) (pins : Nat → Nat) (custody : Nat → Bool)
    (seen : C1.Observation) (tags : List VerificationTag) (e : HeldEvidence) : Prop :=
  CanReleaseFromHold R w Q F scope domain obsId instanceId seen e ∧ DistinctPins R pins ∧
    (∀ p ∈ R, custody p = true) ∧ AuthenticatedObservation verify domain pins seen tags ∧
    ∀ p v, (p,v) ∈ project seen → custody p = true

-- Signatures bind the exact typed canonical log payload and committee
-- vector; no signature is over a caller-selected function. Canonical byte
-- encoding and cryptographic verification remain external obligations.
structure ClosureTag where
  domain : Nat
  actor : Nat
  pin : Nat
  occurrence : Nat
  obsId : Nat
  instanceId : Nat
  seen : C1.Observation
  roster : List Nat
  weights : List Nat
  quorum : Nat
  faultBound : Nat
  token : Nat
abbrev ClosureVerifier := Nat → Nat → Nat → Nat → Nat → Nat → C1.Observation →
    List Nat → List Nat → Nat → Nat → Nat → Prop
def ValidClosureTag (verifyClosure : ClosureVerifier) (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (domain obsId instanceId : Nat) (pins : Nat → Nat) (custody : Nat → Bool)
    (seen : C1.Observation) (e : HeldEvidence) (tag : ClosureTag) : Prop :=
  tag.domain = domain ∧ tag.obsId = obsId ∧ tag.instanceId = instanceId ∧
    tag.actor ∈ R ∧ tag.pin = pins tag.actor ∧ tag.occurrence = e.occurrence ∧
    tag.seen = seen ∧ tag.roster = R ∧ tag.weights = R.map w ∧ tag.quorum = Q ∧ tag.faultBound = F ∧
    custody tag.actor = true ∧
    verifyClosure domain tag.actor tag.pin e.occurrence obsId instanceId seen R (R.map w) Q F tag.token

def ClosureSignatures (verifyClosure : ClosureVerifier) (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (domain obsId instanceId : Nat) (pins : Nat → Nat) (custody : Nat → Bool)
    (seen : C1.Observation) (e : HeldEvidence) (closureSigners : List Nat) (closureTags : List ClosureTag) : Prop :=
  C1.RosterSubset R closureSigners ∧ F < C1.weight w R closureSigners ∧
    (∀ p ∈ closureSigners, custody p = true) ∧
    ∀ p ∈ closureSigners, ∃ t ∈ closureTags, t.actor = p ∧
      ValidClosureTag verifyClosure R w Q F domain obsId instanceId pins custody seen e t

-- External soundness of accepted signer quorums, fixed for every observed
-- log of this policy/instance/occurrence, not a per-candidate claim.
abbrev CompleteLog := List Nat → List Nat → Nat → Nat → Nat → Nat → Nat → Nat → C1.Observation → Prop
def ClosureSound (realComplete : CompleteLog) (vc : ClosureVerifier) (R : List Nat)
    (w : Nat → Nat) (Q F domain obsId instanceId : Nat) (pins : Nat → Nat) (custody : Nat → Bool)
    (e : HeldEvidence) : Prop :=
  ∀ seen signers closureTags,
    ClosureSignatures vc R w Q F domain obsId instanceId pins custody seen e signers closureTags →
    realComplete R (R.map w) Q F domain obsId instanceId e.occurrence seen ∧
    ∀ whole, realComplete R (R.map w) Q F domain obsId instanceId e.occurrence whole → whole = seen

-- Local authenticated acceptance contains no caller-supplied real log relation.
-- Its verdict is authorized relative to the signed singleton; actual completeness
-- requires the external ClosureSound premise in closed_release_real_complete.
def CanReleaseAuthenticatedClosed (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (scope : ScopeVerifier) (domain obsId instanceId : Nat)
    (verify : Verifier) (verifyClosure : ClosureVerifier) (pins : Nat → Nat) (custody : Nat → Bool)
    (admissible : C1.Observation → Prop) (seen : C1.Observation) (b : Bool)
    (tags : List VerificationTag) (e : HeldEvidence) (closureSigners : List Nat) (closureTags : List ClosureTag) : Prop :=
  ClosedLogRelease R w Q F scope domain obsId instanceId admissible
      (singletonBoundary seen e.occurrence) seen b e ∧
    DistinctPins R pins ∧ (∀ p ∈ R, custody p = true) ∧
    AuthenticatedObservation verify domain pins seen tags ∧
    (∀ p v, (p,v) ∈ project seen → custody p = true) ∧
    ClosureSignatures verifyClosure R w Q F domain obsId instanceId pins custody seen e closureSigners closureTags

theorem closed_release_real_complete {R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags realComplete}
    (sound : ClosureSound realComplete vc R w Q F d o i pins custody e)
    (h : CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags) :
    realComplete R (R.map w) Q F d o i e.occurrence seen ∧
    ∀ whole, realComplete R (R.map w) Q F d o i e.occurrence whole → whole = seen :=
  sound seen signers closureTags h.2.2.2.2.2

def fixtureClosureTag (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : C1.Observation) (p : Nat) : ClosureTag :=
  ⟨9,p,bothPins p,goodHeldEvidence.occurrence,10,9,seen,R,R.map w,Q,F,8⟩
def fixtureClosureTags (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : C1.Observation) : List ClosureTag :=
  [fixtureClosureTag R w Q F seen 0,fixtureClosureTag R w Q F seen 1]
def fixtureClosureVerifier (R : List Nat) (w : Nat → Nat) (Q F : Nat) (expected : C1.Observation) : ClosureVerifier :=
  fun d p k occ o i seen r weights q f token =>
    d = 9 ∧ p ∈ [0,1] ∧ k = bothPins p ∧ occ = goodHeldEvidence.occurrence ∧
    o = 10 ∧ i = 9 ∧ seen = expected ∧ r = R ∧ weights = R.map w ∧ q = Q ∧ f = F ∧ token = 8
theorem fixture_closure_valid (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : C1.Observation)
    (p : Nat) (hp : p ∈ [0,1]) (hr : p ∈ R) :
    ValidClosureTag (fixtureClosureVerifier R w Q F seen) R w Q F 9 10 9 bothPins custodyIntact
      seen goodHeldEvidence (fixtureClosureTag R w Q F seen p) :=
  ⟨rfl,rfl,rfl,hr,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,hp,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl⟩
theorem fixture_closure_signatures (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : C1.Observation)
    (sub : C1.RosterSubset R [0,1]) (hw : F < C1.weight w R [0,1]) :
    ClosureSignatures (fixtureClosureVerifier R w Q F seen) R w Q F 9 10 9 bothPins custodyIntact
      seen goodHeldEvidence [0,1] (fixtureClosureTags R w Q F seen) := by
  refine ⟨sub,hw,fun _ _ => rfl,?_⟩
  intro p hp
  refine ⟨fixtureClosureTag R w Q F seen p,?_,rfl,fixture_closure_valid R w Q F seen p hp (sub.2 p hp)⟩
  simp at hp
  rcases hp with hp|hp <;> subst p <;> simp [fixtureClosureTags]
-- The finite fixture checks the entire committee and identity tuple.
def fixtureCompleteLog (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : C1.Observation) : CompleteLog :=
  fun r weights q f d o i occ whole =>
    r = R ∧ weights = R.map w ∧ q = Q ∧ f = F ∧ d = 9 ∧ o = 10 ∧ i = 9 ∧
    occ = goodHeldEvidence.occurrence ∧ whole = seen
theorem positive_signer_or_covered (R : List Nat) (w : Nat → Nat) (S : List Nat) (bad : Nat → Bool) :
    (∃ p ∈ R, p ∈ S ∧ bad p = false ∧ 0 < w p) ∨ C1.weight w R S ≤ C1.measure w bad R := by
  induction R with
  | nil => exact Or.inr (Nat.le_refl 0)
  | cons p R ih =>
    rcases ih with ⟨q,hq,hs,hb,hw⟩ | bound
    · exact Or.inl ⟨q,List.mem_cons_of_mem p hq,hs,hb,hw⟩
    · by_cases hm : p ∈ S <;> cases hb : bad p
      · by_cases hz : w p = 0
        · right; simp [C1.weight,C1.measure,hm,hb,hz] at *; omega
        · exact Or.inl ⟨p,by simp,hm,hb,by omega⟩
      · right; simp [C1.weight,C1.measure,hm,hb] at *; omega
      · right; simpa [C1.weight,C1.measure,hm,hb] using bound
      · right; simp [C1.weight,C1.measure,hm,hb] at *; omega
theorem closure_honest_signer {R w Q F d o i pins custody seen e S ts vc}
    (hs : ClosureSignatures vc R w Q F d o i pins custody seen e S ts)
    (bad : Nat → Bool) (bound : C1.measure w bad R ≤ F) :
    ∃ p ∈ R, p ∈ S ∧ bad p = false ∧ 0 < w p := by
  rcases positive_signer_or_covered R w S bad with h | h
  · exact h
  · have h' := Nat.le_trans h bound
    have he := hs.2.1
    omega
-- Explicit individual honest-signer premise implies quorum soundness.
def HonestClosureSound (realComplete : CompleteLog) (vc : ClosureVerifier) (R : List Nat)
    (w : Nat → Nat) (Q F d o i : Nat) (pins : Nat → Nat) (custody bad : Nat → Bool) (e : HeldEvidence) : Prop :=
  ∀ seen t, ValidClosureTag vc R w Q F d o i pins custody seen e t → bad t.actor = false →
    realComplete R (R.map w) Q F d o i e.occurrence seen ∧
      ∀ whole, realComplete R (R.map w) Q F d o i e.occurrence whole → whole = seen
theorem closure_sound_from_honest_signer {realComplete vc R w Q F d o i pins custody bad e}
    (bound : C1.measure w bad R ≤ F) (honest : HonestClosureSound realComplete vc R w Q F d o i pins custody bad e) :
    ClosureSound realComplete vc R w Q F d o i pins custody e := by
  intro seen S ts hs
  obtain ⟨p,_,hp,hb,_⟩ := closure_honest_signer hs bad bound
  obtain ⟨t,_,ha,ht⟩ := hs.2.2.2 p hp
  exact honest seen t ht (by simpa [ha] using hb)

theorem fixture_closure_sound (R : List Nat) (w : Nat → Nat) (Q F : Nat) (expected : C1.Observation) :
    ClosureSound (fixtureCompleteLog R w Q F expected) (fixtureClosureVerifier R w Q F expected)
      R w Q F 9 10 9 bothPins custodyIntact goodHeldEvidence := by
  apply closure_sound_from_honest_signer (bad := fun _ => false)
  · have hz : C1.measure w (fun _ => false) R = 0 := by
      induction R with
      | nil => rfl
      | cons p ps ih => simp [C1.measure,ih]
    rw [hz]; exact Nat.zero_le _
  · intro seen t ht _
    have actual : seen = expected := ht.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.2.1
    exact ⟨⟨rfl,rfl,rfl,rfl,rfl,rfl,rfl,rfl,actual⟩,fun whole h => h.2.2.2.2.2.2.2.2.trans actual.symm⟩
theorem standard_signers_subset : C1.RosterSubset C1J6Wave2.roster [0,1] := by
  constructor
  · decide
  · intro p hp; simp at hp; rcases hp with hp|hp <;> subst p <;> decide
theorem authenticated_closed_benign_positive :
    CanReleaseAuthenticatedClosed C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound
      (fixtureScope C1J6Wave2.aDone) 9 10 9 aDoneVerifier
      (fixtureClosureVerifier C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound C1J6Wave2.aDone)
      bothPins custodyIntact (fun full => full = C1J6Wave2.aDone)
      C1J6Wave2.aDone false aDoneTags goodHeldEvidence [0,1]
      (fixtureClosureTags C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound C1J6Wave2.aDone) :=
  ⟨base_closed_benign_positive,both_pins_distinct,fun _ _ => rfl,aDone_authenticated,fun _ _ _ => rfl,
    fixture_closure_signatures _ _ _ _ _ standard_signers_subset (by decide)⟩
theorem authenticated_closed_conflict_positive :
    CanReleaseAuthenticatedClosed C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound
      (fixtureScope C1J6Wave2.both) 9 10 9 bothVerifier
      (fixtureClosureVerifier C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound C1J6Wave2.both)
      bothPins custodyIntact (fun full => full = C1J6Wave2.both)
      C1J6Wave2.both true bothTags goodHeldEvidence [0,1]
      (fixtureClosureTags C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound C1J6Wave2.both) :=
  ⟨⟨closed_conflict_positive,standard_quorum,fixture_scope _,fun h => by cases h⟩,
    both_pins_distinct,fun _ _ => rfl,both_authenticated,fun _ _ _ => rfl,
    fixture_closure_signatures _ _ _ _ _ standard_signers_subset (by decide)⟩
theorem authenticated_both_open_positive :
    CanReleaseAuthenticated C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound
      (fixtureScope C1J6Wave2.both) 9 10 9 bothVerifier bothPins custodyIntact C1J6Wave2.both bothTags goodHeldEvidence :=
  ⟨full_conflict_release_positive,both_pins_distinct,fun _ _ => rfl,both_authenticated,fun _ _ _ => rfl⟩

theorem aDone_boundary_both_held {scope domain obsId instanceId verify verifyClosure pins custody admissible tags e signers closureTags}
    (sound : ClosureSound realComplete verifyClosure C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound
      domain obsId instanceId pins custody e)
    (hb : realComplete C1J6Wave2.roster (C1J6Wave2.roster.map C1J6Wave2.unitWeight)
      C1J6Wave2.quorum C1J6Wave2.faultBound domain obsId instanceId e.occurrence C1J6Wave2.both) :
    ¬ CanReleaseAuthenticatedClosed C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound
      scope domain obsId instanceId verify verifyClosure pins custody admissible C1J6Wave2.aDone false tags e signers closureTags := by
  intro h
  have he := (closed_release_real_complete sound h).2 C1J6Wave2.both hb
  exact no_conflict_aDone (he ▸ conflict_both)
theorem empty_log_benign_held {R w Q F scope domain obsId instanceId verify verifyClosure pins custody admissible tags e signers closureTags} :
    ¬ CanReleaseAuthenticatedClosed R w Q F scope domain obsId instanceId verify verifyClosure pins custody admissible
      C1Trace.empty false tags e signers closureTags := fun h => base_closed_empty_held h.1

theorem authenticated_wrong_occurrence_holds {R w Q F scope domain obsId instanceId verify pins custody seen tags e}
    (hn : e.occurrence ≠ e.receiptOccurrence) :
    ¬ CanReleaseAuthenticated R w Q F scope domain obsId instanceId verify pins custody seen tags e :=
  fun h => wrong_occurrence_holds hn h.1.1
theorem authenticated_unknown_effects_hold {R w Q F scope domain obsId instanceId verify pins custody seen tags e}
    (hn : e.effectsSettled = false) :
    ¬ CanReleaseAuthenticated R w Q F scope domain obsId instanceId verify pins custody seen tags e :=
  fun h => unknown_effects_hold hn h.1.1
theorem authenticated_missing_tags_held :
    ¬ CanReleaseAuthenticated C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound
      (fixtureScope C1J6Wave2.both) 9 10 9 bothVerifier bothPins custodyIntact C1J6Wave2.both [] goodHeldEvidence := by
  intro h
  obtain ⟨t,hm,_⟩ := h.2.2.2.1 0 (asCommit 0 1) (by decide)
  simp at hm
def oneBadKey (p : Nat) : Bool := p != 0
theorem authenticated_broken_custody_held :
    ¬ CanReleaseAuthenticated C1J6Wave2.roster C1J6Wave2.unitWeight C1J6Wave2.quorum C1J6Wave2.faultBound
      (fixtureScope C1J6Wave2.both) 9 10 9 bothVerifier bothPins oneBadKey C1J6Wave2.both bothTags goodHeldEvidence := by
  intro h
  have hc := h.2.2.1 0 (by decide)
  cases hc
theorem authenticated_bad_quorum_held :
    ¬ CanReleaseAuthenticated C1J6Wave2.roster C1J6Wave2.unitWeight 0 C1J6Wave2.faultBound
      (fixtureScope C1J6Wave2.both) 9 10 9 bothVerifier bothPins custodyIntact C1J6Wave2.both bothTags goodHeldEvidence :=
  fun h => (by decide : ¬ (0 : Nat) < 0) h.1.2.1.2.1
theorem per_actor_attribution {verify domain pins custody H O tags}
    (ha : AuthenticatedObservation verify domain pins O tags)
    (hs : VerificationSound verify domain pins custody H tags) :
    ∀ p, custody p = true → AuthenticFor (project O) p (H p) :=
  fun _ h => authenticated_attribution ha hs h
theorem compromised_tags_authenticated :
    AuthenticatedObservation fixtureVerifier 9 fixturePins framedObs [honestTag,goodTag] := by
  intro p v hm
  change (p,v) ∈ [(0,honestVote),(0,forgedVote)] at hm
  rcases List.mem_cons.mp hm with hm | hm
  · cases hm
    exact ⟨honestTag,by decide,by decide⟩
  · have hm' : (p,v) = (0,forgedVote) := List.mem_singleton.mp hm
    cases hm'
    exact ⟨goodTag,by decide,by decide⟩
theorem compromised_tags_sound :
    VerificationSound fixtureVerifier 9 fixturePins custodyCompromised honestHistories [honestTag,goodTag] := by
  intro p v t _ _ h
  cases h

#print axioms authenticated_closed_benign_positive
#print axioms authenticated_closed_conflict_positive
#print axioms authenticated_both_open_positive
#print axioms aDone_boundary_both_held
#print axioms empty_log_benign_held
#print axioms authenticated_wrong_occurrence_holds
#print axioms authenticated_unknown_effects_hold
#print axioms authenticated_missing_tags_held
#print axioms authenticated_broken_custody_held
#print axioms authenticated_bad_quorum_held
#print axioms per_actor_attribution
#print axioms compromised_tags_authenticated
#print axioms compromised_tags_sound


-- Concrete symbolic issuance histories contain exactly each fixture actor's
-- projected votes. This is an inhabited model, not a proof of real issuance.
def historyOf (p : Nat) : List (Nat × Vote) → List Vote
  | [] => []
  | (q,v) :: xs => if q = p then v :: historyOf p xs else historyOf p xs
theorem historyOf_member (p : Nat) (v : Vote) (xs : List (Nat × Vote))
    (hm : (p,v) ∈ xs) : v ∈ historyOf p xs := by
  induction xs with
  | nil => simp at hm
  | cons x xs ih =>
    rcases x with ⟨q,u⟩
    rcases List.mem_cons.mp hm with he | ht
    · cases he
      simp [historyOf]
    · by_cases h : q = p
      · simp [historyOf,h,ih ht]
      · simp [historyOf,h,ih ht]
def bothHistories (p : Nat) : List Vote := historyOf p (project C1J6Wave2.both)
theorem both_verification_sound :
    VerificationSound bothVerifier 9 bothPins custodyIntact bothHistories bothTags := by
  intro p v t hm ht _
  obtain ⟨pv,hp,he⟩ := List.mem_map.mp hm
  subst t
  rcases pv with ⟨q,u⟩
  have hq : q = p := ht.2.1
  have hu : u = v := ht.2.2.2.1
  subst q; subst u
  exact historyOf_member p v _ hp
theorem worked_authenticated_accountability :
    ∃ S, C1.RosterSubset C1J6Wave2.roster S ∧ C1J6Wave2.faultBound < C1.weight C1J6Wave2.unitWeight C1J6Wave2.roster S ∧
      ∀ p ∈ S, custodyIntact p = true → GenuineCulprit bothHistories p ∧ ¬ Legal (bothHistories p) :=
  authenticated_weighted_accountability C1J6Wave2.fully_formed_conflicting_trace C1J6Wave2.roster_nodup
    C1J6Wave2.weighted_threshold C1J6Wave2.conflicting_certs.1 C1J6Wave2.conflicting_certs.2.1
    C1J6Wave2.conflicting_certs.2.2.1 both_authenticated both_verification_sound both_pins_distinct
theorem one_bad_key_other_actors_attributed {verify domain pins H O tags}
    (ha : AuthenticatedObservation verify domain pins O tags)
    (hs : VerificationSound verify domain pins oneBadKey H tags)
    (p : Nat) (hn : p ≠ 0) : AuthenticFor (project O) p (H p) := by
  apply authenticated_attribution ha hs
  simp [oneBadKey,hn]
#print axioms both_verification_sound
#print axioms worked_authenticated_accountability
#print axioms one_bad_key_other_actors_attributed

def unequalTags : List VerificationTag := (project unequalBoth).map bothTag
def unequalVerifier : Verifier := fun d p k v sig =>
  decide (d = 9 ∧ k = bothPins p ∧ sig = 7 ∧ (p,v) ∈ project unequalBoth)
theorem unequal_authenticated : AuthenticatedObservation unequalVerifier 9 bothPins unequalBoth unequalTags := by
  intro p v hm
  refine ⟨bothTag (p,v), List.mem_map.mpr ⟨(p,v),hm,rfl⟩,?_⟩
  simp [ValidTag,bothTag,unequalVerifier,hm]
theorem unequal_authenticated_open_positive :
    CanReleaseAuthenticated unequalRoster unequalWeight 4 1
      (policyScope unequalRoster unequalWeight 4 1 unequalBoth) 9 10 9
      unequalVerifier bothPins custodyIntact unequalBoth unequalTags goodHeldEvidence :=
  ⟨unequal_committee_release,pins_distinct _,fun _ _ => rfl,unequal_authenticated,fun _ _ _ => rfl⟩
theorem unequal_authenticated_closed_positive :
    CanReleaseAuthenticatedClosed unequalRoster unequalWeight 4 1
      (policyScope unequalRoster unequalWeight 4 1 unequalBoth) 9 10 9
      unequalVerifier (fixtureClosureVerifier unequalRoster unequalWeight 4 1 unequalBoth) bothPins custodyIntact
      (fun full => full = unequalBoth) unequalBoth true unequalTags goodHeldEvidence
      [0,1] (fixtureClosureTags unequalRoster unequalWeight 4 1 unequalBoth) :=
  ⟨⟨unequal_closed_evidence,unequal_quorum,policy_scope _ _ _ _ _,fun h => by cases h⟩,
    pins_distinct _,fun _ _ => rfl,unequal_authenticated,fun _ _ _ => rfl,
    fixture_closure_signatures _ _ _ _ _ (unequal_subset 0 1) (by decide)⟩

theorem closed_missing_tags_held {R w Q F scope d o i verify vc pins custody admissible seen b e signers closureTags p v}
    (hm : (p,v) ∈ project seen) :
    ¬ CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b [] e signers closureTags := by
  intro h
  obtain ⟨t,ht,_⟩ := h.2.2.2.1 p v hm
  simp at ht
theorem closed_broken_custody_held {R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags p}
    (hp : p ∈ R) (hc : custody p = false) :
    ¬ CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags := by
  intro h
  have hh := h.2.2.1 p hp
  rw [hc] at hh
  cases hh
theorem closed_bad_quorum_held {R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags}
    (hn : ¬ QuorumSane R w Q F) :
    ¬ CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags :=
  fun h => hn h.1.2.1
theorem closed_bad_scope_held {R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags}
    (hn : ¬ SingleInstanceLog R w Q F scope d o i seen e) :
    ¬ CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags :=
  fun h => hn h.1.2.2.1
theorem closed_duplicate_pins_held {R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags}
    (hn : ¬ DistinctPins R pins) :
    ¬ CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags :=
  fun h => hn h.2.1
theorem closed_insufficient_signer_weight_held {R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags}
    (hn : ¬ F < C1.weight w R signers) :
    ¬ CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags :=
  fun h => hn h.2.2.2.2.2.2.1
theorem closed_wrong_closure_instance_held {R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags p}
    (hp : p ∈ signers) (hn : ∀ t ∈ closureTags, t.actor = p → t.instanceId ≠ i) :
    ¬ CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags := by
  intro h
  obtain ⟨t,ht,ha,hv⟩ := h.2.2.2.2.2.2.2.2 p hp
  exact hn t ht ha hv.2.2.1
theorem closed_wrong_closure_domain_held {R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags p}
    (hp : p ∈ signers) (hn : ∀ t ∈ closureTags, t.actor = p → t.domain ≠ d) :
    ¬ CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags := by
  intro h
  obtain ⟨t,ht,ha,hv⟩ := h.2.2.2.2.2.2.2.2 p hp
  exact hn t ht ha hv.1
theorem closed_zero_quorum_held {scope d o i verify vc pins custody admissible seen b tags e signers closureTags} :
    ¬ CanReleaseAuthenticatedClosed unequalRoster unequalWeight 0 1 scope d o i verify vc pins custody admissible seen b tags e signers closureTags :=
  closed_bad_quorum_held (by unfold QuorumSane; decide)
theorem unequal_overlap_only_bad : unequalRoster.Nodup ∧ 0 < (3 : Nat) ∧
    3 ≤ C1.total unequalWeight unequalRoster ∧ ¬ C1.total unequalWeight unequalRoster + 1 < 2 * 3 := by decide
theorem closed_overlap_only_held {scope d o i verify vc pins custody admissible seen b tags e signers closureTags} :
    ¬ CanReleaseAuthenticatedClosed unequalRoster unequalWeight 3 1 scope d o i verify vc pins custody admissible seen b tags e signers closureTags :=
  closed_bad_quorum_held (fun h => unequal_overlap_only_bad.2.2.2 h.2.2.2)
#print axioms unequal_authenticated_open_positive
#print axioms unequal_authenticated_closed_positive
#print axioms closed_missing_tags_held
#print axioms closed_broken_custody_held
#print axioms closed_bad_quorum_held
#print axioms closed_bad_scope_held
#print axioms closed_duplicate_pins_held
#print axioms closed_insufficient_signer_weight_held
#print axioms closed_wrong_closure_instance_held
#print axioms closed_wrong_closure_domain_held
#print axioms closed_zero_quorum_held
#print axioms closed_overlap_only_held

-- Actual non-overlap-only mutation witness: every other closed release
-- premise is inhabited at Q=3; only 5+1<6 is false.
theorem unequal_overlap_only_fixture :
    ClosedReleaseEvidence unequalRoster unequalWeight 3 (fun full => full = unequalBoth)
      (singletonBoundary unequalBoth goodHeldEvidence.occurrence) true unequalBoth true goodHeldEvidence ∧
    unequalRoster.Nodup ∧ 0 < (3 : Nat) ∧ 3 ≤ C1.total unequalWeight unequalRoster ∧
    SingleInstanceLog unequalRoster unequalWeight 3 1 (policyScope unequalRoster unequalWeight 3 1 unequalBoth) 9 10 9 unequalBoth goodHeldEvidence ∧
    DistinctPins unequalRoster bothPins ∧ (∀ p ∈ unequalRoster, custodyIntact p = true) ∧
    AuthenticatedObservation unequalVerifier 9 bothPins unequalBoth unequalTags ∧
    (∀ p v, (p,v) ∈ project unequalBoth → custodyIntact p = true) ∧
    ClosureSignatures (fixtureClosureVerifier unequalRoster unequalWeight 3 1 unequalBoth) unequalRoster unequalWeight 3 1 9 10 9
      bothPins custodyIntact unequalBoth goodHeldEvidence [0,1] (fixtureClosureTags unequalRoster unequalWeight 3 1 unequalBoth) ∧
    (true = false → HasValidCommit unequalRoster unequalWeight 3 unequalBoth) :=
  ⟨unequal_lowq_closed_evidence,unequal_overlap_only_bad.1,unequal_overlap_only_bad.2.1,unequal_overlap_only_bad.2.2.1,
    policy_scope _ _ _ _ _,pins_distinct _,fun _ _=>rfl,unequal_authenticated,fun _ _ _=>rfl,
    fixture_closure_signatures _ _ _ _ _ (unequal_subset 0 1) (by decide),fun h=>by cases h⟩
#print axioms unequal_overlap_only_fixture

theorem authenticated_closed_single_instance {R w Q F scope d o i j verify vc pins custody admissible seen b tags e e' S S' ts ts'}
    (unique : ScopeUnique scope)
    (hi : CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e S ts)
    (hj : CanReleaseAuthenticatedClosed R w Q F scope d o j verify vc pins custody admissible seen b tags e' S' ts') :
    i = j := single_instance_unique unique hi.1.2.2.1 hj.1.2.2.1
#print axioms positive_signer_or_covered
#print axioms closure_honest_signer
#print axioms closure_sound_from_honest_signer
#print axioms fixture_closure_sound
#print axioms closed_release_real_complete
#print axioms authenticated_closed_single_instance

theorem closed_release_real_verdict {R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags realComplete whole}
    (sound : ClosureSound realComplete vc R w Q F d o i pins custody e)
    (h : CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags)
    (hw : realComplete R (R.map w) Q F d o i e.occurrence whole) :
    b = true ↔ ConflictCommit whole := by
  have he := (closed_release_real_complete sound h).2 whole hw
  subst whole
  exact h.1.1.sound seen h.1.1.bound.seenAdmitted
#print axioms closed_release_real_verdict
end C1J6AuthBoundary
