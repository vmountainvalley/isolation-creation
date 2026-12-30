{-# OPTIONS --safe #-}
module WeightedD2 where
open import Agda.Builtin.Nat using (Nat; zero; suc; _+_)
open import Agda.Builtin.Bool using (Bool; true; false)
open import Agda.Builtin.List using (List; []; _∷_)
open import Agda.Builtin.Equality using (_≡_; refl)
-- Pure finite abstract ID rows and natural weights. No actual identity,
-- dishonest behavior, authentication or protocol claims.
data Empty : Set where
Not : Set → Set
Not A = A → Empty
record Both (A B : Set) : Set where
  constructor both
  field fst : A
        snd : B
open Both
data Either (A B : Set) : Set where
  left : A → Either A B
  right : B → Either A B
record Iff (A B : Set) : Set where
  constructor iff
  field forward : A → B
        backward : B → A
open Iff
absurd : {A : Set} → Empty → A
absurd ()
sym : {A : Set} {x y : A} → x ≡ y → y ≡ x
sym refl = refl
trans : {A : Set} {x y z : A} → x ≡ y → y ≡ z → x ≡ z
trans refl q = q
cong : {A B : Set} (f : A → B) {x y : A} → x ≡ y → f x ≡ f y
cong f refl = refl
false-not-true : Not (false ≡ true)
false-not-true ()
data Dec (A : Set) : Set where
  yes : A → Dec A
  no : Not A → Dec A
nat-dec : (x y : Nat) → Dec (x ≡ y)
nat-dec zero zero = yes refl
nat-dec zero (suc y) = no (λ ())
nat-dec (suc x) zero = no (λ ())
nat-dec (suc x) (suc y) with nat-dec x y
... | yes refl = yes refl
... | no nq = no (λ { refl → nq refl })
data Member (x : Nat) : List Nat → Set where
  here : {xs : List Nat} → Member x (x ∷ xs)
  there : {y : Nat} {xs : List Nat} → Member x xs → Member x (y ∷ xs)
member-dec : (x : Nat) (xs : List Nat) → Dec (Member x xs)
member-dec x [] = no (λ ())
member-dec x (y ∷ ys) with nat-dec x y
... | yes refl = yes here
... | no neq with member-dec x ys
...   | yes p = yes (there p)
...   | no np = no (λ { here → neq refl ; (there p) → np p })
mark : List Nat → Nat → Bool
mark raw s with member-dec s raw
... | yes p = true
... | no np = false
mark-sound : (raw : List Nat) (s : Nat) → mark raw s ≡ true → Member s raw
mark-sound raw s p with member-dec s raw
... | yes q = q
... | no nq = absurd (false-not-true p)
mark-complete : (raw : List Nat) (s : Nat) → Member s raw → mark raw s ≡ true
mark-complete raw s p with member-dec s raw
... | yes q = refl
... | no nq = absurd (nq p)

filter : (Nat → Bool) → List Nat → List Nat
filter p [] = []
filter p (x ∷ xs) with p x
... | true = x ∷ filter p xs
... | false = filter p xs
lift-filter-tail : {p : Nat → Bool} {s x : Nat} {xs : List Nat} →
  Both (Member s xs) (p s ≡ true) → Both (Member s (x ∷ xs)) (p s ≡ true)
lift-filter-tail (both h m) = both (there h) m
filter-sound : (p : Nat → Bool) (xs : List Nat) {s : Nat} → Member s (filter p xs) →
  Both (Member s xs) (p s ≡ true)
filter-sound p [] ()
filter-sound p (x ∷ xs) mem with p x in px
... | false = lift-filter-tail {p = p} (filter-sound p xs mem)
... | true with mem
...   | here = both here px
...   | there m = lift-filter-tail {p = p} (filter-sound p xs m)
filter-complete : (p : Nat → Bool) {xs : List Nat} {s : Nat} → Member s xs → p s ≡ true →
  Member s (filter p xs)
filter-complete p {s = s} here h rewrite h = here
filter-complete p (there {y = y} mem) h with p y
... | true = there (filter-complete p mem h)
... | false = filter-complete p mem h

data Unique : List Nat → Set where
  empty : Unique []
  cons : {x : Nat} {xs : List Nat} → Not (Member x xs) → Unique xs → Unique (x ∷ xs)
filter-unique : (p : Nat → Bool) (xs : List Nat) → Unique xs → Unique (filter p xs)
filter-unique p [] empty = empty
filter-unique p (x ∷ xs) (cons absent u) with p x
... | false = filter-unique p xs u
... | true = cons (λ m → absent (fst (filter-sound p xs m))) (filter-unique p xs u)

normalize : List Nat → List Nat → List Nat
normalize roster raw = filter (mark raw) roster
normalizeMembership : (roster raw : List Nat) (s : Nat) →
  Iff (Member s (normalize roster raw)) (Both (Member s roster) (Member s raw))
normalizeMembership roster raw s = iff
  (λ mem → both (fst (filter-sound (mark raw) roster mem))
    (mark-sound raw s (snd (filter-sound (mark raw) roster mem))))
  (λ { (both r m) → filter-complete (mark raw) r (mark-complete raw s m) })
normalizeUnique : (roster raw : List Nat) → Unique roster → Unique (normalize roster raw)
normalizeUnique roster raw u = filter-unique (mark raw) roster u
mark-same : (a b : List Nat) (s : Nat) → Iff (Member s a) (Member s b) → mark a s ≡ mark b s
mark-same a b s eq with member-dec s a | member-dec s b
... | yes p | yes q = refl
... | no p | no q = refl
... | yes p | no q = absurd (q (forward eq p))
... | no p | yes q = absurd (p (backward eq q))
filter-cong : (p q : Nat → Bool) (xs : List Nat) →
  ({s : Nat} → Member s xs → p s ≡ q s) → filter p xs ≡ filter q xs
filter-cong p q [] eq = refl
filter-cong p q (x ∷ xs) eq with p x | q x | eq here
... | true | true | refl = cong (λ ys → x ∷ ys) (filter-cong p q xs (λ m → eq (there m)))
... | false | false | refl = filter-cong p q xs (λ m → eq (there m))
normalizeIrrelevantChanges : (roster a b : List Nat) →
  ({s : Nat} → Member s roster → Iff (Member s a) (Member s b)) →
  normalize roster a ≡ normalize roster b
normalizeIrrelevantChanges roster a b eq = filter-cong (mark a) (mark b) roster (λ {s} m → mark-same a b s (eq m))

infix 4 _≤_ _<_
data _≤_ : Nat → Nat → Set where
  z≤ : {n : Nat} → zero ≤ n
  s≤ : {m n : Nat} → m ≤ n → suc m ≤ suc n
_<_ : Nat → Nat → Set
m < n = suc m ≤ n
le-refl : (n : Nat) → n ≤ n
le-refl zero = z≤
le-refl (suc n) = s≤ (le-refl n)
le-step : {m n : Nat} → m ≤ n → m ≤ suc n
le-step z≤ = z≤
le-step (s≤ p) = s≤ (le-step p)
le-trans : {l m n : Nat} → l ≤ m → m ≤ n → l ≤ n
le-trans z≤ q = z≤
le-trans (s≤ p) (s≤ q) = s≤ (le-trans p q)
no-suc-self : {n : Nat} → Not (suc n ≤ n)
no-suc-self {zero} ()
no-suc-self {suc n} (s≤ p) = no-suc-self p
raise : (k : Nat) {m n : Nat} → m ≤ n → m ≤ k + n
raise zero p = p
raise (suc k) p = le-step (raise k p)
add-left : (k : Nat) {m n : Nat} → m ≤ n → k + m ≤ k + n
add-left zero p = p
add-left (suc k) p = s≤ (add-left k p)
weight : (Nat → Nat) → List Nat → Nat
weight w [] = zero
weight w (x ∷ xs) = w x + weight w xs
markedWeight : (Nat → Nat) → (Nat → Bool) → List Nat → Nat
markedWeight w p [] = zero
markedWeight w p (x ∷ xs) with p x
... | true = w x + markedWeight w p xs
... | false = markedWeight w p xs
weightFromFilter : (w : Nat → Nat) (p : Nat → Bool) (xs : List Nat) →
  weight w (filter p xs) ≡ markedWeight w p xs
weightFromFilter w p [] = refl
weightFromFilter w p (x ∷ xs) with p x
... | false = weightFromFilter w p xs
... | true = cong (λ k → w x + k) (weightFromFilter w p xs)
and : Bool → Bool → Bool
and true b = b
and false b = false
and-true : {a b : Bool} → and a b ≡ true → Both (a ≡ true) (b ≡ true)
and-true {true} {true} refl = both refl refl
and-true {true} {false} ()
and-true {false} {b} ()
commonMark : List Nat → List Nat → Nat → Bool
commonMark a b s = and (mark a s) (mark b s)

positive-from-suc : {k n : Nat} → k ≡ suc n → zero < k
positive-from-suc refl = s≤ z≤
record Positive (roster : List Nat) (w : Nat → Nat) (c D : Nat → Bool) : Set where
  constructor positive
  field memberID : Nat
        inRoster : Member memberID roster
        common : c memberID ≡ true
        notBad : D memberID ≡ false
        positiveWeight : zero < w memberID
positiveOrCovered : (roster : List Nat) (w : Nat → Nat) (c D : Nat → Bool) →
  Either (Positive roster w c D) (markedWeight w c roster ≤ markedWeight w D roster)
positiveOrCovered [] w c D = right z≤
positiveOrCovered (x ∷ xs) w c D with positiveOrCovered xs w c D
... | left (positive s m cm dm pos) = left (positive s (there m) cm dm pos)
... | right bound with c x in cx | D x in dx
...   | false | false = right bound
...   | false | true = right (raise (w x) bound)
...   | true | true = right (add-left (w x) bound)
...   | true | false with w x in wx
...     | zero = right bound
...     | suc n = left (positive x here cx dx (positive-from-suc wx))

record HonestIntersection (roster a b : List Nat) (w : Nat → Nat) (D : Nat → Bool) : Set where
  constructor honest
  field uniqueA : Unique (normalize roster a)
        uniqueB : Unique (normalize roster b)
        memberID : Nat
        inRoster : Member memberID roster
        inA : Member memberID a
        inB : Member memberID b
        notBad : D memberID ≡ false
        positiveWeight : zero < w memberID
weightedHonestIntersection : (roster a b : List Nat) (w : Nat → Nat) (D : Nat → Bool) →
  Unique roster → (f : Nat) → f < markedWeight w (commonMark a b) roster →
  markedWeight w D roster ≤ f → HonestIntersection roster a b w D
weightedHonestIntersection roster a b w D unique f excess badBound with positiveOrCovered roster w (commonMark a b) D
... | left (positive s mem cm dm pos) =
  honest (normalizeUnique roster a unique) (normalizeUnique roster b unique) s mem
    (mark-sound a s (fst (and-true {a = mark a s} {b = mark b s} cm)))
    (mark-sound b s (snd (and-true {a = mark a s} {b = mark b s} cm))) dm pos
... | right bound with no-suc-self (le-trans excess (le-trans bound badBound))
...   | ()

sampleRoster sampleA sampleB : List Nat
sampleRoster = 1 ∷ 2 ∷ 3 ∷ []
sampleA = 1 ∷ 2 ∷ 2 ∷ 99 ∷ []
sampleB = 2 ∷ 1 ∷ 1 ∷ 99 ∷ []
sampleWeight : Nat → Nat
sampleWeight s with nat-dec s 2
... | yes p = 5
... | no np with nat-dec s 99
...   | yes q = 100
...   | no nq = zero
sampleBad : Nat → Bool
sampleBad s with nat-dec s 2
... | yes p = true
... | no np = false
normalizedExample : Both (normalize sampleRoster sampleA ≡ 1 ∷ 2 ∷ [])
  (normalize sampleRoster sampleB ≡ 1 ∷ 2 ∷ [])
normalizedExample = both refl refl
droppedBoundExample : Both (markedWeight sampleWeight (commonMark sampleA sampleB) sampleRoster ≡ 5)
  (Both (4 < markedWeight sampleWeight (commonMark sampleA sampleB) sampleRoster)
    (markedWeight sampleWeight sampleBad sampleRoster ≡ 5))
droppedBoundExample = both refl (both (le-refl 5) refl)
noPositiveHonestInExample : Not (Positive sampleRoster sampleWeight (commonMark sampleA sampleB) sampleBad)
noPositiveHonestInExample (positive s here cm dm ())
noPositiveHonestInExample (positive s (there here) cm () pos)
noPositiveHonestInExample (positive s (there (there here)) () dm pos)
