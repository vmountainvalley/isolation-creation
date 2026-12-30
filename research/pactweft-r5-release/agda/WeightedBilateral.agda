{-# OPTIONS --safe #-}
module WeightedBilateral where

open import Agda.Builtin.Nat using (Nat; zero; suc; _+_)
open import Agda.Builtin.Bool using (Bool; true; false)
open import Agda.Builtin.List using (List; []; _∷_)
open import Agda.Builtin.Equality using (_≡_; refl)

data Empty : Set where
Not : Set → Set
Not P = P → Empty
infix 4 _≠_ _≤_ _<_
_≠_ : {A : Set} → A → A → Set
a ≠ b = Not (a ≡ b)
sym : {A : Set} {a b : A} → a ≡ b → b ≡ a
sym refl = refl
trans : {A : Set} {a b c : A} → a ≡ b → b ≡ c → a ≡ c
trans refl p = p
cong : {A B : Set} (f : A → B) {a b : A} → a ≡ b → f a ≡ f b
cong f refl = refl

data _≤_ : Nat → Nat → Set where
  z≤ : {n : Nat} → zero ≤ n
  s≤ : {m n : Nat} → m ≤ n → suc m ≤ suc n
_<_ : Nat → Nat → Set
m < n = suc m ≤ n
le-refl : (n : Nat) → n ≤ n
le-refl zero = z≤
le-refl (suc n) = s≤ (le-refl n)
le-trans : {l m n : Nat} → l ≤ m → m ≤ n → l ≤ n
le-trans z≤ q = z≤
le-trans (s≤ p) (s≤ q) = s≤ (le-trans p q)
weaken : {m n : Nat} → m ≤ n → m ≤ suc n
weaken z≤ = z≤
weaken (s≤ p) = s≤ (weaken p)
plus-zero : (a : Nat) → a + zero ≡ a
plus-zero zero = refl
plus-zero (suc a) rewrite plus-zero a = refl
plus-suc : (a b : Nat) → a + suc b ≡ suc (a + b)
plus-suc zero b = refl
plus-suc (suc a) b rewrite plus-suc a b = refl
plus-assoc : (a b c : Nat) → (a + b) + c ≡ a + (b + c)
plus-assoc zero b c = refl
plus-assoc (suc a) b c rewrite plus-assoc a b c = refl
plus-comm : (a b : Nat) → a + b ≡ b + a
plus-comm zero b = sym (plus-zero b)
plus-comm (suc a) b rewrite plus-suc b a | plus-comm a b = refl
plus-swap : (a b c : Nat) → a + (b + c) ≡ b + (a + c)
plus-swap a b c = trans (sym (plus-assoc a b c))
  (trans (cong (λ x → x + c) (plus-comm a b)) (plus-assoc b a c))
shuffle : (a b c d : Nat) → (a + b) + (c + d) ≡ (a + c) + (b + d)
shuffle a b c d = trans (plus-assoc a b (c + d))
  (trans (cong (λ x → a + x) (plus-swap b c d)) (sym (plus-assoc a c (b + d))))
add-left : (a : Nat) {b c : Nat} → b ≤ c → a + b ≤ a + c
add-left zero p = p
add-left (suc a) p = s≤ (add-left a p)
prefix : (x y : Nat) → y ≤ x + y
prefix zero y = le-refl y
prefix (suc x) y = weaken (prefix x y)
add-right : {a b : Nat} (c : Nat) → a ≤ b → a + c ≤ b + c
add-right {zero} {b} c z≤ = prefix b c
add-right c (s≤ p) = s≤ (add-right c p)
add-le : {a b c d : Nat} → a ≤ b → c ≤ d → a + c ≤ b + d
add-le {a} {b} {c} p q = le-trans (add-right c p) (add-left b q)
cancel-left : (w : Nat) {a b : Nat} → w + a ≤ w + b → a ≤ b
cancel-left zero p = p
cancel-left (suc w) (s≤ p) = cancel-left w p

-- Nat weights are nonnegative by type. All marks and roster facts are abstract.
choose : Bool → Nat → Nat
choose false w = zero
choose true w = w
and : Bool → Bool → Bool
and false b = false
and true b = b
measure : (Nat → Nat) → (Nat → Bool) → List Nat → Nat
measure w m [] = zero
measure w m (x ∷ xs) = choose (m x) (w x) + measure w m xs
common : (Nat → Bool) → (Nat → Bool) → Nat → Bool
common a b x = and (a x) (b x)
full : (Nat → Nat) → List Nat → Nat
full w = measure w (λ _ → true)

head-bound : (w : Nat) (a b : Bool) → choose a w + choose b w ≤ w + choose (and a b) w
head-bound w false false = z≤
head-bound w false true rewrite plus-zero w = le-refl w
head-bound w true false = le-refl (w + zero)
head-bound w true true = le-refl (w + w)

step-bound : (w a b t i : Nat) (ma mb : Bool) → a + b ≤ t + i →
  (choose ma w + a) + (choose mb w + b) ≤ (w + t) + (choose (and ma mb) w + i)
step-bound w a b t i ma mb p
  rewrite shuffle (choose ma w) a (choose mb w) b
        | shuffle w t (choose (and ma mb) w) i =
  add-le (head-bound w ma mb) p

weighted-union-bound : (w : Nat → Nat) (a b : Nat → Bool) (roster : List Nat) →
  measure w a roster + measure w b roster ≤ full w roster + measure w (common a b) roster
weighted-union-bound w a b [] = z≤
weighted-union-bound w a b (x ∷ xs) =
  step-bound (w x) (measure w a xs) (measure w b xs) (full w xs)
    (measure w (common a b) xs) (a x) (b x) (weighted-union-bound w a b xs)

cancel-strict : (w f i : Nat) → w + f < w + i → f < i
cancel-strict w f i h = cancel-left w (rewrite-proof h)
  where
  rewrite-proof : suc (w + f) ≤ w + i → w + suc f ≤ w + i
  rewrite-proof p rewrite plus-suc w f = p

weighted-excess : (w : Nat → Nat) (a b : Nat → Bool) (roster : List Nat) (f : Nat) →
  full w roster + f < measure w a roster + measure w b roster →
  f < measure w (common a b) roster
weighted-excess w a b roster f h =
  cancel-strict (full w roster) f (measure w (common a b) roster)
    (le-trans h (weighted-union-bound w a b roster))

data Member {A : Set} (x : A) : List A → Set where
  head : {xs : List A} → Member x (x ∷ xs)
  tail : {y : A} {xs : List A} → Member x xs → Member x (y ∷ xs)
data Unique : List Nat → Set where
  empty : Unique []
  cons : {x : Nat} {xs : List Nat} → Not (Member x xs) → Unique xs → Unique (x ∷ xs)

record PositiveSelected (w : Nat → Nat) (m : Nat → Bool) (roster : List Nat) : Set where
  constructor positive
  field
    identifier : Nat
    inRoster : Member identifier roster
    marked : m identifier ≡ true
    positiveWeight : zero < w identifier
open PositiveSelected

positive-selected : (w : Nat → Nat) (m : Nat → Bool) (roster : List Nat) →
  zero < measure w m roster → PositiveSelected w m roster
positive-selected w m [] ()
positive-selected w m (x ∷ xs) h with m x in eq
... | false with positive-selected w m xs h
...   | positive y hy hm hw = positive y (tail hy) hm hw
positive-selected w m (x ∷ xs) h | true with w x in eqw
... | zero with positive-selected w m xs h
...   | positive y hy hm hw = positive y (tail hy) hm hw
positive-selected w m (x ∷ xs) h | true | suc n = positive x head eq (cast eqw (s≤ z≤))
  where
  cast : {a b : Nat} → a ≡ b → zero < b → zero < a
  cast refl p = p

and-left : {a b : Bool} → and a b ≡ true → a ≡ true
and-left {false} ()
and-left {true} p = refl
and-right : {a b : Bool} → and a b ≡ true → b ≡ true
and-right {false} ()
and-right {true} p = p

record Scope : Set where
  constructor scope
  field community epoch slot : Nat
open Scope
record Claim : Set where
  constructor claim
  field person : Nat
        atScope : Scope
        value : Nat
open Claim

record Conflict (admitted : Claim → Set) (exclusive : Nat → Scope → Set)
                (observed : List Claim) (a b : Claim) : Set where
  constructor conflict
  field
    obsA : Member a observed
    obsB : Member b observed
    admA : admitted a
    admB : admitted b
    samePerson : person a ≡ person b
    sameScope : atScope a ≡ atScope b
    declared : exclusive (person a) (atScope a)
    different : value a ≠ value b

record Inputs : Set₁ where
  field
    roster : List Nat
    weight : Nat → Nat
    a b : Nat → Bool
    f : Nat
    theScope : Scope
    low high : Nat
    admitted : Claim → Set
    exclusive : Nat → Scope → Set
    observed : List Claim
open Inputs
claimA : Inputs → Nat → Claim
claimA r x = claim x (theScope r) (low r)
claimB : Inputs → Nat → Claim
claimB r x = claim x (theScope r) (high r)

record Valid (r : Inputs) : Set where
  field
    unique : Unique (roster r)
    excess : full (weight r) (roster r) + f r <
      measure (weight r) (a r) (roster r) + measure (weight r) (b r) (roster r)
    observedA : (x : Nat) → Member x (roster r) → a r x ≡ true → Member (claimA r x) (observed r)
    observedB : (x : Nat) → Member x (roster r) → b r x ≡ true → Member (claimB r x) (observed r)
    admittedA : (x : Nat) → Member x (roster r) → a r x ≡ true → admitted r (claimA r x)
    admittedB : (x : Nat) → Member x (roster r) → b r x ≡ true → admitted r (claimB r x)
    declared : (x : Nat) → Member x (roster r) → exclusive r x (theScope r)
    different : low r ≠ high r
open Valid

record Conclusion (r : Inputs) : Set where
  field
    rosterUnique : Unique (roster r)
    commonWeight : f r < measure (weight r) (common (a r) (b r)) (roster r)
    each : (x : Nat) → Member x (roster r) → a r x ≡ true → b r x ≡ true →
      Conflict (admitted r) (exclusive r) (observed r) (claimA r x) (claimB r x)
    positiveWitness : PositiveSelected (weight r) (common (a r) (b r)) (roster r)
    positiveConflict : Conflict (admitted r) (exclusive r) (observed r)
      (claimA r (identifier positiveWitness)) (claimB r (identifier positiveWitness))
open Conclusion

commonWeightOf : (r : Inputs) → Valid r → f r < measure (weight r) (common (a r) (b r)) (roster r)
commonWeightOf r v = weighted-excess (weight r) (a r) (b r) (roster r) (f r) (excess v)

witnessAt : (r : Inputs) → Valid r → (x : Nat) → Member x (roster r) → a r x ≡ true → b r x ≡ true →
  Conflict (admitted r) (exclusive r) (observed r) (claimA r x) (claimB r x)
witnessAt r v x hx ha hb =
  conflict (observedA v x hx ha) (observedB v x hx hb) (admittedA v x hx ha) (admittedB v x hx hb) refl refl (declared v x hx) (different v)

positiveOf : (r : Inputs) → Valid r → PositiveSelected (weight r) (common (a r) (b r)) (roster r)
positiveOf r v = positive-selected (weight r) (common (a r) (b r)) (roster r)
    (le-trans (s≤ z≤) (commonWeightOf r v))

conditional-witnesses : (r : Inputs) → Valid r → Conclusion r
rosterUnique (conditional-witnesses r v) = unique v
commonWeight (conditional-witnesses r v) = commonWeightOf r v
each (conditional-witnesses r v) = witnessAt r v
positiveWitness (conditional-witnesses r v) = positiveOf r v
positiveConflict (conditional-witnesses r v) =
  witnessAt r v (identifier p) (inRoster p)
    (and-left {a = a r (identifier p)} {b = b r (identifier p)} (marked p))
    (and-right {a = a r (identifier p)} {b = b r (identifier p)} (marked p))
  where p = positiveOf r v

record Both (A B : Set) : Set where
  constructor both
  field first : A
        second : B
-- Independent conditional packages; no cross-community pooling.
bilateral : (l r : Inputs) → community (theScope l) ≠ community (theScope r) →
  Valid l → Valid r → Both (Conclusion l) (Conclusion r)
bilateral l r distinct vl vr = both (conditional-witnesses l vl) (conditional-witnesses r vr)

toyA toyB : Nat → Bool
toyA zero = true
toyA (suc _) = false
toyB (suc zero) = true
toyB _ = false
equal-threshold : measure (λ _ → 1) toyA (0 ∷ 1 ∷ []) + measure (λ _ → 1) toyB (0 ∷ 1 ∷ []) ≡ full (λ _ → 1) (0 ∷ 1 ∷ [])
equal-threshold = refl
zero-common : measure (λ _ → 1) (common toyA toyB) (0 ∷ 1 ∷ []) ≡ zero
zero-common = refl

claimLeft claimOtherScope : Claim
claimLeft = claim 7 (scope 1 0 0) 0
claimOtherScope = claim 7 (scope 2 0 0) 1
data Unit : Set where tt : Unit
claimAdmitted : Claim → Set
claimAdmitted _ = Unit
claimExclusive : Nat → Scope → Set
claimExclusive _ _ = Unit
absent-exact-scope : Not (Conflict claimAdmitted claimExclusive (claimLeft ∷ claimOtherScope ∷ []) claimLeft claimOtherScope)
absent-exact-scope c with Conflict.sameScope c
... | ()
