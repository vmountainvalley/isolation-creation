{-# OPTIONS --safe --without-K #-}
module C1TraceMirror where

open import Agda.Builtin.Nat using (Nat)
open import Agda.Builtin.List using (List; []; _∷_)
open import Agda.Builtin.Maybe using (Maybe; nothing; just)
open import Agda.Builtin.Sigma using (_,_)
import C1 as C
import WeightedBilateral as W
import WeightedD2 as D
open W using (Member; head; tail)
open C using (Vote; Cert; Observation; prepare; commit; obs; pair; PrepValid; CommitValid; Valid; Backing; Included)
open C.Observation
open C.PrepValid
open C.CommitValid
open C.Valid
open C.Cert
open C.Included
open C.Backing
open C using (prepValid; commitValid; valid; backing; included)
data Unit : Set where unit : Unit

empty : Observation
empty = obs [] [] []
addVote : Observation → Vote → Observation
addVote O x = obs (x ∷ votes O) (preps O) (commits O)
addPrep : Observation → Cert → Observation
addPrep O c = obs (votes O) (c ∷ preps O) (commits O)
addCommit : Observation → Cert → Observation
addCommit O c = obs (votes O) (preps O) (c ∷ commits O)

CitationReady : (R : List Nat) (w : Nat → Nat) (Q : Nat) (O : Observation) → Vote → Set
CitationReady R w Q O (commit p v r) = Unit
CitationReady R w Q O (prepare p v r nothing) = Unit
CitationReady R w Q O (prepare p v r (just (pair j val))) = Backing R w Q O val j

data Step (R : List Nat) (w : Nat → Nat) (Q : Nat) : Observation → Observation → Set where
  voteStep : {O : Observation} (x : Vote) → CitationReady R w Q O x → Step R w Q O (addVote O x)
  prepStep : {O : Observation} (c : Cert) → PrepValid R w Q O c → Step R w Q O (addPrep O c)
  commitStep : {O : Observation} (c : Cert) → CommitValid R w Q O c → Step R w Q O (addCommit O c)

data Reachable (R : List Nat) (w : Nat → Nat) (Q : Nat) : Observation → Set where
  initial : Reachable R w Q empty
  next : {O O' : Observation} → Reachable R w Q O → Step R w Q O O' → Reachable R w Q O'

prepLift : {R : List Nat} {w : Nat → Nat} {Q : Nat} {O O' : Observation} {c : Cert} →
  Included O O' → PrepValid R w Q O c → PrepValid R w Q O' c
prepLift i p = prepValid (subsetP p) (weightP p) λ m →
  let (j , hv) = supportsP p m in j , votesInc i hv

backingLift : {R : List Nat} {w : Nat → Nat} {Q : Nat} {O O' : Observation} {v r : Nat} →
  Included O O' → Backing R w Q O v r → Backing R w Q O' v r
backingLift i (backing c m p v r) = backing c (prepsInc i m) (prepLift i p) v r

commitLift : {R : List Nat} {w : Nat → Nat} {Q : Nat} {O O' : Observation} {c : Cert} →
  Included O O' → CommitValid R w Q O c → CommitValid R w Q O' c
commitLift i p = commitValid (subsetC p) (weightC p) (λ m → votesInc i (supportsC p m)) (backingLift i (backedC p))

incVote : (O : Observation) (x : Vote) → Included O (addVote O x)
incVote O x = included tail (λ x → x) (λ x → x)
incPrep : (O : Observation) (c : Cert) → Included O (addPrep O c)
incPrep O c = included (λ x → x) tail (λ x → x)
incCommit : (O : Observation) (c : Cert) → Included O (addCommit O c)
incCommit O c = included (λ x → x) (λ x → x) tail

validEmpty : (R : List Nat) (w : Nat → Nat) (Q : Nat) → Valid R w Q empty
validEmpty R w Q = valid (λ ()) (λ ()) (λ ())

voteClosure : {R : List Nat} {w : Nat → Nat} {Q : Nat} {O : Observation} {x : Vote} →
  CitationReady R w Q O x → Valid R w Q O → {p v r j val : Nat} →
  Member (prepare p v r (just (pair j val))) (votes (addVote O x)) →
  Backing R w Q (addVote O x) val j
voteClosure {O = O} rd h head = backingLift (incVote O _) rd
voteClosure {O = O} {x} rd h (tail m) = backingLift (incVote O x) (closure h m)

validVote : {R : List Nat} {w : Nat → Nat} {Q : Nat} {O : Observation} {x : Vote} →
  Valid R w Q O → CitationReady R w Q O x → Valid R w Q (addVote O x)
validVote {O = O} {x} h rd =
  valid (λ m → prepLift (incVote O x) (allPreps h m))
        (λ m → commitLift (incVote O x) (allCommits h m))
        (voteClosure rd h)

validPrep : {R : List Nat} {w : Nat → Nat} {Q : Nat} {O : Observation} {c : Cert} →
  Valid R w Q O → PrepValid R w Q O c → Valid R w Q (addPrep O c)
validPrep {O = O} {c} h p =
  valid (λ { head → prepLift (incPrep O c) p ; (tail m) → prepLift (incPrep O c) (allPreps h m) })
        (λ m → commitLift (incPrep O c) (allCommits h m))
        (λ m → backingLift (incPrep O c) (closure h m))

validCommit : {R : List Nat} {w : Nat → Nat} {Q : Nat} {O : Observation} {c : Cert} →
  Valid R w Q O → CommitValid R w Q O c → Valid R w Q (addCommit O c)
validCommit {O = O} {c} h p =
  valid (λ m → prepLift (incCommit O c) (allPreps h m))
        (λ { head → commitLift (incCommit O c) p ; (tail m) → commitLift (incCommit O c) (allCommits h m) })
        (λ m → backingLift (incCommit O c) (closure h m))

reachableValid : {R : List Nat} {w : Nat → Nat} {Q : Nat} {O : Observation} →
  Reachable R w Q O → Valid R w Q O
reachableValid {R} {w} {Q} initial = validEmpty R w Q
reachableValid (next r (voteStep x rd)) = validVote (reachableValid r) rd
reachableValid (next r (prepStep c p)) = validPrep (reachableValid r) p
reachableValid (next r (commitStep c p)) = validCommit (reachableValid r) p
