{-# OPTIONS --safe #-}
module C1 where
open import Agda.Builtin.Nat using (Nat; zero; suc; _+_)
open import Agda.Builtin.Bool using (Bool; true; false)
open import Agda.Builtin.List using (List; []; _∷_)
open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Maybe using (Maybe; just; nothing)
open import Agda.Builtin.Sigma using (Σ; _,_; fst; snd)
import WeightedBilateral as W
import WeightedD2 as D
open W using (_≤_; _<_; z≤; s≤; le-refl; le-trans; weaken; add-le; measure; full; Member; head; tail; cong; sym; trans)
open D using (Empty; Not; absurd; Dec; yes; no; Both; both; Iff; iff; nat-dec; Unique)
open Both renaming (fst to first; snd to second)
open Iff
infix 4 _≠_
_≠_ : {A : Set} → A → A → Set
x ≠ y = Not (x ≡ y)
subst : {A : Set} (P : A → Set) {x y : A} → x ≡ y → P x → P y
subst P refl px = px
-- Pure finite typed mathematical records. No execution, real signatures or fault classification.
infixr 5 _×_
_×_ : Set → Set → Set
A × B = Both A B
record Pair : Set where
  constructor pair
  field j val : Nat

data Vote : Set where
  prepare : Nat → Nat → Nat → Maybe Pair → Vote
  commit : Nat → Nat → Nat → Vote
record Cert : Set where
  constructor cert
  field value view : Nat
        voters : List Nat
open Cert
record Observation : Set where
  constructor obs
  field votes : List Vote
        preps commits : List Cert
open Observation

decLe : (a b : Nat) → Dec (a ≤ b)
decLe zero b = yes z≤
decLe (suc a) zero = no (λ ())
decLe (suc a) (suc b) with decLe a b
... | yes p = yes (s≤ p)
... | no n = no (λ { (s≤ p) → n p })
notLeGreater : {a b : Nat} → Not (a ≤ b) → b < a
notLeGreater {zero} n = absurd (n z≤)
notLeGreater {suc a} {zero} n = s≤ z≤
notLeGreater {suc a} {suc b} n = s≤ (notLeGreater (λ p → n (s≤ p)))
leNeStrict : {a b : Nat} → a ≤ b → a ≠ b → a < b
leNeStrict {zero} {zero} p n = absurd (n refl)
leNeStrict {zero} {suc b} p n = s≤ z≤
leNeStrict {suc a} {suc b} (s≤ p) n = s≤ (leNeStrict p (λ e → n (cong suc e)))
noStrictSelf : {a : Nat} → Not (a < a)
noStrictSelf {zero} ()
noStrictSelf {suc a} (s≤ p) = noStrictSelf p

weight : (Nat → Nat) → List Nat → List Nat → Nat
weight w R S = measure w (D.mark S) R
intersectIds : List Nat → List Nat → List Nat → List Nat
intersectIds R A B = D.filter (D.commonMark A B) R
RosterSubset : List Nat → List Nat → Set
RosterSubset R S = Unique S × ({p : Nat} → D.Member p S → D.Member p R)

intersectIds-member : (R A B : List Nat) (p : Nat) → Iff (D.Member p (intersectIds R A B)) (D.Member p R × (D.Member p A × D.Member p B))
intersectIds-member R A B p = iff forward' backward'
  where
  forward' : D.Member p (intersectIds R A B) → D.Member p R × (D.Member p A × D.Member p B)
  forward' m with D.filter-sound (D.commonMark A B) R m
  ... | both r mark with D.and-true {a = D.mark A p} {b = D.mark B p} mark
  ...   | both a b = both r (both (D.mark-sound A p a) (D.mark-sound B p b))
  backward' : D.Member p R × (D.Member p A × D.Member p B) → D.Member p (intersectIds R A B)
  backward' (both r (both a b)) = D.filter-complete (D.commonMark A B) r lemma
    where
    lemma : D.commonMark A B p ≡ true
    lemma rewrite D.mark-complete A p a | D.mark-complete B p b = refl
intersectIds-unique : (R A B : List Nat) → Unique R → Unique (intersectIds R A B)
intersectIds-unique R A B = D.filter-unique (D.commonMark A B) R
measure-congr : (R : List Nat) (w : Nat → Nat) (A B : Nat → Bool) →
  ({p : Nat} → D.Member p R → A p ≡ B p) → measure w A R ≡ measure w B R
measure-congr [] w A B h = refl
measure-congr (p ∷ R) w A B h rewrite h {p} D.here |
  measure-congr R w A B (λ m → h (D.there m)) = refl
measure-intersection-bound : (R : List Nat) (w : Nat → Nat) (A B : Nat → Bool) →
  measure w A R + measure w B R ≤ full w R + measure w (W.common A B) R
measure-intersection-bound R w A B = W.weighted-union-bound w A B R
common-eq : (a b : Bool) → D.and a b ≡ W.and a b
common-eq true b = refl
common-eq false b = refl
intersectIds-weight : (R A B : List Nat) (w : Nat → Nat) →
  weight w R (intersectIds R A B) ≡ measure w (W.common (D.mark A) (D.mark B)) R
intersectIds-weight R A B w = measure-congr R w (D.mark (intersectIds R A B)) (W.common (D.mark A) (D.mark B)) lemma
  where
  lemma : {p : Nat} → D.Member p R → D.mark (intersectIds R A B) p ≡ W.common (D.mark A) (D.mark B) p
  lemma {p} r with D.member-dec p (intersectIds R A B) | D.member-dec p A | D.member-dec p B
  ... | yes s | yes a | yes b = refl
  ... | yes s | yes a | no b = absurd (b (second (second (forward (intersectIds-member R A B p) s))))
  ... | yes s | no a | _ = absurd (a (first (second (forward (intersectIds-member R A B p) s))))
  ... | no s | yes a | yes b = absurd (s (backward (intersectIds-member R A B p) (both r (both a b))))
  ... | no s | yes a | no b = refl
  ... | no s | no a | _ = refl
weighted-intersectIds : (R A B : List Nat) (w : Nat → Nat) (Q F : Nat) →
  full w R + F < Q + Q → Q ≤ weight w R A → Q ≤ weight w R B → F < weight w R (intersectIds R A B)
weighted-intersectIds R A B w Q F h ha hb rewrite intersectIds-weight R A B w =
  W.weighted-excess w (D.mark A) (D.mark B) R F (le-trans h (add-le ha hb))

measure-filter-sum : (R : List Nat) (w : Nat → Nat) (p : Nat → Bool) → measure w p R ≡ D.weight w (D.filter p R)
measure-filter-sum [] w p = refl
measure-filter-sum (x ∷ xs) w p with p x
... | true = cong (λ n → w x + n) (measure-filter-sum xs w p)
... | false = measure-filter-sum xs w p
total-sum : (R : List Nat) (w : Nat → Nat) → full w R ≡ D.weight w R
total-sum [] w = refl
total-sum (x ∷ xs) w = cong (λ n → w x + n) (total-sum xs w)

record PrepValid (R : List Nat) (w : Nat → Nat) (Q : Nat) (O : Observation) (c : Cert) : Set where
  constructor prepValid
  field subsetP : RosterSubset R (voters c)
        weightP : Q ≤ weight w R (voters c)
        supportsP : {p : Nat} → D.Member p (voters c) → Σ (Maybe Pair) (λ x → Member (prepare p (value c) (view c) x) (votes O))
open PrepValid
record Backing (R : List Nat) (w : Nat → Nat) (Q : Nat) (O : Observation) (v r : Nat) : Set where
  constructor backing
  field bcert : Cert
        bmember : Member bcert (preps O)
        bvalid : PrepValid R w Q O bcert
        bvalue : value bcert ≡ v
        bview : view bcert ≡ r
open Backing
record CommitValid (R : List Nat) (w : Nat → Nat) (Q : Nat) (O : Observation) (c : Cert) : Set where
  constructor commitValid
  field subsetC : RosterSubset R (voters c)
        weightC : Q ≤ weight w R (voters c)
        supportsC : {p : Nat} → D.Member p (voters c) → Member (commit p (value c) (view c)) (votes O)
        backedC : Backing R w Q O (value c) (view c)
open CommitValid
record Valid (R : List Nat) (w : Nat → Nat) (Q : Nat) (O : Observation) : Set where
  constructor valid
  field allPreps : {c : Cert} → Member c (preps O) → PrepValid R w Q O c
        allCommits : {c : Cert} → Member c (commits O) → CommitValid R w Q O c
        closure : {p v r j val : Nat} → Member (prepare p v r (just (pair j val))) (votes O) → Backing R w Q O val j
open Valid
InInterval : Nat → Nat → Nat → Maybe Pair → Set
InInterval r s v q = Σ Nat (λ j → (q ≡ just (pair j v)) × ((r < j) × (j < s)))
data Slashable (O : Observation) (p : Nat) : Set where
  s1pp : {v v' r : Nat} {j j' : Maybe Pair} → v ≠ v' → Member (prepare p v r j) (votes O) → Member (prepare p v' r j') (votes O) → Slashable O p
  s1cc : {v v' r : Nat} → v ≠ v' → Member (commit p v r) (votes O) → Member (commit p v' r) (votes O) → Slashable O p
  s1cp : {v v' r : Nat} {j : Maybe Pair} → v ≠ v' → Member (commit p v r) (votes O) → Member (prepare p v' r j) (votes O) → Slashable O p
  s2 : {v v' r s : Nat} {j : Maybe Pair} → v ≠ v' → r < s → Not (InInterval r s v' j) → Member (commit p v r) (votes O) → Member (prepare p v' s j) (votes O) → Slashable O p
record Included (O O' : Observation) : Set where
  constructor included
  field votesInc : {x : Vote} → Member x (votes O) → Member x (votes O')
        prepsInc : {x : Cert} → Member x (preps O) → Member x (preps O')
        commitsInc : {x : Cert} → Member x (commits O) → Member x (commits O')
open Included
open-world-monotonicity : {O O' : Observation} {p : Nat} → Included O O' → Slashable O p → Slashable O' p
open-world-monotonicity i (s1pp n a b) = s1pp n (votesInc i a) (votesInc i b)
open-world-monotonicity i (s1cc n a b) = s1cc n (votesInc i a) (votesInc i b)
open-world-monotonicity i (s1cp n a b) = s1cp n (votesInc i a) (votesInc i b)
open-world-monotonicity i (s2 n h j a b) = s2 n h j (votesInc i a) (votesInc i b)
Qualifies : Cert → Cert → Set
Qualifies a b = (value a ≠ value b) × (view a < view b)
qual-dec : (a b : Cert) → Dec (Qualifies a b)
qual-dec a b with nat-dec (value a) (value b) | decLe (suc (view a)) (view b)
... | yes e | _ = no (λ h → first h e)
... | no n | yes p = yes (both n p)
... | no n | no p = no (λ h → p (second h))
record Candidate (a : Cert) (cs : List Cert) : Set where
  constructor candidate
  field chosen : Cert
        member : Member chosen cs
        qualifies : Qualifies a chosen
open Candidate
candidate-dec : (a : Cert) (cs : List Cert) → Dec (Candidate a cs)
candidate-dec a [] = no (λ { (candidate c () q) })
candidate-dec a (c ∷ cs) with qual-dec a c | candidate-dec a cs
... | yes p | _ = yes (candidate c head p)
... | no n | yes (candidate b m q) = yes (candidate b (tail m) q)
... | no n | no h = no (λ { (candidate .c head q) → n q ; (candidate b (tail m) q) → h (candidate b m q) })
record Least (a : Cert) (cs : List Cert) : Set where
  constructor least
  field cmin : Cert
        mmin : Member cmin cs
        qmin : Qualifies a cmin
        minimal : {b : Cert} → Member b cs → Qualifies a b → view cmin ≤ view b
open Least
least-incompatible : (a : Cert) (cs : List Cert) → Candidate a cs → Least a cs
least-incompatible a [] (candidate c () q)
least-incompatible a (x ∷ xs) h with candidate-dec a xs | qual-dec a x
... | no nt | no nh with h
...   | candidate .x head q = absurd (nh q)
...   | candidate c (tail m) q = absurd (nt (candidate c m q))
least-incompatible a (x ∷ xs) h | no nt | yes hx =
  least x head hx (λ { head q → le-refl (view x) ; (tail m) q → absurd (nt (candidate _ m q)) })
least-incompatible a (x ∷ xs) h | yes ht | no nh with least-incompatible a xs ht
... | least c m q low = least c (tail m) q (λ { head q' → absurd (nh q') ; (tail n) q' → low n q' })
least-incompatible a (x ∷ xs) h | yes ht | yes hx with least-incompatible a xs ht
... | least c m q low with decLe (view x) (view c)
...   | yes hle = least x head hx (λ { head q' → le-refl (view x) ; (tail n) q' → le-trans hle (low n q') })
...   | no hle = least c (tail m) q (λ { head q' → weaken-lower (notLeGreater hle) ; (tail n) q' → low n q' })
  where
  weaken-lower : {a b : Nat} → a < b → a ≤ b
  weaken-lower {zero} h = z≤
  weaken-lower {suc a} {suc b} (s≤ h) = s≤ (weaken-lower h)

qualify-backing : (a b : Cert) {v r : Nat} → value b ≡ v → view b ≡ r →
  value a ≠ v → view a < r → Qualifies a b
qualify-backing a b ev er n l = both (λ e → n (trans e ev)) (subst (λ k → view a < k) (sym er) l)

cross-view-pair : {R : List Nat} {w : Nat → Nat} {Q : Nat} {O : Observation} {a c : Cert} →
  Valid R w Q O → CommitValid R w Q O a → PrepValid R w Q O c → Qualifies a c →
  ({b : Cert} → Member b (preps O) → Qualifies a b → view c ≤ view b) →
  {p : Nat} → D.Member p (voters a) → D.Member p (voters c) → Slashable O p
cross-view-pair {O = O} {a = a} {c = c} vo va vc q low {p} ma mc with supportsP vc mc
... | j , mv = s2 (first q) (second q) noInterval (supportsC va ma) mv
  where
  noInterval : Not (InInterval (view a) (view c) (value c) j)
  noInterval (k , both eq (both lo hi)) with closure vo (subst (λ x → Member (prepare p (value c) (view c) x) (votes O)) eq mv)
  ... | backing b hb vb ev er =
    noStrictSelf (le-trans hi (subst (λ n → view c ≤ n) er (low hb (qualify-backing a b ev er (first q) lo))))

record CulpritSet (R : List Nat) (w : Nat → Nat) (F : Nat) (O : Observation) : Set where
  constructor culprits
  field ids : List Nat
        subset : RosterSubset R ids
        excess : F < weight w R ids
        witnesses : {p : Nat} → D.Member p ids → Slashable O p
open CulpritSet
intersectIds-subset : (R A B : List Nat) → Unique R → RosterSubset R (intersectIds R A B)
intersectIds-subset R A B u = both (intersectIds-unique R A B u) (λ {p} m → first (forward (intersectIds-member R A B p) m))
ordered-accountability : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {O : Observation} {a b : Cert} →
  Unique R → full w R + F < Q + Q → Valid R w Q O → Member a (commits O) → Member b (commits O) →
  value a ≠ value b → view a ≤ view b → CulpritSet R w F O
ordered-accountability {R} {w} {Q} {F} {O} {a} {b} u hw vo ha hb hd ho with nat-dec (view a) (view b)
... | yes eq = culprits (intersectIds R (voters a) (voters b)) (intersectIds-subset R (voters a) (voters b) u)
  (weighted-intersectIds R (voters a) (voters b) w Q F hw (weightC va) (weightC vb)) witness
  where
  va = allCommits vo ha
  vb = allCommits vo hb
  toSame : {p : Nat} → Member (commit p (value b) (view b)) (votes O) → Member (commit p (value b) (view a)) (votes O)
  toSame m rewrite eq = m
  witness : {p : Nat} → D.Member p (intersectIds R (voters a) (voters b)) → Slashable O p
  witness {p} m with forward (intersectIds-member R (voters a) (voters b) p) m
  ... | both _ (both ma mb) = s1cc hd (supportsC va ma) (toSame (supportsC vb mb))
... | no ne with backedC (allCommits vo hb)
...   | backing bc bm bv be br with least-incompatible a (preps O) (candidate bc bm (qualify-backing a bc be br hd (leNeStrict ho ne)))
...     | least c cm cq low = culprits (intersectIds R (voters a) (voters c)) (intersectIds-subset R (voters a) (voters c) u)
  (weighted-intersectIds R (voters a) (voters c) w Q F hw (weightC va) (weightP vc)) witness
  where
  va = allCommits vo ha
  vc = allPreps vo cm
  witness : {p : Nat} → D.Member p (intersectIds R (voters a) (voters c)) → Slashable O p
  witness {p} m with forward (intersectIds-member R (voters a) (voters c) p) m
  ... | both _ (both ma mc) = cross-view-pair vo va vc cq low ma mc
weighted-two-record-accountability : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {O : Observation} {a b : Cert} →
  Unique R → full w R + F < Q + Q → Valid R w Q O → Member a (commits O) → Member b (commits O) →
  value a ≠ value b → CulpritSet R w F O
weighted-two-record-accountability {a = a} {b = b} u hw vo ha hb hd with decLe (view a) (view b)
... | yes le = ordered-accountability u hw vo ha hb hd le
... | no n = ordered-accountability u hw vo hb ha (λ e → hd (sym e)) (strict-to-le (notLeGreater n))
  where
  strict-to-le : {a b : Nat} → a < b → a ≤ b
  strict-to-le {zero} h = z≤
  strict-to-le {suc a} {suc b} (s≤ h) = s≤ (strict-to-le h)
safety-under-pair-weight-bound : {R : List Nat} {w : Nat → Nat} {Q F : Nat} {O : Observation} {a b : Cert} →
  Unique R → full w R + F < Q + Q → Valid R w Q O → Member a (commits O) → Member b (commits O) →
  ((S : List Nat) → RosterSubset R S → ({p : Nat} → D.Member p S → Slashable O p) → weight w R S ≤ F) →
  value a ≡ value b
safety-under-pair-weight-bound {a = a} {b = b} u hw vo ha hb bound with nat-dec (value a) (value b)
... | yes e = e
... | no n with weighted-two-record-accountability u hw vo ha hb n
...   | culprits S sub ex ws = absurd (noStrictSelf (le-trans ex (bound S sub ws)))

-- Actual membership-extensional sum over distinct subsets, independent of order.
notMark : Nat → Nat → Bool
notMark x p with nat-dec p x
... | yes e = false
... | no n = true
notMark-sound : (x p : Nat) → notMark x p ≡ true → p ≠ x
notMark-sound x p h with nat-dec p x
... | yes e = absurd (D.false-not-true h)
... | no n = n
notMark-complete : (x p : Nat) → p ≠ x → notMark x p ≡ true
notMark-complete x p n with nat-dec p x
... | yes e = absurd (n e)
... | no q = refl
remove : Nat → List Nat → List Nat
remove x = D.filter (notMark x)
remove-member : (x p : Nat) (B : List Nat) → Iff (D.Member p (remove x B)) (D.Member p B × (p ≠ x))
remove-member x p B = iff (λ m → both
  (first (D.filter-sound (notMark x) B m))
  (notMark-sound x p (second (D.filter-sound (notMark x) B m))))
  (λ { (both m n) → D.filter-complete (notMark x) m (notMark-complete x p n) })
filter-all : (B : List Nat) (f : Nat → Bool) → ({p : Nat} → D.Member p B → f p ≡ true) → D.filter f B ≡ B
filter-all [] f h = refl
filter-all (p ∷ ps) f h rewrite h {p} D.here | filter-all ps f (λ m → h (D.there m)) = refl
remove-absent : (x : Nat) (B : List Nat) → Not (D.Member x B) → remove x B ≡ B
remove-absent x B n = filter-all B (notMark x)
  (λ {p} m → notMark-complete x p (λ { refl → n m }))
member-drop : {p x : Nat} {xs : List Nat} → p ≠ x → D.Member p (x ∷ xs) → D.Member p xs
member-drop n D.here = absurd (n refl)
member-drop n (D.there m) = m
sum-remove : (x : Nat) (B : List Nat) (w : Nat → Nat) → Unique B → D.Member x B →
  D.weight w B ≡ w x + D.weight w (remove x B)
sum-remove x [] w u ()
sum-remove x (y ∷ ys) w (D.cons absent u) m with nat-dec y x
... | yes refl rewrite remove-absent x ys absent = refl
... | no ne rewrite sum-remove x ys w u (member-drop (λ e → ne (sym e)) m) =
  W.plus-swap (w y) (w x) (D.weight w (remove x ys))
sum-unique-extensional : (A B : List Nat) (w : Nat → Nat) → Unique A → Unique B →
  ({p : Nat} → Iff (D.Member p A) (D.Member p B)) → D.weight w A ≡ D.weight w B
sum-unique-extensional [] [] w D.empty D.empty eq = refl
sum-unique-extensional [] (y ∷ ys) w D.empty ub eq with backward (eq {y}) D.here
... | ()
sum-unique-extensional (x ∷ xs) B w (D.cons absent u) ub eq =
  trans (cong (λ n → w x + n) (sum-unique-extensional xs (remove x B) w u
    (D.filter-unique (notMark x) B ub) eq-tail))
    (sym (sum-remove x B w ub (forward (eq {x}) D.here)))
  where
  eq-tail : {p : Nat} → Iff (D.Member p xs) (D.Member p (remove x B))
  eq-tail {p} = iff
    (λ m → backward (remove-member x p B) (both (forward (eq {p}) (D.there m)) (λ { refl → absent m })))
    (λ m → let bm = forward (remove-member x p B) m in
      member-drop (second bm) (backward (eq {p}) (first bm)))
weight-distinct-sum : (R S : List Nat) (w : Nat → Nat) → Unique R → RosterSubset R S →
  weight w R S ≡ D.weight w S
weight-distinct-sum R S w u (both us sub) = trans (measure-filter-sum R w (D.mark S))
  (sum-unique-extensional (D.normalize R S) S w (D.normalizeUnique R S u) us
    (λ {p} → iff
      (λ m → second (forward (D.normalizeMembership R S p) m))
      (λ m → backward (D.normalizeMembership R S p) (both (sub m) m))))
