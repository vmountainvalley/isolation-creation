{-# OPTIONS --safe --without-K #-}
module C1J6Wave2Mirror where

open import Agda.Builtin.Nat using (Nat; _+_)
open import Agda.Builtin.List using (List; []; _∷_)
open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Maybe using (nothing; just)
open import Agda.Builtin.Sigma using (_,_)
import C1 as C
import C1TraceMirror as T
import C1NoFramingMirror as N
import WeightedBilateral as W
import WeightedD2 as D
open C using (Cert; Observation; cert; prepare; commit; _≠_; RosterSubset; PrepValid; CommitValid; CulpritSet)
open C.Cert
open C.Observation
open W using (Member; head; tail; _≤_; _<_; z≤; s≤; le-refl; full)
open D using (Both; both; Not; Unique)
open Both renaming (fst to first; snd to second)

record JointResult (R : List Nat) (w : Nat → Nat) (F : Nat) (O : Observation)
                   (H : Nat → List N.LocalVote) : Set where
  constructor jointResult
  field weightedCulprits : CulpritSet R w F O
        evidence : {p : Nat} → D.Member p (C.CulpritSet.ids weightedCulprits) → N.PairWitness O p
        jointFailure : {p : Nat} → D.Member p (C.CulpritSet.ids weightedCulprits) →
          Not (Both (N.Legal (H p)) (N.AuthenticFor O p (H p)))

reachableJointEvidence : {R : List Nat} {w : Nat → Nat} {Q F : Nat}
  {O : Observation} {a b : Cert} →
  T.Reachable R w Q O → Unique R → full w R + F < Q + Q →
  Member a (commits O) → Member b (commits O) → value a ≠ value b →
  (H : Nat → List N.LocalVote) → JointResult R w F O H
reachableJointEvidence {R} {w} {Q} {F} {O} {a} {b} r u threshold ha hb hd H
  with C.weighted-two-record-accountability {R = R} {w = w} {Q = Q} {F = F} {O = O} {a = a} {b = b} u threshold (T.reachableValid r) ha hb hd
... | cs = jointResult cs
  (λ m → N.pairBridge (C.CulpritSet.witnesses cs m))
  (λ m → λ { (both lg auth) → N.honestNoFraming lg auth
    (N.pairBridge (C.CulpritSet.witnesses cs m)) })

-- Same concrete witness as Lean Wave 2, not the previous [1,2] overlap example.
roster : List Nat
roster = 0 ∷ 1 ∷ 2 ∷ 3 ∷ []
unitWeight : Nat → Nat
unitWeight _ = 1
certA certB : Cert
certA = cert 0 1 (0 ∷ 1 ∷ 2 ∷ [])
certB = cert 1 3 (0 ∷ 1 ∷ 3 ∷ [])
rosterUnique : Unique roster
rosterUnique = D.cons (λ { (D.there (D.there (D.there ()))) })
  (D.cons (λ { (D.there (D.there ())) }) (D.cons (λ { (D.there ()) }) (D.cons (λ ()) D.empty)))
aSubset : RosterSubset roster (voters certA)
aSubset = both (D.cons (λ { (D.there (D.there ())) }) (D.cons (λ { (D.there ()) }) (D.cons (λ ()) D.empty)))
  (λ { D.here → D.here ; (D.there D.here) → D.there D.here ; (D.there (D.there D.here)) → D.there (D.there D.here) ; (D.there (D.there (D.there ()))) })
bSubset : RosterSubset roster (voters certB)
bSubset = both (D.cons (λ { (D.there (D.there ())) }) (D.cons (λ { (D.there ()) }) (D.cons (λ ()) D.empty)))
  (λ { D.here → D.here ; (D.there D.here) → D.there D.here ; (D.there (D.there D.here)) → D.there (D.there (D.there D.here)) ; (D.there (D.there (D.there ()))) })

aVotes aPrepared aCommitVotes aDone bVotes bPrepared bCommitVotes bothDone : Observation
aVotes = T.addVote (T.addVote (T.addVote T.empty (prepare 0 0 1 nothing)) (prepare 1 0 1 nothing)) (prepare 2 0 1 nothing)
aPrepared = T.addPrep aVotes certA
aCommitVotes = T.addVote (T.addVote (T.addVote aPrepared (commit 0 0 1)) (commit 1 0 1)) (commit 2 0 1)
aDone = T.addCommit aCommitVotes certA
bVotes = T.addVote (T.addVote (T.addVote aDone (prepare 0 1 3 nothing)) (prepare 1 1 3 nothing)) (prepare 3 1 3 nothing)
bPrepared = T.addPrep bVotes certB
bCommitVotes = T.addVote (T.addVote (T.addVote bPrepared (commit 0 1 3)) (commit 1 1 3)) (commit 3 1 3)
bothDone = T.addCommit bCommitVotes certB

prepAOfSupport : {O : Observation} →
  Member (prepare 0 0 1 nothing) (votes O) →
  Member (prepare 1 0 1 nothing) (votes O) →
  Member (prepare 2 0 1 nothing) (votes O) →
  PrepValid roster unitWeight 3 O certA
prepAOfSupport h0 h1 h2 = C.prepValid aSubset (le-refl 3)
  (λ { D.here → nothing , h0 ; (D.there D.here) → nothing , h1 ;
    (D.there (D.there D.here)) → nothing , h2 ; (D.there (D.there (D.there ()))) })

prepBOfSupport : {O : Observation} →
  Member (prepare 0 1 3 nothing) (votes O) →
  Member (prepare 1 1 3 nothing) (votes O) →
  Member (prepare 3 1 3 nothing) (votes O) →
  PrepValid roster unitWeight 3 O certB
prepBOfSupport h0 h1 h3 = C.prepValid bSubset (le-refl 3)
  (λ { D.here → nothing , h0 ; (D.there D.here) → nothing , h1 ;
    (D.there (D.there D.here)) → nothing , h3 ; (D.there (D.there (D.there ()))) })

aPrepValid : PrepValid roster unitWeight 3 aVotes certA
aPrepValid = prepAOfSupport {O = aVotes} (tail (tail head)) (tail head) head
bPrepValid : PrepValid roster unitWeight 3 bVotes certB
bPrepValid = prepBOfSupport {O = bVotes} (tail (tail head)) (tail head) head

aCommitValid : CommitValid roster unitWeight 3 aCommitVotes certA
aCommitValid = C.commitValid aSubset (le-refl 3)
  (λ { D.here → tail (tail head) ; (D.there D.here) → tail head ;
    (D.there (D.there D.here)) → head ; (D.there (D.there (D.there ()))) })
  (C.backing certA head
    (prepAOfSupport {O = aCommitVotes} (tail (tail (tail (tail (tail head)))))
      (tail (tail (tail (tail head)))) (tail (tail (tail head)))) refl refl)
bCommitValid : CommitValid roster unitWeight 3 bCommitVotes certB
bCommitValid = C.commitValid bSubset (le-refl 3)
  (λ { D.here → tail (tail head) ; (D.there D.here) → tail head ;
    (D.there (D.there D.here)) → head ; (D.there (D.there (D.there ()))) })
  (C.backing certB head
    (prepBOfSupport {O = bCommitVotes} (tail (tail (tail (tail (tail head)))))
      (tail (tail (tail (tail head)))) (tail (tail (tail head)))) refl refl)

prepStepNone : {O : Observation} → T.Reachable roster unitWeight 3 O → (p v r : Nat) →
  T.Reachable roster unitWeight 3 (T.addVote O (prepare p v r nothing))
prepStepNone H p v r = T.next H (T.voteStep (prepare p v r nothing) T.unit)
commitVoteStep : {O : Observation} → T.Reachable roster unitWeight 3 O → (p v r : Nat) →
  T.Reachable roster unitWeight 3 (T.addVote O (commit p v r))
commitVoteStep H p v r = T.next H (T.voteStep (commit p v r) T.unit)

aVotesReach : T.Reachable roster unitWeight 3 aVotes
aVotesReach = prepStepNone (prepStepNone (prepStepNone T.initial 0 0 1) 1 0 1) 2 0 1
aPreparedReach : T.Reachable roster unitWeight 3 aPrepared
aPreparedReach = T.next aVotesReach (T.prepStep certA aPrepValid)
aCommitVotesReach : T.Reachable roster unitWeight 3 aCommitVotes
aCommitVotesReach = commitVoteStep (commitVoteStep (commitVoteStep aPreparedReach 0 0 1) 1 0 1) 2 0 1
aDoneReach : T.Reachable roster unitWeight 3 aDone
aDoneReach = T.next aCommitVotesReach (T.commitStep certA aCommitValid)
bVotesReach : T.Reachable roster unitWeight 3 bVotes
bVotesReach = prepStepNone (prepStepNone (prepStepNone aDoneReach 0 1 3) 1 1 3) 3 1 3
bPreparedReach : T.Reachable roster unitWeight 3 bPrepared
bPreparedReach = T.next bVotesReach (T.prepStep certB bPrepValid)
bCommitVotesReach : T.Reachable roster unitWeight 3 bCommitVotes
bCommitVotesReach = commitVoteStep (commitVoteStep (commitVoteStep bPreparedReach 0 1 3) 1 1 3) 3 1 3
fullyFormedConflictingTrace : T.Reachable roster unitWeight 3 bothDone
fullyFormedConflictingTrace = T.next bCommitVotesReach (T.commitStep certB bCommitValid)

aInBoth : Member certA (commits bothDone)
aInBoth = tail head
bInBoth : Member certB (commits bothDone)
bInBoth = head
bothCommitValid : Both (CommitValid roster unitWeight 3 bothDone certA)
                         (CommitValid roster unitWeight 3 bothDone certB)
bothCommitValid = both (C.Valid.allCommits (T.reachableValid fullyFormedConflictingTrace) aInBoth)
                       (C.Valid.allCommits (T.reachableValid fullyFormedConflictingTrace) bInBoth)
threshold : full unitWeight roster + 1 < 3 + 3
threshold = le-refl 6
overlapExact : C.intersectIds roster (voters certA) (voters certB) ≡ 0 ∷ 1 ∷ []
overlapExact = refl
overlapWeight : C.weight unitWeight roster (C.intersectIds roster (voters certA) (voters certB)) ≡ 2
overlapWeight = refl
overlapExcess : 1 < C.weight unitWeight roster (C.intersectIds roster (voters certA) (voters certB))
overlapExcess = le-refl 2

concreteActorZero : C.Slashable bothDone 0
concreteActorZero = C.s2 {v = 0} {v' = 1} {r = 1} {s = 3} {j = nothing} (λ ()) (s≤ (s≤ z≤)) (λ { (_ , both () q) })
  (C.CommitValid.supportsC (first bothCommitValid) D.here)
  (tail (tail (tail (tail (tail head)))))
concreteActorOne : C.Slashable bothDone 1
concreteActorOne = C.s2 {v = 0} {v' = 1} {r = 1} {s = 3} {j = nothing} (λ ()) (s≤ (s≤ z≤)) (λ { (_ , both () q) })
  (C.CommitValid.supportsC (first bothCommitValid) (D.there D.here))
  (tail (tail (tail (tail head))))

concreteCulprits : CulpritSet roster unitWeight 1 bothDone
concreteCulprits = C.culprits (0 ∷ 1 ∷ [])
  (both (D.cons (λ { (D.there ()) }) (D.cons (λ ()) D.empty))
    (λ { D.here → D.here ; (D.there D.here) → D.there D.here ; (D.there (D.there ())) }))
  (le-refl 2)
  (λ { D.here → concreteActorZero ; (D.there D.here) → concreteActorOne ; (D.there (D.there ())) })

witnessJointEvidence : (H : Nat → List N.LocalVote) → JointResult roster unitWeight 1 bothDone H
witnessJointEvidence H = reachableJointEvidence fullyFormedConflictingTrace rosterUnique threshold aInBoth bInBoth (λ ()) H

citedTrace : Observation
citedTrace = T.addVote bothDone (C.prepare 0 1 4 (just (C.pair 3 1)))
citedTraceReachable : T.Reachable roster unitWeight 3 citedTrace
citedTraceReachable = T.next fullyFormedConflictingTrace
  (T.voteStep (C.prepare 0 1 4 (just (C.pair 3 1)))
    (C.backing certB head (C.Valid.allPreps (T.reachableValid fullyFormedConflictingTrace) head) refl refl))
citedTraceHasVote : Member (C.prepare 0 1 4 (just (C.pair 3 1))) (votes citedTrace)
citedTraceHasVote = head

controlCommit : N.LocalVote
controlCommit = N.asCommit 0 1
missingControlBad : N.BadPair controlCommit (N.asPrep 1 3 nothing)
missingControlBad = N.forwardBad (N.directed refl refl (λ ()) (s≤ (s≤ z≤)) (λ { (_ , both () _) }))
sameViewControlBad : N.BadPair controlCommit (N.asPrep 1 1 nothing)
sameViewControlBad = N.sameView refl (λ ())
oldCitationControlBad : N.BadPair controlCommit (N.asPrep 1 3 (just (C.pair 1 1)))
oldCitationControlBad = N.forwardBad (N.directed refl refl (λ ()) (s≤ (s≤ z≤))
  (λ { (j , both refl (both (s≤ ()) _)) }))
futureCitationControlBad : N.BadPair controlCommit (N.asPrep 1 3 (just (C.pair 3 1)))
futureCitationControlBad = N.forwardBad (N.directed refl refl (λ ()) (s≤ (s≤ z≤))
  (λ { (j , both refl (both _ (s≤ (s≤ (s≤ ()))))) }))
