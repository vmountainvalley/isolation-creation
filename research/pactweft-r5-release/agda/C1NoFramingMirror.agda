{-# OPTIONS --safe --without-K #-}
module C1NoFramingMirror where
open import Agda.Builtin.Nat using (Nat; zero; suc)
open import Agda.Builtin.List using (List; []; _∷_)
open import Agda.Builtin.Maybe using (Maybe; nothing; just)
open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Sigma using (Σ; _,_)
import C1 as C
import WeightedBilateral as W
import WeightedD2 as D
open W using (_≤_; _<_; z≤; s≤; le-refl; le-trans; Member; head; tail; sym; trans; cong)
open D using (Both; both; Either; left; right; Not; absurd; yes; no)
open Both renaming (fst to first; snd to second)
open C using (_≠_; subst)

data Phase : Set where preparePhase commitPhase : Phase
record LocalVote : Set where
  constructor localVote
  field phase : Phase
        lvValue lvView : Nat
        citation : Maybe C.Pair
open LocalVote public

asPrep : Nat → Nat → Maybe C.Pair → LocalVote
asPrep v r j = localVote preparePhase v r j
asCommit : Nat → Nat → LocalVote
asCommit v r = localVote commitPhase v r nothing

Justifies : LocalVote → LocalVote → Set
Justifies a b = C.InInterval (lvView a) (lvView b) (lvValue b) (citation b)

record DirectedBad (a b : LocalVote) : Set where
  constructor directed
  field wasCommit : phase a ≡ commitPhase
        isPrepare : phase b ≡ preparePhase
        different : lvValue a ≠ lvValue b
        earlier : lvView a < lvView b
        unjustified : Not (Justifies a b)

data BadPair (a b : LocalVote) : Set where
  sameView : lvView a ≡ lvView b → lvValue a ≠ lvValue b → BadPair a b
  forwardBad : DirectedBad a b → BadPair a b
  reverseBad : DirectedBad b a → BadPair a b

map : {A B : Set} → (A → B) → List A → List B
map f [] = []
map f (a ∷ as) = f a ∷ map f as
mapMember : {A B : Set} (f : A → B) {x : A} {xs : List A} → Member x xs → Member (f x) (map f xs)
mapMember f head = head
mapMember f (tail h) = tail (mapMember f h)

projectVote : C.Vote → Both Nat LocalVote
projectVote (C.prepare p v r j) = both p (asPrep v r j)
projectVote (C.commit p v r) = both p (asCommit v r)

project : C.Observation → List (Both Nat LocalVote)
project O = map projectVote (C.Observation.votes O)

prepMem : {O : C.Observation} {p v r : Nat} {j : Maybe C.Pair} →
  Member (C.prepare p v r j) (C.Observation.votes O) →
  Member (both p (asPrep v r j)) (project O)
prepMem h = mapMember projectVote h
commitMem : {O : C.Observation} {p v r : Nat} →
  Member (C.commit p v r) (C.Observation.votes O) →
  Member (both p (asCommit v r)) (project O)
commitMem h = mapMember projectVote h

record PairWitness (O : C.Observation) (p : Nat) : Set where
  constructor pairWitness
  field a b : LocalVote
        aMember : Member (both p a) (project O)
        bMember : Member (both p b) (project O)
        bad : BadPair a b

pairBridge : {O : C.Observation} {p : Nat} → C.Slashable O p → PairWitness O p
pairBridge {O = O} (C.s1pp {v} {v'} {r} {j} {j'} n a b) =
  pairWitness (asPrep v r j) (asPrep v' r j') (prepMem {O = O} a) (prepMem {O = O} b) (sameView refl n)
pairBridge {O = O} (C.s1cc {v} {v'} {r} n a b) =
  pairWitness (asCommit v r) (asCommit v' r) (commitMem {O = O} a) (commitMem {O = O} b) (sameView refl n)
pairBridge {O = O} (C.s1cp {v} {v'} {r} {j} n a b) =
  pairWitness (asCommit v r) (asPrep v' r j) (commitMem {O = O} a) (prepMem {O = O} b) (sameView refl n)
pairBridge {O = O} (C.s2 {v} {v'} {r} {s} {j} n lt noJ a b) =
  pairWitness (asCommit v r) (asPrep v' s j) (commitMem {O = O} a) (prepMem {O = O} b)
    (forwardBad (directed refl refl n lt noJ))

-- Exact maximum-based guard used by the Lean no-framing history.
maxN : Nat → Nat → Nat
maxN zero b = b
maxN (suc a) zero = suc a
maxN (suc a) (suc b) = suc (maxN a b)
maxLeft : (a b : Nat) → a ≤ maxN a b
maxLeft zero b = z≤
maxLeft (suc a) zero = le-refl (suc a)
maxLeft (suc a) (suc b) = s≤ (maxLeft a b)
maxRight : (a b : Nat) → b ≤ maxN a b
maxRight zero b = le-refl b
maxRight (suc a) zero = z≤
maxRight (suc a) (suc b) = s≤ (maxRight a b)

conflictFloor : Nat → List LocalVote → Nat
conflictFloor v [] = zero
conflictFloor v (x ∷ xs) with phase x | D.nat-dec (lvValue x) v
... | preparePhase | _ = conflictFloor v xs
... | commitPhase | yes _ = conflictFloor v xs
... | commitPhase | no _ = maxN (suc (lvView x)) (conflictFloor v xs)

phaseDisjoint : Not (preparePhase ≡ commitPhase)
phaseDisjoint ()
floorBounds : (v : Nat) (xs : List LocalVote) (a : LocalVote) →
  Member a xs → phase a ≡ commitPhase → lvValue a ≠ v → suc (lvView a) ≤ conflictFloor v xs
floorBounds v [] a () hc hd
floorBounds v (x ∷ xs) .x head hc hd with phase x | D.nat-dec (lvValue x) v
... | preparePhase | _ = absurd (phaseDisjoint hc)
... | commitPhase | yes e = absurd (hd e)
... | commitPhase | no _ = maxLeft (suc (lvView x)) (conflictFloor v xs)
floorBounds v (x ∷ xs) a (tail m) hc hd with phase x | D.nat-dec (lvValue x) v
... | preparePhase | _ = floorBounds v xs a m hc hd
... | commitPhase | yes _ = floorBounds v xs a m hc hd
... | commitPhase | no _ = le-trans (floorBounds v xs a m hc hd) (maxRight (suc (lvView x)) (conflictFloor v xs))

data Unit : Set where unit : Unit
OrderPair : LocalVote → LocalVote → Set
OrderPair a b = Both (lvView a ≤ lvView b) (lvView a ≡ lvView b → lvValue a ≡ lvValue b)
NextOrder : LocalVote → List LocalVote → Set
NextOrder x [] = Unit
NextOrder x (y ∷ ys) = OrderPair y x
PrepareGuard : LocalVote → List LocalVote → Set
PrepareGuard x xs = phase x ≡ preparePhase →
  Either (conflictFloor (lvValue x) xs ≡ zero)
    (Σ Nat (λ j → Both (citation x ≡ just (C.pair j (lvValue x)))
      (Both (conflictFloor (lvValue x) xs ≤ j) (j < lvView x))))

data Legal : List LocalVote → Set where
  legalNil : Legal []
  legalCons : {x : LocalVote} {xs : List LocalVote} →
    Legal xs → NextOrder x xs → PrepareGuard x xs → Legal (x ∷ xs)

leAntisym : {a b : Nat} → a ≤ b → b ≤ a → a ≡ b
leAntisym z≤ z≤ = refl
leAntisym (s≤ p) (s≤ q) = cong suc (leAntisym p q)

earlierOrder : {x y : LocalVote} {xs : List LocalVote} →
  Legal xs → NextOrder x xs → Member y xs → OrderPair y x
earlierOrder {xs = []} l o ()
earlierOrder {xs = z ∷ zs} (legalCons l o g) hz head = hz
earlierOrder {x} {y} {xs = z ∷ zs} (legalCons l o g) (both hz agreeZ) (tail m)
  with earlierOrder l o m
... | both hy agreeY = both (le-trans hy hz) eqValue
  where
  eqValue : lvView y ≡ lvView x → lvValue y ≡ lvValue x
  eqValue eq = trans (agreeY yz) (agreeZ (trans (sym yz) eq))
    where
    yz : lvView y ≡ lvView z
    yz = leAntisym hy (subst (λ n → lvView z ≤ n) (sym eq) hz)

noPositiveZero : {a : Nat} → Not (suc a ≤ zero)
noPositiveZero ()
guardJustifies : {x y : LocalVote} {xs : List LocalVote} →
  PrepareGuard x xs → Member y xs → phase y ≡ commitPhase →
  phase x ≡ preparePhase → lvValue y ≠ lvValue x → Justifies y x
guardJustifies {x} {y} {xs} g m hc hp hn with g hp
... | left eq = absurd (noPositiveZero
  (subst (λ n → suc (lvView y) ≤ n) eq (floorBounds (lvValue x) xs y m hc hn)))
... | right (j , both eq (both floor high)) =
  j , both eq (both (le-trans (floorBounds (lvValue x) xs y m hc hn) floor) high)

badSym : {a b : LocalVote} → BadPair a b → BadPair b a
badSym (sameView e n) = sameView (sym e) (λ q → n (sym q))
badSym (forwardBad h) = reverseBad h
badSym (reverseBad h) = forwardBad h
noBadSelf : (a : LocalVote) → Not (BadPair a a)
noBadSelf a (sameView e n) = n refl
noBadSelf a (forwardBad (directed _ _ _ lt _)) = C.noStrictSelf lt
noBadSelf a (reverseBad (directed _ _ _ lt _)) = C.noStrictSelf lt

noBadEarlier : {x y : LocalVote} {xs : List LocalVote} →
  Legal (x ∷ xs) → Member y xs → Not (BadPair y x)
noBadEarlier (legalCons l o g) m (sameView eq n) = n (second (earlierOrder l o m) eq)
noBadEarlier (legalCons l o g) m (forwardBad (directed hc hp hn lt noJ)) =
  noJ (guardJustifies g m hc hp hn)
noBadEarlier (legalCons l o g) m (reverseBad (directed hc hp hn lt noJ)) =
  C.noStrictSelf (le-trans lt (first (earlierOrder l o m)))

legalNoBad : {xs : List LocalVote} → Legal xs → {a b : LocalVote} →
  Member a xs → Member b xs → Not (BadPair a b)
legalNoBad legalNil ()
legalNoBad {xs = x ∷ xs} l head head = noBadSelf x
legalNoBad l head (tail m) = λ bad → noBadEarlier l m (badSym bad)
legalNoBad l (tail m) head = noBadEarlier l m
legalNoBad (legalCons l o g) (tail m) (tail n) = legalNoBad l m n

AuthenticFor : C.Observation → Nat → List LocalVote → Set
AuthenticFor O p H = {v : LocalVote} → Member (both p v) (project O) → Member v H

honestNoFraming : {O : C.Observation} {p : Nat} {H : List LocalVote} →
  Legal H → AuthenticFor O p H → Not (PairWitness O p)
honestNoFraming l auth (pairWitness a b am bm bad) =
  legalNoBad l (auth am) (auth bm) bad
