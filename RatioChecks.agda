{-# OPTIONS --safe #-}
module RatioChecks where
open import Data.Nat using (ℕ; _*_; _≤_; z≤n; s≤s)
open import Data.Nat.Properties using (*-assoc; *-comm; *-monoˡ-≤; *-monoʳ-≤; *-cancelˡ-≤; ≤-trans; ≤-refl)
open import Data.Product using (_×_; _,_; proj₁; proj₂)
open import Relation.Binary.PropositionalEquality using (_≡_; trans; sym; cong; subst; subst₂)
open import ArithmeticCore using (twoThirds; threeQuarters; nineTenths)
open import CeilingChecks using (two-thirds-rule; three-quarters-rule; nine-tenths-rule)

swap-first : ∀ a b c → (a * b) * c ≡ b * (a * c)
swap-first a b c = trans (cong (_* c) (*-comm a b)) (*-assoc b a c)

ratio : ∀ p d q e n v → p * e ≤ q * d → q * n ≤ e * v → e * (p * n) ≤ e * (d * v)
ratio p d q e n v h₁ h₂ = ≤-trans first second
  where
  first : e * (p * n) ≤ d * (q * n)
  first = subst₂ _≤_ (swap-first p e n) (swap-first q d n) (*-monoˡ-≤ n h₁)
  second : d * (q * n) ≤ e * (d * v)
  second = subst (d * (q * n) ≤_) (trans (sym (*-assoc d e v)) (swap-first d e v)) (*-monoʳ-≤ d h₂)

threshold-order : ∀ n → (twoThirds n ≤ threeQuarters n) × (threeQuarters n ≤ nineTenths n)
threshold-order n = p , q
  where
  p : twoThirds n ≤ threeQuarters n
  p = proj₂ (two-thirds-rule n (threeQuarters n)) (*-cancelˡ-≤ 4 (ratio 2 3 3 4 n (threeQuarters n) (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (z≤n))))))))) (proj₁ (three-quarters-rule n (threeQuarters n)) ≤-refl)))
  q : threeQuarters n ≤ nineTenths n
  q = proj₂ (three-quarters-rule n (nineTenths n)) (*-cancelˡ-≤ 10 (ratio 3 4 9 10 n (nineTenths n) (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (s≤s (z≤n))))))))))))))))))))))))))))))) (proj₁ (nine-tenths-rule n (nineTenths n)) ≤-refl)))

bilateral-threshold : ∀ nA nB vA vB → (((threeQuarters nA ≤ vA) × (threeQuarters nB ≤ vB)) → ((3 * nA ≤ 4 * vA) × (3 * nB ≤ 4 * vB))) × (((3 * nA ≤ 4 * vA) × (3 * nB ≤ 4 * vB)) → ((threeQuarters nA ≤ vA) × (threeQuarters nB ≤ vB)))
bilateral-threshold nA nB vA vB = (λ { (a , b) → proj₁ (three-quarters-rule nA vA) a , proj₁ (three-quarters-rule nB vB) b }) , (λ { (a , b) → proj₂ (three-quarters-rule nA vA) a , proj₂ (three-quarters-rule nB vB) b })
