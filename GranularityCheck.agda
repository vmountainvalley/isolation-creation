{-# OPTIONS --safe #-}
module GranularityCheck where
open import Data.Nat using (ℕ; _*_)
open import Data.Nat.Properties using (*-assoc; *-comm; *-cancelˡ-≡)
open import Data.Nat.DivMod using (_%_)
open import Data.Nat.Divisibility using (_∣_; divides; n∣m⇒m%n≡0)
open import Data.Nat.Coprimality using (Coprime; gcd≡1⇒coprime; coprime-divisor)
open import Relation.Binary.PropositionalEquality using (_≡_; refl; trans; sym)

exact-pool-granularity : ∀ pool t → 100 * t ≡ 66 * pool → pool % 50 ≡ 0
exact-pool-granularity pool t h = n∣m⇒m%n≡0 pool 50 (coprime-divisor co div)
  where
  eq : 50 * t ≡ 33 * pool
  eq = *-cancelˡ-≡ (50 * t) (33 * pool) 2 (trans (sym (*-assoc 2 50 t)) (trans h (*-assoc 2 33 pool)))
  co : Coprime 50 33
  co = gcd≡1⇒coprime refl
  div : 50 ∣ (33 * pool)
  div = divides t (trans (sym eq) (*-comm 50 t))
