{-# OPTIONS --safe --without-K #-}
module C1J6PartialLockMirror where

open import Agda.Builtin.Nat using (Nat; suc; _+_)
open import Agda.Builtin.Bool using (Bool; true; false)
open import Agda.Builtin.List using (List; []; _∷_)
open import Agda.Builtin.Maybe using (Maybe; nothing; just)
open import Agda.Builtin.Sigma using (Σ; _,_)
open import Agda.Builtin.Equality using (_≡_; refl)
import C1 as C
import C1TraceMirror as T
import C1NoFramingMirror as N
import C1J6Wave2Mirror as J
import WeightedBilateral as W
import WeightedD2 as D
open C using (Cert; Observation; _≠_; subst)
open C.Cert
open C.Observation
open N.LocalVote
open W using (Member; head; tail; _≤_; _<_; s≤; z≤; le-trans; full)
open D using (Both; both; Either; left; right; Not; absurd; Unique)
open Both renaming (fst to first; snd to second)

record PriorLock : Set where
  constructor lock
  field lockValue lockView : Nat
open PriorLock

-- The strengthened ReadyFrom below requires reachable included earlier certificate support.
CurrentLockGuard : (Nat → Nat → Set) → PriorLock → N.LocalVote → Set
CurrentLockGuard ready l x = phase x ≡ N.preparePhase →
  lockValue l ≠ lvValue x → lockView l < lvView x →
  Σ Nat (λ j → Both (citation x ≡ just (C.pair j (lvValue x)))
    (Both (ready j (lvValue x)) (Both (lockView l < j) (j < lvView x))))

currentLockToCommitRelative : {ready : Nat → Nat → Set} {l : PriorLock}
  {old x : N.LocalVote} → CurrentLockGuard ready l x →
  phase x ≡ N.preparePhase → lockValue l ≠ lvValue x →
  lvView old ≤ lockView l →
  lockView l < lvView x → N.Justifies old x
currentLockToCommitRelative {ready} {l} {old} {x} g hp hn floor high
  with g hp hn high
... | j , both cite (both _ (both lo hi)) =
  j , both cite (both (le-trans (s≤ floor) lo) hi)

oldCommit newPrepare : N.LocalVote
oldCommit = N.asCommit 0 1
newPrepare = N.asPrep 1 3 nothing
sameNewLock futureLock : PriorLock
sameNewLock = lock 1 2
futureLock = lock 0 4
Ready : Nat → Nat → Set
Ready _ _ = N.Unit

changedLockGuard : CurrentLockGuard Ready sameNewLock newPrepare
changedLockGuard _ neq _ = absurd (neq refl)
aboveTargetGuard : CurrentLockGuard Ready futureLock newPrepare
aboveTargetGuard _ _ (s≤ (s≤ (s≤ ())))
missingCitation : Not (N.Justifies oldCommit newPrepare)
missingCitation (_ , both () _)
changedLockCounterexample : Both (CurrentLockGuard Ready sameNewLock newPrepare)
  (Not (N.Justifies oldCommit newPrepare))
changedLockCounterexample = both changedLockGuard missingCitation
aboveTargetLockCounterexample : Both (CurrentLockGuard Ready futureLock newPrepare)
  (Not (N.Justifies oldCommit newPrepare))
aboveTargetLockCounterexample = both aboveTargetGuard missingCitation

-- An earlier record is in the tail after the newer record.
data EarlierIn (a b : N.LocalVote) : List N.LocalVote → Set where
  earlierHead : {xs : List N.LocalVote} → Member a xs → EarlierIn a b (b ∷ xs)
  earlierTail : {x : N.LocalVote} {xs : List N.LocalVote} → EarlierIn a b xs → EarlierIn a b (x ∷ xs)
earlierMember : {a b : N.LocalVote} {H : List N.LocalVote} → EarlierIn a b H → Member a H
earlierMember (earlierHead m) = tail m
earlierMember (earlierTail m) = tail (earlierMember m)
laterMember : {a b : N.LocalVote} {H : List N.LocalVote} → EarlierIn a b H → Member b H
laterMember (earlierHead m) = head
laterMember (earlierTail m) = tail (laterMember m)
earlierTailOfUniqueHead : {a b x : N.LocalVote} {xs : List N.LocalVote} →
  EarlierIn a b (x ∷ xs) → Not (Member b xs) → Member a xs
earlierTailOfUniqueHead (earlierHead m) _ = m
earlierTailOfUniqueHead (earlierTail m) hn = absurd (hn (laterMember m))

-- earlier commit votes only
ApplicableEarlier : N.LocalVote → N.LocalVote → List N.LocalVote → Set
ApplicableEarlier a b H = Both (EarlierIn a b H) (Both (lvView a ≤ lvView b) (phase a ≡ N.commitPhase))
DerivedAt : Maybe PriorLock → N.LocalVote → List N.LocalVote → Set
DerivedAt nothing b H = {a : N.LocalVote} → Not (ApplicableEarlier a b H)
DerivedAt (just l) b H = Σ N.LocalVote (λ a → Both (ApplicableEarlier a b H)
  (Both (lvValue a ≡ lockValue l) (Both (lvView a ≡ lockView l)
    ({c : N.LocalVote} → ApplicableEarlier c b H → lvView c ≤ lockView l))))
DerivedPriorLock : (N.LocalVote → Maybe PriorLock) → List N.LocalVote → Set
DerivedPriorLock prior H = {b : N.LocalVote} → Member b H → phase b ≡ N.preparePhase → DerivedAt (prior b) b H

-- reachable lower-view subset of scoped observation `E`
-- This checks certificate views and reachable inclusion, NOT whether each support
-- vote preceded the citing vote in a real ordered execution log.
ReadyFrom : List Nat → (Nat → Nat) → Nat → Observation → Nat → Nat → Nat → Set
ReadyFrom R w Q E j v targetView = Σ Observation (λ sub → Both (T.Reachable R w Q sub)
  (Both (C.Included sub E) (Both ({c : Cert} → Member c (preps sub) → C.Cert.view c < targetView)
    (Both ({c : Cert} → Member c (commits sub) → C.Cert.view c < targetView) (C.Backing R w Q sub v j)))))
BackedJustifies : List Nat → (Nat → Nat) → Nat → Observation → N.LocalVote → N.LocalVote → Set
BackedJustifies R w Q E a b = Σ Nat (λ j → Both (citation b ≡ just (C.pair j (lvValue b)))
  (Both (ReadyFrom R w Q E j (lvValue b) (lvView b)) (Both (lvView a < j) (j < lvView b))))

record LockRefinement (R : List Nat) (w : Nat → Nat) (Q : Nat) (E : Observation)
  (prior : N.LocalVote → Maybe PriorLock) (H : List N.LocalVote) : Set where
  constructor refinement
  field sameViewAgreement : {a b : N.LocalVote} → Member a H → Member b H →
          lvView a ≡ lvView b → lvValue a ≡ lvValue b
        guard : {b : N.LocalVote} → Member b H → (l : PriorLock) → prior b ≡ just l →
          CurrentLockGuard (λ j v → ReadyFrom R w Q E j v (lvView b)) l b
        retainsCommit : {a b : N.LocalVote} → Member a H → Member b H →
          phase a ≡ N.commitPhase → phase b ≡ N.preparePhase →
          lvValue a ≠ lvValue b → lvView a < lvView b →
          Either (BackedJustifies R w Q E a b)
            (Σ PriorLock (λ l → Both (prior b ≡ just l) (Both (lockValue l ≠ lvValue b)
              (Both (lvView a ≤ lockView l) (lockView l < lvView b)))))
        derivedPrior : DerivedPriorLock prior H
open LockRefinement
refinedDirectedNoBad : {R : List Nat} {w : Nat → Nat} {Q : Nat} {E : Observation}
  {prior : N.LocalVote → Maybe PriorLock} {H : List N.LocalVote} {a b : N.LocalVote} →
  LockRefinement R w Q E prior H → Member a H → Member b H → Not (N.DirectedBad a b)
refinedDirectedNoBad {R} {w} {Q} {E} {prior} {H} {a} {b} h ha hb (N.directed hc hp hd hv hj)
  with retainsCommit h ha hb hc hp hd hv
... | left (j , both cite (both backing (both lo hi))) = hj (j , both cite (both lo hi))
... | right (l , both eq (both neq (both floor high))) =
  hj (currentLockToCommitRelative {ready = λ j v → ReadyFrom R w Q E j v (lvView b)} {l = l} {old = a} {x = b}
    (guard h hb l eq) hp neq floor high)
refinedNoBad : {R : List Nat} {w : Nat → Nat} {Q : Nat} {E : Observation}
  {prior : N.LocalVote → Maybe PriorLock} {H : List N.LocalVote} {a b : N.LocalVote} →
  LockRefinement R w Q E prior H → Member a H → Member b H → Not (N.BadPair a b)
refinedNoBad h ha hb (N.sameView hv hd) = hd (sameViewAgreement h ha hb hv)
refinedNoBad h ha hb (N.forwardBad bad) = refinedDirectedNoBad h ha hb bad
refinedNoBad h ha hb (N.reverseBad bad) = refinedDirectedNoBad h hb ha bad

record RefinedJointResult (R : List Nat) (w : Nat → Nat) (Q F : Nat) (O : Observation)
  (H : Nat → List N.LocalVote) (E : Nat → Observation)
  (prior : Nat → N.LocalVote → Maybe PriorLock) : Set where
  constructor refinedResult
  field weightedCulprits : C.CulpritSet R w F O
        jointFailure : {p : Nat} → D.Member p (C.CulpritSet.ids weightedCulprits) →
          Not (Both (LockRefinement R w Q (E p) (prior p) (H p)) (N.AuthenticFor O p (H p)))

refinedPairImpossible : {O : Observation} {p : Nat} {H : List N.LocalVote}
  {R : List Nat} {w : Nat → Nat} {Q : Nat} {E : Observation} {prior : N.LocalVote → Maybe PriorLock} →
  N.PairWitness O p → Not (Both (LockRefinement R w Q E prior H) (N.AuthenticFor O p H))
refinedPairImpossible (N.pairWitness a b am bm bad) (both h auth) =
  refinedNoBad h (auth am) (auth bm) bad

reachableRefinedLockJointFailure : {R : List Nat} {w : Nat → Nat} {Q F : Nat}
  {O : Observation} {a b : Cert} →
  T.Reachable R w Q O → Unique R → full w R + F < Q + Q →
  Member a (commits O) → Member b (commits O) → value a ≠ value b →
  (H : Nat → List N.LocalVote) → (E : Nat → Observation) →
  (prior : Nat → N.LocalVote → Maybe PriorLock) → RefinedJointResult R w Q F O H E prior
reachableRefinedLockJointFailure {R} {w} {Q} {F} {O} {a} {b} r u th ha hb hd H E prior
  with J.reachableJointEvidence {R = R} {w = w} {Q = Q} {F = F} {O = O} {a = a} {b = b} r u th ha hb hd H
... | J.jointResult cs pairs _ = refinedResult cs (λ m → refinedPairImpossible (pairs m))

survivingPairPersists : {O O' : Observation} {p : Nat} →
  C.Included O O' → C.Slashable O p → N.PairWitness O' p
survivingPairPersists i h = N.pairBridge (C.open-world-monotonicity i h)

record ConflictCommit (O : Observation) : Set where
  constructor conflict
  field a b : Cert
        aMember : Member a (commits O)
        bMember : Member b (commits O)
        different : value a ≠ value b

partialObs : Observation
partialObs = C.obs (C.commit 0 0 1 ∷ []) [] []

aDoneReachable : T.Reachable J.roster J.unitWeight 3 J.aDone
aDoneReachable = J.aDoneReach
partialInADone : C.Included partialObs J.aDone
partialInADone = C.included
  (λ { head → C.CommitValid.supportsC J.aCommitValid D.here ; (tail ()) })
  (λ ()) (λ ())
partialInBoth : C.Included partialObs J.bothDone
partialInBoth = C.included
  (λ { head → C.CommitValid.supportsC (first J.bothCommitValid) D.here ; (tail ()) })
  (λ ()) (λ ())
noConflictADone : Not (ConflictCommit J.aDone)
noConflictADone (conflict .J.certA .J.certA head head neq) = neq refl
noConflictADone (conflict a b (tail ()) bm neq)
noConflictADone (conflict a b head (tail ()) neq)
conflictBoth : ConflictCommit J.bothDone
conflictBoth = conflict J.certA J.certB J.aInBoth J.bInBoth (λ ())

CompletionVerdict : List Nat → (Nat → Nat) → Nat → Observation → Bool → Set
CompletionVerdict R w Q seen b = Both
  (Σ Observation (λ whole → Both (T.Reachable R w Q whole) (C.Included seen whole)))
  ((whole : Observation) → T.Reachable R w Q whole → C.Included seen whole →
  Both (b ≡ true → ConflictCommit whole) (ConflictCommit whole → b ≡ true))
partialNoBinaryVerdict : Not (Σ Bool (CompletionVerdict J.roster J.unitWeight 3 partialObs))
partialNoBinaryVerdict (b , sound) = noConflictADone
  (first (second sound J.aDone aDoneReachable partialInADone)
    (second (second sound J.bothDone J.fullyFormedConflictingTrace partialInBoth) conflictBoth))

record HeldEvidence : Set where
  constructor heldEvidence
  field occurrence receiptOccurrence writer verifier : Nat
        effectsSettled custodySettled : Bool
        domain obsId instanceId receiptDomain receiptObsId receiptInstanceId : Nat
open HeldEvidence

ExactHeldReconciliation : HeldEvidence → Set
ExactHeldReconciliation e = Both (occurrence e ≡ receiptOccurrence e)
  (Both (writer e ≠ verifier e) (Both (effectsSettled e ≡ true) (custodySettled e ≡ true)))
CommitVotesBacked : List Nat → (Nat → Nat) → Nat → Observation → Set
CommitVotesBacked R w Q O = (p v r : Nat) → Member (C.commit p v r) (votes O) → C.Backing R w Q O v r
OpenReleaseEvidence : List Nat → (Nat → Nat) → Nat → Observation → HeldEvidence → Set
OpenReleaseEvidence R w Q seen e = Both (Σ Bool (CompletionVerdict R w Q seen))
  (Both (ExactHeldReconciliation e) (Both (C.Valid R w Q seen) (CommitVotesBacked R w Q seen)))
partialMustRemainHeld : (e : HeldEvidence) → Not (OpenReleaseEvidence J.roster J.unitWeight 3 partialObs e)
partialMustRemainHeld e h = partialNoBinaryVerdict (first h)
wrongOccurrenceHolds : {R : List Nat} {w : Nat → Nat} {Q : Nat} {seen : Observation} {e : HeldEvidence} →
  occurrence e ≠ receiptOccurrence e → Not (OpenReleaseEvidence R w Q seen e)
wrongOccurrenceHolds neq h = neq (first (first (second h)))
unknownEffectsHolds : {R : List Nat} {w : Nat → Nat} {Q : Nat} {seen : Observation} {e : HeldEvidence} →
  effectsSettled e ≡ false → Not (OpenReleaseEvidence R w Q seen e)
unknownEffectsHolds eq h = falseNotTrue (W.trans (W.sym eq) (first (second (second (first (second h))))))
  where
  falseNotTrue : Not (false ≡ true)
  falseNotTrue ()

-- Two distinct earlier commits and a cited prepare. The actual prior lock at
-- view 2 need not equal the older commit value; it must conflict with target.
secondCommit citedPrepare : N.LocalVote
secondCommit = N.asCommit 1 2
citedPrepare = N.asPrep 2 4 (just (C.pair 3 2))
multiCommitHistory : List N.LocalVote
multiCommitHistory = citedPrepare ∷ secondCommit ∷ oldCommit ∷ []
multiPrior : N.LocalVote → Maybe PriorLock
multiPrior _ = just (lock 1 2)
multiReadyCert : Cert
multiReadyCert = C.cert 2 3 (0 ∷ 1 ∷ 3 ∷ [])
multiReadyObs : Observation
multiReadyObs = C.obs (C.prepare 0 2 3 nothing ∷ C.prepare 1 2 3 nothing ∷ C.prepare 3 2 3 nothing ∷ []) (multiReadyCert ∷ []) []
multiReadyVotes : Observation
multiReadyVotes = T.addVote (T.addVote (T.addVote T.empty (C.prepare 3 2 3 nothing)) (C.prepare 1 2 3 nothing)) (C.prepare 0 2 3 nothing)
multiReadyPrep : C.PrepValid J.roster J.unitWeight 3 multiReadyVotes multiReadyCert
multiReadyPrep = C.prepValid J.bSubset (W.le-refl 3) (λ { D.here → nothing , head ; (D.there D.here) → nothing , tail head ;
  (D.there (D.there D.here)) → nothing , tail (tail head) ; (D.there (D.there (D.there ()))) })
multiReadyReach : T.Reachable J.roster J.unitWeight 3 multiReadyObs
multiReadyReach = T.next (J.prepStepNone (J.prepStepNone (J.prepStepNone T.initial 3 2 3) 1 2 3) 0 2 3)
  (T.prepStep multiReadyCert multiReadyPrep)
multiReady : ReadyFrom J.roster J.unitWeight 3 multiReadyObs 3 2 4
multiReady = multiReadyObs , both multiReadyReach
  (both (C.included (λ m → m) (λ m → m) (λ m → m))
    (both (λ { head → W.le-refl 4 ; (tail ()) })
      (both (λ ()) (C.backing multiReadyCert head (C.Valid.allPreps (T.reachableValid multiReadyReach) head) refl refl))))
reprepareReady : ReadyFrom J.roster J.unitWeight 3 J.bothDone 3 1 4
reprepareReady = J.bothDone , both J.fullyFormedConflictingTrace
  (both (C.included (λ m → m) (λ m → m) (λ m → m))
    (both (λ { head → W.le-refl 4 ; (tail head) → s≤ (s≤ z≤) ; (tail (tail ())) })
      (both (λ { head → W.le-refl 4 ; (tail head) → s≤ (s≤ z≤) ; (tail (tail ())) })
        (C.backing J.certB head (C.Valid.allPreps (T.reachableValid J.fullyFormedConflictingTrace) head) refl refl))))

multiCommitLegal : N.Legal multiCommitHistory
multiCommitLegal = N.legalCons
  (N.legalCons (N.legalCons N.legalNil N.unit (λ ()))
    (both (s≤ z≤) (λ ())) (λ ()))
  (both (s≤ (s≤ z≤)) (λ ()))
  (λ _ → D.right (3 , both refl (both (W.le-refl 3) (W.le-refl 4))))


maximumTail : {a : N.LocalVote} → Member a (secondCommit ∷ oldCommit ∷ []) → lvView a ≤ 2
maximumTail head = W.le-refl 2
maximumTail (tail head) = s≤ z≤
maximumTail (tail (tail ()))
multiDerived : DerivedPriorLock multiPrior multiCommitHistory
multiDerived head _ = secondCommit , both (both (earlierHead head) (both (s≤ (s≤ z≤)) refl))
  (both refl (both refl (λ hc → maximumTail (earlierTailOfUniqueHead (first hc) (λ { (tail (tail ())) })))))
multiDerived (tail head) ()
multiDerived (tail (tail head)) ()
multiDerived (tail (tail (tail ()))) _

multiCommitRefinement : LockRefinement J.roster J.unitWeight 3 multiReadyObs multiPrior multiCommitHistory
multiCommitRefinement = refinement agree guards retains multiDerived
  where
  agree : {a b : N.LocalVote} → Member a multiCommitHistory → Member b multiCommitHistory →
    lvView a ≡ lvView b → lvValue a ≡ lvValue b
  agree head head _ = refl
  agree head (tail head) ()
  agree head (tail (tail head)) ()
  agree head (tail (tail (tail ()))) _
  agree (tail head) head ()
  agree (tail head) (tail head) _ = refl
  agree (tail head) (tail (tail head)) ()
  agree (tail head) (tail (tail (tail ()))) _
  agree (tail (tail head)) head ()
  agree (tail (tail head)) (tail head) ()
  agree (tail (tail head)) (tail (tail head)) _ = refl
  agree (tail (tail head)) (tail (tail (tail ()))) _
  agree (tail (tail (tail ()))) _ _
  guards : {b : N.LocalVote} → Member b multiCommitHistory → (l : PriorLock) → multiPrior b ≡ just l →
    CurrentLockGuard (λ j v → ReadyFrom J.roster J.unitWeight 3 multiReadyObs j v (lvView b)) l b
  guards head .(lock 1 2) refl _ _ _ = 3 , both refl (both multiReady (both (W.le-refl 3) (W.le-refl 4)))
  guards (tail head) .(lock 1 2) refl ()
  guards (tail (tail head)) .(lock 1 2) refl ()
  guards (tail (tail (tail ())))
  retains : {a b : N.LocalVote} → Member a multiCommitHistory → Member b multiCommitHistory →
    phase a ≡ N.commitPhase → phase b ≡ N.preparePhase → lvValue a ≠ lvValue b → lvView a < lvView b →
    Either (BackedJustifies J.roster J.unitWeight 3 multiReadyObs a b)
      (Σ PriorLock (λ l → Both (multiPrior b ≡ just l) (Both (lockValue l ≠ lvValue b)
        (Both (lvView a ≤ lockView l) (lockView l < lvView b)))))
  retains head _ ()
  retains (tail head) head _ _ _ _ = right (lock 1 2 , both refl (both (λ ()) (both (W.le-refl 2) (s≤ (s≤ (s≤ z≤))))))
  retains (tail (tail head)) head _ _ _ _ = right (lock 1 2 , both refl (both (λ ()) (both (s≤ z≤) (s≤ (s≤ (s≤ z≤))))))
  retains (tail head) (tail head) _ ()
  retains (tail head) (tail (tail head)) _ ()
  retains (tail head) (tail (tail (tail ()))) _
  retains (tail (tail head)) (tail head) _ ()
  retains (tail (tail head)) (tail (tail head)) _ ()
  retains (tail (tail head)) (tail (tail (tail ()))) _
  retains (tail (tail (tail ()))) _ _

multiCommitPositiveWitness : Both (N.Legal multiCommitHistory)
  (LockRefinement J.roster J.unitWeight 3 multiReadyObs multiPrior multiCommitHistory)
multiCommitPositiveWitness = both multiCommitLegal multiCommitRefinement

malformedCert : Cert
malformedCert = C.cert 0 1 []
malformedObs : Observation
malformedObs = C.obs [] [] (malformedCert ∷ [])
malformedNoReachableCompletion : Not (Σ Observation (λ whole →
  Both (T.Reachable J.roster J.unitWeight 3 whole) (C.Included malformedObs whole)))
malformedNoReachableCompletion (whole , both reach inc) =
  N.noPositiveZero (C.CommitValid.weightC
    (C.Valid.allCommits (T.reachableValid reach) (C.Included.commitsInc inc head)))
malformedUnreachableMustStayHeld : (e : HeldEvidence) → Not (OpenReleaseEvidence J.roster J.unitWeight 3 malformedObs e)
malformedUnreachableMustStayHeld e h with first h
... | b , both ex _ = malformedNoReachableCompletion ex

includedReflexive : (O : Observation) → C.Included O O
includedReflexive O = C.included (λ m → m) (λ m → m) (λ m → m)
conflictPersists : {O O' : Observation} → C.Included O O' → ConflictCommit O → ConflictCommit O'
conflictPersists inc (conflict a b am bm neq) =
  conflict a b (C.Included.commitsInc inc am) (C.Included.commitsInc inc bm) neq
bothCompletionVerdict : CompletionVerdict J.roster J.unitWeight 3 J.bothDone true
bothCompletionVerdict = both (J.bothDone , both J.fullyFormedConflictingTrace (includedReflexive J.bothDone))
  (λ full reach inc → both (λ _ → conflictPersists inc conflictBoth) (λ _ → refl))
goodHeldEvidence : HeldEvidence
goodHeldEvidence = heldEvidence 1 1 0 1 true true 9 10 9 9 10 9
goodReconciliation : ExactHeldReconciliation goodHeldEvidence
goodReconciliation = both refl (both (λ ()) (both refl refl))
aDoneBacked : CommitVotesBacked J.roster J.unitWeight 3 J.aDone
aDoneBacked .2 .0 .1 head = C.CommitValid.backedC (C.Valid.allCommits (T.reachableValid J.aDoneReach) head)
aDoneBacked .1 .0 .1 (tail head) = C.CommitValid.backedC (C.Valid.allCommits (T.reachableValid J.aDoneReach) head)
aDoneBacked .0 .0 .1 (tail (tail head)) = C.CommitValid.backedC (C.Valid.allCommits (T.reachableValid J.aDoneReach) head)
aDoneBacked p v r (tail (tail (tail (tail (tail (tail (()))))))) 
bothBacked : CommitVotesBacked J.roster J.unitWeight 3 J.bothDone
bothBacked .3 .1 .3 head = C.CommitValid.backedC (second J.bothCommitValid)
bothBacked .1 .1 .3 (tail (head)) = C.CommitValid.backedC (second J.bothCommitValid)
bothBacked .0 .1 .3 (tail (tail (head))) = C.CommitValid.backedC (second J.bothCommitValid)
bothBacked .2 .0 .1 (tail (tail (tail (tail (tail (tail (head))))))) = C.CommitValid.backedC (first J.bothCommitValid)
bothBacked .1 .0 .1 (tail (tail (tail (tail (tail (tail (tail (head)))))))) = C.CommitValid.backedC (first J.bothCommitValid)
bothBacked .0 .0 .1 (tail (tail (tail (tail (tail (tail (tail (tail (head))))))))) = C.CommitValid.backedC (first J.bothCommitValid)
bothBacked p v r (tail (tail (tail (tail (tail (tail (tail (tail (tail (tail (tail (tail (())))))))))))))
fullConflictOpenEvidence : OpenReleaseEvidence J.roster J.unitWeight 3 J.bothDone goodHeldEvidence
fullConflictOpenEvidence = both (true , bothCompletionVerdict)
  (both goodReconciliation (both (T.reachableValid J.fullyFormedConflictingTrace) bothBacked))

aDoneIncludedBoth : C.Included J.aDone J.bothDone
aDoneIncludedBoth = C.included (λ m → tail (tail (tail (tail (tail (tail (m))))))) tail tail
aDoneOpenHeld : (e : HeldEvidence) → Not (OpenReleaseEvidence J.roster J.unitWeight 3 J.aDone e)
aDoneOpenHeld e h with first h
... | b , verdict = noConflictADone
  (first (second verdict J.aDone J.aDoneReach (includedReflexive J.aDone))
    (second (second verdict J.bothDone J.fullyFormedConflictingTrace aDoneIncludedBoth) conflictBoth))

sameWriterVerifierHolds : {R : List Nat} {w : Nat → Nat} {Q : Nat} {seen : Observation} {e : HeldEvidence} →
  writer e ≡ verifier e → Not (OpenReleaseEvidence R w Q seen e)
sameWriterVerifierHolds eq h = first (second (first (second h))) eq
unsettledCustodyHolds : {R : List Nat} {w : Nat → Nat} {Q : Nat} {seen : Observation} {e : HeldEvidence} →
  custodySettled e ≡ false → Not (OpenReleaseEvidence R w Q seen e)
unsettledCustodyHolds eq h = falseNotTrue
  (W.trans (W.sym eq) (second (second (second (first (second h))))))
  where
  falseNotTrue : Not (false ≡ true)
  falseNotTrue ()

-- Actual benign release needs independently verified closed-log completeness.
-- No such real-world closure or effects/custody proof is asserted here; open
-- ambiguous or unreachable logs hold, positive surviving witnesses persist.

rePrepare : N.LocalVote
rePrepare = N.asPrep 1 4 (just (C.pair 3 1))
rePrepareHistory : List N.LocalVote
rePrepareHistory = rePrepare ∷ secondCommit ∷ oldCommit ∷ []
reprepareLegal : N.Legal rePrepareHistory
reprepareLegal = N.legalCons
  (N.legalCons (N.legalCons N.legalNil N.unit (λ ()))
    (both (s≤ z≤) (λ ())) (λ ()))
  (both (s≤ (s≤ z≤)) (λ ()))
  (λ _ → right (3 , both refl (both (s≤ (s≤ z≤)) (W.le-refl 4))))


reprepareDerived : DerivedPriorLock multiPrior rePrepareHistory
reprepareDerived head _ = secondCommit , both (both (earlierHead head) (both (s≤ (s≤ z≤)) refl))
  (both refl (both refl (λ hc → maximumTail (earlierTailOfUniqueHead (first hc) (λ { (tail (tail ())) })))))
reprepareDerived (tail head) ()
reprepareDerived (tail (tail head)) ()
reprepareDerived (tail (tail (tail ()))) _
reprepareRefinement : LockRefinement J.roster J.unitWeight 3 J.bothDone multiPrior rePrepareHistory
reprepareRefinement = refinement agree guards retains reprepareDerived
  where
  agree : {a b : N.LocalVote} → Member a rePrepareHistory → Member b rePrepareHistory →
    lvView a ≡ lvView b → lvValue a ≡ lvValue b
  agree head head _ = refl
  agree head (tail head) ()
  agree head (tail (tail head)) ()
  agree head (tail (tail (tail ()))) _
  agree (tail head) head ()
  agree (tail head) (tail head) _ = refl
  agree (tail head) (tail (tail head)) ()
  agree (tail head) (tail (tail (tail ()))) _
  agree (tail (tail head)) head ()
  agree (tail (tail head)) (tail head) ()
  agree (tail (tail head)) (tail (tail head)) _ = refl
  agree (tail (tail head)) (tail (tail (tail ()))) _
  agree (tail (tail (tail ()))) _ _
  guards : {b : N.LocalVote} → Member b rePrepareHistory → (l : PriorLock) → multiPrior b ≡ just l →
    CurrentLockGuard (λ j v → ReadyFrom J.roster J.unitWeight 3 J.bothDone j v (lvView b)) l b
  guards head .(lock 1 2) refl _ neq _ = absurd (neq refl)
  guards (tail head) .(lock 1 2) refl ()
  guards (tail (tail head)) .(lock 1 2) refl ()
  guards (tail (tail (tail ())))
  retains : {a b : N.LocalVote} → Member a rePrepareHistory → Member b rePrepareHistory →
    phase a ≡ N.commitPhase → phase b ≡ N.preparePhase → lvValue a ≠ lvValue b → lvView a < lvView b →
    Either (BackedJustifies J.roster J.unitWeight 3 J.bothDone a b)
      (Σ PriorLock (λ l → Both (multiPrior b ≡ just l) (Both (lockValue l ≠ lvValue b)
        (Both (lvView a ≤ lockView l) (lockView l < lvView b)))))
  retains head _ ()
  retains (tail head) head _ _ neq _ = absurd (neq refl)
  retains (tail (tail head)) head _ _ _ _ =
    left (3 , both refl (both reprepareReady (both (s≤ (s≤ z≤)) (W.le-refl 4))))
  retains (tail head) (tail head) _ ()
  retains (tail head) (tail (tail head)) _ ()
  retains (tail head) (tail (tail (tail ()))) _
  retains (tail (tail head)) (tail head) _ ()
  retains (tail (tail head)) (tail (tail head)) _ ()
  retains (tail (tail head)) (tail (tail (tail ()))) _
  retains (tail (tail (tail ()))) _ _
honestRepreparePositive : Both (N.Legal rePrepareHistory)
  (Both (LockRefinement J.roster J.unitWeight 3 J.bothDone multiPrior rePrepareHistory)
    (BackedJustifies J.roster J.unitWeight 3 J.bothDone oldCommit rePrepare))
honestRepreparePositive = both reprepareLegal (both reprepareRefinement
  (3 , both refl (both reprepareReady (both (s≤ (s≤ z≤)) (W.le-refl 4)))))

inventedPrior stalePrior : N.LocalVote → Maybe PriorLock
inventedPrior _ = just (lock 99 2)
stalePrior _ = just (lock 0 1)
inventedPriorRejected : Not (DerivedPriorLock inventedPrior multiCommitHistory)
inventedPriorRejected d with d head refl
... | a , both earlier (both eq _) = noneHasValue (earlierMember (first earlier)) eq
  where
  noneHasValue : {a : N.LocalVote} → Member a multiCommitHistory → Not (lvValue a ≡ 99)
  noneHasValue head ()
  noneHasValue (tail head) ()
  noneHasValue (tail (tail head)) ()
  noneHasValue (tail (tail (tail ())))
stalePriorRejected : Not (DerivedPriorLock stalePrior multiCommitHistory)
stalePriorRejected d with d head refl
... | a , both _ (both _ (both _ maximum)) with maximum {secondCommit} (both (earlierHead head) (both (s≤ (s≤ z≤)) refl))
... | s≤ ()

firstPrepare : N.LocalVote
firstPrepare = N.asPrep 0 1 nothing
actorZeroHistory : List N.LocalVote
actorZeroHistory = oldCommit ∷ firstPrepare ∷ []
nonePrior : N.LocalVote → Maybe PriorLock
nonePrior _ = nothing
noEarlierFirst : {a : N.LocalVote} → Not (EarlierIn a firstPrepare actorZeroHistory)
noEarlierFirst (earlierTail (earlierHead ()))
noEarlierFirst (earlierTail (earlierTail ()))
firstPrepareDerived : DerivedPriorLock nonePrior actorZeroHistory
firstPrepareDerived head ()
firstPrepareDerived (tail head) _ ha = noEarlierFirst (first ha)
firstPrepareDerived (tail (tail ())) _
actorZeroLegal : N.Legal actorZeroHistory
actorZeroLegal = N.legalCons
  (N.legalCons N.legalNil N.unit (λ _ → left refl))
  (both (W.le-refl 1) (λ _ → refl)) (λ ())
actorZeroRefinement : LockRefinement J.roster J.unitWeight 3 J.aDone nonePrior actorZeroHistory
actorZeroRefinement = refinement agree guards retains firstPrepareDerived
  where
  agree : {a b : N.LocalVote} → Member a actorZeroHistory → Member b actorZeroHistory →
    lvView a ≡ lvView b → lvValue a ≡ lvValue b
  agree head head _ = refl
  agree head (tail head) _ = refl
  agree head (tail (tail ())) _
  agree (tail head) head _ = refl
  agree (tail head) (tail head) _ = refl
  agree (tail head) (tail (tail ())) _
  agree (tail (tail ())) _ _
  guards : {b : N.LocalVote} → Member b actorZeroHistory → (l : PriorLock) → nonePrior b ≡ just l →
    CurrentLockGuard (λ j v → ReadyFrom J.roster J.unitWeight 3 J.aDone j v (lvView b)) l b
  guards _ l ()
  retains : {a b : N.LocalVote} → Member a actorZeroHistory → Member b actorZeroHistory →
    phase a ≡ N.commitPhase → phase b ≡ N.preparePhase → lvValue a ≠ lvValue b → lvView a < lvView b →
    Either (BackedJustifies J.roster J.unitWeight 3 J.aDone a b)
      (Σ PriorLock (λ l → Both (nonePrior b ≡ just l) (Both (lockValue l ≠ lvValue b)
        (Both (lvView a ≤ lockView l) (lockView l < lvView b)))))
  retains head head _ ()
  retains head (tail head) _ _ neq _ = absurd (neq refl)
  retains head (tail (tail ())) _
  retains (tail head) _ ()
  retains (tail (tail ())) _ _
actorZeroAuthentic : N.AuthenticFor J.aDone 0 actorZeroHistory
actorZeroAuthentic (tail (tail head)) = head
actorZeroAuthentic (tail (tail (tail (tail (tail head))))) = tail head
actorZeroAuthentic (tail (tail (tail (tail (tail (tail ()))))))
honestFirstPreparePositive : Both (N.Legal actorZeroHistory)
  (Both (LockRefinement J.roster J.unitWeight 3 J.aDone nonePrior actorZeroHistory)
    (N.AuthenticFor J.aDone 0 actorZeroHistory))
honestFirstPreparePositive = both actorZeroLegal (both actorZeroRefinement actorZeroAuthentic)

partialValid : C.Valid J.roster J.unitWeight 3 partialObs
partialValid = T.reachableValid (J.commitVoteStep T.initial 0 0 1)

bareGateObs : Observation
bareGateObs = C.obs [] [] (J.certA ∷ J.certB ∷ [])
bareGateCertsCannotRelease : (e : HeldEvidence) →
  Not (OpenReleaseEvidence J.roster J.unitWeight 3 bareGateObs e)
bareGateCertsCannotRelease e h = impossibleVote
  (C.CommitValid.supportsC (C.Valid.allCommits (first (second (second h))) head) D.here)
  where
  impossibleVote : Not (Member (C.commit 0 0 1) (votes bareGateObs))
  impossibleVote ()

bareInBoth : C.Included bareGateObs J.bothDone
bareInBoth = C.included (λ ()) (λ ())
  (λ { head → J.aInBoth ; (tail head) → J.bInBoth ; (tail (tail ())) })
bareConflict : ConflictCommit bareGateObs
bareConflict = conflict J.certA J.certB head (tail head) (λ ())
bareCompletionVerdict : CompletionVerdict J.roster J.unitWeight 3 bareGateObs true
bareCompletionVerdict = both (J.bothDone , both J.fullyFormedConflictingTrace bareInBoth)
  (λ whole reach inc → both (λ _ → conflictPersists inc bareConflict) (λ _ → refl))

-- Structural closure evidence requires coverage; the authenticated gate verifies a closure tag.
-- An occurrence-bound admissible set must cover all reachable consistent
-- completions in the open case, and all verified boundary completions in
-- the closed case. The real closure attestation remains an external premise.
record ClosureBound (R : List Nat) (w : Nat → Nat) (Q : Nat) (seen : Observation)
  (occ : Nat) (admissible : Observation → Set) (boundary : Nat → Observation → Set)
  (closed : Bool) : Set where
  constructor closureBound
  field seenAdmitted : admissible seen
        consistent : (whole : Observation) → admissible whole →
          Both (T.Reachable R w Q whole) (C.Included seen whole)
        coverage : (whole : Observation) → T.Reachable R w Q whole → C.Included seen whole →
          Either (closed ≡ false) (boundary occ whole) → admissible whole
        withinClosed : closed ≡ true → (whole : Observation) → admissible whole → boundary occ whole
        boundaryUnique : closed ≡ true → (whole : Observation) → boundary occ whole → whole ≡ seen
open ClosureBound

record ClosedReleaseEvidence (R : List Nat) (w : Nat → Nat) (Q : Nat)
  (admissible : Observation → Set) (boundary : Nat → Observation → Set)
  (closed : Bool) (seen : Observation) (b : Bool) (e : HeldEvidence) : Set where
  constructor closedRelease
  field validSeen : C.Valid R w Q seen
        backed : CommitVotesBacked R w Q seen
        reconciled : ExactHeldReconciliation e
        bound : ClosureBound R w Q seen (occurrence e) admissible boundary closed
        benignClosed : b ≡ false → closed ≡ true
        sound : (whole : Observation) → admissible whole →
          Both (b ≡ true → ConflictCommit whole) (ConflictCommit whole → b ≡ true)
open ClosedReleaseEvidence

singletonBoundary : Observation → Nat → Nat → Observation → Set
singletonBoundary seen occ o whole = Both (o ≡ occ) (whole ≡ seen)

closedSingletonBound : {R : List Nat} {w : Nat → Nat} {Q : Nat} {seen : Observation} {occ : Nat} →
  T.Reachable R w Q seen → ClosureBound R w Q seen occ (λ whole → whole ≡ seen) (singletonBoundary seen occ) true
closedSingletonBound {seen = seen} reach = closureBound refl
  (λ { .seen refl → both reach (includedReflexive seen) })
  (λ whole r inc → λ { (left ()) ; (right h) → second h })
  (λ _ whole h → both refl h) (λ _ whole h → second h)

closedLogVerdictSound : {R : List Nat} {w : Nat → Nat} {Q : Nat}
  {admissible : Observation → Set} {boundary : Nat → Observation → Set} {closed : Bool}
  {seen whole : Observation} {b : Bool} {e : HeldEvidence} →
  ClosedReleaseEvidence R w Q admissible boundary closed seen b e → admissible whole →
  Both (b ≡ true → ConflictCommit whole) (ConflictCommit whole → b ≡ true)
closedLogVerdictSound {whole = whole} h m = sound h whole m

closedLogBenignPositive : ClosedReleaseEvidence J.roster J.unitWeight 3 (λ whole → whole ≡ J.aDone)
  (singletonBoundary J.aDone (occurrence goodHeldEvidence)) true J.aDone false goodHeldEvidence
closedLogBenignPositive = closedRelease (T.reachableValid aDoneReachable) aDoneBacked goodReconciliation
  (closedSingletonBound aDoneReachable) (λ _ → refl)
  (λ { .J.aDone refl → both (λ ()) (λ c → absurd (noConflictADone c)) })

closedConflictPositive : ClosedReleaseEvidence J.roster J.unitWeight 3 (λ whole → whole ≡ J.bothDone)
  (singletonBoundary J.bothDone (occurrence goodHeldEvidence)) true J.bothDone true goodHeldEvidence
closedConflictPositive = closedRelease (T.reachableValid J.fullyFormedConflictingTrace) bothBacked goodReconciliation
  (closedSingletonBound J.fullyFormedConflictingTrace) (λ ())
  (λ { .J.bothDone refl → both (λ _ → conflictBoth) (λ _ → refl) })

partialClosedStaysHeldWhenBothAdmitted :
  {admissible : Observation → Set} {boundary : Nat → Observation → Set} {closed b : Bool} {e : HeldEvidence} →
  admissible J.aDone → admissible J.bothDone →
  Not (ClosedReleaseEvidence J.roster J.unitWeight 3 admissible boundary closed partialObs b e)
partialClosedStaysHeldWhenBothAdmitted ha hb h = noConflictADone
  (first (sound h J.aDone ha) (second (sound h J.bothDone hb) conflictBoth))

noClosedReleaseEvidenceWithoutCompleteness : {R : List Nat} {w : Nat → Nat} {Q : Nat}
  {admissible : Observation → Set} {boundary : Nat → Observation → Set}
  {closed : Bool} {seen : Observation} {b : Bool} {e : HeldEvidence} →
  Not (ClosureBound R w Q seen (occurrence e) admissible boundary closed) →
  Not (ClosedReleaseEvidence R w Q admissible boundary closed seen b e)
noClosedReleaseEvidenceWithoutCompleteness hn h = hn (bound h)

CommitBackedEvidence : List Nat → (Nat → Nat) → Nat → Observation → HeldEvidence → Set
CommitBackedEvidence = OpenReleaseEvidence
bothWithStray : Observation
bothWithStray = T.addVote J.bothDone (C.commit 0 1 1)
strayCommitOpenEvidenceImpossible : (e : HeldEvidence) → Not (OpenReleaseEvidence J.roster J.unitWeight 3 bothWithStray e)
strayCommitOpenEvidenceImpossible e h with second (second (second h)) 0 1 1 head
... | C.backing c head _ _ ()
... | C.backing c (tail head) _ () _
... | C.backing c (tail (tail ())) _ _ _

unpreparedConflictingVotes : Observation
unpreparedConflictingVotes = C.obs (C.commit 0 0 1 ∷ C.commit 0 1 1 ∷ []) [] []
unpreparedConflictingCannotRelease : (e : HeldEvidence) →
  Not (CommitBackedEvidence J.roster J.unitWeight 3 unpreparedConflictingVotes e)
unpreparedConflictingCannotRelease e h with second (second (second h)) 0 0 1 head
... | C.backing c () pv ev er

strayReachable : T.Reachable J.roster J.unitWeight 3 bothWithStray
strayReachable = J.commitVoteStep J.fullyFormedConflictingTrace 0 1 1
strayConflict : ConflictCommit bothWithStray
strayConflict = conflict J.certA J.certB J.aInBoth J.bInBoth (λ ())
strayCompletionVerdict : CompletionVerdict J.roster J.unitWeight 3 bothWithStray true
strayCompletionVerdict = both (bothWithStray , both strayReachable (includedReflexive bothWithStray))
  (λ whole reach inc → both (λ _ → conflictPersists inc strayConflict) (λ _ → refl))

-- ScopeVerifier is a separately attested instance/observation manifest;
-- the core records lack slot fields. This is an explicit trust boundary.
QuorumSane : List Nat → (Nat → Nat) → Nat → Nat → Set
QuorumSane R w Q F = Both (Unique R) (Both (0 < Q) (Both (Q ≤ full w R) (full w R + F < Q + Q)))
-- Scope uniqueness is an external premise; the verifier binds the policy,
-- instance and exact observation. Core votes do not encode instance IDs.
ScopeVerifier : Set₁
ScopeVerifier = List Nat → List Nat → Nat → Nat → Nat → Nat → Nat → Observation → Set
SingleInstanceLog : List Nat → (Nat → Nat) → Nat → Nat → ScopeVerifier → Nat → Nat → Nat → Observation → HeldEvidence → Set
SingleInstanceLog R w Q F scope d o i seen e =
  Both (domain e ≡ d) (Both (obsId e ≡ o) (Both (instanceId e ≡ i)
    (Both (receiptDomain e ≡ d) (Both (receiptObsId e ≡ o) (Both (receiptInstanceId e ≡ i)
      (scope R (N.map w R) Q F d o i seen))))))
policyScope : List Nat → (Nat → Nat) → Nat → Nat → Observation → ScopeVerifier
policyScope R w Q F expected r weights q f d o i seen =
  Both (r ≡ R) (Both (weights ≡ N.map w R) (Both (q ≡ Q) (Both (f ≡ F)
    (Both (d ≡ 9) (Both (o ≡ 10) (Both (i ≡ 9) (seen ≡ expected)))))))
fixtureScope : Observation → ScopeVerifier
fixtureScope = policyScope J.roster J.unitWeight 3 1
policyScopeProof : (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : Observation) →
  SingleInstanceLog R w Q F (policyScope R w Q F seen) 9 10 9 seen goodHeldEvidence
policyScopeProof R w Q F seen = both refl (both refl (both refl (both refl (both refl (both refl (both refl (both refl (both refl (both refl (both refl (both refl (both refl (refl)))))))))))))
fixtureScopeProof : (seen : Observation) → SingleInstanceLog J.roster J.unitWeight 3 1 (fixtureScope seen) 9 10 9 seen goodHeldEvidence
fixtureScopeProof = policyScopeProof J.roster J.unitWeight 3 1
standardQuorum : QuorumSane J.roster J.unitWeight 3 1
standardQuorum = both J.rosterUnique (both (s≤ z≤) (both (s≤ (s≤ (s≤ z≤))) (W.le-refl 6)))
CanReleaseFromHold : List Nat → (Nat → Nat) → Nat → Nat → ScopeVerifier →
  Nat → Nat → Nat → Observation → HeldEvidence → Set
CanReleaseFromHold R w Q F scope d o i seen e =
  Both (OpenReleaseEvidence R w Q seen e)
    (Both (QuorumSane R w Q F) (SingleInstanceLog R w Q F scope d o i seen e))
fullConflictReleasePositive : CanReleaseFromHold J.roster J.unitWeight 3 1 (fixtureScope J.bothDone) 9 10 9 J.bothDone goodHeldEvidence
fullConflictReleasePositive = both fullConflictOpenEvidence (both standardQuorum (fixtureScopeProof J.bothDone))

-- Intentionally fail safe on every unbacked individual commit vote; no
-- misconduct inference from incomplete support.
UnbackedCommitVotes : List Nat → (Nat → Nat) → Nat → Observation → Set
UnbackedCommitVotes R w Q seen = Σ Nat (λ p → Σ Nat (λ v → Σ Nat (λ r →
  Both (Member (C.commit p v r) (votes seen)) (Not (C.Backing R w Q seen v r)))))
unbackedCommitHolds : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : ScopeVerifier}
  {d o i : Nat} {seen : Observation} {e : HeldEvidence} →
  UnbackedCommitVotes R w Q seen → Not (CanReleaseFromHold R w Q F scope d o i seen e)
unbackedCommitHolds (p , v , r , both hm hn) h = hn (second (second (second (first h))) p v r hm)
strayCommitCannotRelease : {scope : ScopeVerifier} {d o i F : Nat} →
  (e : HeldEvidence) → Not (CanReleaseFromHold J.roster J.unitWeight 3 F scope d o i bothWithStray e)
strayCommitCannotRelease e h = strayCommitOpenEvidenceImpossible e (first h)
badQuorumHolds : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : ScopeVerifier}
  {d o i : Nat} {seen : Observation} {e : HeldEvidence} →
  Not (QuorumSane R w Q F) → Not (CanReleaseFromHold R w Q F scope d o i seen e)
badQuorumHolds hn h = hn (first (second h))

secondUncitedPrepare : N.LocalVote
secondUncitedPrepare = N.asPrep 1 2 nothing
twoPrepareHistory : List N.LocalVote
twoPrepareHistory = secondUncitedPrepare ∷ firstPrepare ∷ []
twoPrepareLegal : N.Legal twoPrepareHistory
twoPrepareLegal = N.legalCons (N.legalCons N.legalNil N.unit (λ _ → left refl))
  (both (s≤ z≤) (λ ())) (λ _ → left refl)
twoPrepareNoCommit : {a : N.LocalVote} → Member a twoPrepareHistory → Not (phase a ≡ N.commitPhase)
twoPrepareNoCommit head ()
twoPrepareNoCommit (tail head) ()
twoPrepareNoCommit (tail (tail ()))
twoPrepareDerived : DerivedPriorLock nonePrior twoPrepareHistory
twoPrepareDerived m _ h = twoPrepareNoCommit (earlierMember (first h)) (second (second h))
twoPrepareRefinement : LockRefinement J.roster J.unitWeight 3 T.empty nonePrior twoPrepareHistory
twoPrepareRefinement = refinement agree (λ _ l ()) (λ a b hc → absurd (twoPrepareNoCommit a hc)) twoPrepareDerived
  where
  agree : {a b : N.LocalVote} → Member a twoPrepareHistory → Member b twoPrepareHistory →
    lvView a ≡ lvView b → lvValue a ≡ lvValue b
  agree head head _ = refl
  agree head (tail head) ()
  agree head (tail (tail ())) _
  agree (tail head) head ()
  agree (tail head) (tail head) _ = refl
  agree (tail head) (tail (tail ())) _
  agree (tail (tail ())) _ _
honestUncitedSecondPrepare : Both (N.Legal twoPrepareHistory)
  (LockRefinement J.roster J.unitWeight 3 T.empty nonePrior twoPrepareHistory)
honestUncitedSecondPrepare = both twoPrepareLegal twoPrepareRefinement

voteClauseObs : Observation
voteClauseObs = C.obs (C.prepare 3 1 3 nothing ∷ C.prepare 1 1 3 nothing ∷ C.prepare 0 1 3 nothing ∷
  C.prepare 2 0 1 nothing ∷ C.prepare 1 0 1 nothing ∷ C.prepare 0 0 1 nothing ∷ [])
  (J.certB ∷ J.certA ∷ []) (J.certB ∷ J.certA ∷ [])
voteClauseVotesInBoth : {x : C.Vote} → Member x (votes voteClauseObs) → Member x (votes J.bothDone)
voteClauseVotesInBoth head = tail (tail (tail head))
voteClauseVotesInBoth (tail head) = tail (tail (tail (tail head)))
voteClauseVotesInBoth (tail (tail head)) = tail (tail (tail (tail (tail head))))
voteClauseVotesInBoth (tail (tail (tail head))) = tail (tail (tail (tail (tail (tail (tail (tail (tail head))))))))
voteClauseVotesInBoth (tail (tail (tail (tail head)))) = tail (tail (tail (tail (tail (tail (tail (tail (tail (tail head)))))))))
voteClauseVotesInBoth (tail (tail (tail (tail (tail head))))) = tail (tail (tail (tail (tail (tail (tail (tail (tail (tail (tail head))))))))))
voteClauseVotesInBoth (tail (tail (tail (tail (tail (tail ()))))))
voteClauseIncluded : C.Included voteClauseObs J.bothDone
voteClauseIncluded = C.included voteClauseVotesInBoth (λ m → m) (λ m → m)
voteClauseConflict : ConflictCommit voteClauseObs
voteClauseConflict = conflict J.certA J.certB (tail head) head (λ ())
voteClauseVerdict : CompletionVerdict J.roster J.unitWeight 3 voteClauseObs true
voteClauseVerdict = both (J.bothDone , both J.fullyFormedConflictingTrace voteClauseIncluded)
  (λ whole reach inc → both (λ _ → conflictPersists inc voteClauseConflict) (λ _ → refl))
voteClausePreps : {c : Cert} → Member c (preps voteClauseObs) → C.PrepValid J.roster J.unitWeight 3 voteClauseObs c
voteClausePreps head = J.prepBOfSupport (tail (tail head)) (tail head) head
voteClausePreps (tail head) = J.prepAOfSupport (tail (tail (tail (tail (tail head))))) (tail (tail (tail (tail head)))) (tail (tail (tail head)))
voteClausePreps (tail (tail ()))
voteClauseBacked : CommitVotesBacked J.roster J.unitWeight 3 voteClauseObs
voteClauseBacked p v r (tail (tail (tail (tail (tail (tail ()))))))
voteClauseClosure : {p v r j val : Nat} → Member (C.prepare p v r (just (C.pair j val))) (votes voteClauseObs) →
  C.Backing J.roster J.unitWeight 3 voteClauseObs val j
voteClauseClosure (tail (tail (tail (tail (tail (tail ()))))))
voteClauseSupportMissing : Not (C.Valid J.roster J.unitWeight 3 voteClauseObs)
voteClauseSupportMissing hv with C.CommitValid.supportsC (C.Valid.allCommits hv (tail head)) D.here
... | tail (tail (tail (tail (tail (tail ())))))

unequalRoster : List Nat
unequalRoster = 0 ∷ 1 ∷ 2 ∷ []
unequalWeight : Nat → Nat
unequalWeight 0 = 2
unequalWeight 1 = 2
unequalWeight _ = 1
unequalCert : Nat → Nat → Cert
unequalCert v r = C.cert v r (0 ∷ 1 ∷ [])
unequalPrepVotes : Observation → Nat → Nat → Observation
unequalPrepVotes O v r = T.addVote (T.addVote O (C.prepare 0 v r nothing)) (C.prepare 1 v r nothing)
unequalPrepared : Observation → Nat → Nat → Observation
unequalPrepared O v r = T.addPrep (unequalPrepVotes O v r) (unequalCert v r)
unequalCommitVotes : Observation → Nat → Nat → Observation
unequalCommitVotes O v r = T.addVote (T.addVote (unequalPrepared O v r) (C.commit 0 v r)) (C.commit 1 v r)
unequalAppend : Observation → Nat → Nat → Observation
unequalAppend O v r = T.addCommit (unequalCommitVotes O v r) (unequalCert v r)
unequalUnique : Unique unequalRoster
unequalUnique = D.cons (λ { (D.there (D.there ())) }) (D.cons (λ { (D.there ()) }) (D.cons (λ ()) D.empty))
unequalSubset : (v r : Nat) → C.RosterSubset unequalRoster (C.Cert.voters (unequalCert v r))
unequalSubset v r = both (D.cons (λ { (D.there ()) }) (D.cons (λ ()) D.empty))
  (λ { D.here → D.here ; (D.there D.here) → D.there D.here ; (D.there (D.there ())) })
unequalPrepValid : (O : Observation) (v r : Nat) →
  C.PrepValid unequalRoster unequalWeight 4 (unequalPrepVotes O v r) (unequalCert v r)
unequalPrepValid O v r = C.prepValid (unequalSubset v r) (W.le-refl 4)
  (λ { D.here → nothing , tail head ; (D.there D.here) → nothing , head ; (D.there (D.there ())) })
unequalPrepValidLift : (O : Observation) (v r : Nat) →
  C.PrepValid unequalRoster unequalWeight 4 (unequalCommitVotes O v r) (unequalCert v r)
unequalPrepValidLift O v r = C.prepValid (unequalSubset v r) (W.le-refl 4)
  (λ { D.here → nothing , tail (tail (tail head)) ; (D.there D.here) → nothing , tail (tail head) ; (D.there (D.there ())) })
unequalCommitValid : (O : Observation) (v r : Nat) →
  C.CommitValid unequalRoster unequalWeight 4 (unequalCommitVotes O v r) (unequalCert v r)
unequalCommitValid O v r = C.commitValid (unequalSubset v r) (W.le-refl 4)
  (λ { D.here → tail head ; (D.there D.here) → head ; (D.there (D.there ())) })
  (C.backing (unequalCert v r) head (unequalPrepValidLift O v r) refl refl)
unequalAppendReachable : {O : Observation} → T.Reachable unequalRoster unequalWeight 4 O →
  (v r : Nat) → T.Reachable unequalRoster unequalWeight 4 (unequalAppend O v r)
unequalAppendReachable {O} h v r =
  T.next (T.next (T.next (T.next (T.next (T.next h (T.voteStep (C.prepare 0 v r nothing) T.unit))
    (T.voteStep (C.prepare 1 v r nothing) T.unit)) (T.prepStep (unequalCert v r) (unequalPrepValid O v r)))
    (T.voteStep (C.commit 0 v r) T.unit)) (T.voteStep (C.commit 1 v r) T.unit))
    (T.commitStep (unequalCert v r) (unequalCommitValid O v r))
unequalBoth : Observation
unequalBoth = unequalAppend (unequalAppend T.empty 0 1) 1 2
unequalBothReachable : T.Reachable unequalRoster unequalWeight 4 unequalBoth
unequalBothReachable = unequalAppendReachable (unequalAppendReachable T.initial 0 1) 1 2
unequalQuorum : QuorumSane unequalRoster unequalWeight 4 1
unequalQuorum = both unequalUnique (both (s≤ z≤) (both (s≤ (s≤ (s≤ (s≤ z≤)))) (s≤ (s≤ (s≤ (s≤ (s≤ (s≤ (s≤ z≤)))))))))
unequalConflict : ConflictCommit unequalBoth
unequalConflict = conflict (unequalCert 0 1) (unequalCert 1 2) (tail head) head (λ ())
unequalVerdict : CompletionVerdict unequalRoster unequalWeight 4 unequalBoth true
unequalVerdict = both (unequalBoth , both unequalBothReachable (includedReflexive unequalBoth))
  (λ whole reach inc → both (λ _ → conflictPersists inc unequalConflict) (λ _ → refl))
unequalBacked : CommitVotesBacked unequalRoster unequalWeight 4 unequalBoth
unequalBacked .1 .1 .2 head = C.CommitValid.backedC (C.Valid.allCommits (T.reachableValid unequalBothReachable) head)
unequalBacked .0 .1 .2 (tail head) = C.CommitValid.backedC (C.Valid.allCommits (T.reachableValid unequalBothReachable) head)
unequalBacked .1 .0 .1 (tail (tail (tail (tail head)))) = C.CommitValid.backedC (C.Valid.allCommits (T.reachableValid unequalBothReachable) (tail head))
unequalBacked .0 .0 .1 (tail (tail (tail (tail (tail head))))) = C.CommitValid.backedC (C.Valid.allCommits (T.reachableValid unequalBothReachable) (tail head))
unequalBacked p v r (tail (tail (tail (tail (tail (tail (tail (tail ()))))))))
unequalCommitteeRelease : CanReleaseFromHold unequalRoster unequalWeight 4 1 (policyScope unequalRoster unequalWeight 4 1 unequalBoth) 9 10 9 unequalBoth goodHeldEvidence
unequalCommitteeRelease = both (both (true , unequalVerdict) (both goodReconciliation
  (both (T.reachableValid unequalBothReachable) unequalBacked))) (both unequalQuorum (policyScopeProof unequalRoster unequalWeight 4 1 unequalBoth))
unequalCommitteeBadQuorumHeld : Not (CanReleaseFromHold unequalRoster unequalWeight 3 1 (policyScope unequalRoster unequalWeight 3 1 unequalBoth) 9 10 9 unequalBoth goodHeldEvidence)
unequalCommitteeBadQuorumHeld = badQuorumHolds {scope = policyScope unequalRoster unequalWeight 3 1 unequalBoth} (λ { (both _ (both _ (both _ (s≤ (s≤ (s≤ (s≤ (s≤ (s≤ ()))))))))) })

HasValidCommit : List Nat → (Nat → Nat) → Nat → Observation → Set
HasValidCommit R w Q seen = Σ Cert (λ c → Both (Member c (commits seen)) (C.CommitValid R w Q seen c))
-- Unauthenticated structural base gate; no signature or closure authority.
ClosedLogRelease : List Nat → (Nat → Nat) → Nat → Nat → ScopeVerifier → Nat → Nat → Nat →
  (Observation → Set) → (Nat → Observation → Set) → Observation → Bool → HeldEvidence → Set
ClosedLogRelease R w Q F scope d o i admissible boundary seen b e =
  Both (ClosedReleaseEvidence R w Q admissible boundary true seen b e)
    (Both (QuorumSane R w Q F) (Both (SingleInstanceLog R w Q F scope d o i seen e) (b ≡ false → HasValidCommit R w Q seen)))
strayUnbackedDiagnostic : UnbackedCommitVotes J.roster J.unitWeight 3 bothWithStray
strayUnbackedDiagnostic = 0 , 1 , 1 , both head noBacking
  where
  noBacking : Not (C.Backing J.roster J.unitWeight 3 bothWithStray 1 1)
  noBacking (C.backing c head _ _ ())
  noBacking (C.backing c (tail head) _ () _)
  noBacking (C.backing c (tail (tail ())) _ _ _)

baseClosedBenignPositive : ClosedLogRelease J.roster J.unitWeight 3 1 (fixtureScope J.aDone) 9 10 9
  (λ whole → whole ≡ J.aDone) (singletonBoundary J.aDone (occurrence goodHeldEvidence)) J.aDone false goodHeldEvidence
baseClosedBenignPositive = both closedLogBenignPositive (both standardQuorum (both (fixtureScopeProof J.aDone)
  (λ _ → J.certA , both head (C.Valid.allCommits (T.reachableValid aDoneReachable) head))))
baseClosedEmptyHeld : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : ScopeVerifier} {d o i : Nat}
  {admissible : Observation → Set} {boundary : Nat → Observation → Set} {e : HeldEvidence} →
  Not (ClosedLogRelease R w Q F scope d o i admissible boundary T.empty false e)
baseClosedEmptyHeld h with second (second (second h)) refl
... | c , both () cv
unequalClosedEvidence : ClosedReleaseEvidence unequalRoster unequalWeight 4 (λ whole → whole ≡ unequalBoth)
  (singletonBoundary unequalBoth (occurrence goodHeldEvidence)) true unequalBoth true goodHeldEvidence
unequalClosedEvidence = closedRelease (T.reachableValid unequalBothReachable) unequalBacked goodReconciliation
  (closedSingletonBound unequalBothReachable) (λ ())
  (λ { .unequalBoth refl → both (λ _ → unequalConflict) (λ _ → refl) })
unbackedCitationCert : Cert
unbackedCitationCert = C.cert 1 3 (0 ∷ 1 ∷ 2 ∷ [])
unbackedCitationObs : Observation
unbackedCitationObs = T.addVote (T.addVote (T.addVote T.empty (C.prepare 0 1 3 nothing))
  (C.prepare 1 1 3 nothing)) (C.prepare 2 1 3 nothing)
unbackedCitationReachable : T.Reachable J.roster J.unitWeight 3 unbackedCitationObs
unbackedCitationReachable = J.prepStepNone (J.prepStepNone (J.prepStepNone T.initial 0 1 3) 1 1 3) 2 1 3
unbackedCitationPrepValid : C.PrepValid J.roster J.unitWeight 3 unbackedCitationObs unbackedCitationCert
unbackedCitationPrepValid = C.prepValid J.aSubset (W.le-refl 3)
  (λ { D.here → nothing , tail (tail head) ; (D.there D.here) → nothing , tail head ;
    (D.there (D.there D.here)) → nothing , head ; (D.there (D.there (D.there ()))) })

lowerPrep : {R : List Nat} {w : Nat → Nat} {Q q : Nat} {O : Observation} {c : Cert} →
  q ≤ Q → C.PrepValid R w Q O c → C.PrepValid R w q O c
lowerPrep le h = C.prepValid (C.PrepValid.subsetP h) (le-trans le (C.PrepValid.weightP h)) (C.PrepValid.supportsP h)
lowerBacking : {R : List Nat} {w : Nat → Nat} {Q q : Nat} {O : Observation} {v r : Nat} →
  q ≤ Q → C.Backing R w Q O v r → C.Backing R w q O v r
lowerBacking le (C.backing c m p eqv eqr) = C.backing c m (lowerPrep le p) eqv eqr
lowerCommit : {R : List Nat} {w : Nat → Nat} {Q q : Nat} {O : Observation} {c : Cert} →
  q ≤ Q → C.CommitValid R w Q O c → C.CommitValid R w q O c
lowerCommit le h = C.commitValid (C.CommitValid.subsetC h) (le-trans le (C.CommitValid.weightC h))
  (C.CommitValid.supportsC h) (lowerBacking le (C.CommitValid.backedC h))
lowerCitation : {R : List Nat} {w : Nat → Nat} {Q q : Nat} {O : Observation} →
  (x : C.Vote) → q ≤ Q → T.CitationReady R w Q O x → T.CitationReady R w q O x
lowerCitation (C.commit p v r) le h = T.unit
lowerCitation (C.prepare p v r nothing) le h = T.unit
lowerCitation (C.prepare p v r (just (C.pair j val))) le h = lowerBacking le h
lowerReachable : {R : List Nat} {w : Nat → Nat} {Q q : Nat} {O : Observation} →
  q ≤ Q → T.Reachable R w Q O → T.Reachable R w q O
lowerReachable le T.initial = T.initial
lowerReachable {R} {w} {Q} {q} le (T.next {O = O} h (T.voteStep x rd)) = T.next (lowerReachable le h) (T.voteStep x (lowerCitation {R = R} {w = w} {Q = Q} {q = q} {O = O} x le rd))
lowerReachable le (T.next h (T.prepStep c pc)) = T.next (lowerReachable le h) (T.prepStep c (lowerPrep le pc))
lowerReachable le (T.next h (T.commitStep c cc)) = T.next (lowerReachable le h) (T.commitStep c (lowerCommit le cc))
lowQReach : T.Reachable unequalRoster unequalWeight 3 unequalBoth
lowQReach = lowerReachable (s≤ (s≤ (s≤ z≤))) unequalBothReachable
unequalLowQClosedEvidence : ClosedReleaseEvidence unequalRoster unequalWeight 3 (λ whole → whole ≡ unequalBoth)
  (singletonBoundary unequalBoth (occurrence goodHeldEvidence)) true unequalBoth true goodHeldEvidence
unequalLowQClosedEvidence = closedRelease (T.reachableValid lowQReach)
  (λ p v r hm → lowerBacking (s≤ (s≤ (s≤ z≤))) (unequalBacked p v r hm)) goodReconciliation
  (closedSingletonBound lowQReach) (λ ())
  (λ { .unequalBoth refl → both (λ _ → unequalConflict) (λ _ → refl) })

-- Explicit premise; exact policy/domain/observation identity is fixed.
ScopeUnique : ScopeVerifier → Set
ScopeUnique scope = (R weights : List Nat) (Q F d o i j : Nat) (seen : Observation) →
  scope R weights Q F d o i seen → scope R weights Q F d o j seen → i ≡ j
singleInstanceUnique : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : ScopeVerifier}
  {d o i j : Nat} {seen : Observation} {e e' : HeldEvidence} →
  ScopeUnique scope → SingleInstanceLog R w Q F scope d o i seen e →
  SingleInstanceLog R w Q F scope d o j seen e' → i ≡ j
singleInstanceUnique {R} {w} {Q} {F} {scope} {d} {o} {i} {j} {seen} u hi hj =
  u R (N.map w R) Q F d o i j seen (second (second (second (second (second (second (hi))))))) (second (second (second (second (second (second (hj)))))))
fixtureScopeUnique : (R : List Nat) (w : Nat → Nat) (Q F : Nat) (seen : Observation) →
  ScopeUnique (policyScope R w Q F seen)
fixtureScopeUnique R w Q F seen r weights q f d o i j O hi hj =
  W.trans (first (second (second (second (second (second (second (hi)))))))) (W.sym (first (second (second (second (second (second (second (hj)))))))))
openReleaseSingleInstance : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {scope : ScopeVerifier}
  {d o i j : Nat} {seen : Observation} {e e' : HeldEvidence} →
  ScopeUnique scope → CanReleaseFromHold R w Q F scope d o i seen e →
  CanReleaseFromHold R w Q F scope d o j seen e' → i ≡ j
openReleaseSingleInstance {R} {w} {Q} {F} {scope} {d} {o} {i} {j} {seen} {e} {e'} u hi hj =
  singleInstanceUnique {R = R} {w = w} {Q = Q} {F = F} {scope = scope}
    {d = d} {o = o} {i = i} {j = j} {seen = seen} {e = e} {e' = e'} u (second (second hi)) (second (second hj))
