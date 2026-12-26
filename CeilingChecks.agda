{-# OPTIONS --safe #-}
module CeilingChecks where
open import Data.Nat using (ℕ; suc; _+_; _*_; _≤_; _<_; s≤s)
open import Data.Nat.Properties using (+-comm; *-comm; +-mono-≤; +-cancelʳ-≤; *-monoˡ-≤; ≤-refl)
open import Data.Nat.DivMod using (_/_; _%_; m≡m%n+[m/n]*n; m%n<n; m<n*o⇒m/o<n)
open import Data.Product using (_×_; _,_)
open import Relation.Binary.PropositionalEquality using (_≡_; cong; sym; subst; subst₂)
open import ArithmeticCore using (twoThirds; threeQuarters; nineTenths)

strip : ∀ {m n} → suc m ≤ suc n → m ≤ n
strip (s≤s h) = h

ceil-forward : ∀ p m v → ((m + p) / suc p) ≤ v → m ≤ suc p * v
ceil-forward p m v h = subst (m ≤_) (*-comm v (suc p)) (+-cancelʳ-≤ p m (v * suc p) adjusted)
  where
  numerator : ℕ
  numerator = m + p
  bound : numerator % suc p + (numerator / suc p) * suc p ≤ p + v * suc p
  bound = +-mono-≤ (strip (m%n<n numerator (suc p))) (*-monoˡ-≤ (suc p) h)
  adjusted : m + p ≤ (v * suc p) + p
  adjusted = subst₂ _≤_ (sym (m≡m%n+[m/n]*n numerator (suc p))) (+-comm p (v * suc p)) bound

ceil-backward : ∀ p m v → m ≤ suc p * v → (m + p) / suc p ≤ v
ceil-backward p m v h = strip (m<n*o⇒m/o<n {n = suc v} {o = suc p} bound)
  where
  b : m + p ≤ v * suc p + p
  b = +-mono-≤ (subst (m ≤_) (*-comm (suc p) v) h) ≤-refl
  bound : m + p < suc v * suc p
  bound = subst (suc (m + p) ≤_) (cong suc (+-comm (v * suc p) p)) (s≤s b)

two-thirds-rule : ∀ n v → (twoThirds n ≤ v → 2 * n ≤ 3 * v) × (2 * n ≤ 3 * v → twoThirds n ≤ v)
two-thirds-rule n v = ceil-forward 2 (2 * n) v , ceil-backward 2 (2 * n) v
three-quarters-rule : ∀ n v → (threeQuarters n ≤ v → 3 * n ≤ 4 * v) × (3 * n ≤ 4 * v → threeQuarters n ≤ v)
three-quarters-rule n v = ceil-forward 3 (3 * n) v , ceil-backward 3 (3 * n) v
nine-tenths-rule : ∀ n v → (nineTenths n ≤ v → 9 * n ≤ 10 * v) × (9 * n ≤ 10 * v → nineTenths n ≤ v)
nine-tenths-rule n v = ceil-forward 9 (9 * n) v , ceil-backward 9 (9 * n) v
