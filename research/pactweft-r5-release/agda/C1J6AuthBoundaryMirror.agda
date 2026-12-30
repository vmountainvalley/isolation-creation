{-# OPTIONS --safe --without-K #-}
module C1J6AuthBoundaryMirror where

open import Agda.Builtin.Nat using (Nat; zero; suc; _+_)
open import Agda.Builtin.Bool using (Bool; true; false)
open import Agda.Builtin.List using (List; []; _∷_)
open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Sigma using (Σ; _,_)
open import Agda.Builtin.Maybe using (nothing)
import C1 as C
import C1TraceMirror as T
import C1NoFramingMirror as N
import C1J6Wave2Mirror as J
import C1J6PartialLockMirror as P
import WeightedBilateral as W
import WeightedD2 as D
open C using (Cert; Observation; _≠_)
open C.Cert
open C.Observation
open W using (Member; head; tail; _≤_; _<_; s≤; z≤; full)
open D using (Both; both; Not; Unique; yes; no; absurd)
open Both renaming (fst to first; snd to second)

-- Exact symbolic verifier interface. Cryptographic soundness and custody
-- are external explicit premises, not derived from a Boolean.
Verifier : Set
Verifier = Nat → Nat → Nat → N.LocalVote → Nat → Bool
record VerificationTag : Set where
  constructor tag
  field domain actor keyPin : Nat
        payload : N.LocalVote
        signature : Nat
open VerificationTag

record ValidTag (verify : Verifier) (scope : Nat) (pins : Nat → Nat)
                (p : Nat) (v : N.LocalVote) (t : VerificationTag) : Set where
  constructor validTag
  field domainMatch : domain t ≡ scope
        actorMatch : actor t ≡ p
        pinMatch : keyPin t ≡ pins p
        payloadMatch : payload t ≡ v
        verified : verify scope p (pins p) v (signature t) ≡ true
open ValidTag

Creditable : Verifier → Nat → (Nat → Nat) → (Nat → Bool) →
  Nat → N.LocalVote → VerificationTag → Set
Creditable verify scope pins custody p v t =
  Both (ValidTag verify scope pins p v t) (custody p ≡ true)

AuthenticatedObservation : Verifier → Nat → (Nat → Nat) → Observation → List VerificationTag → Set
AuthenticatedObservation verify scope pins O tags =
  (p : Nat) (v : N.LocalVote) → Member (both p v) (N.project O) →
  Σ VerificationTag (λ t → Both (Member t tags) (ValidTag verify scope pins p v t))

VerificationSound : Verifier → Nat → (Nat → Nat) → (Nat → Bool) →
  (Nat → List N.LocalVote) → List VerificationTag → Set
VerificationSound verify scope pins custody H tags =
  (p : Nat) (v : N.LocalVote) (t : VerificationTag) →
  Member t tags → ValidTag verify scope pins p v t → custody p ≡ true → Member v (H p)

authenticatedAttribution : {verify : Verifier} {scope : Nat} {pins : Nat → Nat}
  {custody : Nat → Bool} {H : Nat → List N.LocalVote} {O : Observation}
  {tags : List VerificationTag} {p : Nat} →
  AuthenticatedObservation verify scope pins O tags →
  VerificationSound verify scope pins custody H tags → custody p ≡ true →
  N.AuthenticFor O p (H p)
authenticatedAttribution {p = p} auth sound intact {v} m with auth p v m
... | t , both mtag vt = sound p v t mtag vt intact

authenticatedNoFraming : {verify : Verifier} {scope : Nat} {pins : Nat → Nat}
  {custody : Nat → Bool} {H : Nat → List N.LocalVote} {O : Observation}
  {tags : List VerificationTag} {p : Nat} →
  AuthenticatedObservation verify scope pins O tags →
  VerificationSound verify scope pins custody H tags → custody p ≡ true →
  N.Legal (H p) → Not (N.PairWitness O p)
authenticatedNoFraming {verify} {scope} {pins} {custody} {H} {O} {tags} {p} auth sound intact legal =
  N.honestNoFraming legal
    (authenticatedAttribution {verify = verify} {scope = scope} {pins = pins}
      {custody = custody} {H = H} {O = O} {tags = tags} {p = p} auth sound intact)

record GenuineCulprit (H : Nat → List N.LocalVote) (p : Nat) : Set where
  constructor genuine
  field x y : N.LocalVote
        xIssued : Member x (H p)
        yIssued : Member y (H p)
        bad : N.BadPair x y

genuineFromPair : {O : Observation} {H : Nat → List N.LocalVote} {p : Nat} →
  N.AuthenticFor O p (H p) → N.PairWitness O p →
  Both (GenuineCulprit H p) (Not (N.Legal (H p)))
genuineFromPair auth (N.pairWitness x y xm ym bad) =
  both (genuine x y (auth xm) (auth ym) bad)
    (λ legal → N.legalNoBad legal (auth xm) (auth ym) bad)

DistinctPins : List Nat → (Nat → Nat) → Set
DistinctPins R pins = {p q : Nat} → D.Member p R → D.Member q R → pins p ≡ pins q → p ≡ q

record AuthenticatedResult (R : List Nat) (w : Nat → Nat) (F : Nat) (O : Observation)
                           (H : Nat → List N.LocalVote) (custody : Nat → Bool) : Set where
  constructor authenticatedResult
  field weightedCulprits : C.CulpritSet R w F O
        actualCulprits : {p : Nat} → D.Member p (C.CulpritSet.ids weightedCulprits) → custody p ≡ true →
          Both (GenuineCulprit H p) (Not (N.Legal (H p)))

authenticatedWeightedAccountability :
  {R : List Nat} {w : Nat → Nat} {Q F : Nat} {O : Observation} {a b : Cert}
  {verify : Verifier} {scope : Nat} {pins : Nat → Nat} {custody : Nat → Bool}
  {H : Nat → List N.LocalVote} {tags : List VerificationTag} →
  T.Reachable R w Q O → Unique R → full w R + F < Q + Q →
  Member a (commits O) → Member b (commits O) → value a ≠ value b →
  AuthenticatedObservation verify scope pins O tags →
  VerificationSound verify scope pins custody H tags →
  DistinctPins R pins → AuthenticatedResult R w F O H custody
authenticatedWeightedAccountability {R} {w} {Q} {F} {O} {a} {b}
  {verify} {scope} {pins} {custody} {H} {tags} reach u th ha hb hd auth sound distinct
  with J.reachableJointEvidence {R = R} {w = w} {Q = Q} {F = F} {O = O} {a = a} {b = b} reach u th ha hb hd H
... | J.jointResult cs pairs _ = authenticatedResult cs issued
  where
  issued : {p : Nat} → D.Member p (C.CulpritSet.ids cs) → custody p ≡ true →
    Both (GenuineCulprit H p) (Not (N.Legal (H p)))
  issued {p} m intact = genuineFromPair {O = O} {H = H} {p = p}
    (authenticatedAttribution {verify = verify} {scope = scope} {pins = pins}
      {custody = custody} {H = H} {O = O} {tags = tags} {p = p}
      auth sound intact) (pairs m)

honestVote forgedVote : N.LocalVote
honestVote = N.asCommit 0 1
forgedVote = N.asCommit 1 1
honestHist : List N.LocalVote
honestHist = honestVote ∷ []
framedObs : Observation
framedObs = C.obs (C.commit 0 0 1 ∷ C.commit 0 1 1 ∷ []) [] []

honestHistLegal : N.Legal honestHist
honestHistLegal = N.legalCons N.legalNil N.unit (λ ())
forgedNotIssued : Not (Member forgedVote honestHist)
forgedNotIssued (tail ())
framedPair : N.PairWitness framedObs 0
framedPair = N.pairBridge (C.s1cc {v = 0} {v' = 1} {r = 1} (λ ()) head (tail head))
forgedNotAuthentic : Not (N.AuthenticFor framedObs 0 honestHist)
forgedNotAuthentic auth = forgedNotIssued (auth (tail head))
honestActorFramedWithoutAuth : Both (N.Legal honestHist)
  (Both (N.PairWitness framedObs 0) (Not (N.AuthenticFor framedObs 0 honestHist)))
honestActorFramedWithoutAuth = both honestHistLegal (both framedPair forgedNotAuthentic)

-- Finite symbolic verifier: token 7 denotes a successful external check;
-- 0 denotes failure. No real signature, key, byte encoding or crypto claim.
fixtureVerifier : Verifier
fixtureVerifier 9 0 11 (N.localVote N.commitPhase 0 1 nothing) 6 = true
fixtureVerifier 9 0 11 (N.localVote N.commitPhase 1 1 nothing) 7 = true
fixtureVerifier _ _ _ _ _ = false
fixturePins : Nat → Nat
fixturePins _ = 11
custodyIntact custodyCompromised : Nat → Bool
custodyIntact _ = true
custodyCompromised _ = false
goodTag forgedTag otherVoteTag wrongPinTag wrongDomainTag wrongActorTag honestTag : VerificationTag
goodTag = tag 9 0 11 forgedVote 7
forgedTag = tag 9 0 11 forgedVote 0
otherVoteTag = tag 9 0 11 honestVote 7
wrongPinTag = tag 9 0 12 forgedVote 7
wrongDomainTag = tag 8 0 11 forgedVote 7
wrongActorTag = tag 9 1 11 forgedVote 7
honestTag = tag 9 0 11 honestVote 6

matchedFixtureAccepted : Creditable fixtureVerifier 9 fixturePins custodyIntact 0 forgedVote goodTag
matchedFixtureAccepted = both (validTag refl refl refl refl refl) refl
forgedSignatureRejected : Not (ValidTag fixtureVerifier 9 fixturePins 0 forgedVote forgedTag)
forgedSignatureRejected (validTag _ _ _ _ ())
mismatchedPayloadRejected : Not (ValidTag fixtureVerifier 9 fixturePins 0 forgedVote otherVoteTag)
mismatchedPayloadRejected (validTag _ _ _ () _)
mismatchedPinRejected : Not (ValidTag fixtureVerifier 9 fixturePins 0 forgedVote wrongPinTag)
mismatchedPinRejected (validTag _ _ () _ _)
compromisedKeyNotCreditable : Not (Creditable fixtureVerifier 9 fixturePins custodyCompromised 0 forgedVote goodTag)
compromisedKeyNotCreditable (both _ ())

compromisedKeyCounterexample : Both (ValidTag fixtureVerifier 9 fixturePins 0 forgedVote goodTag)
  (Both (custodyCompromised 0 ≡ false)
    (Both (N.Legal honestHist) (Both (Not (Member forgedVote honestHist)) (N.PairWitness framedObs 0))))
compromisedKeyCounterexample = both (first matchedFixtureAccepted)
  (both refl (both honestHistLegal (both forgedNotIssued framedPair)))

BasicQuorumEvidence : List Nat → (Nat → Nat) → Nat → Set
BasicQuorumEvidence R w Q = Both (Unique R) (Both (0 < Q) (Q ≤ full w R))
OpenAuthenticatedEvidence : List Nat → (Nat → Nat) → Nat → Verifier → Nat → (Nat → Nat) → (Nat → Bool) →
  Observation → List VerificationTag → P.HeldEvidence → Set
OpenAuthenticatedEvidence R w Q verify scope pins custody seen tags e =
  Both (P.OpenReleaseEvidence R w Q seen e)
    (Both (BasicQuorumEvidence R w Q)
      (Both ({p : Nat} → D.Member p R → custody p ≡ true)
        (Both (AuthenticatedObservation verify scope pins seen tags)
          ((p : Nat) (v : N.LocalVote) → Member (both p v) (N.project seen) → custody p ≡ true))))

authenticatedPartialStaysHeld : {verify : Verifier} {scope : Nat} {pins : Nat → Nat}
  {custody : Nat → Bool} {tags : List VerificationTag} →
  (e : P.HeldEvidence) → Not (OpenAuthenticatedEvidence J.roster J.unitWeight 3 verify scope pins custody P.partialObs tags e)
authenticatedPartialStaysHeld e h = P.partialMustRemainHeld e (first h)
authenticatedWrongOccurrenceEvidence : {verify : Verifier} {scope : Nat} {pins : Nat → Nat}
  {custody : Nat → Bool} {tags : List VerificationTag} {seen : Observation} {e : P.HeldEvidence} →
  P.HeldEvidence.occurrence e ≠ P.HeldEvidence.receiptOccurrence e →
  Not (OpenAuthenticatedEvidence J.roster J.unitWeight 3 verify scope pins custody seen tags e)
authenticatedWrongOccurrenceEvidence {seen = seen} {e = e} neq h = P.wrongOccurrenceHolds {R = J.roster} {w = J.unitWeight} {Q = 3} {seen = seen} {e = e} neq (first h)
authenticatedUnknownEffectsEvidence : {verify : Verifier} {scope : Nat} {pins : Nat → Nat}
  {custody : Nat → Bool} {tags : List VerificationTag} {seen : Observation} {e : P.HeldEvidence} →
  P.HeldEvidence.effectsSettled e ≡ false →
  Not (OpenAuthenticatedEvidence J.roster J.unitWeight 3 verify scope pins custody seen tags e)
authenticatedUnknownEffectsEvidence {seen = seen} {e = e} eq h = P.unknownEffectsHolds {R = J.roster} {w = J.unitWeight} {Q = 3} {seen = seen} {e = e} eq (first h)

wrongDomainRejected : Not (ValidTag fixtureVerifier 8 fixturePins 0 forgedVote wrongDomainTag)
wrongDomainRejected (validTag _ _ _ _ ())
wrongActorRejected : Not (ValidTag fixtureVerifier 9 fixturePins 1 forgedVote wrongActorTag)
wrongActorRejected (validTag _ _ _ _ ())

honestObs : Observation
honestObs = T.addVote T.empty (C.commit 0 0 1)
honestTags : List VerificationTag
honestTags = honestTag ∷ []
honestHistories : Nat → List N.LocalVote
honestHistories _ = honestHist

honestTraceReachable : T.Reachable J.roster J.unitWeight 3 honestObs
honestTraceReachable = J.commitVoteStep T.initial 0 0 1
honestObservationAuthenticated : AuthenticatedObservation fixtureVerifier 9 fixturePins honestObs honestTags
honestObservationAuthenticated .0 .honestVote head =
  honestTag , both head (validTag refl refl refl refl refl)
honestObservationAuthenticated p v (tail ())

honestTagsVerificationSound : VerificationSound fixtureVerifier 9 fixturePins custodyIntact honestHistories honestTags
honestTagsVerificationSound p v .honestTag head (validTag _ _ _ refl _) _ = head
honestTagsVerificationSound p v t (tail ()) vt intact

inhabitedAuthenticityPremises :
  Both (T.Reachable J.roster J.unitWeight 3 honestObs)
    (Both ((p : Nat) → N.Legal (honestHistories p))
      (Both (AuthenticatedObservation fixtureVerifier 9 fixturePins honestObs honestTags)
        (Both (VerificationSound fixtureVerifier 9 fixturePins custodyIntact honestHistories honestTags)
          ((p : Nat) → custodyIntact p ≡ true))))
inhabitedAuthenticityPremises = both honestTraceReachable
  (both (λ _ → honestHistLegal) (both honestObservationAuthenticated
    (both honestTagsVerificationSound (λ _ → refl))))

authenticatedMalformedUnreachableMustStayHeld : {verify : Verifier} {scope : Nat} {pins : Nat → Nat}
  {custody : Nat → Bool} {tags : List VerificationTag} →
  (e : P.HeldEvidence) → Not (OpenAuthenticatedEvidence J.roster J.unitWeight 3 verify scope pins custody P.malformedObs tags e)
authenticatedMalformedUnreachableMustStayHeld e h = P.malformedUnreachableMustStayHeld e (first h)

-- A pair of bare certificate labels is invalid without surviving vote support.
bareConflictingObs : Observation
bareConflictingObs = C.obs [] [] (J.certA ∷ J.certB ∷ [])

bareConflictingCertsCannotRelease :
  Not (OpenAuthenticatedEvidence J.roster J.unitWeight 3 fixtureVerifier 9 fixturePins custodyCompromised
    bareConflictingObs [] P.goodHeldEvidence)
bareConflictingCertsCannotRelease h = impossibleVote
  (C.CommitValid.supportsC (C.Valid.allCommits (first (second (second (first h)))) head) D.here)
  where
  impossibleVote : Not (Member (C.commit 0 0 1) (votes bareConflictingObs))
  impossibleVote ()

-- Call context and verification check are valid; exactly the tag field differs.
tagDomainMismatchRejected : Not (ValidTag fixtureVerifier 9 fixturePins 0 forgedVote wrongDomainTag)
tagDomainMismatchRejected (validTag () _ _ _ _)
tagActorMismatchRejected : Not (ValidTag fixtureVerifier 9 fixturePins 0 forgedVote wrongActorTag)
tagActorMismatchRejected (validTag _ () _ _ _)

-- Domain denotes a single slot/epoch identifier; real mapping injectivity is
-- an external encoding obligation rather than a consequence of this check.
tagSingleDomain : {verify : Verifier} {d d' : Nat} {pins : Nat → Nat}
  {p : Nat} {v : N.LocalVote} {t : VerificationTag} →
  ValidTag verify d pins p v t → ValidTag verify d' pins p v t → d ≡ d'
tagSingleDomain h h' = W.trans (W.sym (domainMatch h)) (domainMatch h')
crossSlotTagCannotReuse : {verify : Verifier} {d d' : Nat} {pins : Nat → Nat}
  {p : Nat} {v : N.LocalVote} {t : VerificationTag} →
  d ≠ d' → ValidTag verify d pins p v t → Not (ValidTag verify d' pins p v t)
crossSlotTagCannotReuse neq h h' = neq (tagSingleDomain h h')

CommitBackedAuthenticatedEvidence : List Nat → (Nat → Nat) → Nat → Verifier → Nat →
  (Nat → Nat) → (Nat → Bool) → Observation → List VerificationTag → P.HeldEvidence → Set
CommitBackedAuthenticatedEvidence = OpenAuthenticatedEvidence
authenticatedUnpreparedConflictingCannotRelease :
  {verify : Verifier} {scope : Nat} {pins : Nat → Nat} {custody : Nat → Bool}
  {tags : List VerificationTag} → (e : P.HeldEvidence) →
  Not (CommitBackedAuthenticatedEvidence J.roster J.unitWeight 3 verify scope pins custody
    P.unpreparedConflictingVotes tags e)
authenticatedUnpreparedConflictingCannotRelease e h =
  P.unpreparedConflictingCannotRelease e (first h)

ClosedAuthenticatedEvidence : List Nat → (Nat → Nat) → Nat →
  Verifier → Nat → (Nat → Nat) → (Nat → Bool) →
  (Observation → Set) → (Nat → Observation → Set) → Bool → Observation → Bool →
  List VerificationTag → P.HeldEvidence → Set
ClosedAuthenticatedEvidence R w Q verify scope pins custody admissible boundary closed seen b tags e =
  Both (P.ClosedReleaseEvidence R w Q admissible boundary closed seen b e)
    (Both (BasicQuorumEvidence R w Q)
      (Both ({p : Nat} → D.Member p R → custody p ≡ true)
        (Both (AuthenticatedObservation verify scope pins seen tags)
          ((p : Nat) (v : N.LocalVote) → Member (both p v) (N.project seen) → custody p ≡ true))))

bothPins : Nat → Nat
bothPins p = p + 11
bothTag : Both Nat N.LocalVote → VerificationTag
bothTag (both p v) = tag 9 p (bothPins p) v 7
bothTags : List VerificationTag
bothTags = N.map bothTag (N.project J.bothDone)
bothVote : Nat → N.LocalVote → Bool
bothVote 3 (N.localVote N.commitPhase 1 3 nothing) = true
bothVote 1 (N.localVote N.commitPhase 1 3 nothing) = true
bothVote 0 (N.localVote N.commitPhase 1 3 nothing) = true
bothVote 3 (N.localVote N.preparePhase 1 3 nothing) = true
bothVote 1 (N.localVote N.preparePhase 1 3 nothing) = true
bothVote 0 (N.localVote N.preparePhase 1 3 nothing) = true
bothVote 2 (N.localVote N.commitPhase 0 1 nothing) = true
bothVote 1 (N.localVote N.commitPhase 0 1 nothing) = true
bothVote 0 (N.localVote N.commitPhase 0 1 nothing) = true
bothVote 2 (N.localVote N.preparePhase 0 1 nothing) = true
bothVote 1 (N.localVote N.preparePhase 0 1 nothing) = true
bothVote 0 (N.localVote N.preparePhase 0 1 nothing) = true
bothVote _ _ = false
bothVerifier : Verifier
bothVerifier 9 p pin v 7 with D.nat-dec pin (bothPins p)
... | yes _ = bothVote p v
... | no _ = false
bothVerifier _ _ _ _ _ = false
bothVoteAccepted : {p : Nat} {v : N.LocalVote} → Member (both p v) (N.project J.bothDone) → bothVote p v ≡ true
bothVoteAccepted head = refl
bothVoteAccepted (tail (head)) = refl
bothVoteAccepted (tail (tail (head))) = refl
bothVoteAccepted (tail (tail (tail (head)))) = refl
bothVoteAccepted (tail (tail (tail (tail (head))))) = refl
bothVoteAccepted (tail (tail (tail (tail (tail (head)))))) = refl
bothVoteAccepted (tail (tail (tail (tail (tail (tail (head))))))) = refl
bothVoteAccepted (tail (tail (tail (tail (tail (tail (tail (head)))))))) = refl
bothVoteAccepted (tail (tail (tail (tail (tail (tail (tail (tail (head))))))))) = refl
bothVoteAccepted (tail (tail (tail (tail (tail (tail (tail (tail (tail (head)))))))))) = refl
bothVoteAccepted (tail (tail (tail (tail (tail (tail (tail (tail (tail (tail (head))))))))))) = refl
bothVoteAccepted (tail (tail (tail (tail (tail (tail (tail (tail (tail (tail (tail (head)))))))))))) = refl
bothVoteAccepted (tail (tail (tail (tail (tail (tail (tail (tail (tail (tail (tail (tail (())))))))))))))
bothVerifierMatches : {p : Nat} {v : N.LocalVote} → Member (both p v) (N.project J.bothDone) →
  bothVerifier 9 p (bothPins p) v 7 ≡ true
bothVerifierMatches {p} m with D.nat-dec (bothPins p) (bothPins p)
... | yes _ = bothVoteAccepted m
... | no neq = absurd (neq refl)
bothAuthenticated : AuthenticatedObservation bothVerifier 9 bothPins J.bothDone bothTags
bothAuthenticated p v hm = bothTag (both p v) ,
  both (N.mapMember bothTag hm) (validTag refl refl refl refl (bothVerifierMatches hm))
bothBasicQuorumEvidence : BasicQuorumEvidence J.roster J.unitWeight 3
bothBasicQuorumEvidence = both J.rosterUnique (both (s≤ z≤) (s≤ (s≤ (s≤ z≤))))
authenticatedClosedConflictEvidence :
  ClosedAuthenticatedEvidence J.roster J.unitWeight 3 bothVerifier 9 bothPins custodyIntact
    (λ whole → whole ≡ J.bothDone)
    (P.singletonBoundary J.bothDone (P.HeldEvidence.occurrence P.goodHeldEvidence))
    true J.bothDone true bothTags P.goodHeldEvidence
authenticatedClosedConflictEvidence = both P.closedConflictPositive
  (both bothBasicQuorumEvidence (both (λ _ → refl) (both bothAuthenticated (λ _ _ _ → refl))))
authenticatedBothOpenEvidence :
  OpenAuthenticatedEvidence J.roster J.unitWeight 3 bothVerifier 9 bothPins custodyIntact J.bothDone bothTags P.goodHeldEvidence
authenticatedBothOpenEvidence = both P.fullConflictOpenEvidence
  (both bothBasicQuorumEvidence (both (λ _ → refl) (both bothAuthenticated (λ _ _ _ → refl))))

-- Benign release under an explicit closed occurrence boundary, with tags
-- exactly for the six surviving projected votes and no real crypto claim.
aDoneTags : List VerificationTag
aDoneTags = N.map bothTag (N.project J.aDone)
aDoneVote : Nat → N.LocalVote → Bool
aDoneVote 2 (N.localVote N.commitPhase 0 1 nothing) = true
aDoneVote 1 (N.localVote N.commitPhase 0 1 nothing) = true
aDoneVote 0 (N.localVote N.commitPhase 0 1 nothing) = true
aDoneVote 2 (N.localVote N.preparePhase 0 1 nothing) = true
aDoneVote 1 (N.localVote N.preparePhase 0 1 nothing) = true
aDoneVote 0 (N.localVote N.preparePhase 0 1 nothing) = true
aDoneVote _ _ = false
aDoneVerifier : Verifier
aDoneVerifier 9 p pin v 7 with D.nat-dec pin (bothPins p)
... | yes _ = aDoneVote p v
... | no _ = false
aDoneVerifier _ _ _ _ _ = false
aDoneVoteAccepted : {p : Nat} {v : N.LocalVote} → Member (both p v) (N.project J.aDone) → aDoneVote p v ≡ true
aDoneVoteAccepted head = refl
aDoneVoteAccepted (tail (head)) = refl
aDoneVoteAccepted (tail ((tail (head)))) = refl
aDoneVoteAccepted (tail ((tail ((tail (head)))))) = refl
aDoneVoteAccepted (tail ((tail ((tail ((tail (head)))))))) = refl
aDoneVoteAccepted (tail ((tail ((tail ((tail ((tail (head)))))))))) = refl
aDoneVoteAccepted (tail ((tail ((tail ((tail ((tail ((tail (()))))))))))))
aDoneVerifierMatches : {p : Nat} {v : N.LocalVote} → Member (both p v) (N.project J.aDone) →
  aDoneVerifier 9 p (bothPins p) v 7 ≡ true
aDoneVerifierMatches {p} m with D.nat-dec (bothPins p) (bothPins p)
... | yes _ = aDoneVoteAccepted m
... | no neq = absurd (neq refl)
aDoneAuthenticated : AuthenticatedObservation aDoneVerifier 9 bothPins J.aDone aDoneTags
aDoneAuthenticated p v hm = bothTag (both p v) ,
  both (N.mapMember bothTag hm) (validTag refl refl refl refl (aDoneVerifierMatches hm))
authenticatedClosedBenignEvidence :
  ClosedAuthenticatedEvidence J.roster J.unitWeight 3 aDoneVerifier 9 bothPins custodyIntact
    (λ whole → whole ≡ J.aDone)
    (P.singletonBoundary J.aDone (P.HeldEvidence.occurrence P.goodHeldEvidence))
    true J.aDone false aDoneTags P.goodHeldEvidence
authenticatedClosedBenignEvidence = both P.closedLogBenignPositive
  (both bothBasicQuorumEvidence (both (λ _ → refl) (both aDoneAuthenticated (λ _ _ _ → refl))))

sucInjective : {p q : Nat} → suc p ≡ suc q → p ≡ q
sucInjective refl = refl
plusRightInjective : (k : Nat) → {p q : Nat} → p + k ≡ q + k → p ≡ q
plusRightInjective zero {p} {q} h rewrite W.plus-zero p | W.plus-zero q = h
plusRightInjective (suc k) {p} {q} h rewrite W.plus-suc p k | W.plus-suc q k = plusRightInjective k (sucInjective h)
pinsDistinct : (R : List Nat) → DistinctPins R bothPins
pinsDistinct R _ _ h = plusRightInjective 11 h
bothPinsDistinct : DistinctPins J.roster bothPins
bothPinsDistinct = pinsDistinct J.roster

CanReleaseAuthenticated : List Nat → (Nat → Nat) → Nat → Nat → P.ScopeVerifier →
  Nat → Nat → Nat → Verifier → (Nat → Nat) → (Nat → Bool) → Observation →
  List VerificationTag → P.HeldEvidence → Set
CanReleaseAuthenticated R w Q F scope d o i verify pins custody seen tags e =
  Both (P.CanReleaseFromHold R w Q F scope d o i seen e)
    (Both (DistinctPins R pins) (Both ({p : Nat} → D.Member p R → custody p ≡ true)
      (Both (AuthenticatedObservation verify d pins seen tags)
        ((p : Nat) (v : N.LocalVote) → Member (both p v) (N.project seen) → custody p ≡ true))))

-- A canonical typed log tuple, never a caller-provided function. Real
-- canonical encoding, signatures, and scope uniqueness remain external.
record ClosureTag : Set where
  constructor closureTag
  field closureDomain closureActor closurePin closureOccurrence closureObsId instanceId : Nat
        closureSeen : Observation
        closureRoster closureWeights : List Nat
        closureQuorum closureFaultBound closureToken : Nat
open ClosureTag
ClosureVerifier : Set₁
ClosureVerifier = Nat → Nat → Nat → Nat → Nat → Nat → Observation → List Nat → List Nat → Nat → Nat → Nat → Set
ValidClosureTag : ClosureVerifier → List Nat → (Nat → Nat) → Nat → Nat → Nat → Nat → Nat →
  (Nat → Nat) → (Nat → Bool) → Observation → P.HeldEvidence → ClosureTag → Set
ValidClosureTag verify R w Q F d o i pins custody seen e t =
  Both (closureDomain t ≡ d) (Both (closureObsId t ≡ o) (Both (instanceId t ≡ i) (Both (D.Member (closureActor t) R) (Both (closurePin t ≡ pins (closureActor t)) (Both (closureOccurrence t ≡ P.HeldEvidence.occurrence e) (Both (closureSeen t ≡ seen) (Both (closureRoster t ≡ R) (Both (closureWeights t ≡ N.map w R) (Both (closureQuorum t ≡ Q) (Both (closureFaultBound t ≡ F) (Both (custody (closureActor t) ≡ true) (verify d (closureActor t) (closurePin t) (P.HeldEvidence.occurrence e) o i seen R (N.map w R) Q F (closureToken t)))))))))))))
ClosureSignatures : ClosureVerifier → List Nat → (Nat → Nat) → Nat → Nat → Nat → Nat → Nat →
  (Nat → Nat) → (Nat → Bool) → Observation → P.HeldEvidence → List Nat → List ClosureTag → Set
ClosureSignatures verify R w Q F d o i pins custody seen e signers closureTags =
  Both (C.RosterSubset R signers) (Both (F < C.weight w R signers) (Both (({p : Nat} → D.Member p signers → custody p ≡ true)) (({p : Nat} → D.Member p signers → Σ ClosureTag (λ t → Both (Member t closureTags) (Both (closureActor t ≡ p) (ValidClosureTag verify R w Q F d o i pins custody seen e t)))))))
CompleteLog : Set₁
CompleteLog = List Nat → List Nat → Nat → Nat → Nat → Nat → Nat → Nat → Observation → Set
-- Fixed external soundness implication for every accepted signed log.
ClosureSound : CompleteLog → ClosureVerifier → List Nat → (Nat → Nat) → Nat → Nat → Nat → Nat → Nat →
  (Nat → Nat) → (Nat → Bool) → P.HeldEvidence → Set
ClosureSound realComplete vc R w Q F d o i pins custody e =
  (seen : Observation) (signers : List Nat) (closureTags : List ClosureTag) →
  ClosureSignatures vc R w Q F d o i pins custody seen e signers closureTags →
  Both (realComplete R (N.map w R) Q F d o i (P.HeldEvidence.occurrence e) seen)
    ((whole : Observation) → realComplete R (N.map w R) Q F d o i (P.HeldEvidence.occurrence e) whole → whole ≡ seen)
-- Local acceptance has no caller-supplied real log relation.
CanReleaseAuthenticatedClosed : List Nat → (Nat → Nat) → Nat → Nat → P.ScopeVerifier →
  Nat → Nat → Nat → Verifier → ClosureVerifier → (Nat → Nat) → (Nat → Bool) →
  (Observation → Set) → Observation → Bool → List VerificationTag → P.HeldEvidence → List Nat → List ClosureTag → Set
CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags =
  Both (P.ClosedLogRelease R w Q F scope d o i admissible (P.singletonBoundary seen (P.HeldEvidence.occurrence e)) seen b e)
    (Both (DistinctPins R pins) (Both ({p : Nat} → D.Member p R → custody p ≡ true)
      (Both (AuthenticatedObservation verify d pins seen tags)
        (Both ((p : Nat) (v : N.LocalVote) → Member (both p v) (N.project seen) → custody p ≡ true)
          (ClosureSignatures vc R w Q F d o i pins custody seen e signers closureTags)))))
closedReleaseRealComplete : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen : Observation} {b : Bool} {tags : List VerificationTag} {e : P.HeldEvidence}
  {signers : List Nat} {closureTags : List ClosureTag} {realComplete : CompleteLog} →
  ClosureSound realComplete vc R w Q F d o i pins custody e →
  CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags →
  Both (realComplete R (N.map w R) Q F d o i (P.HeldEvidence.occurrence e) seen)
    ((whole : Observation) → realComplete R (N.map w R) Q F d o i (P.HeldEvidence.occurrence e) whole → whole ≡ seen)
closedReleaseRealComplete {seen = seen} {signers = signers} {closureTags = closureTags} sound h =
  sound seen signers closureTags (second (second (second (second (second (h))))))
fixtureClosureTag : List Nat → (Nat → Nat) → Nat → Nat → Observation → Nat → ClosureTag
fixtureClosureTag R w Q F seen p = closureTag 9 p (bothPins p) (P.HeldEvidence.occurrence P.goodHeldEvidence) 10 9 seen R (N.map w R) Q F 8
fixtureClosureTags : List Nat → (Nat → Nat) → Nat → Nat → Observation → List ClosureTag
fixtureClosureTags R w Q F seen = fixtureClosureTag R w Q F seen 0 ∷ fixtureClosureTag R w Q F seen 1 ∷ []
fixtureClosureVerifier : List Nat → (Nat → Nat) → Nat → Nat → Observation → ClosureVerifier
fixtureClosureVerifier R w Q F expected d p k occ o i seen r weights q f token =
  Both (d ≡ 9) (Both (D.Member p (0 ∷ 1 ∷ [])) (Both (k ≡ bothPins p) (Both (occ ≡ P.HeldEvidence.occurrence P.goodHeldEvidence) (Both (o ≡ 10) (Both (i ≡ 9) (Both (seen ≡ expected) (Both (r ≡ R) (Both (weights ≡ N.map w R) (Both (q ≡ Q) (Both (f ≡ F) (token ≡ 8)))))))))))
fixtureClosureValid : (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : Observation) →
  {p : Nat} → D.Member p (0 ∷ 1 ∷ []) → D.Member p R →
  ValidClosureTag (fixtureClosureVerifier R w Q F seen) R w Q F 9 10 9 bothPins custodyIntact seen P.goodHeldEvidence (fixtureClosureTag R w Q F seen p)
fixtureClosureValid R w Q F seen hp hr = both refl (both refl (both refl (both hr (both refl (both refl (both refl (both refl (both refl (both refl (both refl (both refl ((both refl (both hp (both refl (both refl (both refl (both refl (both refl (both refl (both refl (both refl (both refl (refl))))))))))))))))))))))))
fixtureClosureSignatures : (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : Observation) →
  C.RosterSubset R (0 ∷ 1 ∷ []) → F < C.weight w R (0 ∷ 1 ∷ []) →
  ClosureSignatures (fixtureClosureVerifier R w Q F seen) R w Q F 9 10 9 bothPins custodyIntact seen P.goodHeldEvidence
    (0 ∷ 1 ∷ []) (fixtureClosureTags R w Q F seen)
fixtureClosureSignatures R w Q F seen sub wt = both sub (both wt (both (λ _ → refl) proof))
  where
  proof : {p : Nat} → D.Member p (0 ∷ 1 ∷ []) → Σ ClosureTag (λ t →
    Both (Member t (fixtureClosureTags R w Q F seen)) (Both (closureActor t ≡ p)
      (ValidClosureTag (fixtureClosureVerifier R w Q F seen) R w Q F 9 10 9 bothPins custodyIntact seen P.goodHeldEvidence t)))
  proof D.here = fixtureClosureTag R w Q F seen 0 , both head (both refl (fixtureClosureValid R w Q F seen D.here (second sub D.here)))
  proof (D.there D.here) = fixtureClosureTag R w Q F seen 1 , both (tail head)
    (both refl (fixtureClosureValid R w Q F seen (D.there D.here) (second sub (D.there D.here))))
  proof (D.there (D.there ()))
fixtureCompleteLog : List Nat → (Nat → Nat) → Nat → Nat → Observation → CompleteLog
fixtureCompleteLog R w Q F seen r weights q f d o i occ whole =
  Both (r ≡ R) (Both (weights ≡ N.map w R) (Both (q ≡ Q) (Both (f ≡ F) (Both (d ≡ 9)
    (Both (o ≡ 10) (Both (i ≡ 9) (Both (occ ≡ P.HeldEvidence.occurrence P.goodHeldEvidence) (whole ≡ seen))))))))
markedMeasure : (R : List Nat) (w : Nat → Nat) (pred : Nat → Bool) →
  D.markedWeight w pred R ≡ W.measure w pred R
markedMeasure [] w pred = refl
markedMeasure (p ∷ R) w pred with pred p
... | true = W.cong (λ z → w p + z) (markedMeasure R w pred)
... | false = markedMeasure R w pred
dLeToWLe : {a b : Nat} → a D.≤ b → a ≤ b
dLeToWLe D.z≤ = z≤
dLeToWLe (D.s≤ h) = W.s≤ (dLeToWLe h)
wLeToDLe : {a b : Nat} → a ≤ b → a D.≤ b
wLeToDLe z≤ = D.z≤
wLeToDLe (W.s≤ h) = D.s≤ (wLeToDLe h)
closureHonestSigner : {R : List Nat} {w : Nat → Nat} {Q F d o i : Nat} {pins : Nat → Nat} {custody : Nat → Bool}
  {seen : Observation} {e : P.HeldEvidence} {signers : List Nat} {ts : List ClosureTag} {vc : ClosureVerifier} →
  ClosureSignatures vc R w Q F d o i pins custody seen e signers ts →
  (bad : Nat → Bool) → W.measure w bad R ≤ F →
  Σ Nat (λ p → Both (D.Member p R) (Both (D.Member p signers) (Both (bad p ≡ false) (0 < w p))))
closureHonestSigner {R} {w} {F = F} {signers = S} hs bad bound with D.positiveOrCovered R w (D.mark S) bad
... | D.left (D.positive p hr hm hb hw) = p , both hr (both (D.mark-sound S p hm) (both hb (dLeToWLe hw)))
... | D.right covered = absurd (D.no-suc-self (wLeToDLe (W.le-trans (first (second hs))
  (W.le-trans (C.subst (λ z → z ≤ W.measure w bad R) (markedMeasure R w (D.mark S))
    (C.subst (λ z → D.markedWeight w (D.mark S) R ≤ z) (markedMeasure R w bad) (dLeToWLe covered))) bound))))
HonestClosureSound : CompleteLog → ClosureVerifier → List Nat → (Nat → Nat) → Nat → Nat → Nat → Nat → Nat →
  (Nat → Nat) → (Nat → Bool) → (Nat → Bool) → P.HeldEvidence → Set
HonestClosureSound realComplete vc R w Q F d o i pins custody bad e =
  (seen : Observation) (t : ClosureTag) → ValidClosureTag vc R w Q F d o i pins custody seen e t →
  bad (closureActor t) ≡ false →
  Both (realComplete R (N.map w R) Q F d o i (P.HeldEvidence.occurrence e) seen)
    ((whole : Observation) → realComplete R (N.map w R) Q F d o i (P.HeldEvidence.occurrence e) whole → whole ≡ seen)
closureSoundFromHonestSigner : {realComplete : CompleteLog} {vc : ClosureVerifier} {R : List Nat} {w : Nat → Nat}
  {Q F d o i : Nat} {pins : Nat → Nat} {custody bad : Nat → Bool} {e : P.HeldEvidence} →
  W.measure w bad R ≤ F → HonestClosureSound realComplete vc R w Q F d o i pins custody bad e →
  ClosureSound realComplete vc R w Q F d o i pins custody e
closureSoundFromHonestSigner {vc = vc} {R = R} {w = w} {Q = Q} {F = F} {d = d} {o = o} {i = i}
  {pins = pins} {custody = custody} {bad = bad} {e = e} bound honest seen S ts hs
  with closureHonestSigner {R = R} {w = w} {Q = Q} {F = F} {d = d} {o = o} {i = i}
    {pins = pins} {custody = custody} {seen = seen} {e = e} {signers = S} {ts = ts} {vc = vc} hs bad bound
... | p , both _ (both hm (both hb _)) with second (second (second hs)) hm
... | t , both _ (both actor ht) = honest seen t ht (C.subst (λ x → bad x ≡ false) (W.sym actor) hb)
zeroFaultMeasure : (R : List Nat) (w : Nat → Nat) → W.measure w (λ _ → false) R ≡ 0
zeroFaultMeasure [] w = refl
zeroFaultMeasure (p ∷ R) w = zeroFaultMeasure R w
fixtureClosureSound : (R : List Nat) (w : Nat → Nat) (Q F : Nat) (expected : Observation) →
  ClosureSound (fixtureCompleteLog R w Q F expected) (fixtureClosureVerifier R w Q F expected)
    R w Q F 9 10 9 bothPins custodyIntact P.goodHeldEvidence
fixtureClosureSound R w Q F expected = closureSoundFromHonestSigner
  {realComplete = fixtureCompleteLog R w Q F expected} {vc = fixtureClosureVerifier R w Q F expected}
  {R = R} {w = w} {Q = Q} {F = F} {d = 9} {o = 10} {i = 9}
  {pins = bothPins} {custody = custodyIntact} {bad = λ _ → false} {e = P.goodHeldEvidence}
  (C.subst (λ k → k ≤ F) (W.sym (zeroFaultMeasure R w)) z≤) honest
  where
  honest : HonestClosureSound (fixtureCompleteLog R w Q F expected) (fixtureClosureVerifier R w Q F expected)
    R w Q F 9 10 9 bothPins custodyIntact (λ _ → false) P.goodHeldEvidence
  honest seen t ht _ = both (both refl (both refl (both refl (both refl (both refl (both refl (both refl (both refl ((first (second (second (second (second (second (second (second (second (second (second (second (second (second (second (second (second (second (second (ht)))))))))))))))))))))))))))))
    (λ whole h → W.trans (second (second (second (second (second (second (second (second (h))))))))) (W.sym (first (second (second (second (second (second (second (second (second (second (second (second (second (second (second (second (second (second (second (ht))))))))))))))))))))))
standardSignersSubset : C.RosterSubset J.roster (0 ∷ 1 ∷ [])
standardSignersSubset = both (D.cons (λ { (D.there ()) }) (D.cons (λ ()) D.empty))
  (λ { D.here → D.here ; (D.there D.here) → D.there D.here ; (D.there (D.there ())) })
authenticatedClosedBenignPositive :
  CanReleaseAuthenticatedClosed J.roster J.unitWeight 3 1 (P.fixtureScope J.aDone) 9 10 9
    aDoneVerifier (fixtureClosureVerifier J.roster J.unitWeight 3 1 J.aDone) bothPins custodyIntact
    (λ whole → whole ≡ J.aDone)
    J.aDone false aDoneTags P.goodHeldEvidence (0 ∷ 1 ∷ []) (fixtureClosureTags J.roster J.unitWeight 3 1 J.aDone)
authenticatedClosedBenignPositive = both P.baseClosedBenignPositive (both bothPinsDistinct (both (λ _ → refl) (both aDoneAuthenticated (both (λ _ _ _ → refl) ((fixtureClosureSignatures J.roster J.unitWeight 3 1 J.aDone standardSignersSubset (W.le-refl 2)))))))
authenticatedClosedConflictPositive :
  CanReleaseAuthenticatedClosed J.roster J.unitWeight 3 1 (P.fixtureScope J.bothDone) 9 10 9
    bothVerifier (fixtureClosureVerifier J.roster J.unitWeight 3 1 J.bothDone) bothPins custodyIntact
    (λ whole → whole ≡ J.bothDone)
    J.bothDone true bothTags P.goodHeldEvidence (0 ∷ 1 ∷ []) (fixtureClosureTags J.roster J.unitWeight 3 1 J.bothDone)
authenticatedClosedConflictPositive = both (both P.closedConflictPositive (both P.standardQuorum (both (P.fixtureScopeProof J.bothDone) ((λ ()))))) (both bothPinsDistinct (both (λ _ → refl) (both bothAuthenticated (both (λ _ _ _ → refl) ((fixtureClosureSignatures J.roster J.unitWeight 3 1 J.bothDone standardSignersSubset (W.le-refl 2)))))))
authenticatedBothOpenPositive :
  CanReleaseAuthenticated J.roster J.unitWeight 3 1 (P.fixtureScope J.bothDone) 9 10 9
    bothVerifier bothPins custodyIntact J.bothDone bothTags P.goodHeldEvidence
authenticatedBothOpenPositive = both P.fullConflictReleasePositive
  (both bothPinsDistinct (both (λ _ → refl) (both bothAuthenticated (λ _ _ _ → refl))))
aDoneBoundaryBothHeld : {scope : P.ScopeVerifier} {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier}
  {pins : Nat → Nat} {custody : Nat → Bool} {admissible : Observation → Set} {realComplete : CompleteLog}
  {tags : List VerificationTag} {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} →
  ClosureSound realComplete vc J.roster J.unitWeight 3 1 d o i pins custody e →
  realComplete J.roster (N.map J.unitWeight J.roster) 3 1 d o i (P.HeldEvidence.occurrence e) J.bothDone →
  Not (CanReleaseAuthenticatedClosed J.roster J.unitWeight 3 1 scope d o i verify vc pins custody
    admissible J.aDone false tags e signers closureTags)
aDoneBoundaryBothHeld {scope = scope} {d} {o} {i} {verify} {vc} {pins} {custody} {admissible} {realComplete}
  {tags} {e} {signers} {closureTags} sound hb h =
  P.noConflictADone (C.subst P.ConflictCommit (second
    (closedReleaseRealComplete {R = J.roster} {w = J.unitWeight} {Q = 3} {F = 1} {scope = scope}
      {d = d} {o = o} {i = i} {verify = verify} {vc = vc} {pins = pins} {custody = custody}
      {admissible = admissible} {seen = J.aDone} {b = false} {tags = tags} {e = e}
      {signers = signers} {closureTags = closureTags} {realComplete = realComplete} sound h) J.bothDone hb) P.conflictBoth)
emptyLogBenignHeld : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {tags : List VerificationTag} {e : P.HeldEvidence}
  {signers : List Nat} {closureTags : List ClosureTag} →
  Not (CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible T.empty false tags e signers closureTags)
emptyLogBenignHeld {scope = scope} h = P.baseClosedEmptyHeld {scope = scope} (first h)
authenticatedWrongOccurrenceHolds : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {pins : Nat → Nat} {custody : Nat → Bool} {tags : List VerificationTag}
  {seen : Observation} {e : P.HeldEvidence} → P.HeldEvidence.occurrence e ≠ P.HeldEvidence.receiptOccurrence e →
  Not (CanReleaseAuthenticated R w Q F scope d o i verify pins custody seen tags e)
authenticatedWrongOccurrenceHolds {R} {w} {Q} {seen = seen} {e = e} neq h = P.wrongOccurrenceHolds {R = R} {w = w} {Q = Q} {seen = seen} {e = e} neq (first (first h))
authenticatedUnknownEffectsHold : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {pins : Nat → Nat} {custody : Nat → Bool} {tags : List VerificationTag}
  {seen : Observation} {e : P.HeldEvidence} → P.HeldEvidence.effectsSettled e ≡ false →
  Not (CanReleaseAuthenticated R w Q F scope d o i verify pins custody seen tags e)
authenticatedUnknownEffectsHold {R} {w} {Q} {seen = seen} {e = e} eq h = P.unknownEffectsHolds {R = R} {w = w} {Q = Q} {seen = seen} {e = e} eq (first (first h))
authenticatedMissingTagsHeld :
  Not (CanReleaseAuthenticated J.roster J.unitWeight 3 1 (P.fixtureScope J.bothDone) 9 10 9
    bothVerifier bothPins custodyIntact J.bothDone [] P.goodHeldEvidence)
authenticatedMissingTagsHeld h with first (second (second (second h))) 3 (N.asCommit 1 3) head
... | t , both () vt
oneBadKey : Nat → Bool
oneBadKey zero = false
oneBadKey (suc _) = true
authenticatedBrokenCustodyHeld :
  Not (CanReleaseAuthenticated J.roster J.unitWeight 3 1 (P.fixtureScope J.bothDone) 9 10 9
    bothVerifier bothPins oneBadKey J.bothDone bothTags P.goodHeldEvidence)
authenticatedBrokenCustodyHeld h with first (second (second h)) D.here
... | ()
authenticatedBadQuorumHeld :
  Not (CanReleaseAuthenticated J.roster J.unitWeight 0 1 (P.fixtureScope J.bothDone) 9 10 9
    bothVerifier bothPins custodyIntact J.bothDone bothTags P.goodHeldEvidence)
authenticatedBadQuorumHeld h with first (second (first (second (first h))))
... | ()
perActorAttribution : {verify : Verifier} {scope : Nat} {pins : Nat → Nat}
  {custody : Nat → Bool} {H : Nat → List N.LocalVote} {O : Observation} {tags : List VerificationTag} →
  AuthenticatedObservation verify scope pins O tags → VerificationSound verify scope pins custody H tags →
  (p : Nat) → custody p ≡ true → N.AuthenticFor O p (H p)
perActorAttribution {verify} {scope} {pins} {custody} {H} {O} {tags} auth sound p intact =
  authenticatedAttribution {verify = verify} {scope = scope} {pins = pins} {custody = custody}
    {H = H} {O = O} {tags = tags} {p = p} auth sound intact
compromisedTagsAuthenticated : AuthenticatedObservation fixtureVerifier 9 fixturePins framedObs (honestTag ∷ goodTag ∷ [])
compromisedTagsAuthenticated .0 .honestVote head = honestTag , both head (validTag refl refl refl refl refl)
compromisedTagsAuthenticated .0 .forgedVote (tail head) = goodTag , both (tail head) (validTag refl refl refl refl refl)
compromisedTagsAuthenticated p v (tail (tail ()))
compromisedTagsSound : VerificationSound fixtureVerifier 9 fixturePins custodyCompromised honestHistories (honestTag ∷ goodTag ∷ [])
compromisedTagsSound p v t m vt ()

historyOf : Nat → List (Both Nat N.LocalVote) → List N.LocalVote
historyOf p [] = []
historyOf p (both q v ∷ xs) with D.nat-dec q p
... | yes _ = v ∷ historyOf p xs
... | no _ = historyOf p xs
historyOfMember : (p : Nat) (v : N.LocalVote) {xs : List (Both Nat N.LocalVote)} →
  Member (both p v) xs → Member v (historyOf p xs)
historyOfMember p v {both .p .v ∷ xs} head with D.nat-dec p p
... | yes _ = head
... | no neq = absurd (neq refl)
historyOfMember p v {both q u ∷ xs} (tail m) with D.nat-dec q p
... | yes _ = tail (historyOfMember p v m)
... | no _ = historyOfMember p v m
bothHistories : Nat → List N.LocalVote
bothHistories p = historyOf p (N.project J.bothDone)
mappedTagSource : {t : VerificationTag} {xs : List (Both Nat N.LocalVote)} →
  Member t (N.map bothTag xs) → Σ (Both Nat N.LocalVote) (λ pv → Both (Member pv xs) (bothTag pv ≡ t))
mappedTagSource {xs = pv ∷ xs} head = pv , both head refl
mappedTagSource {xs = pv ∷ xs} (tail m) with mappedTagSource {xs = xs} m
... | q , both hm eq = q , both (tail hm) eq
bothVerificationSound : VerificationSound bothVerifier 9 bothPins custodyIntact bothHistories bothTags
bothVerificationSound p v t hm vt intact with mappedTagSource {xs = N.project J.bothDone} hm
... | both q u , both hp refl with vt
... | validTag _ refl _ refl _ = historyOfMember p v hp
workedAuthenticatedAccountability : AuthenticatedResult J.roster J.unitWeight 1 J.bothDone bothHistories custodyIntact
workedAuthenticatedAccountability = authenticatedWeightedAccountability
  {R = J.roster} {w = J.unitWeight} {Q = 3} {F = 1} {O = J.bothDone} {a = J.certA} {b = J.certB}
  {verify = bothVerifier} {scope = 9} {pins = bothPins} {custody = custodyIntact} {H = bothHistories} {tags = bothTags}
  J.fullyFormedConflictingTrace J.rosterUnique (W.le-refl 6) J.aInBoth J.bInBoth (λ ())
  bothAuthenticated bothVerificationSound bothPinsDistinct
oneBadKeyOtherActorsAttributed : {verify : Verifier} {scope : Nat} {pins : Nat → Nat}
  {H : Nat → List N.LocalVote} {O : Observation} {tags : List VerificationTag} →
  AuthenticatedObservation verify scope pins O tags → VerificationSound verify scope pins oneBadKey H tags →
  (p : Nat) → p ≠ 0 → N.AuthenticFor O p (H p)
oneBadKeyOtherActorsAttributed auth sound zero neq = absurd (neq refl)
oneBadKeyOtherActorsAttributed {verify} {scope} {pins} {H} {O} {tags} auth sound (suc p) neq =
  authenticatedAttribution {verify = verify} {scope = scope} {pins = pins} {custody = oneBadKey}
    {H = H} {O = O} {tags = tags} {p = suc p} auth sound refl

unequalTags : List VerificationTag
unequalTags = N.map bothTag (N.project P.unequalBoth)
unequalVote : Nat → N.LocalVote → Bool
unequalVote 1 (N.localVote N.commitPhase 1 2 nothing) = true
unequalVote 0 (N.localVote N.commitPhase 1 2 nothing) = true
unequalVote 1 (N.localVote N.preparePhase 1 2 nothing) = true
unequalVote 0 (N.localVote N.preparePhase 1 2 nothing) = true
unequalVote 1 (N.localVote N.commitPhase 0 1 nothing) = true
unequalVote 0 (N.localVote N.commitPhase 0 1 nothing) = true
unequalVote 1 (N.localVote N.preparePhase 0 1 nothing) = true
unequalVote 0 (N.localVote N.preparePhase 0 1 nothing) = true
unequalVote _ _ = false
unequalVerifier : Verifier
unequalVerifier 9 p pin v 7 with D.nat-dec pin (bothPins p)
... | yes _ = unequalVote p v
... | no _ = false
unequalVerifier _ _ _ _ _ = false
unequalVoteAccepted : {p : Nat} {v : N.LocalVote} → Member (both p v) (N.project P.unequalBoth) → unequalVote p v ≡ true
unequalVoteAccepted head = refl
unequalVoteAccepted (tail head) = refl
unequalVoteAccepted (tail (tail head)) = refl
unequalVoteAccepted (tail (tail (tail head))) = refl
unequalVoteAccepted (tail (tail (tail (tail head)))) = refl
unequalVoteAccepted (tail (tail (tail (tail (tail head))))) = refl
unequalVoteAccepted (tail (tail (tail (tail (tail (tail head)))))) = refl
unequalVoteAccepted (tail (tail (tail (tail (tail (tail (tail head))))))) = refl
unequalVoteAccepted (tail (tail (tail (tail (tail (tail (tail (tail ()))))))))
unequalVerifierMatches : {p : Nat} {v : N.LocalVote} → Member (both p v) (N.project P.unequalBoth) →
  unequalVerifier 9 p (bothPins p) v 7 ≡ true
unequalVerifierMatches {p} m with D.nat-dec (bothPins p) (bothPins p)
... | yes _ = unequalVoteAccepted m
... | no neq = absurd (neq refl)
unequalAuthenticated : AuthenticatedObservation unequalVerifier 9 bothPins P.unequalBoth unequalTags
unequalAuthenticated p v hm = bothTag (both p v) , both (N.mapMember bothTag hm)
  (validTag refl refl refl refl (unequalVerifierMatches hm))
unequalAuthenticatedOpenPositive :
  CanReleaseAuthenticated P.unequalRoster P.unequalWeight 4 1
    (P.policyScope P.unequalRoster P.unequalWeight 4 1 P.unequalBoth) 9 10 9
    unequalVerifier bothPins custodyIntact P.unequalBoth unequalTags P.goodHeldEvidence
unequalAuthenticatedOpenPositive = both P.unequalCommitteeRelease (both (pinsDistinct P.unequalRoster) (both (λ _ → refl) (both unequalAuthenticated ((λ _ _ _ → refl)))))
unequalAuthenticatedClosedPositive :
  CanReleaseAuthenticatedClosed P.unequalRoster P.unequalWeight 4 1
    (P.policyScope P.unequalRoster P.unequalWeight 4 1 P.unequalBoth) 9 10 9
    unequalVerifier (fixtureClosureVerifier P.unequalRoster P.unequalWeight 4 1 P.unequalBoth)
    bothPins custodyIntact (λ whole → whole ≡ P.unequalBoth)
    P.unequalBoth true unequalTags P.goodHeldEvidence (0 ∷ 1 ∷ [])
    (fixtureClosureTags P.unequalRoster P.unequalWeight 4 1 P.unequalBoth)
unequalAuthenticatedClosedPositive = both (both P.unequalClosedEvidence (both P.unequalQuorum (both (P.policyScopeProof P.unequalRoster P.unequalWeight 4 1 P.unequalBoth) ((λ ()))))) (both (pinsDistinct P.unequalRoster) (both (λ _ → refl) (both unequalAuthenticated (both (λ _ _ _ → refl) ((fixtureClosureSignatures P.unequalRoster P.unequalWeight 4 1 P.unequalBoth (P.unequalSubset 0 1) (s≤ (s≤ z≤))))))))

closedMissingTagsHeld : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen : Observation} {b : Bool}
  {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} {p : Nat} {v : N.LocalVote} →
  Member (both p v) (N.project seen) → Not (CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b [] e signers closureTags)
closedMissingTagsHeld {p = p} {v = v} hm h with first (second (second (second (h)))) p v hm
... | t , both () vt
closedBrokenCustodyHeld : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen : Observation} {b : Bool}
  {tags : List VerificationTag} {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} {p : Nat} →
  D.Member p R → custody p ≡ false → Not (CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags)
closedBrokenCustodyHeld hp eq h with W.trans (W.sym eq) (first (second (second (h))) hp)
... | ()
closedBadQuorumHeld : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen : Observation} {b : Bool}
  {tags : List VerificationTag} {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} →
  Not (P.QuorumSane R w Q F) → Not (CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags)
closedBadQuorumHeld hn h = hn (first (second (first h)))
closedBadScopeHeld : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen : Observation} {b : Bool}
  {tags : List VerificationTag} {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} →
  Not (P.SingleInstanceLog R w Q F scope d o i seen e) → Not (CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags)
closedBadScopeHeld hn h = hn (first (second (second (first h))))
closedDuplicatePinsHeld : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen : Observation} {b : Bool}
  {tags : List VerificationTag} {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} →
  Not (DistinctPins R pins) → Not (CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags)
closedDuplicatePinsHeld hn h = hn (first (second h))
closedInsufficientSignerWeightHeld : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen : Observation} {b : Bool}
  {tags : List VerificationTag} {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} →
  Not (F < C.weight w R signers) → Not (CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags)
closedInsufficientSignerWeightHeld hn h = hn (first (second (second (second (second (second (second (h))))))))
closedWrongClosureInstanceHeld : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen : Observation} {b : Bool}
  {tags : List VerificationTag} {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} {p : Nat} →
  D.Member p signers → ((t : ClosureTag) → Member t closureTags → closureActor t ≡ p → instanceId t ≠ i) →
  Not (CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags)
closedWrongClosureInstanceHeld hp hn h with second (second (second (second (second (second (second (second (h)))))))) hp
... | t , both hm (both actor ht) = hn t hm actor (first (second (second ht)))
closedWrongClosureDomainHeld : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen : Observation} {b : Bool}
  {tags : List VerificationTag} {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} {p : Nat} →
  D.Member p signers → ((t : ClosureTag) → Member t closureTags → closureActor t ≡ p → closureDomain t ≠ d) →
  Not (CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags)
closedWrongClosureDomainHeld hp hn h with second (second (second (second (second (second (second (second (h)))))))) hp
... | t , both hm (both actor ht) = hn t hm actor (first ht)
unequalOverlapOnlyBad : Both (Unique P.unequalRoster) (Both (0 < 3)
  (Both (3 ≤ full P.unequalWeight P.unequalRoster) (Not (full P.unequalWeight P.unequalRoster + 1 < 3 + 3))))
unequalOverlapOnlyBad = both P.unequalUnique (both (s≤ z≤) (both (s≤ (s≤ (s≤ z≤)))
  (λ { (s≤ (s≤ (s≤ (s≤ (s≤ (s≤ ())))))) })))
closedZeroQuorumHeld : {scope : P.ScopeVerifier} {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier}
  {pins : Nat → Nat} {custody : Nat → Bool} {admissible : Observation → Set}
  {seen : Observation} {b : Bool} {tags : List VerificationTag} {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} →
  Not (CanReleaseAuthenticatedClosed P.unequalRoster P.unequalWeight 0 1 scope d o i verify vc pins custody admissible seen b tags e signers closureTags)
closedZeroQuorumHeld h with first (second (first (second (first h))))
... | ()
closedOverlapOnlyHeld : {scope : P.ScopeVerifier} {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier}
  {pins : Nat → Nat} {custody : Nat → Bool} {admissible : Observation → Set}
  {seen : Observation} {b : Bool} {tags : List VerificationTag} {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} →
  Not (CanReleaseAuthenticatedClosed P.unequalRoster P.unequalWeight 3 1 scope d o i verify vc pins custody admissible seen b tags e signers closureTags)
closedOverlapOnlyHeld h = second (second (second unequalOverlapOnlyBad)) (second (second (second (first (second (first h))))))

unequalOverlapOnlyFixture :
  Both (P.ClosedReleaseEvidence P.unequalRoster P.unequalWeight 3 (λ whole → whole ≡ P.unequalBoth) (P.singletonBoundary P.unequalBoth (P.HeldEvidence.occurrence P.goodHeldEvidence)) true P.unequalBoth true P.goodHeldEvidence) (Both (Unique P.unequalRoster) (Both (0 < 3) (Both (3 ≤ full P.unequalWeight P.unequalRoster) (Both (P.SingleInstanceLog P.unequalRoster P.unequalWeight 3 1 (P.policyScope P.unequalRoster P.unequalWeight 3 1 P.unequalBoth) 9 10 9 P.unequalBoth P.goodHeldEvidence) (Both (DistinctPins P.unequalRoster bothPins) (Both (({p : Nat} → D.Member p P.unequalRoster → custodyIntact p ≡ true)) (Both (AuthenticatedObservation unequalVerifier 9 bothPins P.unequalBoth unequalTags) (Both (((p : Nat) (v : N.LocalVote) → Member (both p v) (N.project P.unequalBoth) → custodyIntact p ≡ true)) (Both (ClosureSignatures (fixtureClosureVerifier P.unequalRoster P.unequalWeight 3 1 P.unequalBoth) P.unequalRoster P.unequalWeight 3 1 9 10 9 bothPins custodyIntact P.unequalBoth P.goodHeldEvidence (0 ∷ 1 ∷ []) (fixtureClosureTags P.unequalRoster P.unequalWeight 3 1 P.unequalBoth)) ((true ≡ false → P.HasValidCommit P.unequalRoster P.unequalWeight 3 P.unequalBoth)))))))))))
unequalOverlapOnlyFixture = both P.unequalLowQClosedEvidence (both P.unequalUnique (both (s≤ z≤) (both (s≤ (s≤ (s≤ z≤))) (both (P.policyScopeProof P.unequalRoster P.unequalWeight 3 1 P.unequalBoth) (both (pinsDistinct P.unequalRoster) (both (λ _ → refl) (both unequalAuthenticated (both (λ _ _ _ → refl) (both (fixtureClosureSignatures P.unequalRoster P.unequalWeight 3 1 P.unequalBoth (P.unequalSubset 0 1) (s≤ (s≤ z≤))) ((λ ())))))))))))

authenticatedClosedSingleInstance : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i j : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen : Observation} {b : Bool} {tags : List VerificationTag} {e e' : P.HeldEvidence}
  {S S' : List Nat} {ts ts' : List ClosureTag} →
  P.ScopeUnique scope →
  CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e S ts →
  CanReleaseAuthenticatedClosed R w Q F scope d o j verify vc pins custody admissible seen b tags e' S' ts' → i ≡ j
authenticatedClosedSingleInstance {R} {w} {Q} {F} {scope} {d} {o} {i} {j} {verify} {vc} {pins} {custody}
  {admissible} {seen} {b} {tags} {e} {e'} u hi hj =
  P.singleInstanceUnique {R = R} {w = w} {Q = Q} {F = F} {scope = scope}
    {d = d} {o = o} {i = i} {j = j} {seen = seen} {e = e} {e' = e'}
    u (first (second (second (first hi)))) (first (second (second (first hj))))

closedReleaseRealVerdict : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : P.ScopeVerifier}
  {d o i : Nat} {verify : Verifier} {vc : ClosureVerifier} {pins : Nat → Nat} {custody : Nat → Bool}
  {admissible : Observation → Set} {seen whole : Observation} {b : Bool} {tags : List VerificationTag}
  {e : P.HeldEvidence} {signers : List Nat} {closureTags : List ClosureTag} {realComplete : CompleteLog} →
  ClosureSound realComplete vc R w Q F d o i pins custody e →
  CanReleaseAuthenticatedClosed R w Q F scope d o i verify vc pins custody admissible seen b tags e signers closureTags →
  realComplete R (N.map w R) Q F d o i (P.HeldEvidence.occurrence e) whole →
  Both (b ≡ true → P.ConflictCommit whole) (P.ConflictCommit whole → b ≡ true)
closedReleaseRealVerdict {R} {w} {Q} {F} {scope} {d} {o} {i} {verify} {vc} {pins} {custody}
  {admissible} {seen} {whole} {b} {tags} {e} {signers} {closureTags} {realComplete} sound h hw
  with second (closedReleaseRealComplete {R = R} {w = w} {Q = Q} {F = F} {scope = scope} {d = d} {o = o} {i = i}
    {verify = verify} {vc = vc} {pins = pins} {custody = custody} {admissible = admissible} {seen = seen} {b = b}
    {tags = tags} {e = e} {signers = signers} {closureTags = closureTags} {realComplete = realComplete} sound h) whole hw
... | refl = P.ClosedReleaseEvidence.sound (first (first h)) seen
  (P.ClosureBound.seenAdmitted (P.ClosedReleaseEvidence.bound (first (first h))))
